"""JSON-002: compact JSON encoding of jq values in jqi.encoder."""

import json
import sys

import pytest

from jqi.encoder import DEEP_MARKER, MAX_DEPTH, dumps, format_double
from jqi.values import JNum

# --- preserved literals -------------------------------------------------------------------------


def test_valid_literal_keeps_its_spelling_on_standard_output() -> None:
    big = "1000000000000000002"
    number = JNum(float(big), big)
    assert number.literal == big
    assert dumps(number) == big


def test_valid_literal_keeps_its_spelling_inside_an_array() -> None:
    big = "1000000000000000002"
    number = JNum(float(big), big)
    assert dumps([number]) == "[" + big + "]"


def test_tojson_form_writes_the_double_not_the_literal() -> None:
    big = "1000000000000000002"
    number = JNum(float(big), big)
    assert dumps(number, literals=False) == "1e+18"


def test_arithmetic_on_a_literal_uses_the_double() -> None:
    precise = "13911860366432393"
    value = JNum(float(precise), precise)
    assert dumps(value - 10) == str(int(float(precise) - 10))


def test_tojson_form_of_a_precise_literal_uses_the_double() -> None:
    precise = "13911860366432393"
    value = JNum(float(precise), precise)
    assert dumps(value, literals=False) == str(int(float(precise)))


def test_overflowing_literal_keeps_its_spelling_on_standard_output() -> None:
    huge = "1E+1000"
    overflow = JNum(float(huge), huge)
    assert dumps(overflow) == huge


def test_overflowing_literal_tojson_form_is_the_largest_double() -> None:
    huge = "1E+1000"
    overflow = JNum(float(huge), huge)
    assert dumps(overflow, literals=False) == repr(sys.float_info.max)


@pytest.mark.parametrize("spelling", ["1.", "NaN", "Infinity", "-Infinity", "+1", ".5"])
def test_non_json_literal_is_not_written_verbatim(spelling: str) -> None:
    number = JNum(float(spelling.replace("NaN", "nan").replace("Infinity", "inf")), spelling)
    text = dumps(number)
    json.loads(text)  # must be valid JSON
    assert text != spelling


def test_literal_with_negative_zero_is_preserved() -> None:
    assert dumps(JNum(-0.0, "-0")) == "-0"


# --- computed doubles ---------------------------------------------------------------------------


def test_round_numbers_have_no_trailing_point_zero() -> None:
    assert dumps(100.0) == str(100)


def test_small_integer_is_plain() -> None:
    assert dumps(5) == str(5)


def test_fifteen_digit_power_of_ten_is_plain() -> None:
    assert dumps(1e15) == str(10**15)


def test_sixteen_digit_power_of_ten_is_exponent_form() -> None:
    assert dumps(1e16) == "1e+16"


def test_seventeen_digit_power_of_ten_is_exponent_form() -> None:
    assert dumps(1e17) == "1e+17"


def test_four_decimal_places_is_plain() -> None:
    assert dumps(0.0001) == "0.0001"


def test_five_decimal_places_is_exponent_form() -> None:
    assert dumps(0.00001) == "1e-05"


def test_negative_fraction_is_plain() -> None:
    assert dumps(-1.5) == "-1.5"


def test_negative_zero_is_minus_zero() -> None:
    assert dumps(-0.0) == "-0"


def test_positive_zero_is_zero() -> None:
    assert dumps(0.0) == "0"


def test_nan_is_null() -> None:
    assert dumps(float("nan")) == "null"


def test_positive_infinity_is_largest_finite_double() -> None:
    assert dumps(float("inf")) == repr(sys.float_info.max)


def test_negative_infinity_is_negated_largest_finite_double() -> None:
    assert dumps(float("-inf")) == repr(-sys.float_info.max)


def test_nan_literal_is_null() -> None:
    assert dumps(JNum(float("nan"), "NaN")) == "null"


def test_infinity_literal_is_largest_finite_double() -> None:
    assert dumps(JNum(float("inf"), "Infinity")) == repr(sys.float_info.max)


def test_dotted_literal_that_is_not_json_is_written_from_its_double() -> None:
    assert dumps(JNum(float("1."), "1.")) == str(1)


@pytest.mark.parametrize(
    "value",
    [0.1, 1 / 3, 5e-324, sys.float_info.max, -2.5e-7, 123456789.123, 1e300, 2.0**53 + 2],
)
def test_computed_double_reads_back_as_the_same_double(value: float) -> None:
    assert json.loads(dumps(value, literals=False)) == value


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1.0, "1"),
        (10.0, "10"),
        (0.5, "0.5"),
        (1e-4, "0.0001"),
        (1.5e-5, "1.5e-05"),
        (1.25e16, "12500000000000000"),
        (1.25e18, "1.25e+18"),
        (1e100, "1e+100"),
        (-1e-100, "-1e-100"),
        (123.0e3, "123000"),
    ],
)
def test_format_double_follows_jq_form(value: float, expected: str) -> None:
    assert format_double(value) == expected


def test_integer_input_is_treated_as_a_computed_number() -> None:
    assert dumps(10**15) == str(10**15)


def test_integer_beyond_double_range_is_largest_finite_double() -> None:
    assert dumps(10**400) == repr(sys.float_info.max)


# --- booleans, null and strings -----------------------------------------------------------------


def test_booleans_stay_booleans() -> None:
    assert dumps(True) == "true"
    assert dumps(False) == "false"


def test_null_is_null() -> None:
    assert dumps(None) == "null"


def test_string_escapes_match_json_for_control_characters() -> None:
    text = 'q"b\\s/\b\f\n\r\t\x00\x01'
    assert dumps(text) == json.dumps(text)


def test_delete_character_is_escaped_and_reads_back() -> None:
    delete = "\x7f"
    encoded = dumps(delete)
    assert delete not in encoded
    assert json.loads(encoded) == delete


def test_non_ascii_text_is_written_as_itself() -> None:
    assert dumps("é✓") == '"é✓"'


def test_empty_string_is_two_quotes() -> None:
    assert dumps("") == '""'


# --- structure ----------------------------------------------------------------------------------


def test_structure_is_compact_and_keeps_insertion_order() -> None:
    value = {"b": [1.0, True, False, None, "x"], "a": {}, "c": []}
    plain = {"b": [1, True, False, None, "x"], "a": {}, "c": []}
    assert dumps(value) == json.dumps(plain, separators=(",", ":"))


def test_object_keys_keep_insertion_order_not_sorted_order() -> None:
    assert dumps({"z": 1, "a": 2}) == '{"z":1,"a":2}'


def test_empty_array_and_object() -> None:
    assert dumps([]) == "[]"
    assert dumps({}) == "{}"


def test_nested_structure_has_no_whitespace() -> None:
    value = {"k": [{"x": [1, [2, [3]]]}]}
    text = dumps(value)
    assert " " not in text
    assert json.loads(text) == value


def test_key_escapes_are_applied() -> None:
    assert json.loads(dumps({'a"b': 1})) == {'a"b': 1}


def test_non_string_key_is_rejected() -> None:
    with pytest.raises(TypeError):
        dumps({1: "x"})


def test_unsupported_value_is_rejected() -> None:
    with pytest.raises(TypeError):
        dumps(object())


# --- depth --------------------------------------------------------------------------------------


def _nest(depth: int) -> list:
    value: list = []
    for _ in range(depth):
        value = [value]
    return value


def test_deep_array_encodes_without_recursion_failure() -> None:
    limit = MAX_DEPTH + 1
    assert dumps(_nest(MAX_DEPTH)) == "[" * limit + "]" * limit


def test_value_at_maximum_depth_is_not_replaced() -> None:
    text = dumps(_nest(MAX_DEPTH))
    assert DEEP_MARKER not in text


def test_value_beyond_maximum_depth_is_replaced_by_marker() -> None:
    limit = MAX_DEPTH + 1
    text = dumps([_nest(MAX_DEPTH)])
    assert text.startswith("[" * limit)
    assert text.endswith("]" * limit)
    assert text[limit:-limit] == DEEP_MARKER


def test_marker_is_not_quoted() -> None:
    text = dumps([_nest(MAX_DEPTH)])
    assert '"' + DEEP_MARKER not in text


def test_deep_object_encodes_without_recursion_failure() -> None:
    value: object = 1
    for _ in range(MAX_DEPTH):
        value = {"k": value}
    # The innermost scalar sits at depth MAX_DEPTH, which is not beyond the limit.
    assert dumps(value) == '{"k":' * MAX_DEPTH + "1" + "}" * MAX_DEPTH


# --- idempotence --------------------------------------------------------------------------------


def test_encoding_twice_gives_the_same_text() -> None:
    value = {"a": [JNum(1.0, "1.0"), 2.5, "x"]}
    assert dumps(value) == dumps(value)
