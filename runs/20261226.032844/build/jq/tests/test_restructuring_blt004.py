"""BLT-004: flatten, transpose, reverse and combinations.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises. The executable is exercised through a subprocess for the exit status.
"""

from __future__ import annotations

import itertools
import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value: Any = None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


def nest(depth: int) -> list:
    """An array nested ``depth`` levels deep, built iteratively."""
    value: list = []
    for _ in range(depth - 1):
        value = [value]
    return value


# --------------------------------------------------------------------------------------------
# Acceptance assertions (AC restructuring-flatten-transpose, AC restructuring-reverse-combinations)
# --------------------------------------------------------------------------------------------


def test_flatten_with_no_argument_removes_every_level():
    assert outputs("flatten", [1, [2, [3]]]) == [[1, 2, 3]]


def test_flatten_one_level_keeps_the_deeper_array():
    assert outputs("flatten(1)", [1, [2, [3]]]) == [[1, 2, [3]]]


def test_flatten_with_multiple_depths_yields_one_result_per_depth_in_order():
    assert outputs("[flatten(0, 1)]", [1, [2]]) == [[[1, [2]], [1, 2]]]


def test_flatten_with_a_negative_depth_is_a_run_time_error_with_exit_five():
    result = subprocess.run([str(JQ), "-c", "flatten(-1)"], input="[1]\n", capture_output=True, text=True)
    assert result.returncode == 5


def test_flatten_with_a_negative_depth_raises_the_jq_message():
    assert error_value("flatten(-1)", [1]) == "flatten depth must not be negative"


def test_transpose_pads_short_rows_with_null():
    assert outputs("transpose", [[1, 2], [3]]) == [[[1, 3], [2, None]]]


def test_transpose_of_an_empty_array_is_empty():
    assert outputs("transpose", []) == [[]]


def test_reverse_of_an_array():
    assert outputs("reverse", [1, 2, 3, 4]) == [[4, 3, 2, 1]]


def test_combinations_of_two_arrays_varies_the_last_fastest():
    rows = [[1, 2], [3, 4]]
    assert outputs("combinations", rows) == [list(item) for item in itertools.product(*rows)]


def test_combinations_with_a_count_takes_repeated_input_arrays():
    pool = [0, 1]
    assert outputs("combinations(2)", pool) == [
        list(item) for item in itertools.product(pool, repeat=2)
    ]


def test_flatten_of_a_ten_thousand_level_nest_completes():
    assert outputs("reduce range(10000) as $_ ([]; [.]) | flatten", None) == [[]]


def test_flatten_of_deep_input_piped_from_the_executable():
    text = "[" * 10000 + "]" * 10000 + "\n"
    result = subprocess.run([str(JQ), "-c", "flatten"], input=text, capture_output=True, text=True)
    assert result.returncode == 0
    assert json.loads(result.stdout) == []


# --------------------------------------------------------------------------------------------
# flatten
# --------------------------------------------------------------------------------------------


def test_flatten_of_an_empty_array_is_empty():
    assert outputs("flatten", []) == [[]]


def test_flatten_depth_zero_changes_nothing():
    assert outputs("flatten(0)", [1, [2]]) == [[1, [2]]]


def test_flatten_keeps_objects_and_scalars_as_elements():
    assert outputs("flatten", [{"a": [1]}, [None, "s"]]) == [[{"a": [1]}, None, "s"]]


def test_flatten_of_an_object_iterates_its_values():
    assert outputs("flatten", {"a": [1], "b": 2}) == [[1, 2]]


def test_flatten_of_a_scalar_raises_the_iteration_error():
    assert error_value("flatten", 5) == "Cannot iterate over number (5)"


def test_flatten_depth_that_is_not_a_number_raises():
    assert error_value('flatten("a")', [1]) == 'string ("a") is not a number'


def test_flatten_with_several_depths_yields_each_result_in_order():
    # flatten(2) of [[[1]]] is [1]; flatten(1) of it is [[1]].
    assert outputs("[flatten(2,1)]", [[[1]]]) == [[[1], [[1]]]]


# --------------------------------------------------------------------------------------------
# transpose
# --------------------------------------------------------------------------------------------


def test_transpose_of_a_rectangular_matrix():
    assert outputs("transpose", [[1, 2], [3, 4]]) == [[[1, 3], [2, 4]]]


def test_transpose_of_rows_with_no_elements_is_empty():
    assert outputs("transpose", [[], []]) == [[]]


# --------------------------------------------------------------------------------------------
# reverse and combinations
# --------------------------------------------------------------------------------------------


def test_reverse_of_an_empty_array_is_empty():
    assert outputs("reverse", []) == [[]]


def test_reverse_of_null_is_empty():
    assert outputs("reverse", None) == [[]]


def test_combinations_of_an_empty_input_is_one_empty_array():
    assert outputs("combinations", []) == [[]]


def test_combinations_with_an_empty_inner_array_yields_nothing():
    assert outputs("[combinations]", [[1, 2], []]) == [[]]


def test_combinations_of_three_single_element_arrays_is_one_combination():
    assert outputs("[combinations]", [[1], [2], [3]]) == [[[1, 2, 3]]]


def test_combinations_count_zero_yields_one_empty_combination():
    assert outputs("[combinations(0)]", [1, 2]) == [[[]]]
