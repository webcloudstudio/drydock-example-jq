import pytest

from jqlib.values import JqNumber, is_truthy, type_name


def test_number_keeps_literal_text_and_double_value():
    number = JqNumber("1.000")
    assert isinstance(number, float)
    assert number == 1.0
    assert number.literal == "1.000"


def test_number_literal_overflow_is_infinite():
    assert JqNumber("1e400") == float("inf")


def test_arithmetic_on_number_yields_plain_float():
    number = JqNumber("1.000")
    assert type(number + 0) is float
    assert type(-number) is float


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, "null"),
        (False, "boolean"),
        (True, "boolean"),
        (1.5, "number"),
        (JqNumber("2"), "number"),
        ("s", "string"),
        ([], "array"),
        ({}, "object"),
    ],
)
def test_type_name(value, expected):
    assert type_name(value) == expected


def test_type_name_rejects_non_jq_values():
    with pytest.raises(TypeError):
        type_name(object())


@pytest.mark.parametrize(
    ("value", "expected"),
    [(None, False), (False, False), (True, True), (0.0, True), ("", True), ([], True), ({}, True)],
)
def test_is_truthy_only_null_and_false_are_false(value, expected):
    assert is_truthy(value) is expected
