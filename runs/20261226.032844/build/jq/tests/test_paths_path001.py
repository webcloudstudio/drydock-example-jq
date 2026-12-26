"""PATH-001: path expressions, getpath, setpath, paths and the streaming builtins.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises. The executable is exercised through a subprocess for the exit status.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from jqlang import paths
from jqlang.errors import JqError
from jqlang.evaluator import compile_program

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value: Any = None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


def run_cli(program: str, text: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(JQ), "-c", program], input=text, capture_output=True, text=True)


def nest(depth: int) -> list:
    """An array nested ``depth`` levels deep, built iteratively."""
    value: list = []
    for _ in range(depth - 1):
        value = [value]
    return value


# --------------------------------------------------------------------------------------------
# Acceptance assertions (AC paths-streaming, AC paths-invalid-exit)
# --------------------------------------------------------------------------------------------


def test_tostream_matches_the_manual_form():
    assert outputs("tostream", ["a", ["b"]]) == [[[0], "a"], [[1, 0], "b"], [[1, 0]], [[1]]]


def test_truncate_stream_drops_the_leading_path_element():
    program = 'truncate_stream([[0],"a"],[[1,0],"b"],[[1,0]],[[1]])'
    assert outputs(program, 1) == [[[0], "b"], [[0]]]


def test_fromstream_rebuilds_the_truncated_stream():
    program = 'fromstream(1|truncate_stream([[0],"a"],[[1,0],"b"],[[1,0]],[[1]]))'
    assert outputs(program, None) == [["b"]]


def test_fromstream_of_tostream_round_trips_a_value():
    value = {"a": [0, [1, {"b": 2}]], "c": [], "d": {}, "e": None}
    assert outputs("fromstream(tostream)", value) == [value]


def test_path_of_a_constant_fails_at_run_time_with_exit_five():
    result = run_cli("path(1)", "{}\n")
    assert result.returncode == 5


def test_scoped_acceptance_programs_run_through_the_executable():
    result = run_cli("tostream", json.dumps(["a", ["b"]]) + "\n")
    assert result.returncode == 0
    assert [json.loads(line) for line in result.stdout.splitlines()] == [
        [[0], "a"],
        [[1, 0], "b"],
        [[1, 0]],
        [[1]],
    ]


# --------------------------------------------------------------------------------------------
# path(f)
# --------------------------------------------------------------------------------------------


def test_path_of_a_field_and_index_chain():
    assert outputs("path(.a.b[0])", {"a": {"b": [1]}}) == [["a", "b", 0]]


def test_path_of_an_absent_field_is_produced_for_an_object():
    assert outputs("path(.foo[0,1])", {}) == [["foo", 0], ["foo", 1]]


def test_path_of_a_field_on_null_is_produced():
    assert outputs("path(.a)", None) == [["a"]]


def test_path_of_the_identity_is_the_empty_path():
    assert outputs("path(.)", {"a": 1}) == [[]]


def test_path_of_iteration_with_select_keeps_only_matching_elements():
    assert outputs("[path(.[] | select(. > 3))]", [1, 2, 3, 4, 5]) == [[[3], [4]]]


def test_path_of_a_slice_records_start_and_end():
    assert outputs("path(.[1:])", [1, 2]) == [[{"start": 1, "end": None}]]


def test_path_of_a_pipeline_through_a_conditional():
    assert outputs("path(if .a then .b else .c end)", None) == [["c"]]


def test_path_of_alternative_operator_takes_the_fallback_branch():
    assert outputs("path(.a // .b)", {"a": None}) == [["b"]]


def test_path_through_a_variable_binding_uses_the_original_input():
    assert outputs("path(.a as $x | .b)", {"a": 5}) == [["b"]]


def test_path_of_getpath_extends_the_current_path():
    assert outputs('path(getpath(["x","y"]))', {"a": 1}) == [["x", "y"]]


def test_path_of_a_user_function_is_the_path_of_its_body():
    assert outputs("def f: .a.b; path(f)", None) == [["a", "b"]]


def test_path_of_a_recursion_with_a_filter_argument():
    assert outputs("[path(recurse(.[]?; . != 2))]", [1, 2]) == [[[], [0]]]


def test_path_of_first_follows_the_first_output_only():
    assert outputs("path(first(.a,.b))", {"a": 1, "b": 2}) == [["a"]]


def test_path_of_limit_tracks_items_of_a_foreach_source():
    assert outputs("path(limit(2; .[]))", [1, 2, 3]) == [[0], [1]]


def test_path_of_reduce_follows_the_state_path():
    assert outputs("path(reduce .[] as $x (.; .[0]))", [3]) == [[0]]


def test_path_of_foreach_follows_the_extracted_state():
    assert outputs("path(foreach .[] as $x (.; .[0]; .))", [3]) == [[0]]


def test_path_of_an_inner_path_call_starts_its_own_tracking():
    assert outputs("path(.a[path(.b)[0]])", {"a": {"b": 0}}) == [["a", "b"]]


def test_path_of_a_negative_index_keeps_the_negative_key():
    assert outputs("path(.a | last)", {"a": [1]}) == [["a", -1]]


def test_path_of_a_non_path_result_is_invalid():
    assert error_value("path(1)", {}) == "Invalid path expression with result 1"


def test_path_of_a_computed_result_is_invalid():
    assert error_value('path(.a | tostring)', {"a": 1}) == 'Invalid path expression with result "1"'


def test_path_of_null_literal_on_null_input_is_the_empty_path():
    assert outputs("path(null)", None) == [[]]


def test_indexing_a_non_path_value_inside_a_path_is_invalid():
    message = error_value("path((1,2) | .a)", None)
    assert message == "Invalid path expression near attempt to access element \"a\" of 1"


def test_iterating_a_non_path_value_inside_a_path_is_invalid():
    message = error_value("path(1 | .[])", None)
    assert message == "Invalid path expression near attempt to iterate through 1"


def test_optional_access_suppresses_an_invalid_path_error():
    assert outputs("[path((1,2) | .a?)]", None) == [[]]


def test_try_catches_an_invalid_path_error():
    assert outputs("try path(.a | map(select(.b == 0))) catch .", {}) == [
        "Cannot iterate over null (null)"
    ]


# --------------------------------------------------------------------------------------------
# getpath
# --------------------------------------------------------------------------------------------


def test_getpath_reads_a_nested_value():
    assert outputs('getpath(["a", 0])', {"a": [7]}) == [7]


def test_getpath_of_an_absent_key_is_null():
    assert outputs('getpath(["x", 0])', {"a": [1]}) == [None]


def test_getpath_through_null_is_null():
    assert outputs('getpath(["a", "b"])', None) == [None]


def test_getpath_of_a_scalar_type_mismatch_raises_the_indexing_error():
    assert error_value('getpath(["a", "b"])', {"a": 1}) == 'Cannot index number with string ("b")'


def test_getpath_of_a_non_array_path_raises():
    assert error_value("getpath(0)", 1) == "Path must be specified as an array"


def test_getpath_accepts_a_path_of_exactly_ten_thousand_elements():
    assert outputs("getpath([range(10000) | 0])", nest(10000)) == [None]


def test_getpath_rejects_a_path_longer_than_ten_thousand_elements():
    assert error_value("getpath([range(10001) | 0])", nest(10000)) == "Path too deep"


# --------------------------------------------------------------------------------------------
# setpath
# --------------------------------------------------------------------------------------------


def test_setpath_on_null_with_a_number_key_creates_an_array_padded_with_null():
    assert outputs("setpath([1]; 1)", None) == [[None, 1]]


def test_setpath_on_null_with_a_string_key_creates_an_object():
    assert outputs('setpath(["a"]; 1)', None) == [{"a": 1}]


def test_setpath_never_changes_its_input():
    value = {"a": [1]}
    outputs('setpath(["a", 0]; 9)', value)
    assert value == {"a": [1]}


def test_setpath_truncates_a_fractional_index_toward_zero():
    assert outputs("setpath([1.7]; 9)", [0]) == [[0, 9]]


def test_setpath_counts_a_negative_index_from_the_end():
    assert outputs("setpath([-1]; 9)", [1, 2]) == [[1, 9]]


def test_setpath_beyond_the_start_with_a_negative_index_raises():
    assert error_value("setpath([-2]; 9)", [1]) == "Out of bounds negative array index"


def test_setpath_with_a_nan_index_raises():
    assert error_value("setpath([nan]; 9)", None) == "Cannot set array element at NaN index"


def test_setpath_with_a_huge_index_raises_before_allocating():
    assert error_value("setpath([536870912]; 9)", None) == "Array index too large"


def test_setpath_replaces_an_array_slice_with_an_array():
    assert outputs('setpath([{"start": 0, "end": 2}]; ["a"])', [1, 2, 3]) == [["a", 3]]


def test_setpath_into_a_string_slice_raises():
    assert error_value('setpath([{"start": 0, "end": 1}]; "x")', "abc") == "Cannot update string slices"


def test_setpath_with_a_number_key_on_an_object_raises_the_indexing_error():
    assert error_value("setpath([1]; 1)", {"a": 1}) == "Cannot index object with number (1)"


def test_setpath_with_an_array_key_on_an_array_raises():
    assert error_value("setpath([[1]]; 1)", []) == "Cannot update field at array index of array"


def test_setpath_of_a_path_of_ten_thousand_elements_is_accepted():
    result = outputs("setpath([range(10000) | 0]; 0) | [paths] | length", None)
    assert result == [10000]


def test_setpath_of_a_path_longer_than_ten_thousand_raises():
    assert error_value("setpath([range(10001) | 0]; 0)", None) == "Path too deep"


# --------------------------------------------------------------------------------------------
# paths and paths(f)
# --------------------------------------------------------------------------------------------


def test_paths_lists_every_non_root_path_in_pre_order():
    assert outputs("[paths]", {"a": [1, {"b": 0}]}) == [
        [["a"], ["a", 0], ["a", 1], ["a", 1, "b"]]
    ]


def test_paths_with_a_filter_keeps_only_matching_values():
    assert outputs('[paths(type == "number")]', {"a": [1, {"b": 0}]}) == [
        [["a", 0], ["a", 1, "b"]]
    ]


# --------------------------------------------------------------------------------------------
# Streaming builtins
# --------------------------------------------------------------------------------------------


def test_tostream_of_a_scalar_is_one_top_level_event():
    assert outputs("[tostream]", 5) == [[[[], 5]]]


def test_tostream_of_an_empty_array_is_one_event():
    assert outputs("[tostream]", []) == [[[[], []]]]


def test_fromstream_of_a_single_scalar_event():
    assert outputs("fromstream(tostream)", 5) == [5]


@pytest.mark.parametrize(
    "value",
    [[], {}, [1, [2, [3]]], {"a": {"b": {"c": None}}}, {"x": [{"y": 1}, [], {}]}],
)
def test_fromstream_round_trips_a_nested_value(value):
    assert outputs("fromstream(tostream)", value) == [value]


def test_truncate_stream_of_an_empty_stream_is_empty():
    assert outputs("[truncate_stream(empty)]", 1) == [[]]


# --------------------------------------------------------------------------------------------
# Scoped path operations stay pure
# --------------------------------------------------------------------------------------------


def test_getpath_and_setpath_helpers_do_not_mutate_their_inputs():
    value = {"a": [1, 2]}
    updated = paths.setpath(value, ["a", 0], 9)
    assert value == {"a": [1, 2]}
    assert updated == {"a": [9, 2]}
    assert paths.getpath(updated, ["a", 1]) == 2
