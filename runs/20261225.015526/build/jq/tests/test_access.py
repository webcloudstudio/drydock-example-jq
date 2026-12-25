"""CORE-002: access operators (jqi.ops.access) through the compiler.

Each test compiles a program, runs it on an input, and compares the returned values with the
expected values. Path-mode tests call ``paths`` on the compiled filter and compare the returned
path components. Error tests check the exception type, never a message.
"""

import pytest

from jqi.compiler import EMPTY_ENV, _compile, compile_program
from jqi.errors import JqError
from jqi.parser import parse
from jqi.values import JNum


def run(program, value=None):
    return list(compile_program(program)(value))


def paths_of(program, value):
    """Path mode: the ``(output, path)`` pairs of ``program`` on ``value``, from the root path."""
    return list(_compile(parse(program)).paths(value, [], EMPTY_ENV))


# --- field and string-key access -------------------------------------------------------------


def test_field_returns_the_member_value():
    assert run(".foo", {"foo": 42}) == [42]


def test_missing_field_is_null():
    assert run(".foo", {"bar": 1}) == [None]


def test_field_on_null_is_null():
    assert run(".foo", None) == [None]


def test_bracketed_string_key_returns_the_member_value():
    assert run('.["foo"]', {"foo": 3}) == [3]


def test_quoted_field_name_returns_the_member_value():
    assert run('."foo"', {"foo": 3}) == [3]


def test_chained_fields_descend_in_order():
    assert run(".foo.bar", {"foo": {"bar": 7}}) == [7]


def test_field_name_with_underscore_is_a_field():
    assert run(".foo_bar", {"foo_bar": 9}) == [9]


def test_field_access_on_a_non_object_raises():
    with pytest.raises(JqError):
        run(".a", 1)


def test_string_key_on_an_array_raises():
    with pytest.raises(JqError):
        run('.["a"]', [1])


# --- integer indexes -------------------------------------------------------------------------


def test_index_returns_the_element():
    assert run(".[1]", ["a", "b", "c"]) == ["b"]


def test_negative_index_counts_from_the_end():
    assert run(".[-1]", ["a", "b", "c"]) == ["c"]


def test_out_of_range_index_is_null():
    assert run(".[10]", ["a"]) == [None]


def test_negative_index_before_the_start_is_null():
    assert run(".[-10]", ["a"]) == [None]


def test_fractional_index_truncates_toward_zero():
    assert run(".[1.7]", ["a", "b", "c"]) == ["b"]


def test_negative_fractional_index_truncates_toward_zero():
    assert run(".[-0.5]", ["a", "b"]) == ["a"]


def test_nan_index_is_null():
    assert run(".a[.i]", {"a": ["a"], "i": float("nan")}) == [None]


def test_infinite_index_is_null():
    assert run(".a[.i]", {"a": ["a"], "i": float("inf")}) == [None]


def test_index_on_null_is_null():
    assert run(".[0]", None) == [None]


def test_index_of_an_object_with_a_number_raises():
    with pytest.raises(JqError):
        run(".[0]", {})


def test_index_of_a_string_raises():
    with pytest.raises(JqError):
        run(".[0]", "ab")


def test_boolean_key_raises():
    with pytest.raises(JqError):
        run(".[true]", ["a"])


def test_index_of_a_number_raises():
    with pytest.raises(JqError):
        run(".[0]", 1)


def test_index_of_null_with_an_array_key_raises():
    with pytest.raises(JqError):
        run(".[[1]]", None)


def test_index_of_an_array_with_an_object_key_raises():
    with pytest.raises(JqError):
        run(".a[.k]", {"a": [1], "k": {}})


def test_index_keeps_the_source_spelling_of_the_element():
    (only,) = run(".[0]", [JNum(1.50, "1.50")])
    assert only.literal == "1.50"


# --- key evaluation order and multiplicity ---------------------------------------------------


def test_comma_keys_are_the_outer_loop_and_targets_the_inner_loop():
    rows = [["a", "b"], ["c", "d"]]
    assert run("[(.[0], .[1])[0, 1]]", rows) == [["a", "c", "b", "d"]]


def test_key_is_evaluated_against_the_outer_input():
    data = {"items": ["a", "b", "c", "d"], "i": 1.0, "j": 3.0}
    assert run(".items[.i, .j]", data) == ["b", "d"]


def test_key_generator_yields_one_result_per_value_in_order():
    assert run(".[1, 0, 1]", ["a", "b"]) == ["b", "a", "b"]


def test_array_index_with_an_empty_generator_key_yields_nothing():
    assert run(".[empty]", ["a"]) == []


def test_key_error_propagates_when_target_is_not_optional():
    with pytest.raises(JqError):
        run(".[.x[]]", [1])


# --- array-in-array indexing -----------------------------------------------------------------


def test_subarray_key_gives_every_start_position():
    haystack = ["a", "b", "c", "b", "c"]
    assert run('.[["b", "c"]]', haystack) == [[1, 3]]


def test_subarray_key_with_no_occurrence_is_empty():
    assert run('.[["z"]]', ["a", "b"]) == [[]]


def test_empty_subarray_key_gives_an_empty_array():
    assert run(".[[]]", ["a", "b"]) == [[]]


def test_subarray_key_longer_than_the_target_is_empty():
    assert run(".[[1, 2, 3]]", [1, 2]) == [[]]


def test_subarray_key_compares_booleans_and_numbers_as_different_types():
    assert run(".[[1]]", [True, 1.0]) == [[1]]


def test_subarray_key_on_an_object_raises():
    with pytest.raises(JqError):
        run(".[[1]]", {})


# --- slices ----------------------------------------------------------------------------------

ITEMS = ["a", "b", "c", "d", "e"]


def test_slice_takes_the_half_open_range():
    assert run(".[1:3]", ITEMS) == [["b", "c"]]


def test_slice_with_an_omitted_start_begins_at_zero():
    assert run(".[:2]", ITEMS) == [["a", "b"]]


def test_slice_with_an_omitted_end_runs_to_the_end():
    assert run(".[3:]", ITEMS) == [["d", "e"]]


def test_slice_with_a_null_bound_is_an_omitted_bound():
    assert run(".[null:2]", ITEMS) == [["a", "b"]]


def test_slice_with_a_negative_bound_counts_from_the_end():
    assert run(".[-2:]", ITEMS) == [["d", "e"]]


def test_slice_with_a_negative_end_counts_from_the_end():
    assert run(".[:-2]", ITEMS) == [["a", "b", "c"]]


def test_slice_bound_before_the_start_is_clamped_to_zero():
    assert run(".[-10:2]", ITEMS) == [["a", "b"]]


def test_slice_bound_past_the_end_is_clamped_to_the_length():
    assert run(".[3:10]", ITEMS) == [["d", "e"]]


def test_slice_with_an_end_before_the_start_is_empty():
    assert run(".[3:2]", ITEMS) == [[]]


def test_slice_start_rounds_down_and_end_rounds_up():
    assert run(".[1.2:2.5]", ITEMS) == [["b", "c"]]
    assert run(".[1.2:2.2]", ITEMS) == [["b", "c"]]
    assert run(".[1.0:2.0]", ITEMS) == [["b"]]


def test_slice_with_a_nan_start_begins_at_zero():
    assert run(".a[.s:2]", {"a": ITEMS, "s": float("nan")}) == [["a", "b"]]


def test_slice_with_a_nan_end_runs_to_the_end():
    assert run(".a[3:.e]", {"a": ITEMS, "e": float("nan")}) == [["d", "e"]]


def test_slice_of_a_string_is_by_codepoint():
    text = "\u6b63xyz"
    assert run(".[0:2]", text) == [text[0:2]]


def test_slice_of_null_is_null():
    assert run(".[1:2]", None) == [None]


def test_slice_of_a_number_raises():
    with pytest.raises(JqError):
        run(".[1:2]", 1)


def test_slice_of_an_object_raises():
    with pytest.raises(JqError):
        run(".[1:2]", {})


def test_slice_with_a_string_bound_raises():
    with pytest.raises(JqError):
        run('.["a":2]', ITEMS)


def test_slice_start_is_the_outer_loop_then_end_then_target():
    assert run("[.[(0,1):(2,3)]]", ["a", "b", "c"]) == [[["a", "b"], ["a", "b", "c"], ["b"], ["b", "c"]]]


# --- iteration -------------------------------------------------------------------------------


def test_iterate_yields_array_elements_in_order():
    assert run(".[]", [1, 2, 3]) == [1, 2, 3]


def test_iterate_yields_object_values_in_insertion_order():
    assert run(".[]", {"b": 1, "a": 2}) == [1, 2]


def test_iterate_of_an_empty_array_yields_nothing():
    assert run(".[]", []) == []


def test_iterate_of_null_raises():
    with pytest.raises(JqError):
        run(".[]", None)


def test_iterate_of_a_number_raises():
    with pytest.raises(JqError):
        run(".[]", 1)


def test_iterate_of_a_string_raises():
    with pytest.raises(JqError):
        run(".[]", "ab")


def test_iterate_then_field_maps_each_element():
    assert run(".[] | .foo", [{"foo": 1}, {"foo": 2}]) == [1, 2]


def test_iterate_applies_to_each_target_output():
    assert run(".[][]", [[1, 2], [3]]) == [1, 2, 3]


# --- recursive descent -----------------------------------------------------------------------


def test_recurse_yields_the_input_first_then_descendants_in_preorder():
    data = {"a": [1, {"b": 2}], "c": 3}
    assert run("[..]", data) == [[data, [1, {"b": 2}], 1, {"b": 2}, 2, 3]]


def test_recurse_of_a_scalar_yields_only_the_scalar():
    assert run("..", 5) == [5]


def test_recurse_of_null_yields_null():
    assert run("..", None) == [None]


def test_recurse_of_an_empty_array_yields_the_array():
    assert run("..", []) == [[]]


def test_recurse_takes_suffixes():
    assert run("[..[0]?]", [[7], 8]) == [[[7], 7]]


def test_recurse_then_field_selects_matches_at_every_depth():
    data = {"name": "x", "child": {"name": "y"}}
    assert run("[.. | .name?]", data) == [["x", "y"]]


def test_recurse_handles_a_deep_document_without_recursion_error():
    depth = 2000
    deep = None
    for _ in range(depth):
        deep = [deep]
    assert len(run("[..]", deep)[0]) == depth + 1


# --- optional forms --------------------------------------------------------------------------


def test_optional_field_on_a_non_object_yields_nothing():
    assert run(".a?", 1) == []


def test_optional_iterate_on_a_number_yields_nothing():
    assert run(".[]?", 1) == []


def test_optional_index_on_an_object_yields_nothing():
    assert run(".[0]?", {}) == []


def test_optional_slice_on_a_number_yields_nothing():
    assert run(".[0:1]?", 1) == []


def test_optional_form_keeps_the_outputs_that_succeed():
    assert run(".[]? | .foo?", [{"foo": 1}, 2, {"foo": 3}]) == [1, 3]


def test_optional_form_suppresses_only_the_access_error():
    assert run("[.[]?.bar?]", [1, {"bar": 2}]) == [[2]]


def test_optional_form_does_not_suppress_an_error_from_the_target():
    with pytest.raises(JqError):
        run(".[].a?", None)


def test_optional_form_does_not_suppress_an_error_from_the_key():
    with pytest.raises(JqError):
        run(".[.x[]]?", {})


def test_optional_form_does_not_suppress_an_error_from_the_iterate_target():
    with pytest.raises(JqError):
        run(".a[]?", 1)


def test_optional_form_keeps_outputs_before_the_access_error():
    assert run("[.[] | .a?]", [{"a": 1}, 2]) == [[1]]


# --- path mode ------------------------------------------------------------------------------


def test_field_path_mode_yields_the_field_as_a_component():
    assert paths_of(".foo", {"foo": 4}) == [(4, ["foo"])]


def test_chained_field_path_mode_yields_components_in_order():
    assert paths_of(".a.b", {"a": {"b": 5}}) == [(5, ["a", "b"])]


def test_missing_field_path_mode_keeps_the_component():
    assert paths_of(".missing", {}) == [(None, ["missing"])]


def test_index_path_mode_yields_the_index_component():
    assert paths_of(".[1]", ["a", "b"]) == [("b", [1])]


def test_iterate_path_mode_yields_one_component_per_element():
    assert paths_of(".[]", [1, 2]) == [(1, [0]), (2, [1])]


def test_iterate_path_mode_over_an_object_yields_keys():
    assert paths_of(".[]", {"x": 1}) == [(1, ["x"])]


def test_slice_path_mode_yields_a_start_and_end_component():
    assert paths_of(".[1:3]", ["a", "b", "c"]) == [(["b", "c"], [{"start": 1, "end": 3}])]


def test_slice_path_mode_with_omitted_bounds_yields_nulls():
    assert paths_of(".[2:]", ["a", "b", "c"]) == [(["c"], [{"start": 2, "end": None}])]


def test_recurse_path_mode_yields_every_path_in_preorder():
    assert paths_of("..", {"a": [1]}) == [
        ({"a": [1]}, []),
        ([1], ["a"]),
        (1, ["a", 0]),
    ]


def test_key_is_evaluated_in_value_mode_for_path_mode():
    assert paths_of(".[.k]", {"k": "x", "x": 9}) == [(9, ["x"])]


def test_optional_path_mode_on_a_non_container_yields_nothing():
    assert paths_of(".a?", 1) == []


def test_path_mode_on_a_non_path_raises():
    with pytest.raises(JqError):
        list(_compile(parse("1 | .a")).paths(None, [], EMPTY_ENV))


def test_path_mode_index_of_a_literal_raises():
    with pytest.raises(JqError):
        list(_compile(parse("(1) | .[0]")).paths(None, [], EMPTY_ENV))
