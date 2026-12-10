from datetime import date
from typing import Annotated

from pydantic import BaseModel, Field, NonNegativeInt, model_validator

from .construction_type import ConstructionType
from .date_range import DateRange
from .job import Job
from .location import Location
from .wage import Wage


class WageDetermination(BaseModel):
    decision_number: Annotated[str, Field(pattern=r'^[A-Z]{2}[0-9]{8}$')]
    modification_number: NonNegativeInt
    publication_date: date
    effective: DateRange
    active: bool
    construction_type: ConstructionType
    location: Location
    rate_identifier: str
    survey_date: date
    job: Job
    wage: Wage = None
    notes: str = None

    @model_validator(mode='after')
    def validate_dates(self):
        if self.effective.start_date < self.publication_date:
            raise ValueError(f'Effective start date of {self.effective.start_date} cannot '
                             f'be before publication date of {self.publication_date}')
        if self.survey_date > self.publication_date:
            raise ValueError(f'Survey completion date of {self.survey_date} cannot '
                             f'be after publication date of {self.publication_date}')
        return self

    def model_dump_json(self, *args, **kwargs):
        if 'exclude_none' not in kwargs:
            kwargs['exclude_none'] = True
        return super().model_dump_json(*args, **kwargs)

    def model_dump_tuple(self, *args, **kwargs):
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
