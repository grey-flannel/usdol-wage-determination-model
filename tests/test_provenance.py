import json
from copy import deepcopy

from pydantic import ValidationError
from pytest import raises

from .common import check_error
from .data import test_provenance

from usdol_wage_determination_model import Provenance

sha256_pattern = "String should match pattern '^[0-9a-f]{64}$'"


def test_basic():
    provenance = Provenance(**test_provenance)
    assert provenance.source_sha256 == test_provenance['source_sha256']
    assert str(provenance.source_url) == test_provenance['source_url']
    assert provenance.parser_version == '1.2.3'
    assert provenance.source_lines == (412, 431)


def test_digest_only():
    # Handmade documents have no source URL
    provenance = Provenance(source_sha256=test_provenance['source_sha256'])
    assert provenance.source_url is None
    assert provenance.source_lines is None
    assert provenance.parser_version is None
    assert json.loads(provenance.model_dump_json(exclude_none=True)) == {
        'source_sha256': test_provenance['source_sha256'],
    }


def test_missing_digest():
    test_missing = deepcopy(test_provenance)
    del test_missing['source_sha256']
    with raises(ValidationError) as error:
        Provenance(**test_missing)
    check_error(error, 'Field required')


def test_bad_digests():
    digest = test_provenance['source_sha256']
    for bad_digest in (digest.upper(), digest[:-1], digest + '0', 'g' + digest[1:], '', f'sha256:{digest}',
                       f' {digest}'):
        test_bad = deepcopy(test_provenance)
        test_bad['source_sha256'] = bad_digest
        with raises(ValidationError) as error:
            Provenance(**test_bad)
        check_error(error, sha256_pattern)
    test_bad = deepcopy(test_provenance)
    test_bad['source_sha256'] = None
    with raises(ValidationError) as error:
        Provenance(**test_bad)
    check_error(error, 'Input should be a valid string')


def test_bad_urls():
    bad_urls = (
        ('sam.gov/api/prod/wdol/v1/wd/CA20250001/0', 'Input should be a valid URL, relative URL without a base'),
        ('not a url', 'Input should be a valid URL, relative URL without a base'),
        ('ftp://sam.gov/CA20250001.txt', "URL scheme should be 'http' or 'https'"),
        ('file:///tmp/CA20250001.0.txt', "URL scheme should be 'http' or 'https'"),
        ('', 'Input should be a valid URL, input is empty'),
    )
    for url, message in bad_urls:
        test_bad = deepcopy(test_provenance)
        test_bad['source_url'] = url
        with raises(ValidationError) as error:
            Provenance(**test_bad)
        check_error(error, message)


def test_bad_parser_versions():
    test_bad = deepcopy(test_provenance)
    test_bad['parser_version'] = ''
    with raises(ValidationError) as error:
        Provenance(**test_bad)
    check_error(error, 'String should have at least 1 character')
    test_bad['parser_version'] = 1.2
    with raises(ValidationError) as error:
        Provenance(**test_bad)
    check_error(error, 'Input should be a valid string')


def test_round_trip():
    provenance = Provenance(**test_provenance)
    dumped = json.loads(provenance.model_dump_json())
    assert dumped == test_provenance
    assert list(dumped) == ['source_sha256', 'source_url', 'source_lines', 'parser_version']
    assert Provenance(**dumped) == provenance


def test_source_lines():
    digest = test_provenance['source_sha256']
    # A single line is a range of itself, and the range serializes as a two-item array
    provenance = Provenance(source_sha256=digest, source_lines=(7, 7))
    dumped = json.loads(provenance.model_dump_json(exclude_none=True))
    assert dumped == {'source_sha256': digest, 'source_lines': [7, 7]}
    bad_lines = (
        ((9, 7), 'Value error, Last source line must not be before the first'),
        ((0, 7), 'Input should be greater than 0'),
        ((7,), 'Field required'),
        ((7, 8, 9), 'Tuple should have at most 2 items after validation, not 3'),
        ((7.5, 8), 'Input should be a valid integer, got a number with a fractional part'),
        ('7-8', 'Input should be a valid tuple'),
    )
    for lines, message in bad_lines:
        with raises(ValidationError) as error:
            Provenance(source_sha256=digest, source_lines=lines)
        check_error(error, message)
