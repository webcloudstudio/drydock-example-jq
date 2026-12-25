"""Operator semantics (jqi.ops): binary, compare, equal, negate, truthy.

Each test acts on the operator (a return value or a raised JqError), reads the result back as
parsed JSON where it is a jq value, and compares it with the expected value. Failure is observed
through the declared signal: a JqError whose ``.value`` is jq's message text.
The declared acceptance behaviour of FEATURE-Operators.md is mirrored first.
"""

import functools
import json
import math

import pytest

from jqi import ops
from jqi.jsonio import dumps, parse_stream
from jqi.ops import binary, compare, equal, negate, truthy
from jqi.values import JqError


def doc(value):
    """A Python value (as JSON) read into a jq value through the shipped reader."""
    return next(iter(parse_stream(json.dumps(value))))


def apply(op, left, right):
    """Apply a binary operator to two Python values; the result as parsed JSON."""
    return json.loads(dumps(binary(op, doc(left), doc(right))))


def failure(op, left, right):
    """The message value of the JqError that ``left op right`` raises."""
    with pytest.raises(JqError) as caught:
        binary(op, doc(left), doc(right))
    return caught.value.value


def pair_equal(left, right):
    return equal(doc(left), doc(right))


# ----- declared acceptance behaviour (mirrors the Programmatic Acceptance in FEATURE-Operators.md)


def test_declared_type_semantics_of_the_arithmetic_helper():
    assert apply("+", None, 3) == 3
    assert apply("+", {"a": 1, "b": 1}, {"b": 2}) == {"a": 1, "b": 2}
    assert apply("-", [1, 2, 3, 2], [2]) == [1, 3]
    assert apply("*", "ab", 3) == "ababab"
    assert apply("*", "ab", -1) is None
    assert apply("*", {"k": {"a": 1, "b": 2}}, {"k": {"a": 0, "c": 3}}) == {
        "k": {"a": 0, "b": 2, "c": 3}
    }
    assert apply("/", "x,y,z", ",") == ["x", "y", "z"]
    for left, right in ((-7, 3), (7, -3), (25, 7)):
        assert apply("%", left, right) == math.fmod(left, right)


def test_declared_total_order_places_types_and_containers_as_jq_sorts_them():
    ordered = [None, False, True, 1, 2.5, "a", "ab", [1], [1, 0], [2], {"a": 2}, {"a": 1, "b": 0}, {"b": 0}]
    values = [doc(v) for v in reversed(ordered)]
    result = sorted(values, key=functools.cmp_to_key(compare))
    assert [json.loads(dumps(v)) for v in result] == ordered


def test_declared_equality_is_structural_and_ignores_key_order():
    assert pair_equal(1, 1.0) is True
    assert pair_equal(True, 1) is False
    assert pair_equal({"a": 1, "b": [2]}, {"b": [2], "a": 1}) is True
    assert pair_equal([1, 2], [2, 1]) is False


def test_declared_runtime_errors_for_bad_operands_and_zero_divisors():
    assert failure("/", 0, 0) == "number (0) and number (0) cannot be divided because the divisor is zero"
    assert failure("%", 1, 0) == (
        "number (1) and number (0) cannot be divided (remainder) because the divisor is zero"
    )
    assert failure("+", "text", 1) == 'string ("text") and number (1) cannot be added'
    with pytest.raises(JqError) as caught:
        negate(doc("text"))
    assert caught.value.value == 'string ("text") cannot be negated'
    assert binary("*", "abc", 1) == "abc"  # sanity: a small repetition is not an error
    with pytest.raises(JqError) as caught:
        binary("*", "abc", 1000000000.0)
    assert caught.value.value == "Repeat string result too long"


# ----- addition ------------------------------------------------------------------------------------


@pytest.mark.parametrize("left, right, expected", [
    (None, None, None),
    (None, "x", "x"),
    ("x", None, "x"),
    (None, [1], [1]),
    (2, None, 2),
    (1, 2, 3),
    (1.5, -0.5, 1),
    ("ab", "cd", "abcd"),
    ([1], [2], [1, 2]),
    ({"a": 1, "b": 1}, {"b": 2}, {"a": 1, "b": 2}),
    (None, False, False),
])
def test_addition_by_type(left, right, expected):
    assert apply("+", left, right) == expected


@pytest.mark.parametrize("left, right", [(True, 1), (1, "1"), ([1], {"a": 1}), ("a", True)])
def test_addition_of_incompatible_types_is_an_error(left, right):
    assert failure("+", left, right).endswith("cannot be added")


# ----- subtraction ---------------------------------------------------------------------------------


def test_subtracting_numbers():
    assert apply("-", 5, 2) == 3


def test_array_difference_removes_every_equal_element():
    assert apply("-", [1, 2, 1, 3], [1]) == [2, 3]


def test_array_difference_uses_structural_equality():
    assert apply("-", [[1], {"a": 1}, 1.0], [[1.0], 1]) == [{"a": 1}]


def test_subtracting_strings_is_an_error():
    assert failure("-", "a", "b") == 'string ("a") and string ("b") cannot be subtracted'


# ----- multiplication ------------------------------------------------------------------------------


def test_multiplying_numbers():
    assert apply("*", 3, -2) == -6


@pytest.mark.parametrize("left, right", [("ab", 3), (3, "ab")])
def test_string_repetition_works_in_either_order(left, right):
    assert apply("*", left, right) == "ababab"


@pytest.mark.parametrize("count, expected", [(0, ""), (0.5, ""), (2.9, "abab"), (-0.5, None), (-1, None)])
def test_string_repetition_truncates_the_count(count, expected):
    assert apply("*", "ab", count) == expected


def test_repeating_nan_times_gives_null():
    assert binary("*", "ab", math.nan) is None


def test_repeating_the_empty_string_is_empty_at_any_count():
    assert apply("*", "", 1000000000) == ""


def test_repetition_at_the_size_limit_is_an_error_before_allocation():
    assert failure("*", "abc", 1000000000) == "Repeat string result too long"


def test_repetition_of_an_infinite_count_is_an_error_for_a_nonempty_string():
    with pytest.raises(JqError) as caught:
        binary("*", "a", math.inf)
    assert caught.value.value == "Repeat string result too long"


def test_recursive_object_merge_keeps_both_sides_where_objects_meet():
    assert apply("*", {"a": {"x": 1}}, {"a": {"y": 2}}) == {"a": {"x": 1, "y": 2}}


def test_recursive_object_merge_takes_the_right_side_for_non_objects():
    assert apply("*", {"a": 1}, {"a": {"y": 2}}) == {"a": {"y": 2}}


def test_multiplying_arrays_is_an_error():
    assert failure("*", [1], [2]) == "array ([1]) and array ([2]) cannot be multiplied"


# ----- division ------------------------------------------------------------------------------------


def test_dividing_numbers():
    assert apply("/", 7, 2) == 3.5


def test_dividing_by_zero_is_an_error():
    assert failure("/", 1, 0) == "number (1) and number (0) cannot be divided because the divisor is zero"


def test_string_split_on_a_separator():
    assert apply("/", "a, b,c", ", ") == ["a", "b,c"]


def test_string_split_with_an_empty_separator_splits_into_codepoints():
    assert apply("/", "a☆", "") == ["a", "☆"]


def test_splitting_the_empty_string_gives_the_empty_array():
    assert apply("/", "", ",") == []


def test_string_split_on_a_non_string_is_an_error():
    assert failure("/", "a", 1) == 'string ("a") and number (1) cannot be divided'


# ----- remainder -----------------------------------------------------------------------------------


@pytest.mark.parametrize("left, right, expected", [
    (25, 7, 4),
    (49732, 472, 172),
    (-7, 3, -1),
    (7, -3, 1),
    (7, -1, 0),
    (-7, -1, 0),
    (7.9, 2.9, 1),
    (-0.5, 3, 0),
])
def test_remainder_truncates_then_keeps_the_sign_of_the_dividend(left, right, expected):
    assert apply("%", left, right) == expected


def test_remainder_of_nan_is_nan():
    assert math.isnan(binary("%", math.nan, 1))
    assert math.isnan(binary("%", 1, math.nan))


def test_remainder_with_infinite_operands_saturates_to_signed_64_bits():
    assert binary("%", math.inf, 1) == 0
    assert binary("%", -math.inf, 1) == 0
    assert binary("%", math.inf, math.inf) == 0
    assert binary("%", -math.inf, math.inf) == -1.0


def test_remainder_by_a_divisor_that_truncates_to_zero_is_an_error():
    assert failure("%", 1, 0.5).endswith("cannot be divided (remainder) because the divisor is zero")


def test_remainder_of_non_numbers_is_an_error():
    assert failure("%", "a", 2).endswith("cannot be divided")


# ----- negation and truthiness ---------------------------------------------------------------------


def test_negation_of_a_number():
    assert negate(doc(4)) == -4


def test_negation_of_a_non_number_is_an_error():
    with pytest.raises(JqError) as caught:
        negate(doc([1]))
    assert caught.value.value == "array ([1]) cannot be negated"


@pytest.mark.parametrize("value, expected", [
    (None, False), (False, False), (True, True), (0, True), ("", True), ([], True), ({}, True),
])
def test_only_null_and_false_are_falsy(value, expected):
    assert truthy(doc(value)) is expected


# ----- comparison ----------------------------------------------------------------------------------


@pytest.mark.parametrize("left, right, expected", [
    (None, False, -1), (False, True, -1), (True, 0, -1), (0, "a", -1),
    ("b", "a", 1), ("a", "a", 0), ("é", "z", 1), ([1], [1, 0], -1), ([2], [1, 9], 1),
    ({"a": 1}, {"a": 1}, 0), ({"a": 1}, {"b": 0}, -1), ({"a": 2}, {"a": 1, "b": 0}, -1),
])
def test_compare_orders_by_type_then_content(left, right, expected):
    result = compare(doc(left), doc(right))
    assert (result > 0) - (result < 0) == expected


def test_compare_places_nan_below_every_number():
    assert compare(math.nan, 1e308) < 0
    assert compare(-math.inf, math.nan) > 0


def test_compare_of_infinities_is_exact():
    assert compare(math.inf, math.inf) == 0
    assert compare(-math.inf, math.inf) < 0


def test_compare_of_deep_arrays_does_not_recurse():
    deep_left = doc([])
    deep_right = doc([])
    for _ in range(5000):
        deep_left = [deep_left]
        deep_right = [deep_right]
    assert compare(deep_left, deep_right) == 0
    assert compare(deep_left, [deep_right]) < 0


def test_compare_is_consistent_with_equal_for_containers():
    assert compare(doc({"a": [1]}), doc({"a": [1.0]})) == 0
    assert equal(doc({"a": [1]}), doc({"a": [1.0]})) is True


def test_bool_never_leaks_into_equality_or_order():
    assert equal(True, 1.0) is False
    assert compare(True, 1.0) < 0
    assert ops.equal is equal


def test_unknown_operator_is_an_internal_error():
    with pytest.raises(AssertionError):
        binary("**", 1.0, 2.0)
