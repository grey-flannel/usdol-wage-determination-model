from copy import deepcopy

from pydantic import ValidationError
from pytest import raises

from .common import check_error
from .data import test_location

from usdol_wage_determination_model import Location
from usdol_wage_determination_model.location import STATE_FIPS_CODES, US_STATE_CODES

bad_states = (
    'ca',
    'XX',
    'California',
    'US-CA',
    '',
    'C',
)

# Independent cities that share a name with a county get their own codes (issue #4)
good_county_fips = (
    ('VA', 'Roanoke', '51161'),
    ('VA', 'Roanoke City', '51770'),
    ('VA', 'Fairfax', '51059'),
    ('VA', 'Fairfax City', '51600'),
    ('MO', 'St. Louis City', '29510'),
    ('MD', 'Baltimore City', '24510'),
    ('NV', 'Carson City', '32510'),
    ('AK', 'Anchorage', '02020'),
    ('LA', 'Orleans', '22071'),
    ('PR', 'San Juan', '72127'),
    ('GU', 'Guam', '66010'),
    ('DC', 'District of Columbia', '11001'),
)

bad_county_fips_shapes = ('6073', '060730', '06-073', 'O6073', '06 73', '', ' 06073', '０６０７３')


def test_basic():
    location = Location(**test_location)
    assert location.state == 'CA'
    assert location.county == 'San Diego'
    assert location.county_fips == '06073'
    assert location.area == 'within 25 miles of San Diego'
    assert location.zone.center.latitude == 32.7157
    assert location.zone.center.longitude == 117.1611
    assert location.zone.radius_min == 0.0
    assert location.zone.radius_max == 10.0


def test_defaults():
    location = Location(state='CA', county='San Diego')
    assert location.county_fips is None
    assert location.area is None
    assert location.zone is None


def test_states_and_territories():
    for state in ('DC', 'PR', 'GU', 'NY'):
        test_good_location = deepcopy(test_location)
        test_good_location['state'] = state
        del test_good_location['county_fips']
        assert Location(**test_good_location).state == state


def test_bad_state():
    for state in bad_states:
        test_bad_location = deepcopy(test_location)
        test_bad_location['state'] = state
        with raises(ValidationError) as error:
            Location(**test_bad_location)
        check_error(error, f'Value error, Invalid US state or territory code: {state}')


def test_every_state_has_a_fips_code():
    assert set(STATE_FIPS_CODES) == US_STATE_CODES
    assert len(set(STATE_FIPS_CODES.values())) == len(STATE_FIPS_CODES)
    assert all(len(code) == 2 and code.isdigit() for code in STATE_FIPS_CODES.values())


def test_county_fips():
    for state, county, county_fips in good_county_fips:
        location = Location(state=state, county=county, county_fips=county_fips)
        assert location.county_fips == county_fips


def test_county_fips_in_every_state():
    for state, state_fips in STATE_FIPS_CODES.items():
        assert Location(state=state, county='Any', county_fips=f'{state_fips}001').county_fips == f'{state_fips}001'


def test_bad_county_fips_shape():
    for county_fips in bad_county_fips_shapes:
        test_bad_location = deepcopy(test_location)
        test_bad_location['county_fips'] = county_fips
        with raises(ValidationError) as error:
            Location(**test_bad_location)
        check_error(error, "String should match pattern '^[0-9]{5}$'")


def test_bad_county_fips_type():
    for county_fips in (6073, None, ['06073']):
        test_bad_location = deepcopy(test_location)
        test_bad_location['county_fips'] = county_fips
        with raises(ValidationError) as error:
            Location(**test_bad_location)
        check_error(error, 'Input should be a valid string')


def test_county_fips_in_another_state():
    for state, county_fips in (('CA', '51770'), ('VA', '06073'), ('MO', '24510'), ('PR', '78010')):
        with raises(ValidationError) as error:
            Location(state=state, county='Any', county_fips=county_fips)
        check_error(error, f'Value error, County FIPS code {county_fips} is not in state {state}, '
                           f'whose FIPS code is {STATE_FIPS_CODES[state]}')


def test_county_fips_with_bad_state_reports_only_the_state():
    with raises(ValidationError) as error:
        Location(state='XX', county='Any', county_fips='06073')
    check_error(error, 'Value error, Invalid US state or territory code: XX')


def test_areas():
    for area in ('north of the 63rd parallel', 'City of Hartford', 'within 25 miles of Los Angeles',
                 'east of the Mississippi River', 'except the City of Davenport'):
        test_area = deepcopy(test_location)
        test_area['area'] = area
        assert Location(**test_area).area == area


def test_bad_areas():
    test_bad_location = deepcopy(test_location)
    test_bad_location['area'] = ''
    with raises(ValidationError) as error:
        Location(**test_bad_location)
    check_error(error, 'String should have at least 1 character')
    for area in (None, 63, ['City of Hartford']):
        test_bad_location['area'] = area
        with raises(ValidationError) as error:
            Location(**test_bad_location)
        check_error(error, 'Input should be a valid string')


def test_serialization_order_and_round_trip():
    location = Location(**test_location)
    dumped = location.model_dump(mode='json', exclude_none=True)
    assert list(dumped) == ['state', 'county', 'county_fips', 'area', 'zone']
    assert Location(**dumped) == location
    sparse = Location(state='CA', county='San Diego')
    assert sparse.model_dump(mode='json', exclude_none=True) == {'state': 'CA', 'county': 'San Diego'}
