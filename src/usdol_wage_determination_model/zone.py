"""Zone model."""

from typing import Annotated

from pydantic import BaseModel, Field, NonNegativeFloat, model_validator
from pydantic_extra_types.coordinate import Coordinate


class Zone(BaseModel):
    """Distance band (radius_min to radius_max, in miles) around a center coordinate, used for zone-based rates."""

    center: Annotated[Coordinate, Field(description='Center coordinate the radii are measured from')]
    radius_min: Annotated[NonNegativeFloat, Field(description='Inner radius of the band, in miles')] = 0.0
    radius_max: Annotated[NonNegativeFloat, Field(description='Outer radius of the band, in miles')] = float('inf')

    @model_validator(mode='after')
    def validate_radii(self):
        """Require the max radius to be larger than the min radius."""
        if self.radius_max <= self.radius_min:
            raise ValueError(f'Max radius of {self.radius_max} must be '
                             f'larger than min radius of {self.radius_min}')
        return self
