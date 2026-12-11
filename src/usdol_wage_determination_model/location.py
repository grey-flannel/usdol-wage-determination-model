"""Location model."""

from typing import Annotated

import pycountry
from pydantic import BaseModel, Field, field_validator

from .zone import Zone

US_STATE_CODES = frozenset(
    subdivision.code.removeprefix('US-') for subdivision in pycountry.subdivisions.get(country_code='US')
)


class Location(BaseModel):
    """Place a wage determination applies to: a state and county, optionally narrowed to a zone."""

    state: Annotated[str, Field(description='Two-letter USPS code of a US state, DC or territory')]
    county: Annotated[str, Field(description='County name')]
    zone: Annotated[Zone, Field(description='Distance band from a center coordinate, for zone-based rates')] = None

    @field_validator('state')
    @classmethod
    def validate_state(cls, value: str) -> str:
        """Require a valid US state, DC or territory code."""
        if value not in US_STATE_CODES:
            raise ValueError(f'Invalid US state or territory code: {value}')
        return value
