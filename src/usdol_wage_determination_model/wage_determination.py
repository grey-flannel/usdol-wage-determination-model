"""Root wage determination model."""

from datetime import date
from typing import Annotated

from pydantic import BaseModel, Field, NonNegativeInt, model_validator

from .construction_type import ConstructionType
from .date_range import DateRange
from .job import Job
from .location import Location
from .wage import Wage


class WageDetermination(BaseModel):
    """One modification of a USDOL Davis-Bacon wage determination, with the wage for one job in one location."""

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
    rate_identifier: Annotated[str, Field(
        description='Source of the rate: union-negotiated like LABO0324-012 (craft, local number, rate sequence), '
                    'survey like SUCA2025-100, union average like UAVG-NY-0001, '
                    'or empty when the source lists no identifier',
        pattern=r'^([A-Z]{4}[0-9]{4}-[0-9]{3}|UAVG-[A-Z]{2}-[0-9]{4})?$',
    )]
    survey_date: Annotated[date, Field(
        description='Effective date of the underlying rate: CBA effective date or survey completion date',
    )]
    job: Annotated[Job, Field(description='Job the wage applies to')]
    wage: Annotated[Wage, Field(description='Base rate and fringe benefits')] = None
    notes: Annotated[str, Field(description='Free-text notes from the wage determination')] = None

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
        """Flatten the record into a fixed-order tuple of strings, with missing optional values as empty strings."""
        zone = self.location.zone
        wage = self.wage
        fringe = wage.fringe if wage else None
        holidays = fringe.holidays if fringe else None
        return (
            self.decision_number,
            str(self.modification_number),
            self.publication_date.isoformat(),
            self.effective.start_date.isoformat(),
            self.effective.end_date.isoformat(),
            str(self.active),
            str(self.construction_type),
            self.location.state,
            self.location.county,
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
        )


def _str(value) -> str:
    return '' if value is None else str(value)
