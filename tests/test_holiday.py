import holidays

from usdol_wage_determination_model import Holiday

undated = [Holiday.floating_holiday, Holiday.personal_day, Holiday.employee_birthday]


def _holidays_package_names():
    names = set()
    for subdivision in holidays.US.subdivisions:
        calendar = holidays.US(subdiv=subdivision, years=range(2017, 2031),
                               categories=holidays.US.supported_categories)
        for value in calendar.values():
            names |= set(value.split('; '))
    return names


def test_dated_names_match_holidays_package():
    names = _holidays_package_names()
    dated = [h for h in Holiday if h not in undated]
    assert [h.value for h in dated if h.value not in names] == []


def test_undated_names_are_not_in_holidays_package():
    names = _holidays_package_names()
    assert [h.value for h in undated if h.value in names] == []


def test_declaration_order():
    # Calendar order for dated holidays, then the paid days with no fixed date; JSON output follows this order
    assert [h.value for h in Holiday] == [
        'New Year\'s Day',
        'Martin Luther King Jr. Day',
        'Inauguration Day',
        'Lincoln\'s Birthday',
        'Washington\'s Birthday',
        'Good Friday',
        'Patriots\' Day',
        'Memorial Day',
        'Juneteenth National Independence Day',
        'Independence Day',
        'Victory Day',
        'Labor Day',
        'Columbus Day',
        'Election Day',
        'Veterans Day',
        'Thanksgiving Day',
        'Day After Thanksgiving',
        'Christmas Eve',
        'Christmas Day',
        'New Year\'s Eve',
        'Floating Holiday',
        'Personal Day',
        'Employee\'s Birthday',
    ]
