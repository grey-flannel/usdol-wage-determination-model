"""Paid holiday enum."""

from enum import StrEnum


# These names were taken from the Python holidays package for consistency, and are listed in calendar order.
# Presidents' Day is Washington's Birthday, its federal name.
class Holiday(StrEnum):
    """Paid holidays that can be listed in a wage determination's fringe benefits."""

    new_years_day = 'New Year\'s Day'
    mlk_day = 'Martin Luther King Jr. Day'
    lincolns_birthday = 'Lincoln\'s Birthday'
    washingtons_birthday = 'Washington\'s Birthday'
    good_friday = 'Good Friday'
    memorial_day = 'Memorial Day'
    juneteenth = 'Juneteenth National Independence Day'
    independence_day = 'Independence Day'
    labor_day = 'Labor Day'
    columbus_day = 'Columbus Day'
    election_day = 'Election Day'
    veterans_day = 'Veterans Day'
    thanksgiving_day = 'Thanksgiving Day'
    day_after_thanksgiving = 'Day After Thanksgiving'
    christmas_eve = 'Christmas Eve'
    christmas_day = 'Christmas Day'
    new_years_eve = 'New Year\'s Eve'
