"""Root wage determination model."""

from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, NonNegativeInt, TypeAdapter, model_validator

from .construction_type import ConstructionType
from .date_range import DateRange
from .job import Job
from .location import Location
from .minimum_wage import MinimumWage
from .period import Period
from .provenance import Provenance
from .verification import Verification
from .wage import VacationTier, Wage

_minimum_wages_adapter = TypeAdapter(list[MinimumWage])
_vacation_adapter = TypeAdapter(list[VacationTier])


class WageDetermination(BaseModel):
    """One modification of a USDOL Davis-Bacon wage determination, with the wage for one job in one location."""

    id: Annotated[str, Field(
        description='Stable identifier of the record; its scheme is set by the publisher',
        min_length=1,
    )] = None
    decision_number: Annotated[str, Field(
        description='Wage determination number: state, year and sequence, e.g. CA20250001',
        pattern=r'^[A-Z]{2}[0-9]{8}$',
    )]
    modification_number: Annotated[NonNegativeInt, Field(
        description='Modification sequence number of the wage determination; 0 is the original',
    )]
    publication_date: Annotated[date, Field(description='Date this modification was published')]
    effective: Annotated[DateRange, Field(description='Dates this modification is in effect')]
    active: Annotated[bool, Field(description='Whether this is the current version on SAM.gov')]
    construction_type: Annotated[ConstructionType, Field(description='Davis-Bacon construction category')]
    location: Annotated[Location, Field(description='Where the wage determination applies')]
    restrictions: Annotated[str, Field(
        description='Limit the document places on the whole wage determination, as it words it, '
                    'e.g. Navajo Indian Reservation Only',
        min_length=1,
    )] = None
    rate_identifier: Annotated[str, Field(
        description='Source of the rate, as the document lists it with any hyphens restored: '
                    'union-negotiated like LABO0324-012 (craft, local number, rate sequence); '
                    'survey like SUCA2025-100 or state-adopted like SANV2025-001 (prefix, state, year, sequence), '
                    'sometimes without the sequence, like SUWY2004; '
                    'union average like UAVG-NY-0001 (state, sequence); '
                    'survey from a union average like SUUAVG-AZ-0006 (written SUUAVGAZ0006 in the source); '
                    'or empty when the source lists no identifier',
        pattern=r'^([A-Z]{4}[0-9]{4}-[0-9]{3}|S[AU][A-Z]{2}[0-9]{4}|(SU)?UAVG-[A-Z]{2}-[0-9]{4})?$',
    )]
    survey_date: Annotated[date, Field(
        description='Effective date of the underlying rate: CBA effective date or survey completion date',
    )]
    job: Annotated[Job, Field(description='Job the wage applies to')]
    wage: Annotated[Wage, Field(description='Base rate and fringe benefits')] = None
    minimum_wages: Annotated[list[MinimumWage], Field(
        description='Minimum wages the document states for covered contracts, in document order; '
                    'the published rate is left as listed even when it is lower',
        min_length=1,
    )] = None
    notes: Annotated[str, Field(
        description='Free text from the wage determination that the structured fields do not hold: '
                    'footnotes, conditional premiums, alternatives and anything else',
    )] = None
    verification: Annotated[Verification, Field(
        description='How far the record has been checked against its source',
    )] = None
    provenance: Annotated[Provenance, Field(description='Source document and parser the record came from')] = None

    @model_validator(mode='after')
    def validate_dates(self):
        """Require effective start not before publication and survey date not after publication."""
        if self.effective.start_date < self.publication_date:
            raise ValueError(f'Effective start date of {self.effective.start_date} cannot '
                             f'be before publication date of {self.publication_date}')
        if self.survey_date > self.publication_date:
            raise ValueError(f'Survey completion date of {self.survey_date} cannot '
                             f'be after publication date of {self.publication_date}')
        return self

    def model_dump_json(self, *args, **kwargs):
        """Dump to JSON, omitting None values unless exclude_none is given."""
        if 'exclude_none' not in kwargs:
            kwargs['exclude_none'] = True
        return super().model_dump_json(*args, **kwargs)

    def model_dump_tuple(self, *args, **kwargs):
        """Flatten the record into a tuple of strings in `TUPLE_COLUMNS` order, with missing values as empty strings.

        Periodic fringe amounts become one column per period (day, week, month), summed when a period repeats.
        Minimum wages and vacation tiers each become one column holding a JSON array.
        """
        return tuple(get(self) for _, get in _TUPLE_GETTERS)


def _periodic_total(periodic, period) -> Decimal | None:
    amounts = [p.amount for p in periodic or () if p.period == period]
    return sum(amounts, Decimal(0)) if amounts else None


def _str(value) -> str:
    return '' if value is None else str(value)


def _zone(get):
    return lambda w: _str(get(w.location.zone) if w.location.zone else None)


def _wage(get):
    return lambda w: _str(get(w.wage) if w.wage else None)


def _periodic(period):
    return _wage(lambda wage: _periodic_total(wage.fringe.periodic, period))


def _holidays(w) -> str:
    holidays = w.wage.fringe.holidays if w.wage else None
    return str(sorted(str(h) for h in holidays)) if holidays is not None else ''


def _vacation(w) -> str:
    vacation = w.wage.fringe.vacation if w.wage else None
    return _vacation_adapter.dump_json(vacation, exclude_none=True).decode() if vacation else ''


def _minimum_wages(w) -> str:
    return _minimum_wages_adapter.dump_json(w.minimum_wages).decode() if w.minimum_wages else ''


def _provenance(get):
    return lambda w: _str(get(w.provenance) if w.provenance else None)


# Column name and getter, in the order of the record: identity, when, where, which rate, what job, what pay, then
# how far to trust it
_TUPLE_GETTERS = (
    ('id', lambda w: _str(w.id)),
    ('decision_number', lambda w: w.decision_number),
    ('modification_number', lambda w: str(w.modification_number)),
    ('publication_date', lambda w: w.publication_date.isoformat()),
    ('effective.start_date', lambda w: w.effective.start_date.isoformat()),
    ('effective.end_date', lambda w: w.effective.end_date.isoformat()),
    ('active', lambda w: str(w.active)),
    ('restrictions', lambda w: _str(w.restrictions)),
    ('construction_type', lambda w: str(w.construction_type)),
    ('location.state', lambda w: w.location.state),
    ('location.county', lambda w: w.location.county),
    ('location.county_fips', lambda w: _str(w.location.county_fips)),
    ('location.area', lambda w: _str(w.location.area)),
    ('location.zone.center.latitude', _zone(lambda zone: zone.center.latitude)),
    ('location.zone.center.longitude', _zone(lambda zone: zone.center.longitude)),
    ('location.zone.radius_min', _zone(lambda zone: zone.radius_min)),
    ('location.zone.radius_max', _zone(lambda zone: zone.radius_max)),
    ('rate_identifier', lambda w: w.rate_identifier),
    ('survey_date', lambda w: w.survey_date.isoformat()),
    ('job.classification', lambda w: w.job.classification),
    ('job.subclassification', lambda w: _str(w.job.subclassification)),
    ('wage.currency', _wage(lambda wage: wage.currency)),
    ('wage.unit', _wage(lambda wage: wage.unit)),
    ('wage.rate', _wage(lambda wage: wage.rate)),
    ('wage.fringe.fixed', _wage(lambda wage: wage.fringe.fixed)),
    ('wage.fringe.percentage', _wage(lambda wage: wage.fringe.percentage)),
    ('wage.fringe.periodic.day', _periodic(Period.day)),
    ('wage.fringe.periodic.week', _periodic(Period.week)),
    ('wage.fringe.periodic.month', _periodic(Period.month)),
    ('wage.fringe.holidays', _holidays),
    ('wage.fringe.vacation', _vacation),
    ('minimum_wages', _minimum_wages),
    ('notes', lambda w: _str(w.notes)),
    ('verification', lambda w: _str(w.verification)),
    ('provenance.source_sha256', _provenance(lambda provenance: provenance.source_sha256)),
    ('provenance.source_url', _provenance(lambda provenance: provenance.source_url)),
    ('provenance.source_lines.first', _provenance(lambda p: p.source_lines[0] if p.source_lines else None)),
    ('provenance.source_lines.last', _provenance(lambda p: p.source_lines[1] if p.source_lines else None)),
    ('provenance.parser_version', _provenance(lambda provenance: provenance.parser_version)),
)

TUPLE_COLUMNS = tuple(name for name, _ in _TUPLE_GETTERS)
"""Column names of `WageDetermination.model_dump_tuple`, in order."""
