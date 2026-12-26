"""GEN-004: comparison operators, equality, total ordering and boolean logic, as programs.

Each test compiles a program, runs it in-process and reads back the parsed outputs, or the
``JqError`` it raises. Compile failures are checked through ``CompileError``.
"""

from __future__ import annotations

import math
import subprocess
from pathlib import Path

import pytest

from jqlang.errors import CompileError, JqError
from jqlang.evaluator import compile_program
from jqlang.values import MAX_DEPTH

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


def nested_array(levels: int) -> list:
    value: list = []
    for _ in range(levels):
        value = [value]
    return value


# --------------------------------------------------------------------------------------------
# Comparison operators
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, expected",
    [
        ("1 < 2", True),
        ("2 < 2", False),
        ("2 <= 2", True),
        ("3 <= 2", False),
        ("3 > 2", True),
        ("2 > 2", False),
        ("2 >= 2", True),
        ("1 >= 2", False),
        ("1 == 1.0", True),
        ("1 != 2", True),
        ("1 != 1", False),
        ('"a" < "b"', True),
        ('"b" <= "a"', False),
        ("[1,2] < [1,3]", True),
        ("{} == {}", True),
        ("null == false", False),
    ],
)
def test_comparison_operator_yields_its_boolean(program, expected):
    assert outputs(program, None) == [expected]


def test_not_equal_is_the_exact_negation_of_equal():
    samples = ["null", "true", "1", '"1"', "[1]", '{"a":1}']
    for left in samples:
        for right in samples:
            equal = outputs(f"{left} == {right}")
            not_equal = outputs(f"{left} != {right}")
            assert equal == [not not_equal[0]], (left, right)


def test_comparison_right_operand_is_the_outer_loop():
    assert outputs("[(1,2) < (2,0)]") == [[True, False, False, False]]
    assert outputs("[(1,2) == (1,2)]") == [[True, False, False, True]]


# --------------------------------------------------------------------------------------------
# Total order across kinds
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program",
    [
        "null < false",
        "false < true",
        "true < 0",
        "0 < \"\"",
        '"" < []',
        "[] < {}",
        '"Z" < "a"',
        "[1] < [1,0]",
        '{"a":2} < {"b":1}',
        '{"a":1,"b":1} > {"a":2}',
        '{"a":1} < {"a":2}',
    ],
)
def test_total_order_holds_across_and_within_kinds(program):
    assert outputs(program) == [True]


@pytest.mark.parametrize(
    "program, expected",
    [
        ("true == 1", False),
        ("false == 0", False),
        ("null == false", False),
        ("1 == 1.0", True),
        ('{"a":1,"b":2} == {"b":2,"a":1}', True),
    ],
)
def test_booleans_never_equal_numbers_and_object_key_order_is_irrelevant(program, expected):
    assert outputs(program) == [expected]


def test_nan_is_not_equal_to_itself_and_orders_first():
    nan_input = {"x": math.nan}
    assert outputs(".x == .x", nan_input) == [False]
    assert outputs(".x < 0", nan_input) == [True]


# --------------------------------------------------------------------------------------------
# Boolean logic and jq truthiness
# --------------------------------------------------------------------------------------------


def test_and_short_circuits_when_the_left_is_false_or_null():
    assert outputs("[false and (1/0)]") == [[False]]
    assert outputs("[null and (1/0)]") == [[False]]


def test_or_short_circuits_when_the_left_is_truthy():
    assert outputs("[true or (1/0)]") == [[True]]
    assert outputs("[0 or (1/0)]") == [[True]]


def test_and_left_operand_is_the_outer_loop():
    assert outputs("[(true,true) and (true,false)]") == [[True, False, True, False]]
    assert outputs("[(true,false) and (true,false)]") == [[True, False, False]]


def test_or_left_operand_is_the_outer_loop():
    assert outputs("[(true,false) or false]") == [[True, False]]
    assert outputs("[(false,null) or (true,false)]") == [[True, False, True, False]]


@pytest.mark.parametrize(
    "value, expected",
    [(None, True), (False, True), (True, False), (0, False), ("", False), ([], False), ({}, False)],
)
def test_not_uses_jq_truthiness(value, expected):
    assert outputs("not", value) == [expected]


def test_only_false_and_null_are_falsy_in_logic():
    assert outputs("[0 and 1, \"\" and 1, [] and 1, {} and 1]") == [[True, True, True, True]]


def test_not_maps_each_input_in_a_stream():
    assert outputs("[.[] | not]", [False, None, 1]) == [[True, True, False]]


def test_logic_outputs_booleans_not_the_operand_values():
    assert outputs("[1 and 2, null or 3]") == [[True, True]]


# --------------------------------------------------------------------------------------------
# Structural equality and depth limits, through programs
# --------------------------------------------------------------------------------------------


def test_structural_equality_compares_nested_values():
    assert outputs('[[1,{"a":2}] == [1,{"a":2}], [1,{"a":2}] == [1,{"a":3}]]') == [[True, False]]


def test_equality_past_the_depth_limit_is_a_catchable_error_value():
    deep = nested_array(MAX_DEPTH + 1)
    assert error_value(". == .", deep) == "Equality check too deep"


def test_ordering_past_the_depth_limit_is_a_catchable_error_value():
    deep = nested_array(MAX_DEPTH + 1)
    assert error_value(". < .", deep) == "Comparison too deep"


def test_comparison_at_the_depth_limit_still_yields_a_value():
    assert outputs(". == .", nested_array(MAX_DEPTH)) == [True]


# --------------------------------------------------------------------------------------------
# Compile-time and exit status
# --------------------------------------------------------------------------------------------


def test_bare_comparison_operator_without_operand_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("1 ==")


def test_comparison_program_exits_zero_on_the_command_line():
    result = subprocess.run(
        [str(JQ), "-c", "[10 == 10, 10 != 10]"],
        input=b"null",
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 0
    assert result.stdout.decode("utf-8").strip() == "[true,false]"
