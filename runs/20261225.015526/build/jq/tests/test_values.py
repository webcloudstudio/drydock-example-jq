"""JSON-002: the jq number representation in jqi.values.JNum."""

import pytest

from jqi.values import HAVE_DECNUM, JNum


def test_jnum_is_a_float() -> None:
    assert isinstance(JNum(1.5), float)


def test_jnum_carries_its_double() -> None:
    assert float(JNum(0.1, "0.1")) == 0.1


def test_jnum_carries_its_source_literal() -> None:
    assert JNum(1.0, "1.0").literal == "1.0"


def test_jnum_without_literal_has_none() -> None:
    assert JNum(3.0).literal is None


def test_jnum_literal_is_kept_as_given_even_when_not_json() -> None:
    assert JNum(float("nan"), "NaN").literal == "NaN"


def test_arithmetic_on_jnum_yields_plain_float() -> None:
    result = JNum(5.0, "5.0") - 1
    assert type(result) is float
    assert result == 4.0
    assert not hasattr(result, "literal")


@pytest.mark.parametrize(
    "result",
    [
        lambda n: n + 1,
        lambda n: n * 2,
        lambda n: n / 2,
        lambda n: -n,
        lambda n: abs(n),
    ],
)
def test_derived_numbers_carry_no_literal(result) -> None:
    value = result(JNum(4.0, "4.0"))
    assert type(value) is float
    assert not hasattr(value, "literal")


def test_jnum_compares_as_its_double() -> None:
    assert JNum(2.0, "2.0") == 2.0
    assert JNum(2.0, "2.000") == JNum(2.0, "2")


def test_boolean_is_never_a_number() -> None:
    assert not isinstance(True, JNum)
    assert not isinstance(False, JNum)


def test_have_decnum_is_false() -> None:
    assert HAVE_DECNUM is False
