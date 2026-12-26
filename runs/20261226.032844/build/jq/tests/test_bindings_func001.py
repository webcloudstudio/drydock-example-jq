"""FUNC-001: variables bound with ``as``, destructuring patterns, lexical scope and ``$__loc__``.

Each test compiles a program, runs it in-process and reads back the parsed outputs, or the
``CompileError`` or ``JqError`` it raises.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from jqlang.errors import CompileError, JqError
from jqlang.evaluator import compile_program

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


# --------------------------------------------------------------------------------------------
# Binding and the input of the body
# --------------------------------------------------------------------------------------------


def test_binding_yields_the_bound_value_and_ignores_the_input():
    assert outputs("42 as $x | $x", "ignored") == [42]


def test_body_receives_the_original_input_not_the_bound_value():
    assert outputs("1 as $x | .", 5) == [5]
    assert outputs('{"a":1} as $o | .b', {"b": 2}) == [2]


def test_body_runs_once_for_each_output_of_the_source_in_order():
    assert outputs("[1,2,3][] as $x | $x * 10") == [10, 20, 30]


def test_nested_bindings_see_each_other_and_multiply_in_order():
    assert outputs("(1,2) as $x | (10,20) as $y | [$x,$y]") == [
        [1, 10],
        [1, 20],
        [2, 10],
        [2, 20],
    ]


def test_source_producing_nothing_produces_nothing():
    assert outputs("[][] as $x | $x") == []


def test_keyword_names_are_valid_variables():
    assert outputs("1 as $foreach | 2 as $and | 3 as $or | [$foreach, $and, $or]") == [
        [1, 2, 3]
    ]
    assert outputs("123 as $label | $label") == [123]


# --------------------------------------------------------------------------------------------
# Lexical scope
# --------------------------------------------------------------------------------------------


def test_inner_binding_shadows_the_outer_one_only_in_its_body():
    assert outputs("1 as $x | (2 as $x | $x), $x") == [2, 1]


def test_later_binding_of_the_same_name_is_visible_in_its_body_only():
    assert outputs("1 as $x | 2 as $x | $x") == [2]


def test_variable_used_in_its_own_source_is_undefined():
    with pytest.raises(CompileError):
        compile_program("$x as $x | $x")


def test_variable_outside_its_scope_is_undefined():
    with pytest.raises(CompileError):
        compile_program("(1 as $x | $x), $x")


def test_undefined_variable_exits_three_with_no_output_on_the_command_line():
    result = subprocess.run(
        [str(JQ), "-c", "$nope"], input=b"null", capture_output=True, timeout=30
    )
    assert result.returncode == 3
    assert result.stdout == b""


# --------------------------------------------------------------------------------------------
# Array patterns
# --------------------------------------------------------------------------------------------


def test_array_pattern_binds_each_element():
    assert outputs("[1, [2, 3]] as [$a, [$b, $c]] | [$a, $b, $c]") == [[1, 2, 3]]


def test_missing_array_element_binds_null():
    assert outputs("[1] as [$a, $b] | [$a, $b]") == [[1, None]]


def test_destructuring_null_binds_every_name_to_null():
    assert outputs("null as [$a, {b: $c}] | [$a, $c]") == [[None, None]]


def test_array_pattern_on_a_number_raises_like_indexing_it():
    assert error_value("5 as [$a] | $a") == error_value(".[0]", 5)


def test_array_pattern_on_an_object_raises_like_indexing_it():
    assert error_value("{} as [$a] | $a") == error_value(".[0]", {})


# --------------------------------------------------------------------------------------------
# Object patterns
# --------------------------------------------------------------------------------------------


def test_shorthand_variable_key_binds_the_field():
    assert outputs('{"a": 1, "b": 2} as {$a} | $a') == [1]


def test_variable_key_with_a_pattern_binds_and_destructures_the_same_field():
    assert outputs('{"a": [7]} as {$a: [$b]} | [$a, $b]') == [[[7], 7]]


def test_identifier_key_matches_a_field_and_a_keyword_name():
    assert outputs('{"as": 7} as {as: $v} | $v') == [7]


def test_string_key_matches_a_field_with_spaces():
    assert outputs('{"a b": 2} as {"a b": $v} | $v') == [2]


def test_computed_key_is_evaluated_against_the_destructured_value():
    assert outputs('{"k": "a", "a": 9} as {(.k): $v} | $v') == [9]


def test_multi_output_computed_key_runs_the_body_once_per_key():
    assert outputs('{"a": 1, "b": 2} as {("a", "b"): $v} | $v') == [1, 2]


def test_object_pattern_on_a_number_raises_like_indexing_it():
    assert error_value("5 as {$a} | $a") == error_value(".a", 5)


def test_destructuring_null_with_object_pattern_binds_null():
    assert outputs("null as {a: $x} | $x") == [None]


def test_nested_patterns_bind_at_any_depth():
    assert outputs('{"a": {"b": [1, {"c": 3}]}} as {a: {b: [$x, {c: $y}]}} | [$x, $y]') == [
        [1, 3]
    ]


# --------------------------------------------------------------------------------------------
# $__loc__
# --------------------------------------------------------------------------------------------


def test_location_on_line_one():
    assert outputs("$__loc__") == [{"file": "<top-level>", "line": 1}]


def test_location_reports_the_line_on_which_it_occurs():
    assert outputs("1,\n$__loc__") == [1, {"file": "<top-level>", "line": 2}]


def test_location_as_an_object_shorthand_key():
    assert outputs("{$__loc__}") == [{"__loc__": {"file": "<top-level>", "line": 1}}]


# --------------------------------------------------------------------------------------------
# Not yet implemented
# --------------------------------------------------------------------------------------------


def test_unimplemented_builtin_is_still_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("no_such_builtin([])")
