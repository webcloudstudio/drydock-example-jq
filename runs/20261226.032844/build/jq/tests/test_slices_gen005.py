"""GEN-005: array and string slices, and non-integer array indexes.

Each test compiles a program, runs it in-process on a value and reads back the parsed outputs, or
the ``JqError`` it raises. Outputs are compared as values, never as text.
"""

from __future__ import annotations

import math

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


ITEMS = list(range(10))


# --------------------------------------------------------------------------------------------
# Bounds on arrays
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, expected",
    [
        (".[3:2]", []),
        (".[-5:4]", ITEMS[-5:4]),
        (".[-5:8]", ITEMS[-5:8]),
        (".[:-2]", ITEMS[:-2]),
        (".[-2:]", [8, 9]),
        (".[3:3][1:]", []),
        (".[10:]", []),
        (".[:20]", ITEMS),
    ],
)
def test_bounds_clamp_negative_and_omitted_forms(program, expected):
    assert outputs(program, ITEMS) == [expected]


@pytest.mark.parametrize(
    "program, expected",
    [
        (".[1.2:3.5]", ITEMS[1:4]),
        (".[1.5:3.5]", ITEMS[1:4]),
        (".[1.7:3.5]", ITEMS[1:4]),
        (".[1.7:4294967295]", ITEMS[1:]),
        (".[1.7:-4294967296]", []),
    ],
)
def test_fractional_bounds_start_down_and_end_up(program, expected):
    assert outputs(program, ITEMS) == [expected]


def test_slice_of_array_returns_an_array_with_the_same_elements():
    assert outputs(".[1:3]", ["a", ["b"], None, 4]) == [[["b"], None]]


def test_slice_beyond_the_end_is_empty_not_an_error():
    assert outputs(".[5:]", [1, 2]) == [[]]


# --------------------------------------------------------------------------------------------
# Strings are sliced by codepoint
# --------------------------------------------------------------------------------------------


def test_string_slice_counts_codepoints_not_utf8_bytes():
    text = "a\u00e9\u4e2dz"
    assert outputs(".[1:-1]", text) == ["\u00e9\u4e2d"]


def test_string_slice_keeps_a_supplementary_codepoint_whole():
    text = "x\U0001f600y"
    assert outputs(".[1:2]", text) == ["\U0001f600"]


def test_string_chained_slices_apply_left_to_right():
    assert outputs(".[1:][0:2]", "abcdef") == ["bc"]


def test_long_repeated_string_slices_from_the_far_end():
    assert outputs("(. * 100000) | .[199998:]", "ab") == ["ab"]


# --------------------------------------------------------------------------------------------
# Null and the error paths
# --------------------------------------------------------------------------------------------


def test_slice_of_null_is_null():
    assert outputs(".[1:2]", None) == [None]


def test_slice_of_null_is_null_even_with_non_numeric_bounds():
    assert outputs('.["a":"b"]', None) == [None]


@pytest.mark.parametrize(
    "value, message",
    [
        (5, "Cannot index number with object"),
        (True, "Cannot index boolean with object"),
        ({"a": 1}, "Cannot index object with object"),
    ],
)
def test_slice_of_other_types_raises_a_run_time_error(value, message):
    assert error_value(".[1:2]", value) == message


def test_slice_with_non_numeric_bound_raises_on_array():
    assert error_value('.["a":]', [1, 2]) == (
        "Start and end indices of an array slice must be numbers"
    )


def test_slice_with_non_numeric_bound_raises_on_string():
    assert error_value(".[:true]", "abc") == (
        "Start and end indices of an array slice must be numbers"
    )


def test_optional_slice_suppresses_its_own_error_only():
    assert outputs("[.[] | .[1:3]?]", [[0, 1, 2, 3], 5]) == [[[1, 2]]]


def test_optional_slice_of_a_wrong_type_yields_nothing():
    assert outputs(".[1:2]?", 5) == []


# --------------------------------------------------------------------------------------------
# Multi-output bounds: start is outermost, end inner, target innermost
# --------------------------------------------------------------------------------------------


def test_multi_output_bounds_yield_one_slice_per_combination_in_order():
    assert outputs("[.[(0,1):(2,3)]]", [0, 1, 2, 3]) == [[[0, 1], [0, 1, 2], [1], [1, 2]]]


def test_multi_output_target_is_the_inner_loop():
    value = {"a": [1, 2], "b": [3, 4]}
    assert outputs("[(.a,.b)[0:1]]", value) == [[[1], [3]]]


# --------------------------------------------------------------------------------------------
# Non-integer indexes
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("index", ["1.1", "1.5", "1.7"])
def test_fractional_index_truncates_toward_zero(index):
    assert outputs(f".[{index}]", ["a", "b", "c"]) == ["b"]


def test_nan_array_index_reads_null():
    assert outputs("[0,1,2] as $a | $a[.n]", {"n": math.nan}) == [None]


def test_nan_bounds_mean_the_start_and_the_open_end():
    assert outputs("[0,1,2] as $a | $a[.n:1]", {"n": math.nan}) == [[0]]
    assert outputs("[0,1,2] as $a | $a[1:.n]", {"n": math.nan}) == [[1, 2]]


def test_indexing_a_string_with_a_fraction_raises_with_jq_message():
    assert error_value(".[1.5]", "abc") == "Cannot index string with number (1.5)"
