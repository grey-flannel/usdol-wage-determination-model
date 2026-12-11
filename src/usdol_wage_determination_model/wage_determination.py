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
from .wage import Wage

PERIODIC_COLUMNS = (Period.day, Period.week, Period.month)

_minimum_wages_adapter = TypeAdapter(list[MinimumWage])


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
        """Flatten the record into a fixed-order tuple of strings, with missing optional values as empty strings.

        Columns added after version 0.6.0 follow the original ones, so earlier columns keep their positions.
        Periodic fringe amounts become one column per period (day, week, month), summed when a period repeats.
        Minimum wages become one column holding a JSON array.
        """
        location = self.location
        zone = location.zone
        wage = self.wage
        fringe = wage.fringe if wage else None
        holidays = fringe.holidays if fringe else None
        periodic = fringe.periodic if fringe else None
        provenance = self.provenance
        return (
            self.decision_number,
            str(self.modification_number),
            self.publication_date.isoformat(),
            self.effective.start_date.isoformat(),
            self.effective.end_date.isoformat(),
            str(self.active),
            str(self.construction_type),
            location.state,
            location.county,
            _str(zone.center.latitude if zone else None),
            _str(zone.center.longitude if zone else None),
            _str(zone.radius_min if zone else None),
            _str(zone.radius_max if zone else None),
            self.survey_date.isoformat(),
            self.job.classification,
            _str(self.job.subclassification),
            _str(wage.currency if wage else None),
            _str(wage.rate if wage else None),
            _str(fringe.fixed if fringe else None),
            _str(fringe.percentage if fringe else None),
            str(sorted(str(h) for h in holidays)) if holidays is not None else '',
            _str(self.notes),
            _str(location.county_fips),
            _str(location.area),
            _str(wage.unit if wage else None),
            *(_str(_periodic_total(periodic, period)) for period in PERIODIC_COLUMNS),
            _minimum_wages_adapter.dump_json(self.minimum_wages).decode() if self.minimum_wages else '',
            _str(self.restrictions),
            _str(self.verification),
            _str(provenance.source_sha256 if provenance else None),
            _str(provenance.source_url if provenance else None),
            _str(provenance.parser_version if provenance else None),
            _str(self.id),
        )


def _periodic_total(periodic, period) -> Decimal | None:
    amounts = [p.amount for p in periodic or () if p.period == period]
    return sum(amounts, Decimal(0)) if amounts else None


def _str(value) -> str:
    return '' if value is None else str(value)
