"""Wage and fringe benefit models."""

from decimal import Decimal
from typing import Annotated, Set

from pydantic import BaseModel, Field, field_serializer, model_validator
from pydantic_extra_types.currency_code import Currency

from .holiday import Holiday


class Fringe(BaseModel):
    """Fringe benefits: a fixed hourly amount, a percentage of the base rate, or both, plus paid holidays."""

    fixed: Annotated[Decimal, Field(
        description='Fringe benefits in currency per hour', max_digits=6, decimal_places=3, ge=0.0,
    )] = None
    percentage: Annotated[Decimal, Field(
        description='Fringe benefits as a fraction of the base rate, e.g. 0.123',
        max_digits=4, decimal_places=3, ge=0.0,
    )] = None
    holidays: Annotated[Set[Holiday], Field(description='Paid holidays')] = None

    @field_serializer('holidays', when_used='json')
    def serialize_holidays(self, holidays: Set[Holiday]) -> list[Holiday] | None:
        """Serialize holidays in Holiday enum order for stable JSON output."""
        return None if holidays is None else [h for h in Holiday if h in holidays]

    @model_validator(mode='after')
    def validate_at_least_one_provided(self):
        """Require a fixed amount, a percentage, or both."""
        if self.fixed is None and self.percentage is None:
            raise ValueError('At least one of fixed or percentage must be provided.')
        return self


class Wage(BaseModel):
    """Hourly base wage rate and its fringe benefits."""

    currency: Annotated[Currency, Field(description='Currency code of the rate and fixed fringe')] = 'USD'
    rate: Annotated[Decimal, Field(description='Hourly base rate', max_digits=6, decimal_places=3, ge=0.0)]
    fringe: Annotated[Fringe, Field(description='Fringe benefits paid in addition to the base rate')]
