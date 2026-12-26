"""GEN-004: the one total order and the one equality that comparison, sorting and search share.

These tests call :mod:`jqlang.ordering` directly. Each reads back the returned sign or boolean.
"""

from __future__ import annotations

import math

import pytest

from jqlang import ordering
from jqlang.errors import JqError
from jqlang.values import MAX_DEPTH


def nested_array(levels: int) -> list:
    """``[[...[]...]]`` with ``levels`` wrapping arrays around the empty array."""
    value: list = []
    for _ in range(levels):
        value = [value]
    return value


def nested_object(levels: int) -> dict:
    """``{"a": {"a": ...{}...}}`` with ``levels`` wrapping objects around the empty object."""
    value: dict = {}
    for _ in range(levels):
        value = {"a": value}
    return value


# --------------------------------------------------------------------------------------------
# Order of kinds
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "smaller, larger",
    [
        (None, False),
        (False, True),
        (True, 0),
        (-1e308, ""),
        ("", []),
        ([], {}),
    ],
)
def test_each_kind_orders_before_the_next(smaller, larger):
    assert ordering.compare(smaller, larger) == -1
    assert ordering.compare(larger, smaller) == 1


def test_null_is_equal_only_to_null():
    assert ordering.compare(None, None) == 0
    assert ordering.equal(None, None)
    assert not ordering.equal(None, False)


def test_boolean_never_equals_a_number():
    assert not ordering.equal(True, 1)
    assert not ordering.equal(False, 0)
    # Booleans are kinds of their own and order before every number, so true < 0.
    assert ordering.compare(True, 0) == -1


# --------------------------------------------------------------------------------------------
# Numbers, strings, arrays, objects
# --------------------------------------------------------------------------------------------


def test_numbers_compare_by_value():
    assert ordering.compare(1, 2.5) == -1
    assert ordering.compare(-3, -3.0) == 0


def test_integer_and_float_forms_of_one_are_equal():
    assert ordering.equal(1, 1.0)
    assert ordering.compare(1, 1.0) == 0


def test_strings_compare_by_codepoint_not_by_utf16():
    # U+FFFF is smaller than U+1F600 by codepoint; a UTF-16 comparison would reverse them.
    assert ordering.compare("\uffff", "\U0001f600") == -1
    assert ordering.compare("Z", "a") == -1
    assert ordering.compare("z", "\u00e9") == -1


def test_array_prefix_is_smaller_than_its_extension():
    assert ordering.compare([1], [1, 0]) == -1
    assert ordering.compare([1, 2], [1]) == 1


def test_array_compares_element_by_element_before_length():
    assert ordering.compare([1, 9, 9], [2]) == -1
    assert ordering.compare([1, 5], [1, 6, 0]) == -1


def test_object_compares_sorted_key_arrays_before_values():
    assert ordering.compare({"a": 2}, {"b": 1}) == -1
    assert ordering.compare({"b": 1}, {"a": 1, "c": 0}) == 1


def test_object_with_a_prefix_of_keys_is_smaller():
    assert ordering.compare({"a": 1}, {"a": 1, "b": 1}) == -1


def test_object_with_equal_keys_compares_values_in_sorted_key_order():
    assert ordering.compare({"a": 1, "b": 9}, {"a": 1, "b": 2}) == 1
    assert ordering.compare({"a": 1}, {"a": 2}) == -1


def test_object_key_order_is_irrelevant_to_equality():
    assert ordering.equal({"a": 1, "b": [2]}, {"b": [2], "a": 1})
    assert ordering.compare({"a": 1, "b": 2}, {"b": 2, "a": 1}) == 0


# --------------------------------------------------------------------------------------------
# NaN
# --------------------------------------------------------------------------------------------


def test_nan_orders_before_every_number():
    assert ordering.compare(math.nan, -math.inf) == -1
    assert ordering.compare(math.nan, 0) == -1
    assert ordering.compare(3, math.nan) == 1


def test_nan_equals_nothing_including_itself():
    assert not ordering.equal(math.nan, math.nan)
    assert not ordering.equal([math.nan], [math.nan])
    assert not ordering.equal(math.nan, 0)


def test_nan_compares_before_itself_as_jq_does():
    assert ordering.compare(math.nan, math.nan) == -1


# --------------------------------------------------------------------------------------------
# Depth limits
# --------------------------------------------------------------------------------------------


def test_equality_at_the_depth_limit_succeeds():
    assert ordering.equal(nested_array(MAX_DEPTH), nested_array(MAX_DEPTH))


def test_equality_beyond_the_depth_limit_raises_catchably():
    with pytest.raises(JqError) as excinfo:
        ordering.equal(nested_array(MAX_DEPTH + 1), nested_array(MAX_DEPTH + 1))
    assert excinfo.value.value == "Equality check too deep"


def test_comparison_at_the_depth_limit_succeeds():
    assert ordering.compare(nested_object(MAX_DEPTH), nested_object(MAX_DEPTH)) == 0


def test_comparison_beyond_the_depth_limit_raises_catchably():
    with pytest.raises(JqError) as excinfo:
        ordering.compare(nested_object(MAX_DEPTH + 1), nested_object(MAX_DEPTH + 1))
    assert excinfo.value.value == "Comparison too deep"


def test_shallow_difference_is_decided_without_reaching_the_depth_limit():
    deep = nested_array(MAX_DEPTH + 1)
    assert ordering.compare([0], deep) == -1
    assert not ordering.equal([0], deep)
