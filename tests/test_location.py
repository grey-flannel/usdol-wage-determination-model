from copy import deepcopy

from pydantic import ValidationError
from pytest import raises

from .common import check_error
from .data import test_location

from usdol_wage_determination_model import Location

bad_states = (
    'ca',
    'XX',
    'California',
    'US-CA',
    '',
    'C',
)


def test_basic():
    location = Location(**test_location)
    assert location.state == 'CA'
    assert location.county == 'San Diego'
    assert location.zone.center.latitude == 32.7157
    assert location.zone.center.longitude == 117.1611
    assert location.zone.radius_min == 0.0
    assert location.zone.radius_max == 10.0


def test_states_and_territories():
    for state in ('DC', 'PR', 'GU', 'NY'):
        test_good_location = deepcopy(test_location)
        test_good_location['state'] = state
        assert Location(**test_good_location).state == state


def test_bad_state():
    for state in bad_states:
        test_bad_location = deepcopy(test_location)
        test_bad_location['state'] = state
        with raises(ValidationError) as error:
            Location(**test_bad_location)
        check_error(error, f'Value error, Invalid US state or territory code: {state}')
