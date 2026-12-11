"""Date range model."""

from datetime import date
from typing import Annotated

from pydantic import BaseModel, Field, model_validator


class DateRange(BaseModel):
    """Inclusive range of dates, open-ended when no end date is given."""

    start_date: Annotated[date, Field(description='First date of the range')]
    end_date: Annotated[date, Field(
        description='Last date of the range; defaults to the maximum date (open-ended)',
    )] = date.max

    @model_validator(mode='after')
    def validate_end(self):
        """Require the end date to be on or after the start date."""
        if self.end_date < self.start_date:
            raise ValueError(f'End date of {self.end_date} cannot be before '
                             f'start date of {self.start_date}')
        return self
