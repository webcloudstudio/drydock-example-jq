"""FUNC-003: user-defined functions, closures, value parameters, recursion and the jq-source prelude.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` or ``CompileError`` it raises. The prelude is exercised from an unrelated directory
through a subprocess, which reads back the exit status and the output values.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import pytest

from jqlang.errors import CompileError, JqError
from jqlang.evaluator import compile_program

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value: Any = None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


# --------------------------------------------------------------------------------------------
# Definitions and lexical resolution
# --------------------------------------------------------------------------------------------


def test_definition_with_no_parameters_is_called_by_name():
    assert outputs("def f: 1; f") == [1]


def test_call_body_runs_against_the_callers_input():
    assert outputs("def f: . + 1; f", 4) == [5]


def test_functions_are_keyed_by_name_and_arity():
    assert outputs("def f: 1; def f(a): 2; [f, f(0)]") == [[1, 2]]


def test_a_definition_is_not_called_at_a_different_arity():
    with pytest.raises(CompileError):
        compile_program("def f: 1; f(2)")


def test_body_sees_an_earlier_definition_not_a_later_one():
    assert outputs("def f: 1; def g: f; def f: 2; g") == [1]


def test_redefinition_affects_only_later_references():
    assert outputs("def f: 1; def g: f; def f: 2; [g, f]") == [[1, 2]]


def test_a_later_definition_is_not_visible_to_an_earlier_body():
    with pytest.raises(CompileError):
        compile_program("def g: f; def f: 1; g")


def test_nested_definition_is_visible_only_in_its_scope():
    assert outputs("def f: def g: 3; g; f") == [3]
    with pytest.raises(CompileError):
        compile_program("def f: def g: 3; g; g")


def test_definition_inside_a_subexpression_is_visible_there():
    assert outputs("[(def f: 5; f) + 1]") == [[6]]


def test_each_output_of_a_body_is_an_output_of_the_call():
    assert outputs("def f: (1, 2); [f, f]") == [[1, 2, 1, 2]]


def test_a_definition_can_be_a_comma_separated_sequence():
    assert outputs("def f: (1000, 2000); f") == [1000, 2000]


def test_user_definition_shadows_a_builtin_of_the_same_arity():
    assert outputs("def select(f): 5; select(1)") == [5]


def test_user_definition_of_not_shadows_the_builtin():
    assert outputs("def not: 9; not", True) == [9]


def test_body_that_refers_to_a_builtin_still_gets_the_builtin():
    assert outputs("def f: select(. > 1); [f]", 0) == [[]]


def test_definition_inside_a_body_does_not_leak_out():
    assert outputs("def f: (def g: 3; g); f") == [3]
    with pytest.raises(CompileError):
        compile_program("def f: (def g: 3; g); g")


# --------------------------------------------------------------------------------------------
# Filter parameters are closures over the caller
# --------------------------------------------------------------------------------------------


def test_filter_parameter_runs_its_argument_at_the_point_of_use():
    assert outputs("def f(g): 10 | g; 1 | f(. + 1)") == [11]


def test_filter_parameter_is_a_closure_over_the_caller_environment():
    assert outputs("def f(g): g; def h: f(. + 1); 4 | h") == [5]


def test_filter_parameter_outputs_are_each_an_output():
    assert outputs("def f(g): [g]; f(1, 2)") == [[1, 2]]


def test_parameter_name_shadows_an_outer_function_of_arity_zero():
    assert outputs("def g: 9; def f(g): g; f(1)") == [1]


def test_parameter_of_arity_zero_shadows_outer_definition_only_inside_the_body():
    assert outputs("def g: 9; def f(g): g; [f(1), g]") == [[1, 9]]


def test_argument_expression_sees_the_caller_input_not_the_body_input():
    assert outputs("def f(g): [.[] | g]; f(. * 2)", [1, 2]) == [[2, 4]]


def test_filter_parameter_called_inside_a_nested_definition():
    assert outputs("def f(g): def h: g; h; 3 | f(. * 2)") == [6]


def test_two_arity_parameters_are_independent_closures():
    assert outputs("def x(a; b): a + b; x(1; 2)") == [3]


def test_filter_arguments_are_evaluated_each_time_they_are_used():
    assert outputs("def f(g): [g, g]; 1 | f(. + 1)") == [[2, 2]]


# --------------------------------------------------------------------------------------------
# Value parameters
# --------------------------------------------------------------------------------------------


def test_value_parameter_binds_the_variable_and_stays_callable_as_a_filter():
    assert outputs("def f($x): [x, $x]; [f(1, 2)]") == [[[1, 2, 1], [1, 2, 2]]]


def test_value_parameters_nest_with_the_first_as_the_outer_loop():
    assert outputs("def f($a; $b): [$a, $b]; [f(1, 2; 3, 4)]") == [
        [[1, 3], [1, 4], [2, 3], [2, 4]]
    ]


def test_value_parameter_argument_runs_against_the_caller_input():
    assert outputs("def f($x): $x; [f(.a, .b)]", {"a": 1, "b": 2}) == [[1, 2]]


def test_value_parameter_sees_variables_from_the_caller():
    assert outputs("2 as $y | def f($x): [$x, $y]; f(1)") == [[1, 2]]


def test_value_parameter_is_bound_in_the_body_but_not_outside_it():
    with pytest.raises(CompileError):
        compile_program("def f($x): $x; $x")


def test_two_definitions_share_a_name_but_differ_in_value_parameter_kind():
    assert outputs("def f(x): x; def g($x): x; [f(1), g(2)]") == [[1, 2]]


def test_value_parameter_binding_across_a_call_site_is_independent():
    assert outputs("def f($x): $x * 10; [f(1, 2)]") == [[10, 20]]


# --------------------------------------------------------------------------------------------
# Recursion and nesting
# --------------------------------------------------------------------------------------------


def test_recursive_function_computes_a_factorial():
    assert outputs("def fac: if . <= 1 then 1 else . * (. - 1 | fac) end; 5 | fac") == [120]


def test_recursive_function_with_a_filter_parameter():
    assert outputs("def down(f): if . <= 0 then 0 else (. - 1 | down(f)) + 1 end; 4 | down(.)") == [
        4
    ]


def test_each_recursive_invocation_has_its_own_environment():
    program = "def count($n): if $n <= 0 then [] else [$n] + count($n - 1) end; count(3)"
    assert outputs(program) == [[3, 2, 1]]


def test_backtracking_into_an_invocation_keeps_its_own_bindings():
    # Each output of the body is produced while the invocation's $n is still its own value.
    assert outputs("def f($n): (1, 2) | . + $n; [f(10, 20)]") == [[11, 12, 21, 22]]


def test_recursion_over_a_long_chain_completes_through_the_executable():
    # The executable runs on a large stack with a raised recursion limit, so a depth that would
    # exceed the default in-process limit completes there.
    result = subprocess.run(
        [str(JQ), "-c", "def f: if . == 0 then 0 else (. - 1 | f) + 1 end; f"],
        input="300",
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0
    assert json.loads(result.stdout) == 300


def test_nested_definitions_capture_the_enclosing_parameters():
    assert outputs("def f($x): def g: $x + 1; g; f(41)") == [42]


def test_inner_function_can_call_outer_function_of_same_arity():
    assert outputs("def a: 1; def b: (def a: 2; a) + a; b") == [3]


# --------------------------------------------------------------------------------------------
# The jq-source prelude
# --------------------------------------------------------------------------------------------


def test_map_applies_the_filter_to_each_element():
    assert outputs("map(. + 1)", [1, 2]) == [[2, 3]]


def test_map_over_an_empty_array_is_an_empty_array():
    assert outputs("map(. + 1)", []) == [[]]


def test_map_of_a_generator_collects_every_output_in_order():
    assert outputs("map(., -.)", [1, 2]) == [[1, -1, 2, -2]]


def test_user_definition_of_map_shadows_the_prelude():
    assert outputs("def map(f): 7; map(.)", [1, 2]) == [7]


def test_prelude_map_works_from_an_unrelated_directory():
    with tempfile.TemporaryDirectory() as elsewhere:
        result = subprocess.run(
            [str(JQ), "-c", "map(. + 1)"],
            input="[1, 2]",
            capture_output=True,
            text=True,
            cwd=elsewhere,
            timeout=60,
        )
    assert result.returncode == 0
    assert json.loads(result.stdout) == [2, 3]


def test_prelude_definition_is_visible_to_every_program_without_import():
    assert outputs("map(.)", [5]) == [[5]]
