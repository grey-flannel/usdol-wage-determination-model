"""Wage and fringe benefit models."""

from decimal import Decimal
from typing import Annotated, Literal, Set

from pydantic import BaseModel, Field, NonNegativeInt, PositiveInt, field_serializer, model_validator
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


class VacationTier(BaseModel):
    """Vacation earned by employees within a range of service: a percentage, an hourly amount, or paid time off."""

    service_months_min: Annotated[NonNegativeInt, Field(
        description='Months of service at which the tier starts, inclusive; 0 when it applies from hire',
    )]
    service_months_max: Annotated[PositiveInt, Field(
        description='Months of service at which the tier ends, exclusive; omitted when it has no upper limit',
    )] = None
    percentage: Annotated[Decimal, Field(
        description='Vacation credit as a fraction of the base rate, e.g. 0.08 for 8%',
        max_digits=5, decimal_places=4, gt=0.0,
    )] = None
    fixed: Annotated[Decimal, Field(
        description='Vacation credit in currency per hour', max_digits=7, decimal_places=4, gt=0.0,
    )] = None
    weeks: Annotated[PositiveInt, Field(
        description='Weeks of paid vacation per year, added to any days',
    )] = None
    days: Annotated[PositiveInt, Field(
        description='Days of paid vacation per year, added to any weeks',
    )] = None

    @model_validator(mode='after')
    def validate_service_range(self):
        """Require the end of the service range to be after its start."""
        if self.service_months_max is not None and self.service_months_max <= self.service_months_min:
            raise ValueError(f'Maximum service of {self.service_months_max} months must be '
                             f'greater than minimum service of {self.service_months_min} months')
        return self

    @model_validator(mode='after')
    def validate_one_benefit(self):
        """Require exactly one kind of benefit: a percentage, a fixed amount, or time off in weeks, days or both."""
        time_off = self.weeks if self.weeks is not None else self.days
        if sum(benefit is not None for benefit in (self.percentage, self.fixed, time_off)) != 1:
            raise ValueError('Exactly one of percentage, fixed, or weeks and days must be provided.')
        return self


class Fringe(BaseModel):
    """Fringe benefits: a fixed hourly amount, percentage of the base rate, periodic amounts, holidays and vacation."""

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
    vacation: Annotated[list[VacationTier], Field(
        description='Vacation that depends on length of service, in order of service, in addition to the other '
                    'amounts; at most one tier applies to an employee, and service outside every tier has no '
                    'vacation listed',
        min_length=1, exclude_if=lambda vacation: vacation is None,
    )] = None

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

    @model_validator(mode='after')
    def validate_vacation_order(self):
        """Require vacation tiers in order of service, with no overlap."""
        tiers = self.vacation or []
        for tier, following in zip(tiers, tiers[1:]):
            if tier.service_months_max is None or tier.service_months_max > following.service_months_min:
                raise ValueError('Vacation tiers must be in order of service and must not overlap.')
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
