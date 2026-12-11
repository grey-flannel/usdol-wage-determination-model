"""Wage and fringe benefit models."""

from decimal import Decimal
from typing import Annotated, Literal, Set

from pydantic import BaseModel, Field, field_serializer, model_validator
from pydantic_extra_types.currency_code import Currency

from .holiday import Holiday
from .period import Period


class PeriodicAmount(BaseModel):
    """Fringe amount paid once per day, week or month rather than per hour worked."""

    amount: Annotated[Decimal, Field(
        description='Amount in currency per period', max_digits=9, decimal_places=4, ge=0.0,
    )]
    period: Annotated[Literal[Period.day, Period.week, Period.month], Field(
        description='Period the amount is paid for; hourly amounts belong in Fringe.fixed',
    )]


class Fringe(BaseModel):
    """Fringe benefits: a fixed hourly amount, a percentage of the base rate, periodic amounts, plus paid holidays."""

    fixed: Annotated[Decimal, Field(
        description='Fringe benefits in currency per hour', max_digits=7, decimal_places=4, ge=0.0,
    )] = None
    percentage: Annotated[Decimal, Field(
        description='Fringe benefits as a fraction of the base rate, e.g. 0.5925 for 59.25%',
        max_digits=5, decimal_places=4, ge=0.0,
    )] = None
    periodic: Annotated[list[PeriodicAmount], Field(
        description='Amounts paid per day, week or month in addition to the hourly fringe, in source order',
        min_length=1,
    )] = None
    holidays: Annotated[Set[Holiday], Field(description='Paid holidays')] = None

    @field_serializer('holidays', when_used='json')
    def serialize_holidays(self, holidays: Set[Holiday]) -> list[Holiday] | None:
        """Serialize holidays in Holiday enum order for stable JSON output."""
        return None if holidays is None else [h for h in Holiday if h in holidays]

    @model_validator(mode='after')
    def validate_at_least_one_provided(self):
        """Require a fixed amount, a percentage, periodic amounts, or any combination."""
        if self.fixed is None and self.percentage is None and self.periodic is None:
            raise ValueError('At least one of fixed, percentage or periodic must be provided.')
        return self


class Wage(BaseModel):
    """Base wage rate and its fringe benefits."""

    currency: Annotated[Currency, Field(description='Currency code of the rate and fixed fringe')] = 'USD'
    rate: Annotated[Decimal, Field(description='Base rate per unit', max_digits=6, decimal_places=3, ge=0.0)]
    unit: Annotated[Literal[Period.hour, Period.day], Field(
        description='Period the base rate is quoted for: hour, or day for rates quoted per day; '
                    'omitted from serialized output when hour',
        exclude_if=lambda unit: unit == Period.hour,
    )] = Period.hour
    fringe: Annotated[Fringe, Field(description='Fringe benefits paid in addition to the base rate')]
