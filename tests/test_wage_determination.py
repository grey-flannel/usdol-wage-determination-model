import re
from copy import deepcopy
from datetime import date
from decimal import Decimal
from json import loads

from pydantic import ValidationError
from pytest import raises

from .common import check_error
from .data import test_date_range, test_zone, test_location, test_job, test_wage, test_wage_determination
from .data import bad_decision_numbers, bad_modification_numbers, test_wage_determination_tuple
from .data import legacy_wage_determination_json, test_minimum_wage, test_provenance, test_vacation
from .data import test_wage_determination_tuple_columns

from usdol_wage_determination_model import TUPLE_COLUMNS, ConstructionType, Period, Verification, WageDetermination

rate_identifier_pattern = r'^([A-Z]{4}[0-9]{4}-[0-9]{3}|S[AU][A-Z]{2}[0-9]{4}|(SU)?UAVG-[A-Z]{2}-[0-9]{4})?$'

new_fields = ('id', 'restrictions', 'minimum_wages', 'verification', 'provenance')


def test_basic():
    wage_determination = WageDetermination(**test_wage_determination)
    assert wage_determination.decision_number == test_wage_determination['decision_number']
    assert wage_determination.modification_number == test_wage_determination['modification_number']
    assert wage_determination.publication_date == date.fromisoformat(test_wage_determination['publication_date'])
    assert wage_determination.effective.start_date == date.fromisoformat(test_date_range['start_date'])
    assert wage_determination.effective.end_date == date.fromisoformat(test_date_range['end_date'])
    assert wage_determination.active
    assert wage_determination.location.state == test_location['state']
    assert wage_determination.location.county == test_location['county']
    assert wage_determination.location.zone.center.latitude == test_zone['center']['latitude']
    assert wage_determination.location.zone.center.longitude == test_zone['center']['longitude']
    assert wage_determination.location.zone.radius_min == test_zone['radius_min']
    assert wage_determination.location.zone.radius_max == test_zone['radius_max']
    assert wage_determination.construction_type == ConstructionType.building
    assert wage_determination.rate_identifier == test_wage_determination['rate_identifier']
    assert wage_determination.survey_date == date.fromisoformat(test_wage_determination['survey_date'])
    assert wage_determination.job.classification == test_job['classification']
    assert wage_determination.wage.currency == test_wage['currency']
    assert wage_determination.wage.rate == Decimal(test_wage['rate'])
    assert wage_determination.wage.fringe.fixed == Decimal(test_wage['fringe']['fixed'])
    assert wage_determination.wage.fringe.percentage == Decimal(test_wage['fringe']['percentage'])
    assert wage_determination.notes == test_wage_determination['notes']
    assert wage_determination.id == 'CA00000001.0-1'
    assert wage_determination.restrictions == 'Navajo Indian Reservation Only'
    assert wage_determination.location.county_fips == '06073'
    assert wage_determination.wage.unit == Period.day
    assert wage_determination.minimum_wages[0].order == test_minimum_wage['order']
    assert wage_determination.minimum_wages[0].rate == Decimal(test_minimum_wage['rate'])
    assert wage_determination.verification == Verification.sample_audited
    assert wage_determination.provenance.source_sha256 == test_provenance['source_sha256']


def test_no_notes():
    no_notes_wage_determination = deepcopy(test_wage_determination)
    del no_notes_wage_determination['notes']
    wage_determination = WageDetermination(**no_notes_wage_determination)
    assert wage_determination.notes is None


def test_bad_decision_numbers():
    for bad_decision_number in bad_decision_numbers:
        test_bad_wage_determination = deepcopy(test_wage_determination)
        test_bad_wage_determination['decision_number'] = bad_decision_number
        with raises(ValidationError) as error:
            WageDetermination(**test_bad_wage_determination)
        if isinstance(bad_decision_number, str):
            check_error(error, 'String should match pattern \'^[A-Z]{2}[0-9]{8}$\'')
        else:
            check_error(error, 'Input should be a valid string')


good_rate_identifiers = ['LABO0324-012', 'SUCA2025-100', 'UAVG-NY-0001', '', 'SANV2025-001', 'SAMN2025-001',
                         'SUUAVG-AZ-0006', 'SUWY2004', 'SAWY2025', 'UAVG-OH-0010', 'SFCA0483-005']
bad_rate_identifiers = ['labo0324-012', 'LABO324-012', 'LABO0324-12', 'LABO0324012', 'UAVG-NY-001',
                        'UAVG-NYC-0001', ' LABO0324-012', '* ELEC0280-010', None,
                        'SUUAVGAZ0006', 'UAVGNY0002', 'SUUAVG-AZ-006', 'SAUAVG-AZ-0006', 'LABO0324', 'SXWY2004',
                        'SUWY204', 'SUWY20045', 'SUWY2004-', 'SUWY2004 ']


def test_good_rate_identifiers():
    for good_rate_identifier in good_rate_identifiers:
        test_good_wage_determination = deepcopy(test_wage_determination)
        test_good_wage_determination['rate_identifier'] = good_rate_identifier
        wage_determination = WageDetermination(**test_good_wage_determination)
        assert wage_determination.rate_identifier == good_rate_identifier


def test_bad_rate_identifiers():
    for bad_rate_identifier in bad_rate_identifiers:
        test_bad_wage_determination = deepcopy(test_wage_determination)
        test_bad_wage_determination['rate_identifier'] = bad_rate_identifier
        with raises(ValidationError) as error:
            WageDetermination(**test_bad_wage_determination)
        if isinstance(bad_rate_identifier, str):
            check_error(error, f"String should match pattern '{rate_identifier_pattern}'")
        else:
            check_error(error, 'Input should be a valid string')


def test_bad_modification_numbers():
    for bad_modification_number in bad_modification_numbers:
        test_bad_wage_determination = deepcopy(test_wage_determination)
        test_bad_wage_determination['modification_number'] = bad_modification_number
        with raises(ValidationError) as error:
            WageDetermination(**test_bad_wage_determination)
        if isinstance(bad_modification_number, int):
            check_error(error, 'Input should be greater than or equal to 0')
        elif isinstance(bad_modification_number, float):
            check_error(error, 'Input should be a valid integer, got a number with a fractional part')
        else:
            check_error(error, 'Input should be a valid integer')


def test_effective_date_before_publication_date():
    test_bad_wage_determination = deepcopy(test_wage_determination)
    test_bad_wage_determination['publication_date'] = '2026-01-01'
    with raises(ValidationError) as error:
        WageDetermination(**test_bad_wage_determination)
    check_error(error, 'Value error, Effective start date of 2025-01-01 cannot be before '
                       'publication date of 2026-01-01')


def test_survey_date_after_publication_date():
    test_bad_wage_determination = deepcopy(test_wage_determination)
    test_bad_wage_determination['survey_date'] = '2026-01-01'
    with raises(ValidationError) as error:
        WageDetermination(**test_bad_wage_determination)
    check_error(error, 'Value error, Survey completion date of 2026-01-01 cannot be after '
                       'publication date of 2025-01-01')


def test_dump_json_with_all_values():
    wage_determination = WageDetermination(**test_wage_determination)
    serialized_wage_determination = wage_determination.model_dump_json()
    serialized_wage_determination = loads(serialized_wage_determination)
    deserialized_wage_determination = WageDetermination(**serialized_wage_determination)
    assert wage_determination == deserialized_wage_determination


def test_dump_json_without_optional_values():
    test_no_zone_wage_determination = deepcopy(test_wage_determination)
    del test_no_zone_wage_determination['location']['zone']
    wage_determination = WageDetermination(**test_no_zone_wage_determination)
    serialized_wage_determination = wage_determination.model_dump_json()
    serialized_wage_determination = loads(serialized_wage_determination)
    deserialized_wage_determination = WageDetermination(**serialized_wage_determination)
    assert wage_determination == deserialized_wage_determination
    wage_determination = WageDetermination(**test_no_zone_wage_determination)
    serialized_wage_determination = wage_determination.model_dump_json(exclude_none=False)
    serialized_wage_determination = loads(serialized_wage_determination)
    with raises(ValidationError) as error:
        WageDetermination(**serialized_wage_determination)
    check_error(error, 'Input should be a valid dictionary or instance of Zone')


def test_dump_tuple_with_all_values():
    wage_determination = WageDetermination(**test_wage_determination)
    wage_determination_tuple = wage_determination.model_dump_tuple()
    assert wage_determination_tuple == test_wage_determination_tuple


def _expected_tuple(**changes):
    expected = dict(zip(test_wage_determination_tuple_columns, test_wage_determination_tuple))
    for column, value in changes.items():
        assert column in expected
        expected[column] = value
    return tuple(expected.values())


def _blank(*columns):
    return {column: '' for column in columns}


def test_dump_tuple_columns_match_values():
    assert len(test_wage_determination_tuple_columns) == len(test_wage_determination_tuple) == 39
    assert len(set(test_wage_determination_tuple_columns)) == 39
    assert TUPLE_COLUMNS == test_wage_determination_tuple_columns


def test_dump_tuple_without_optional_values():
    sparse_wage_determination = deepcopy(test_wage_determination)
    del sparse_wage_determination['location']['zone']
    del sparse_wage_determination['location']['county_fips']
    del sparse_wage_determination['location']['area']
    del sparse_wage_determination['job']['subclassification']
    del sparse_wage_determination['wage']['unit']
    del sparse_wage_determination['wage']['fringe']['percentage']
    del sparse_wage_determination['wage']['fringe']['periodic']
    del sparse_wage_determination['wage']['fringe']['holidays']
    for field in new_fields + ('notes',):
        del sparse_wage_determination[field]
    wage_determination_tuple = WageDetermination(**sparse_wage_determination).model_dump_tuple()
    assert all(isinstance(value, str) for value in wage_determination_tuple)
    assert wage_determination_tuple == _expected_tuple(
        **_blank('location.zone.center.latitude', 'location.zone.center.longitude', 'location.zone.radius_min',
                 'location.zone.radius_max', 'job.subclassification', 'wage.fringe.percentage',
                 'wage.fringe.holidays', 'notes', 'location.county_fips', 'location.area',
                 'wage.fringe.periodic.day', 'wage.fringe.periodic.week', 'minimum_wages', 'restrictions',
                 'verification', 'provenance.source_sha256', 'provenance.source_url',
                 'provenance.source_lines.first', 'provenance.source_lines.last', 'provenance.parser_version', 'id'),
        **{'wage.unit': 'hour'},
    )


def test_dump_tuple_without_wage():
    no_wage_wage_determination = deepcopy(test_wage_determination)
    del no_wage_wage_determination['wage']
    wage_determination_tuple = WageDetermination(**no_wage_wage_determination).model_dump_tuple()
    assert wage_determination_tuple == _expected_tuple(**_blank(
        'wage.currency', 'wage.rate', 'wage.fringe.fixed', 'wage.fringe.percentage', 'wage.fringe.holidays',
        'wage.unit', 'wage.fringe.periodic.day', 'wage.fringe.periodic.week', 'wage.fringe.periodic.month'))


def test_dump_tuple_periodic_totals_by_period():
    test_periodic = deepcopy(test_wage_determination)
    test_periodic['wage']['fringe']['periodic'] = [
        {'amount': '46.20', 'period': 'day'},
        {'amount': '450.00', 'period': 'week'},
        {'amount': '10.05', 'period': 'day'},
        {'amount': '1200.0000', 'period': 'month'},
    ]
    wage_determination_tuple = WageDetermination(**test_periodic).model_dump_tuple()
    assert wage_determination_tuple == _expected_tuple(**{
        'wage.fringe.periodic.day': '56.25',
        'wage.fringe.periodic.week': '450.00',
        'wage.fringe.periodic.month': '1200.0000',
    })


def test_dump_tuple_vacation():
    test_tiers = deepcopy(test_wage_determination)
    test_tiers['wage']['fringe']['vacation'] = test_vacation
    wage_determination = WageDetermination(**test_tiers)
    assert wage_determination.model_dump_tuple() == _expected_tuple(**{
        'wage.fringe.vacation': '[{"service_months_min":6,"service_months_max":60,"percentage":"0.06"},'
                                '{"service_months_min":60,"percentage":"0.08"}]',
    })
    assert WageDetermination.model_validate_json(wage_determination.model_dump_json()) == wage_determination


def test_dump_tuple_minimum_wages_in_order():
    test_minimums = deepcopy(test_wage_determination)
    test_minimums['minimum_wages'] = [
        test_minimum_wage,
        {'order': 'Executive Order 14026', 'rate': '17.75', 'effective': {'start_date': '2025-01-01'}},
    ]
    wage_determination_tuple = WageDetermination(**test_minimums).model_dump_tuple()
    column = dict(zip(test_wage_determination_tuple_columns, wage_determination_tuple))['minimum_wages']
    assert loads(column) == [
        test_minimum_wage,
        {'order': 'Executive Order 14026', 'rate': '17.75',
         'effective': {'start_date': '2025-01-01', 'end_date': '9999-12-31'}},
    ]


def test_dump_tuple_provenance_digest_only():
    test_digest_only = deepcopy(test_wage_determination)
    test_digest_only['provenance'] = {'source_sha256': test_provenance['source_sha256']}
    wage_determination_tuple = WageDetermination(**test_digest_only).model_dump_tuple()
    assert wage_determination_tuple == _expected_tuple(**_blank(
        'provenance.source_url', 'provenance.source_lines.first', 'provenance.source_lines.last',
        'provenance.parser_version'))


def test_new_fields_default_to_none():
    legacy = deepcopy(test_wage_determination)
    for field in new_fields:
        del legacy[field]
    wage_determination = WageDetermination(**legacy)
    for field in new_fields:
        assert getattr(wage_determination, field) is None


def test_legacy_record_serializes_unchanged():
    # A 0.6.0 record has none of the new fields; reading and writing it must give back the same bytes
    wage_determination = WageDetermination.model_validate_json(legacy_wage_determination_json)
    assert wage_determination.model_dump_json() == legacy_wage_determination_json
    assert wage_determination.wage.unit == Period.hour
    assert wage_determination.wage.fringe.percentage == Decimal('0.123')
    for field in new_fields:
        assert getattr(wage_determination, field) is None
    assert wage_determination.location.county_fips is None
    assert wage_determination.location.area is None
    assert wage_determination.wage.fringe.periodic is None


def test_dump_json_field_order():
    dumped = loads(WageDetermination(**test_wage_determination).model_dump_json())
    assert list(dumped) == [
        'id', 'decision_number', 'modification_number', 'publication_date', 'effective', 'active',
        'construction_type', 'location', 'restrictions', 'rate_identifier', 'survey_date', 'job', 'wage',
        'minimum_wages', 'notes', 'verification', 'provenance',
    ]
    assert list(dumped['wage']) == ['currency', 'rate', 'unit', 'fringe']
    assert list(dumped['wage']['fringe']) == ['fixed', 'percentage', 'periodic', 'holidays']
    assert list(dumped['location']) == ['state', 'county', 'county_fips', 'area', 'zone']


def test_dump_json_new_values():
    dumped = loads(WageDetermination(**test_wage_determination).model_dump_json())
    assert dumped['id'] == 'CA00000001.0-1'
    assert dumped['restrictions'] == 'Navajo Indian Reservation Only'
    assert dumped['minimum_wages'] == [test_minimum_wage]
    assert dumped['verification'] == 'sample_audited'
    assert dumped['provenance'] == test_provenance
    assert dumped['wage']['unit'] == 'day'
    assert dumped['wage']['fringe']['percentage'] == '0.5925'
    assert dumped['wage']['fringe']['periodic'] == test_wage['fringe']['periodic']
    assert dumped['location']['county_fips'] == '06073'
    assert dumped['location']['area'] == 'within 25 miles of San Diego'


def test_dump_json_is_stable():
    first = WageDetermination(**test_wage_determination).model_dump_json()
    second = WageDetermination.model_validate_json(first).model_dump_json()
    assert first == second


def test_ids():
    for record_id in ('CA00000001.0-1', 'urn:uuid:0f8fad5b-d9cb-469f-a165-70867728950e', 'x'):
        test_id = deepcopy(test_wage_determination)
        test_id['id'] = record_id
        assert WageDetermination(**test_id).id == record_id


def test_restrictions():
    for restrictions in ('Elevated storage tanks',
                         'Excludes projects funded under the National Defense Authorization Act of 2010'):
        test_restrictions = deepcopy(test_wage_determination)
        test_restrictions['restrictions'] = restrictions
        assert WageDetermination(**test_restrictions).restrictions == restrictions


def test_bad_free_text():
    for field in ('id', 'restrictions'):
        test_bad = deepcopy(test_wage_determination)
        test_bad[field] = ''
        with raises(ValidationError) as error:
            WageDetermination(**test_bad)
        check_error(error, 'String should have at least 1 character')
        for value in (None, 1):
            test_bad[field] = value
            with raises(ValidationError) as error:
                WageDetermination(**test_bad)
            check_error(error, 'Input should be a valid string')


def test_verification_levels():
    for level in Verification:
        test_level = deepcopy(test_wage_determination)
        test_level['verification'] = level.value
        wage_determination = WageDetermination(**test_level)
        assert wage_determination.verification is level
        assert loads(wage_determination.model_dump_json())['verification'] == level.value


def test_bad_verification():
    for level in ('audited', 'Parsed', '', None, 1):
        test_bad = deepcopy(test_wage_determination)
        test_bad['verification'] = level
        with raises(ValidationError) as error:
            WageDetermination(**test_bad)
        check_error(error, "Input should be 'parsed', 'validated', 'sample_audited', 'reviewed' or 'hand_checked'")


def test_bad_minimum_wages():
    test_bad = deepcopy(test_wage_determination)
    test_bad['minimum_wages'] = []
    with raises(ValidationError) as error:
        WageDetermination(**test_bad)
    check_error(error, 'List should have at least 1 item after validation, not 0')
    test_bad['minimum_wages'] = test_minimum_wage
    with raises(ValidationError) as error:
        WageDetermination(**test_bad)
    check_error(error, 'Input should be a valid list')
    test_bad['minimum_wages'] = [{'order': 'Executive Order 13658', 'rate': '13.65'}]
    with raises(ValidationError) as error:
        WageDetermination(**test_bad)
    check_error(error, 'Field required')


def test_bad_provenance():
    test_bad = deepcopy(test_wage_determination)
    test_bad['provenance'] = 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
    with raises(ValidationError) as error:
        WageDetermination(**test_bad)
    check_error(error, 'Input should be a valid dictionary or instance of Provenance')
    test_bad['provenance'] = {}
    with raises(ValidationError) as error:
        WageDetermination(**test_bad)
    check_error(error, 'Field required')


def _schema_without_description(schema, path='WageDetermination'):
    missing = []
    for name, field in schema.get('properties', {}).items():
        if 'description' not in field:
            missing.append(f'{path}.{name}')
    for name, definition in schema.get('$defs', {}).items():
        if name == 'Coordinate':  # from pydantic-extra-types, which does not describe it
            continue
        if 'description' not in definition and definition.get('type') == 'object':
            missing.append(name)
        missing.extend(_schema_without_description(definition, name))
    return missing


def test_json_schema_describes_every_field_and_class():
    for mode in ('validation', 'serialization'):
        schema = WageDetermination.model_json_schema(mode=mode)
        assert 'description' in schema
        assert _schema_without_description(schema) == []


def test_json_schema_new_constraints():
    definitions = WageDetermination.model_json_schema()['$defs']
    assert definitions['Wage']['properties']['unit'] == {
        'default': 'hour', 'description': definitions['Wage']['properties']['unit']['description'],
        'enum': ['hour', 'day'], 'title': 'Unit', 'type': 'string',
    }
    assert definitions['PeriodicAmount']['properties']['period']['enum'] == ['day', 'week', 'month']
    assert definitions['Location']['properties']['county_fips']['pattern'] == '^[0-9]{5}$'
    percentage_pattern = definitions['Fringe']['properties']['percentage']['anyOf'][1]['pattern']
    assert re.fullmatch(percentage_pattern, '0.5925')
    assert not re.fullmatch(percentage_pattern, '0.12345')
    assert definitions['Verification']['enum'] == ['parsed', 'validated', 'sample_audited', 'reviewed', 'hand_checked']
