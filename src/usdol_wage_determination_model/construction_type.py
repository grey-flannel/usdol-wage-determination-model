"""Davis-Bacon construction categories."""

from enum import StrEnum


class ConstructionType(StrEnum):
    """Davis-Bacon Act construction category that a wage determination applies to."""

    building = 'building'
    highway = 'highway'
    heavy = 'heavy'
    residential = 'residential'
