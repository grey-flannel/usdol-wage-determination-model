"""Pay period enum."""

from enum import StrEnum


class Period(StrEnum):
    """Period an amount of pay is quoted for."""

    hour = 'hour'
    day = 'day'
    week = 'week'
    month = 'month'
