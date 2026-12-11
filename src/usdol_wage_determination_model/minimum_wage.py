"""Minimum wage model."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field

from .date_range import DateRange


class MinimumWage(BaseModel):
    """Hourly minimum wage that a wage determination states under an order or law, for a period of dates."""

    order: Annotated[str, Field(
        description='Order or law that sets the minimum, as the document names it, e.g. Executive Order 13658',
        min_length=1,
    )]
    rate: Annotated[Decimal, Field(description='Minimum hourly rate', max_digits=6, decimal_places=3, ge=0.0)]
    effective: Annotated[DateRange, Field(description='Dates the minimum rate applies')]
