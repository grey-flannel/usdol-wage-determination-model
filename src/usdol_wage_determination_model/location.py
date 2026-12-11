"""Location model."""

from typing import Annotated

import pycountry
from pydantic import BaseModel, Field, field_validator, model_validator

from .zone import Zone

US_STATE_CODES = frozenset(
    subdivision.code.removeprefix('US-') for subdivision in pycountry.subdivisions.get(country_code='US')
)

# Two-digit FIPS state codes (Census ANSI codes), which pycountry does not carry, for every code in US_STATE_CODES
STATE_FIPS_CODES = {
    'AL': '01', 'AK': '02', 'AZ': '04', 'AR': '05', 'CA': '06', 'CO': '08', 'CT': '09', 'DE': '10', 'DC': '11',
    'FL': '12', 'GA': '13', 'HI': '15', 'ID': '16', 'IL': '17', 'IN': '18', 'IA': '19', 'KS': '20', 'KY': '21',
    'LA': '22', 'ME': '23', 'MD': '24', 'MA': '25', 'MI': '26', 'MN': '27', 'MS': '28', 'MO': '29', 'MT': '30',
    'NE': '31', 'NV': '32', 'NH': '33', 'NJ': '34', 'NM': '35', 'NY': '36', 'NC': '37', 'ND': '38', 'OH': '39',
    'OK': '40', 'OR': '41', 'PA': '42', 'RI': '44', 'SC': '45', 'SD': '46', 'TN': '47', 'TX': '48', 'UT': '49',
    'VT': '50', 'VA': '51', 'WA': '53', 'WV': '54', 'WI': '55', 'WY': '56', 'AS': '60', 'GU': '66', 'MP': '69',
    'PR': '72', 'UM': '74', 'VI': '78',
}


class Location(BaseModel):
    """Place a wage determination applies to: a state and county, optionally narrowed to an area or a zone."""

    state: Annotated[str, Field(description='Two-letter USPS code of a US state, DC or territory')]
    county: Annotated[str, Field(
        description='County name, or the equivalent: parish, borough, census area, independent city',
    )]
    county_fips: Annotated[str, Field(
        description='Five-digit FIPS code of the county or equivalent: two-digit state code, three-digit county code',
        pattern=r'^[0-9]{5}$',
    )] = None
    area: Annotated[str, Field(
        description='Part of the county the rate is limited to, as the document words it, '
                    'e.g. north of the 63rd parallel, City of Hartford, within 25 miles of Los Angeles',
        min_length=1,
    )] = None
    zone: Annotated[Zone, Field(description='Distance band from a center coordinate, for zone-based rates')] = None

    @field_validator('state')
    @classmethod
    def validate_state(cls, value: str) -> str:
        """Require a valid US state, DC or territory code."""
        if value not in US_STATE_CODES:
            raise ValueError(f'Invalid US state or territory code: {value}')
        return value

    @model_validator(mode='after')
    def validate_county_fips(self):
        """Require the county FIPS code to start with the state's FIPS code."""
        if self.county_fips is not None and self.county_fips[:2] != STATE_FIPS_CODES[self.state]:
            raise ValueError(f'County FIPS code {self.county_fips} is not in state {self.state}, '
                             f'whose FIPS code is {STATE_FIPS_CODES[self.state]}')
        return self
