"""PATH-002: delpaths, del and pick.

Each test runs a program or calls ``delpaths`` in-process and reads back the value it yields or the
``JqError`` it raises. Values are compared as parsed JSON structures, never as text.
"""

from __future__ import annotations

import copy
import math

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program
from jqlang.paths import MAX_PATH_LENGTH, delpaths


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


# --------------------------------------------------------------------------------------------
# delpaths: arrays
# --------------------------------------------------------------------------------------------


def test_deletes_one_array_element():
    assert delpaths([1, 2, 3], [[1]]) == [1, 3]


def test_deletes_last_array_element_by_negative_index():
    assert delpaths([1, 2, 3], [[-1]]) == [1, 2]


def test_negative_index_counts_from_original_length_for_several_paths():
    assert delpaths([10, 20, 30], [[-1], [-3]]) == [20]


def test_fractional_index_truncates_toward_zero():
    assert delpaths([10, 20, 30], [[1.9]]) == [10, 30]


def test_fractional_negative_index_truncates_toward_zero():
    assert delpaths([10, 20, 30], [[-0.5]]) == [20, 30]


def test_duplicate_paths_delete_once():
    assert delpaths([10, 20, 30], [[0], [0], [0]]) == [20, 30]


def test_simultaneous_deletions_resolve_against_original_array():
    assert delpaths([10, 20, 30, 40, 50], [[0], [1], [0]]) == [30, 40, 50]


@pytest.mark.parametrize("index", [5, -6, 1e9, -1e9])
def test_out_of_range_index_deletes_nothing(index):
    assert delpaths([1, 2, 3], [[index]]) == [1, 2, 3]


@pytest.mark.parametrize("index", [math.nan, math.inf, -math.inf])
def test_non_finite_index_deletes_nothing(index):
    assert delpaths([1, 2, 3], [[index]]) == [1, 2, 3]


def test_slice_key_deletes_the_range_of_the_original_array():
    assert delpaths([0, 1, 2, 3, 4], [[{"start": 1, "end": 3}]]) == [0, 3, 4]


def test_slice_key_with_null_start_starts_at_the_beginning():
    assert delpaths([0, 1, 2, 3], [[{"start": None, "end": 2}]]) == [2, 3]


def test_slice_key_with_negative_bounds_counts_from_the_end():
    assert delpaths([0, 1, 2, 3, 4], [[{"start": -2, "end": None}]]) == [0, 1, 2]


def test_empty_slice_deletes_nothing():
    assert delpaths([0, 1, 2], [[{"start": 2, "end": 1}]]) == [0, 1, 2]


def test_slice_and_index_deletions_combine():
    assert delpaths(list(range(10)), [[{"start": 2, "end": 4}], [2]]) == [0, 1, 4, 5, 6, 7, 8, 9]


def test_deletion_from_an_empty_array_deletes_nothing():
    assert delpaths([], [[0]]) == []


# --------------------------------------------------------------------------------------------
# delpaths: objects and nesting
# --------------------------------------------------------------------------------------------


def test_deletes_an_object_key():
    assert delpaths({"a": 1, "b": 2}, [["a"]]) == {"b": 2}


def test_absent_object_key_deletes_nothing():
    assert delpaths({"a": 1}, [["z"]]) == {"a": 1}


def test_nested_key_deletion_keeps_the_siblings():
    assert delpaths({"a": {"x": 1, "y": 2}}, [["a", "x"]]) == {"a": {"y": 2}}


def test_path_through_null_deletes_nothing():
    assert delpaths({"a": None}, [["a", "b", 0]]) == {"a": None}


def test_path_through_missing_key_deletes_nothing():
    assert delpaths({}, [["a", 0]]) == {}


def test_nested_path_deletes_in_an_array_of_objects():
    assert delpaths([{"foo": 2, "x": 1}], [[0, "foo"]]) == [{"x": 1}]


def test_deleted_ancestor_covers_its_descendants():
    assert delpaths({"a": {"b": 1}}, [["a"], ["a", "b"]]) == {}


def test_deleted_index_covers_a_descendant_path_through_it():
    assert delpaths([[1, 2], [3]], [[0], [0, 1]]) == [[3]]


def test_deleted_slice_covers_a_descendant_path_inside_it():
    assert delpaths([0, 1, 2, 3], [[{"start": 1, "end": 3}], [2, "x"]]) == [0, 3]


def test_slice_with_descendants_applies_the_path_to_the_subarray():
    assert delpaths([[1, 2], [3], [4]], [[{"start": 0, "end": 2}, 0]]) == [[3], [4]]


def test_slice_with_descendants_replaces_only_its_range():
    assert delpaths([[1], [2], [3]], [[{"start": 1, "end": 3}, 0]]) == [[1], [3]]


def test_overlapping_slices_with_descendants_are_rejected():
    value = [[1], [2], [3]]
    with pytest.raises(JqError):
        delpaths(value, [[{"start": 0, "end": 2}, 0], [{"start": 1, "end": 3}, 0]])


def test_null_root_deletes_nothing():
    assert delpaths(None, [["a"], [0]]) is None


# --------------------------------------------------------------------------------------------
# delpaths: whole value, empty list and malformed arguments
# --------------------------------------------------------------------------------------------


def test_empty_path_deletes_the_whole_value():
    assert delpaths({"a": 1}, [[]]) is None


def test_empty_path_among_others_deletes_the_whole_value():
    assert delpaths([1, 2], [[0], []]) is None


def test_empty_list_of_paths_returns_the_value():
    assert delpaths([1, 2], []) == [1, 2]


def test_non_array_paths_argument_raises():
    assert error_value("delpaths(0)", {}) == "Paths must be specified as an array"


def test_non_array_element_raises():
    assert error_value("delpaths([0])", [1]) == "Path must be specified as an array"


def test_string_key_on_array_raises():
    with pytest.raises(JqError):
        delpaths([1], [["a"]])


def test_number_key_on_object_raises():
    with pytest.raises(JqError):
        delpaths({"a": 1}, [[0]])


def test_key_path_through_a_scalar_raises():
    with pytest.raises(JqError):
        delpaths({"a": 1}, [["a", "b"]])


def test_path_of_maximum_length_is_accepted():
    assert delpaths(None, [[0] * MAX_PATH_LENGTH]) is None


def test_path_longer_than_the_maximum_raises():
    with pytest.raises(JqError) as excinfo:
        delpaths(None, [[0] * (MAX_PATH_LENGTH + 1)])
    assert excinfo.value.value == "Path too deep"


def test_very_deep_path_deletes_at_the_bottom_without_recursion():
    depth = 5000
    value: list = [1, 2]
    for _ in range(depth):
        value = [value, 0]
    result = delpaths(value, [[0] * depth + [1]])
    # Walk the result iteratively: every wrapper keeps its two elements, the innermost lost one.
    node = result
    for _ in range(depth):
        assert len(node) == 2
        node = node[0]
    assert node == [1]


def test_input_object_is_never_mutated():
    value = {"a": [1, {"b": 2, "c": 3}], "d": [4, 5]}
    snapshot = copy.deepcopy(value)
    delpaths(value, [["a", 1, "b"], ["d", 0]])
    assert value == snapshot


def test_input_nested_array_is_never_mutated():
    value = [[1, 2], [3, 4]]
    snapshot = copy.deepcopy(value)
    delpaths(value, [[0, 0], [1]])
    assert value == snapshot


# --------------------------------------------------------------------------------------------
# del(f)
# --------------------------------------------------------------------------------------------


def test_del_removes_one_array_element():
    assert outputs("del(.[1])", [1, 2, 3]) == [[1, 3]]


def test_del_of_identity_yields_null():
    assert outputs("del(.)", [1, 2]) == [None]


def test_del_of_empty_yields_the_input():
    assert outputs("del(empty)", {"a": 1}) == [{"a": 1}]


def test_del_collects_every_output_of_the_path_expression():
    value = {"foo": [0, 1, 2, 3, 4], "bar": [0, 1]}
    assert outputs("del(.foo[0], .bar[0], .foo, .baz.bar[0].x)", value) == [{"bar": [1]}]


def test_del_of_slices_and_indices_together():
    assert outputs("del(.[2:4], .[0], .[-2:])", [0, 1, 2, 3, 4, 5, 6, 7]) == [[1, 4, 5]]


def test_del_of_a_missing_key_leaves_the_input_unchanged():
    assert outputs("del(.z)", {"a": 1}) == [{"a": 1}]


# --------------------------------------------------------------------------------------------
# pick(pathexps)
# --------------------------------------------------------------------------------------------


def test_pick_keeps_only_the_selected_field():
    assert outputs("pick(.a)", {"a": 1, "b": 2}) == [{"a": 1}]


def test_pick_keeps_a_missing_leaf_as_null():
    assert outputs("pick(.a.b.c)", None) == [{"a": {"b": {"c": None}}}]


def test_pick_of_the_first_element_builds_a_single_element_array():
    assert outputs("pick(first)", [1, 2]) == [[1]]


def test_pick_of_a_nested_first_element_keeps_the_inner_structure():
    assert outputs("pick(first|first)", [[10, 20], 30]) == [[[10]]]


def test_pick_with_several_paths_is_the_union_of_the_selections():
    assert outputs("pick(.a, .b)", {"a": 1, "b": 2, "c": 3}) == [{"a": 1, "b": 2}]


def test_pick_of_a_negative_index_raises_out_of_bounds():
    assert error_value("pick(last)", [1, 2]) == "Out of bounds negative array index"


def test_pick_does_not_mutate_its_input():
    value = {"a": {"b": 1}, "c": 2}
    snapshot = copy.deepcopy(value)
    outputs("pick(.a.b)", value)
    assert value == snapshot
