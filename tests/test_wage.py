import json
import os
import subprocess  # nosec B404
import sys
from copy import deepcopy
from decimal import Decimal

from pydantic import ValidationError
from pytest import raises

from .common import check_error
from .data import test_periodic, test_vacation, test_wage

from usdol_wage_determination_model import Fringe, Holiday, Period, PeriodicAmount, VacationTier, Wage


def test_basic_values():
    wage = Wage(**test_wage)
    assert wage.currency == test_wage['currency']
    assert wage.rate == Decimal(test_wage['rate'])
    assert wage.unit == Period.day
    assert wage.fringe.fixed == Decimal(test_wage['fringe']['fixed'])
    assert wage.fringe.percentage == Decimal(test_wage['fringe']['percentage'])
    assert wage.fringe.periodic == [
        PeriodicAmount(amount=Decimal('456.70'), period=Period.week),
        PeriodicAmount(amount=Decimal('67.10'), period=Period.day),
    ]


def test_zero_values():
    test_zero_values = deepcopy(test_wage)
    test_zero_values['rate'] = '0.0'
    test_zero_values['fringe'] = {'fixed': '0.0', 'percentage': '0.0', 'periodic': [{'amount': '0', 'period': 'week'}]}
    wage = Wage(**test_zero_values)
    assert wage.currency == test_wage['currency']
    assert wage.rate == Decimal('0.0')
    assert wage.fringe.fixed == Decimal('0.0')
    assert wage.fringe.percentage == Decimal('0.0')
    assert wage.fringe.periodic[0].amount == Decimal('0')


def test_default_currency():
    test_default_currency = deepcopy(test_wage)
    del test_default_currency['currency']
    wage = Wage(**test_default_currency)
    assert wage.currency == test_wage['currency']
    assert wage.rate == Decimal(test_wage['rate'])
    assert wage.fringe.fixed == Decimal(test_wage['fringe']['fixed'])
    assert wage.fringe.percentage == Decimal(test_wage['fringe']['percentage'])


def test_alternate_currency():
    test_alt_currency = deepcopy(test_wage)
    test_alt_currency['currency'] = 'EUR'
    wage = Wage(**test_alt_currency)
    assert wage.currency == 'EUR'
    assert wage.rate == Decimal(test_wage['rate'])
    assert wage.fringe.fixed == Decimal(test_wage['fringe']['fixed'])
    assert wage.fringe.percentage == Decimal(test_wage['fringe']['percentage'])


def test_fringe_fixed_only():
    test_fringe_fixed_only = deepcopy(test_wage)
    del test_fringe_fixed_only['fringe']['percentage']
    wage = Wage(**test_fringe_fixed_only)
    assert wage.currency == 'USD'
    assert wage.rate == Decimal(test_wage['rate'])
    assert wage.fringe.fixed == Decimal(test_wage['fringe']['fixed'])
    assert wage.fringe.percentage is None


def test_fringe_percentage_only():
    test_fringe_percentage_only = deepcopy(test_wage)
    del test_fringe_percentage_only['fringe']['fixed']
    wage = Wage(**test_fringe_percentage_only)
    assert wage.currency == 'USD'
    assert wage.rate == Decimal(test_wage['rate'])
    assert wage.fringe.fixed is None
    assert wage.fringe.percentage == Decimal(test_wage['fringe']['percentage'])


def test_fractional_values():
    test_fractional_values = deepcopy(test_wage)
    test_fractional_values['rate'] = '123.456'
    test_fractional_values['fringe']['fixed'] = '12.345'
    wage = Wage(**test_fractional_values)
    assert wage.currency == 'USD'
    assert wage.rate == Decimal('123.456')
    assert wage.fringe.fixed == Decimal('12.345')
    assert wage.fringe.percentage == Decimal(test_wage['fringe']['percentage'])


def test_fringe_fixed_four_decimal_places():
    test_fringe = deepcopy(test_wage)
    test_fringe['fringe'] = {'fixed': '59.6525'}
    assert Wage(**test_fringe).fringe.fixed == Decimal('59.6525')


def test_holidays():
    all_holidays = {h.value for h in Holiday}
    test_holidays = deepcopy(test_wage)
    test_holidays['fringe']['holidays'] = all_holidays
    wage = Wage(**test_holidays)
    assert wage.fringe.holidays == all_holidays


def test_bad_currency():
    test_bad_currency = deepcopy(test_wage)
    test_bad_currency['currency'] = 'FOO'
    with raises(ValidationError) as error:
        Wage(**test_bad_currency)
    check_error(error, 'Invalid currency code.')


def test_bad_rate():
    test_bad_rate = deepcopy(test_wage)
    del test_bad_rate['rate']
    with raises(ValidationError) as error:
        Wage(**test_bad_rate)
    check_error(error, 'Field required')
    test_bad_rate['rate'] = None
    with raises(ValidationError) as error:
        Wage(**test_bad_rate)
    check_error(error, 'Decimal input should be an integer, float, string or Decimal object')
    test_bad_rate['rate'] = 'foo'
    with raises(ValidationError) as error:
        Wage(**test_bad_rate)
    check_error(error, 'Input should be a valid decimal')
    test_bad_rate['rate'] = '-123.45'
    with raises(ValidationError) as error:
        Wage(**test_bad_rate)
    check_error(error, 'Input should be greater than or equal to 0.0')
    test_bad_rate['rate'] = '12.3456'
    with raises(ValidationError) as error:
        Wage(**test_bad_rate)
    check_error(error, 'Decimal input should have no more than 3 decimal places')
    test_bad_rate['rate'] = '1234.567'
    with raises(ValidationError) as error:
        Wage(**test_bad_rate)
    check_error(error, 'Decimal input should have no more than 6 digits in total')


def test_bad_fringe():
    test_bad_fringe = deepcopy(test_wage)
    test_bad_fringe['fringe'] = None
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Input should be a valid dictionary or instance of Fringe')
    test_bad_fringe['fringe'] = 'foo'
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Input should be a valid dictionary or instance of Fringe')
    test_bad_fringe['fringe'] = '12.34'
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Input should be a valid dictionary or instance of Fringe')
    test_bad_fringe['fringe'] = {'fixed': None}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Decimal input should be an integer, float, string or Decimal object')
    test_bad_fringe['fringe'] = {}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Value error, At least one of fixed, percentage or periodic must be provided')
    test_bad_fringe['fringe'] = {'fixed': 'foo'}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Input should be a valid decimal')
    test_bad_fringe['fringe'] = {'fixed': '-123.45'}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Input should be greater than or equal to 0.0')
    test_bad_fringe['fringe'] = {'fixed': '12.34567'}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Decimal input should have no more than 4 decimal places')
    test_bad_fringe['fringe'] = {'fixed': '1234.5678'}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Decimal input should have no more than 7 digits in total')
    test_bad_fringe['fringe'] = {'percentage': None}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Decimal input should be an integer, float, string or Decimal object')
    test_bad_fringe['fringe'] = {'percentage': 'foo'}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Input should be a valid decimal')
    test_bad_fringe['fringe'] = {'percentage': '-0.123'}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Input should be greater than or equal to 0.0')
    test_bad_fringe['fringe'] = {'percentage': '0.12345'}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Decimal input should have no more than 4 decimal places')
    test_bad_fringe['fringe'] = {'percentage': '12.234'}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Decimal input should have no more than 1 digit before the decimal point')
    test_bad_fringe['fringe'] = {'percentage': '10'}
    with raises(ValidationError) as error:
        Wage(**test_bad_fringe)
    check_error(error, 'Decimal input should have no more than 1 digit before the decimal point')


def test_bad_holidays():
    test_bad_holidays = deepcopy(test_wage)
    test_bad_holidays['fringe']['holidays'] = None
    with raises(ValidationError) as error:
        Wage(**test_bad_holidays)
    check_error(error, 'Input should be a valid set')
    test_bad_holidays['fringe']['holidays'] = 'Not A Holiday'
    with raises(ValidationError) as error:
        Wage(**test_bad_holidays)
    check_error(error, 'Input should be a valid set')
    test_bad_holidays['fringe']['holidays'] = {'Not A Holiday'}
    with raises(ValidationError) as error:
        Wage(**test_bad_holidays)
    check_error(error, 'Input should be "New Year\'s Day"')


def _fringe_json_in_subprocess(seed):
    code = (
        'from usdol_wage_determination_model.wage import Fringe;'
        'print(Fringe(fixed="1.0", holidays=["Christmas Day", "Labor Day", "New Year\'s Day",'
        ' "Veterans Day", "Memorial Day"]).model_dump_json())'
    )
    env = {**os.environ, 'PYTHONHASHSEED': str(seed)}
    result = subprocess.run(  # noqa: S603  # nosec B603
        [sys.executable, '-c', code], env=env, capture_output=True, text=True, check=True
    )
    return result.stdout.strip()


def test_fringe_holidays_json_deterministic_across_hash_seeds():
    outputs = {_fringe_json_in_subprocess(seed) for seed in (0, 1, 2, 3, 42, 12345)}
    assert len(outputs) == 1
    holidays = json.loads(outputs.pop())['holidays']
    assert holidays == ['New Year\'s Day', 'Memorial Day', 'Labor Day', 'Veterans Day', 'Christmas Day']


def test_fringe_holidays_json_calendar_order_ignores_input_order():
    expected = [h.value for h in Holiday]
    for holidays in (list(Holiday), list(reversed(Holiday)), [Holiday.christmas_day, Holiday.mlk_day] * 2):
        fringe = Fringe(fixed='1.0', holidays=holidays)
        dumped = fringe.model_dump(mode='json')['holidays']
        assert dumped == [h for h in expected if h in {Holiday(x) for x in holidays}]
        assert json.loads(fringe.model_dump_json())['holidays'] == dumped
    assert Fringe(fixed='1.0', holidays=list(reversed(Holiday))).model_dump(mode='json')['holidays'] == expected


def test_fringe_holidays_duplicates_collapse():
    fringe = Fringe(fixed='1.0', holidays=['Labor Day', 'Labor Day', Holiday.labor_day])
    assert fringe.model_dump(mode='json')['holidays'] == ['Labor Day']


def test_fringe_holidays_none_serializes_as_none():
    fringe = Fringe(fixed='1.0')
    assert fringe.model_dump(mode='json')['holidays'] is None
    assert json.loads(fringe.model_dump_json())['holidays'] is None


def test_fringe_holidays_python_dump_is_still_a_set():
    fringe = Fringe(fixed='1.0', holidays=['Labor Day', 'Christmas Day'])
    assert fringe.model_dump()['holidays'] == {Holiday.labor_day, Holiday.christmas_day}
    assert isinstance(fringe.model_dump()['holidays'], set)


def test_fringe_percentage_four_decimal_places():
    # 59.25% and 21.25% lost their last digit at three places (issue #11)
    for percentage in ('0.5925', '0.2125', '0.0001', '9.9999', '0.123'):
        test_fringe = deepcopy(test_wage)
        test_fringe['fringe'] = {'percentage': percentage}
        assert Wage(**test_fringe).fringe.percentage == Decimal(percentage)


def test_fringe_percentage_serializes_as_given():
    for percentage in ('0.5925', '0.123', '0.06', '0.0'):
        fringe = Fringe(percentage=percentage)
        assert json.loads(fringe.model_dump_json())['percentage'] == percentage


def test_default_unit_is_hour():
    test_hourly = deepcopy(test_wage)
    del test_hourly['unit']
    assert Wage(**test_hourly).unit == Period.hour
    assert Wage(**test_hourly).unit == 'hour'


def test_units():
    # CA20260015.6 CARP0213-002 quotes diver rates per day
    for unit in ('hour', 'day', Period.hour, Period.day):
        test_unit = deepcopy(test_wage)
        test_unit['unit'] = unit
        assert Wage(**test_unit).unit == unit


def test_bad_units():
    for unit in ('week', 'month', 'Day', 'hourly', '', None, 1):
        test_bad_unit = deepcopy(test_wage)
        test_bad_unit['unit'] = unit
        with raises(ValidationError) as error:
            Wage(**test_bad_unit)
        check_error(error, "Input should be <Period.hour: 'hour'> or <Period.day: 'day'>")


def test_hourly_unit_is_omitted_from_output():
    test_hourly = deepcopy(test_wage)
    for unit in (None, 'hour'):
        if unit is None:
            del test_hourly['unit']
        else:
            test_hourly['unit'] = unit
        wage = Wage(**test_hourly)
        assert 'unit' not in json.loads(wage.model_dump_json())
        assert 'unit' not in wage.model_dump()
        assert 'unit' not in wage.model_dump(mode='json')
        assert Wage(**json.loads(wage.model_dump_json())).unit == Period.hour


def test_daily_unit_is_written():
    wage = Wage(**test_wage)
    dumped = json.loads(wage.model_dump_json())
    assert dumped['unit'] == 'day'
    assert list(dumped) == ['currency', 'rate', 'unit', 'fringe']
    assert Wage(**dumped) == wage


def test_fringe_periodic_only():
    # IN20260002.3 TEAM0135-001: $36.40 per day and $450.00 per week, with no hourly fringe
    fringe = Fringe(periodic=[{'amount': '36.40', 'period': 'day'}, {'amount': '450.00', 'period': 'week'}])
    assert fringe.fixed is None
    assert fringe.percentage is None
    assert [(p.amount, p.period) for p in fringe.periodic] == [
        (Decimal('36.40'), Period.day), (Decimal('450.00'), Period.week),
    ]


def test_fringe_periodic_periods():
    for period in ('day', 'week', 'month', Period.day, Period.week, Period.month):
        amount = PeriodicAmount(amount='422.50', period=period)
        assert amount.period == period
        assert isinstance(amount.period, Period)


def test_fringe_periodic_keeps_source_order_and_repeats():
    periodic = [
        {'amount': '67.10', 'period': 'day'},
        {'amount': '456.70', 'period': 'week'},
        {'amount': '10.00', 'period': 'day'},
    ]
    fringe = Fringe(fixed='0.70', periodic=periodic)
    dumped = json.loads(fringe.model_dump_json())['periodic']
    assert dumped == periodic
    assert Fringe(**json.loads(fringe.model_dump_json(exclude_none=True))) == fringe


def test_fringe_periodic_round_trip():
    wage = Wage(**test_wage)
    dumped = json.loads(wage.model_dump_json())
    assert dumped['fringe']['periodic'] == test_periodic
    assert Wage(**dumped) == wage


def test_fringe_periodic_omitted_when_absent():
    test_no_periodic = deepcopy(test_wage)
    del test_no_periodic['fringe']['periodic']
    fringe = Wage(**test_no_periodic).fringe
    assert fringe.periodic is None
    assert 'periodic' not in json.loads(fringe.model_dump_json(exclude_none=True))


def test_bad_fringe_periodic():
    bad_periodics = (
        (None, 'Input should be a valid list'),
        ('456.70', 'Input should be a valid list'),
        ({'amount': '456.70', 'period': 'week'}, 'Input should be a valid list'),
        ([], 'List should have at least 1 item after validation, not 0'),
        (['456.70'], 'Input should be a valid dictionary or instance of PeriodicAmount'),
        ([{'period': 'week'}], 'Field required'),
        ([{'amount': '456.70'}], 'Field required'),
        ([{'amount': None, 'period': 'week'}], 'Decimal input should be an integer, float, string or Decimal object'),
        ([{'amount': 'foo', 'period': 'week'}], 'Input should be a valid decimal'),
        ([{'amount': '-456.70', 'period': 'week'}], 'Input should be greater than or equal to 0.0'),
        ([{'amount': '456.70001', 'period': 'week'}], 'Decimal input should have no more than 4 decimal places'),
        ([{'amount': '123456.7890', 'period': 'week'}],
         'Decimal input should have no more than 5 digits before the decimal point'),
        ([{'amount': '456.70', 'period': 'hour'}],
         "Input should be <Period.day: 'day'>, <Period.week: 'week'> or <Period.month: 'month'>"),
        ([{'amount': '456.70', 'period': 'year'}],
         "Input should be <Period.day: 'day'>, <Period.week: 'week'> or <Period.month: 'month'>"),
        ([{'amount': '456.70', 'period': 'WEEK'}],
         "Input should be <Period.day: 'day'>, <Period.week: 'week'> or <Period.month: 'month'>"),
        ([{'amount': '456.70', 'period': None}],
         "Input should be <Period.day: 'day'>, <Period.week: 'week'> or <Period.month: 'month'>"),
    )
    for periodic, message in bad_periodics:
        test_bad_fringe = deepcopy(test_wage)
        test_bad_fringe['fringe'] = {'fixed': '0.70', 'periodic': periodic}
        with raises(ValidationError) as error:
            Wage(**test_bad_fringe)
        check_error(error, message)


def test_fringe_vacation_round_trip():
    test_tiers = deepcopy(test_wage)
    test_tiers['fringe']['vacation'] = test_vacation
    wage = Wage(**test_tiers)
    assert wage.fringe.vacation[0] == VacationTier(
        service_months_min=6, service_months_max=60, percentage=Decimal('0.06'))
    assert wage.fringe.vacation[1].service_months_max is None
    dumped = json.loads(wage.model_dump_json(exclude_none=True))
    assert dumped['fringe']['vacation'] == test_vacation
    assert Wage(**dumped) == wage


def test_fringe_vacation_omitted_when_absent():
    fringe = Fringe(fixed='0.70')
    assert fringe.vacation is None
    assert 'vacation' not in json.loads(fringe.model_dump_json())
    assert 'vacation' not in fringe.model_dump()


def test_fringe_vacation_published_forms():
    published_vacations = (
        # NY20260020 ELEV0001-002: three percentages
        [{'service_months_min': 0, 'service_months_max': 60, 'percentage': '0.04'},
         {'service_months_min': 60, 'service_months_max': 180, 'percentage': '0.06'},
         {'service_months_min': 180, 'percentage': '0.08'}],
        # OH20260102 ELEC0038-004: weeks
        [{'service_months_min': 12, 'service_months_max': 24, 'weeks': 1}, {'service_months_min': 24, 'weeks': 2}],
        # OH20260001 PAIN0639-001: days
        [{'service_months_min': 12, 'service_months_max': 24, 'days': 5},
         {'service_months_min': 24, 'service_months_max': 120, 'days': 10},
         {'service_months_min': 120, 'service_months_max': 240, 'days': 15},
         {'service_months_min': 240, 'days': 20}],
        # NY20260025 TEAM0456-001, in part: weeks and days together
        [{'service_months_min': 192, 'service_months_max': 204, 'weeks': 3, 'days': 1},
         {'service_months_min': 204, 'service_months_max': 216, 'weeks': 3, 'days': 2}],
        # SUCA1985: currency per hour
        [{'service_months_min': 0, 'service_months_max': 12, 'fixed': '0.80'},
         {'service_months_min': 12, 'service_months_max': 60, 'fixed': '1.13'},
         {'service_months_min': 60, 'service_months_max': 120, 'fixed': '1.48'},
         {'service_months_min': 120, 'fixed': '1.83'}],
        # A gap in service is allowed
        [{'service_months_min': 0, 'service_months_max': 6, 'days': 1}, {'service_months_min': 12, 'days': 5}],
    )
    for vacation in published_vacations:
        fringe = Fringe(fixed='0.70', vacation=vacation)
        assert json.loads(fringe.model_dump_json(exclude_none=True))['vacation'] == vacation


def test_bad_fringe_vacation():
    one_benefit = 'Value error, Exactly one of percentage, fixed, or weeks and days must be provided.'
    order = 'Value error, Vacation tiers must be in order of service and must not overlap.'
    bad_vacations = (
        (None, 'Input should be a valid list'),
        ([], 'List should have at least 1 item after validation, not 0'),
        ([{'percentage': '0.06'}], 'Field required'),
        ([{'service_months_min': -1, 'weeks': 1}], 'Input should be greater than or equal to 0'),
        ([{'service_months_min': 1.5, 'weeks': 1}], 'Input should be a valid integer'),
        ([{'service_months_min': 0, 'service_months_max': 0, 'weeks': 1}], 'Input should be greater than 0'),
        ([{'service_months_min': 12, 'service_months_max': 12, 'weeks': 1}],
         'Value error, Maximum service of 12 months must be greater than minimum service of 12 months'),
        ([{'service_months_min': 12, 'service_months_max': 6, 'weeks': 1}],
         'Value error, Maximum service of 6 months must be greater than minimum service of 12 months'),
        ([{'service_months_min': 12, 'weeks': 0}], 'Input should be greater than 0'),
        ([{'service_months_min': 12, 'days': 0}], 'Input should be greater than 0'),
        ([{'service_months_min': 12, 'percentage': '0'}], 'Input should be greater than 0.0'),
        ([{'service_months_min': 12, 'percentage': '0.06001'}],
         'Decimal input should have no more than 4 decimal places'),
        ([{'service_months_min': 12, 'fixed': '0'}], 'Input should be greater than 0.0'),
        ([{'service_months_min': 12}], one_benefit),
        ([{'service_months_min': 12, 'percentage': '0.06', 'fixed': '0.80'}], one_benefit),
        ([{'service_months_min': 12, 'percentage': '0.06', 'days': 5}], one_benefit),
        ([{'service_months_min': 12, 'fixed': '0.80', 'weeks': 1, 'days': 5}], one_benefit),
        ([{'service_months_min': 60, 'weeks': 2}, {'service_months_min': 12, 'service_months_max': 60, 'weeks': 1}],
         order),
        ([{'service_months_min': 12, 'weeks': 1}, {'service_months_min': 60, 'weeks': 2}], order),
        ([{'service_months_min': 12, 'service_months_max': 61, 'weeks': 1}, {'service_months_min': 60, 'weeks': 2}],
         order),
    )
    for vacation, message in bad_vacations:
        test_bad_fringe = deepcopy(test_wage)
        test_bad_fringe['fringe'] = {'fixed': '0.70', 'vacation': vacation}
        with raises(ValidationError) as error:
            Wage(**test_bad_fringe)
        check_error(error, message)


def test_new_holidays():
    for holiday in ('Patriots\' Day', 'Victory Day', 'Inauguration Day', 'Floating Holiday', 'Personal Day',
                    'Employee\'s Birthday'):
        fringe = Fringe(fixed='1.0', holidays=[holiday, 'Labor Day'])
        assert Holiday(holiday) in fringe.holidays
        assert holiday in fringe.model_dump(mode='json')['holidays']
