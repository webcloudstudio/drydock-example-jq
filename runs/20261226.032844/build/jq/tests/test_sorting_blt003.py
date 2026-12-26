"""BLT-003: sorting, grouping, uniqueness, extrema and binary search.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises.
"""

from __future__ import annotations

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


ROWS = [{"k": 2, "id": 0}, {"k": 1, "id": 1}, {"k": 2, "id": 2}, {"k": 1, "id": 3}]


# --------------------------------------------------------------------------------------------
# sort
# --------------------------------------------------------------------------------------------


def test_sort_orders_mixed_kinds_by_jq_order():
    assert outputs("sort", [{"a": 1}, "b", 2, None, [1], True, "a"]) == [
        [None, True, 2, "a", "b", [1], {"a": 1}]
    ]


def test_sort_of_empty_array_is_empty():
    assert outputs("sort", []) == [[]]


def test_sort_by_is_stable_for_equal_keys():
    assert outputs("sort_by(.k)", ROWS) == [
        [{"k": 1, "id": 1}, {"k": 1, "id": 3}, {"k": 2, "id": 0}, {"k": 2, "id": 2}]
    ]


def test_sort_by_compares_all_outputs_of_the_key_as_an_array():
    assert outputs("sort_by(.a, .b)", [{"a": 1, "b": 0}, {"a": 0, "b": 5}, {"a": 1, "b": -1}]) == [
        [{"a": 0, "b": 5}, {"a": 1, "b": -1}, {"a": 1, "b": 0}]
    ]


def test_sort_of_a_non_array_is_a_runtime_error():
    assert error_value("sort", {"a": 1}) == "object ({\"a\":1}) cannot be sorted, as it is not an array"


# --------------------------------------------------------------------------------------------
# group_by and unique
# --------------------------------------------------------------------------------------------


def test_group_by_collects_equal_keys_in_key_order_keeping_input_order():
    assert outputs("group_by(.k)", ROWS) == [
        [[{"k": 1, "id": 1}, {"k": 1, "id": 3}], [{"k": 2, "id": 0}, {"k": 2, "id": 2}]]
    ]


def test_unique_keeps_the_first_of_each_group_in_ascending_order():
    assert outputs("unique", [3, 1, 3, 2, 1]) == [[1, 2, 3]]


def test_unique_by_keeps_the_first_element_of_each_key_group():
    assert outputs("unique_by(.k)", ROWS) == [[{"k": 1, "id": 1}, {"k": 2, "id": 0}]]


def test_unique_of_empty_array_is_empty():
    assert outputs("unique", []) == [[]]


# --------------------------------------------------------------------------------------------
# min and max
# --------------------------------------------------------------------------------------------


def test_min_and_max_of_numbers():
    assert outputs("[min, max]", [4, 2, 9]) == [[2, 9]]


def test_min_of_empty_array_is_null():
    assert outputs("[min, max]", []) == [[None, None]]


def test_min_by_takes_first_of_equal_minima():
    assert outputs("min_by(.k)", ROWS) == [{"k": 1, "id": 1}]


def test_max_by_takes_last_of_equal_maxima():
    assert outputs("max_by(.k)", ROWS) == [{"k": 2, "id": 2}]


def test_min_by_of_empty_array_is_null():
    assert outputs("min_by(.k)", []) == [None]


# --------------------------------------------------------------------------------------------
# bsearch
# --------------------------------------------------------------------------------------------


def test_bsearch_finds_present_element_index():
    assert outputs("bsearch(3)", [1, 3, 5]) == [1]


def test_bsearch_gives_minus_one_minus_insertion_point_when_absent():
    assert outputs("bsearch(0, 4, 6)", [1, 3, 5]) == [-1, -3, -4]


def test_bsearch_of_empty_array_gives_minus_one():
    assert outputs("bsearch(7)", []) == [-1]


def test_bsearch_of_a_non_array_is_a_catchable_runtime_error():
    assert error_value("bsearch(0)", "aa") == 'string ("aa") cannot be searched from'
    assert outputs('try bsearch(0) catch "caught"', "aa") == ["caught"]
