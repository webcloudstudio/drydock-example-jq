"""GEN-003: arithmetic, negation and the type-dependent operators, with catchable errors.

In-process tests run a compiled program and read back its outputs, or the ``JqError`` it raises.
Outputs are compared as parsed values. The last group drives ``./jq`` as a subprocess and reads
back the exit status and the standard output lines.
"""

from __future__ import annotations

import json
import math
import os
import subprocess

import pytest

from jqlang import arithmetic
from jqlang.errors import JqError
from jqlang.evaluator import compile_program
from jqlang.values import MAX_DEPTH

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    stream = compile_program(program).run(value)
    with pytest.raises(JqError) as excinfo:
        list(stream)
    return excinfo.value.value


def nested_object(depth: int) -> dict:
    """``{"a": {"a": ... {} ...}}`` with ``depth`` wrapping objects around the empty object."""
    value: dict = {}
    for _ in range(depth):
        value = {"a": value}
    return value


# --------------------------------------------------------------------------------------------
# Addition
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, value, expected",
    [
        ("1 + 2", None, [3]),
        ("null + 4", None, [4]),
        (". + null", 4, [4]),
        (". + null", None, [None]),
        ('"ab" + "cd"', None, ["abcd"]),
        ("[1] + [2, 3]", None, [[1, 2, 3]]),
        ('{"a": 1} + {"a": 2, "b": 3}', None, [{"a": 2, "b": 3}]),
        ('{"a": {"x": 1}} + {"a": {"y": 2}}', None, [{"a": {"y": 2}}]),
    ],
)
def test_addition_by_type(program, value, expected):
    assert outputs(program, value) == expected


def test_addition_of_numbers_is_an_ieee_double():
    (result,) = outputs("0.1 + 0.2", None)
    assert result == 0.1 + 0.2


def test_addition_with_boolean_is_a_type_error_not_a_number():
    assert error_value("true + 1") == "boolean (true) and number (1) cannot be added"


def test_null_with_null_is_null():
    assert outputs("null + null", None) == [None]


# --------------------------------------------------------------------------------------------
# Subtraction
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, value, expected",
    [
        ("10 - 4", None, [6]),
        ("0 - .", 3, [-3]),
        ("[1,2,3,4,1] - [.,3]", 1, [[2, 4]]),
        ('["a", "b"] - ["b"]', None, [["a"]]),
    ],
)
def test_subtraction_of_numbers_and_arrays(program, value, expected):
    assert outputs(program, value) == expected


def test_array_difference_is_structural_and_boolean_never_equals_a_number():
    program = '. - [1, {"b": 2, "a": 1}]'
    value = [1, True, 1.0, {"a": 1, "b": 2}, {"a": 1}]
    assert outputs(program, value) == [[True, {"a": 1}]]


def test_array_difference_keeps_duplicates_that_are_not_removed():
    assert outputs("[1, 2, 2, 3] - [2]", None) == [[1, 3]]


def test_subtraction_with_a_non_number_is_a_type_error():
    assert error_value('"a" - "b"') == 'string ("a") and string ("b") cannot be subtracted'


# --------------------------------------------------------------------------------------------
# Multiplication, string repetition and object merge
# --------------------------------------------------------------------------------------------


def test_multiplication_of_numbers():
    assert outputs("3 * 4", None) == [12]


@pytest.mark.parametrize(
    "program, expected",
    [
        ('"ab" * 3', "ababab"),
        ('3 * "ab"', "ababab"),
        ('"ab" * 0', ""),
        ('"ab" * 0.5', ""),
        ('"ab" * 2.9', "abab"),
    ],
)
def test_string_repetition_truncates_the_count_toward_zero(program, expected):
    assert outputs(program, None) == [expected]


def test_negative_count_repeats_to_null():
    assert outputs('"ab" * -1', None) == [None]


def test_nan_count_repeats_to_null():
    assert list(compile_program('"ab" * .').run(math.nan)) == [None]


def test_empty_string_repeats_to_empty_for_any_count_without_looping():
    assert outputs('"" * 1000000000000', None) == [""]


def test_repetition_result_too_long_raises_before_allocating():
    assert error_value('"abc" * 1000000000') == "Repeat string result too long"


def test_infinite_count_on_a_non_empty_string_is_too_long():
    assert error_value('"a" * 1e400') == "Repeat string result too long"


def test_recursive_object_merge_merges_nested_objects_and_right_wins_otherwise():
    program = '{"a": {"b": 1, "c": 2}, "e": 5} * {"a": {"c": 3, "d": 4}}'
    assert outputs(program, None) == [{"a": {"b": 1, "c": 3, "d": 4}, "e": 5}]


def test_object_merge_replaces_a_scalar_with_an_object_and_back():
    assert outputs('{"a": 1} * {"a": {"x": 1}}', None) == [{"a": {"x": 1}}]
    assert outputs('{"a": {"x": 1}} * {"a": 1}', None) == [{"a": 1}]


def test_object_merge_does_not_change_its_operands():
    left = {"a": {"b": 1}}
    right = {"a": {"c": 2}}
    result = arithmetic.multiply(left, right)
    assert result == {"a": {"b": 1, "c": 2}}
    assert left == {"a": {"b": 1}}
    assert right == {"a": {"c": 2}}


def test_object_merge_at_the_depth_limit_succeeds():
    value = nested_object(arithmetic.MAX_MERGE_DEPTH)
    (result,) = outputs(". * .", value)
    assert arithmetic.values_equal(result, value)


def test_object_merge_beyond_the_depth_limit_raises():
    value = nested_object(arithmetic.MAX_MERGE_DEPTH + 1)
    assert error_value(". * .", value) == "Object merge too deep"


def test_multiplication_of_array_with_number_is_a_type_error():
    assert error_value("[1] * 2") == "array ([1]) and number (2) cannot be multiplied"


# --------------------------------------------------------------------------------------------
# Division
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, expected",
    [
        ("1 / 4", [0.25]),
        ("16 / 4 / 2", [2]),
        ('"a,b,,c" / ","', [["a", "b", "", "c"]]),
        ('"abc" / ""', [["a", "b", "c"]]),
        ('"" / ","', [[]]),
        ('"a" / "a"', [["", ""]]),
    ],
)
def test_division_of_numbers_and_splitting_of_strings(program, expected):
    assert outputs(program, None) == expected


def test_division_by_zero_raises_with_the_divisor_message():
    assert error_value("1 / 0") == (
        "number (1) and number (0) cannot be divided because the divisor is zero"
    )


def test_zero_over_zero_raises():
    assert error_value("0 / 0") == (
        "number (0) and number (0) cannot be divided because the divisor is zero"
    )


def test_division_of_array_is_a_type_error():
    assert error_value("[1] / 1") == "array ([1]) and number (1) cannot be divided"


# --------------------------------------------------------------------------------------------
# Remainder
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "left, right, expected",
    [
        (5, 3, 2),
        (-5, 3, -2),
        (5, -3, 2),
        (-5, -3, -2),
        (5.9, 3.9, 2),
        (-5.9, 3.9, -2),
        (5, -1, 0),
        (-4, 2, 0),
    ],
)
def test_remainder_truncates_and_takes_the_sign_of_the_dividend(left, right, expected):
    (result,) = outputs(f"{left} % {right}", None)
    assert result == expected
    if expected == 0:
        assert math.copysign(1.0, result) == 1.0  # a zero remainder is never negative zero


def test_remainder_saturates_infinite_operands_to_the_int64_limits():
    limit = 2**63 - 1
    (result,) = outputs(". % 7", math.inf)
    assert result == float(limit % 7)


def test_remainder_with_nan_operand_is_nan():
    (result,) = outputs(". % 1", math.nan)
    assert math.isnan(result)


def test_remainder_by_a_divisor_that_truncates_to_zero_raises():
    assert error_value("1 % 0.5") == (
        "number (1) and number (0.5) cannot be divided (remainder) because the divisor is zero"
    )


def test_remainder_by_zero_raises():
    assert error_value("1 % 0") == (
        "number (1) and number (0) cannot be divided (remainder) because the divisor is zero"
    )


def test_remainder_of_string_is_a_type_error():
    assert error_value('"a" % 2') == (
        'string ("a") and number (2) cannot be divided (remainder)'
    )


# --------------------------------------------------------------------------------------------
# Negation
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, value, expected",
    [
        ("-.", 3, [-3]),
        ("-(-.)", 3, [3]),
        ("-.a", {"a": 2}, [-2]),
        ("-1 - -1", None, [0]),
        ("-.[]", [1, 2], [-1, -2]),
    ],
)
def test_negation_of_numbers(program, value, expected):
    assert outputs(program, value) == expected


def test_negation_of_non_number_is_a_catchable_error():
    assert error_value('-"a"') == 'string ("a") cannot be negated'


def test_negation_of_boolean_is_an_error():
    assert error_value("-.", True) == "boolean (true) cannot be negated"


def test_negation_of_null_is_an_error():
    assert error_value("-.a", {}) == "null (null) cannot be negated"


# --------------------------------------------------------------------------------------------
# Operand evaluation order and multi-output operands
# --------------------------------------------------------------------------------------------


def test_right_operand_is_the_outer_loop():
    assert outputs("[(1,2) + (10,20)]", None) == [[11, 12, 21, 22]]


def test_subtraction_shows_the_right_operand_in_the_outer_loop():
    assert outputs("[(1,2) - (10,20)]", None) == [[-9, -8, -19, -18]]


def test_operand_that_yields_nothing_yields_no_result():
    assert outputs(".[] + 1", []) == []
    assert outputs("1 + .[]", []) == []


def test_outputs_before_a_run_time_error_are_kept():
    stream = compile_program("1, (1 / 0), 2").run(None)
    assert next(stream) == 1
    with pytest.raises(JqError):
        next(stream)


# --------------------------------------------------------------------------------------------
# Error message truncation
# --------------------------------------------------------------------------------------------


def test_long_dump_in_an_error_is_cut_with_an_ellipsis_and_closing_delimiter():
    value = [1] * 30
    assert error_value(". + 1", value) == (
        "array ([1,1,1,1,1,1,1,1,1,1,1,1,...]) and number (1) cannot be added"
    )


# --------------------------------------------------------------------------------------------
# The operators, called directly
# --------------------------------------------------------------------------------------------


def test_values_equal_treats_key_order_as_irrelevant():
    assert arithmetic.values_equal({"a": 1, "b": [2]}, {"b": [2], "a": 1})


def test_values_equal_distinguishes_boolean_from_number():
    assert not arithmetic.values_equal(True, 1)
    assert not arithmetic.values_equal([False], [0])


def test_values_equal_handles_deep_nesting_without_recursion():
    # 10001 containers: the top-level value plus MAX_DEPTH levels below it.
    left = nested_object(MAX_DEPTH)
    right = nested_object(MAX_DEPTH)
    assert arithmetic.values_equal(left, right)
    right["a"]["a"] = {"x": 1}
    assert not arithmetic.values_equal(left, right)


def test_values_equal_beyond_the_depth_limit_raises():
    left = nested_object(MAX_DEPTH + 1)
    right = nested_object(MAX_DEPTH + 1)
    with pytest.raises(JqError) as excinfo:
        arithmetic.values_equal(left, right)
    assert excinfo.value.value == "Equality check too deep"


# --------------------------------------------------------------------------------------------
# The command line
# --------------------------------------------------------------------------------------------


def run_jq(program: str, stdin: str):
    return subprocess.run(
        ["./jq", "-c", program],
        input=stdin.encode("utf-8"),
        capture_output=True,
        cwd=ROOT,
        timeout=30,
    )


def test_cli_arithmetic_writes_each_value_and_exits_zero():
    result = run_jq("[1,2] - [2], 3 * 2", "null")
    assert result.returncode == 0
    assert [json.loads(line) for line in result.stdout.splitlines()] == [[1], 6]


def test_cli_run_time_error_keeps_earlier_output_and_exits_five():
    result = run_jq("1, (1 % 0), 2", "null")
    assert result.returncode == 5
    assert [json.loads(line) for line in result.stdout.splitlines()] == [1]


def test_cli_operator_program_that_does_not_compile_still_exits_three():
    result = run_jq('include "a"; .', "null")
    assert result.returncode == 3
    assert result.stdout == b""
