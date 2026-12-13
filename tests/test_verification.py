from pytest import raises

from usdol_wage_determination_model import Verification

levels = [Verification.parsed, Verification.validated, Verification.sample_audited, Verification.reviewed,
          Verification.hand_checked]


def test_values():
    assert [v.value for v in Verification] == ['parsed', 'validated', 'sample_audited', 'reviewed', 'hand_checked']
    assert Verification('hand_checked') == 'hand_checked'
    assert str(Verification.sample_audited) == 'sample_audited'


def test_ranks():
    assert [v.rank for v in levels] == [0, 1, 2, 3, 4]


def test_order_is_by_level_not_alphabet():
    assert sorted(reversed(levels)) == levels
    assert sorted(['hand_checked', 'parsed', 'reviewed', 'validated', 'sample_audited']) != [v.value for v in levels]
    assert Verification.hand_checked > Verification.validated
    assert Verification.parsed < Verification.sample_audited
    assert Verification.hand_checked >= Verification.sample_audited
    assert not Verification.validated >= Verification.sample_audited
    assert Verification.sample_audited < Verification.reviewed < Verification.hand_checked
    assert max(levels) == Verification.hand_checked
    assert min(levels) == Verification.parsed


def test_all_comparisons():
    for i, left in enumerate(levels):
        for j, right in enumerate(levels):
            assert (left < right) == (i < j)
            assert (left <= right) == (i <= j)
            assert (left > right) == (i > j)
            assert (left >= right) == (i >= j)
            assert (left == right) == (i == j)


def test_compare_with_strings():
    assert Verification.hand_checked > 'sample_audited'
    assert 'sample_audited' < Verification.hand_checked
    assert Verification.parsed <= 'parsed'
    assert Verification.validated >= 'parsed'


def test_compare_with_unknown_values():
    for other in ('audited', 1, None):
        with raises(TypeError):
            Verification.parsed < other
        with raises(TypeError):
            Verification.parsed >= other
    with raises(TypeError):
        'audited' < Verification.parsed
