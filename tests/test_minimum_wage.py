import json
from copy import deepcopy
from datetime import date
from decimal import Decimal

from pydantic import ValidationError
from pytest import raises

from .common import check_error
from .data import test_minimum_wage

from usdol_wage_determination_model import MinimumWage


def test_basic():
    minimum_wage = MinimumWage(**test_minimum_wage)
    assert minimum_wage.order == 'Executive Order 13658'
    assert minimum_wage.rate == Decimal('13.65')
    assert minimum_wage.effective.start_date == date(2026, 5, 11)
    assert minimum_wage.effective.end_date == date(2026, 12, 31)


def test_open_ended():
    test_open = deepcopy(test_minimum_wage)
    del test_open['effective']['end_date']
    assert MinimumWage(**test_open).effective.end_date == date.max


def test_other_orders():
    # Executive Order 14026 set $17.75 an hour for 2025
    minimum_wage = MinimumWage(order='Executive Order 14026', rate='17.75',
                               effective={'start_date': '2025-01-01', 'end_date': '2025-12-31'})
    assert minimum_wage.order == 'Executive Order 14026'
    assert minimum_wage.rate == Decimal('17.75')


def test_missing_fields():
    for field in ('order', 'rate', 'effective'):
        test_missing = deepcopy(test_minimum_wage)
        del test_missing[field]
        with raises(ValidationError) as error:
            MinimumWage(**test_missing)
        check_error(error, 'Field required')


def test_bad_order():
    test_bad = deepcopy(test_minimum_wage)
    test_bad['order'] = ''
    with raises(ValidationError) as error:
        MinimumWage(**test_bad)
    check_error(error, 'String should have at least 1 character')
    for order in (None, 13658):
        test_bad['order'] = order
        with raises(ValidationError) as error:
            MinimumWage(**test_bad)
        check_error(error, 'Input should be a valid string')


def test_bad_rate():
    bad_rates = (
        (None, 'Decimal input should be an integer, float, string or Decimal object'),
        ('foo', 'Input should be a valid decimal'),
        ('-13.65', 'Input should be greater than or equal to 0.0'),
        ('13.6555', 'Decimal input should have no more than 3 decimal places'),
        ('1234.5', 'Decimal input should have no more than 3 digits before the decimal point'),
    )
    for rate, message in bad_rates:
        test_bad = deepcopy(test_minimum_wage)
        test_bad['rate'] = rate
        with raises(ValidationError) as error:
            MinimumWage(**test_bad)
        check_error(error, message)


def test_bad_effective():
    test_bad = deepcopy(test_minimum_wage)
    test_bad['effective'] = {'start_date': '2026-12-31', 'end_date': '2026-05-11'}
    with raises(ValidationError) as error:
        MinimumWage(**test_bad)
    check_error(error, 'Value error, End date of 2026-05-11 cannot be before start date of 2026-12-31')
    test_bad['effective'] = '2026-05-11'
    with raises(ValidationError) as error:
        MinimumWage(**test_bad)
    check_error(error, 'Input should be a valid dictionary or instance of DateRange')


def test_round_trip():
    minimum_wage = MinimumWage(**test_minimum_wage)
    dumped = json.loads(minimum_wage.model_dump_json())
    assert dumped == test_minimum_wage
    assert MinimumWage(**dumped) == minimum_wage
