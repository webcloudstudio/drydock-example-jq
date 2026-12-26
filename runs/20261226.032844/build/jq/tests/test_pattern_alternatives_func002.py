"""FUNC-002: the destructuring alternative operator ``?//`` on ``as`` bindings.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises.
"""

from __future__ import annotations

from typing import Any

import pytest

from jqlang.errors import CompileError, JqError
from jqlang.evaluator import compile_program


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value: Any = None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


# --------------------------------------------------------------------------------------------
# Choosing the alternative
# --------------------------------------------------------------------------------------------


def test_a_matching_first_pattern_runs_alone_and_leaves_later_names_null():
    assert outputs(". as [$a] ?// $b | [$a, $b]", [1]) == [[1, None]]


def test_the_first_alternative_that_matches_is_the_only_one_bound():
    assert outputs(".[] as [$a] ?// $b | [$a, $b]", [[1], [2]]) == [[1, None], [2, None]]


def test_second_alternative_runs_when_the_first_pattern_does_not_match():
    assert outputs(".[] as [$a] ?// $b | $a", [[1], 2]) == [1, None]


def test_second_alternative_binds_the_whole_value_when_the_first_fails_to_match():
    assert outputs(".[] as [$a] ?// $b | [$a, $b]", [[1], 2]) == [[1, None], [None, 2]]


def test_body_error_moves_to_the_next_alternative_and_resets_the_first_variable():
    program = '.[] as [$a] ?// [$b] | if $a != null then error("x") else {$a, $b} end'
    assert outputs(program, [[3]]) == [{"a": None, "b": 3}]


def test_every_variable_of_every_alternative_is_bound_with_null_when_unset():
    program = ".[] as [$a] ?// {b: $b} | [$a, $b]"
    assert outputs(program, [[1], {"b": 2}]) == [[1, None], [None, 2]]


def test_third_alternative_is_reached_after_two_failures():
    program = ".[] as [$a] ?// [$b] ?// $c | [$a, $b, $c]"
    assert outputs(program, [6]) == [[None, None, 6]]


def test_alternative_destructuring_works_with_object_patterns():
    assert outputs(".[] as {a: $x} ?// [$x] | $x", [{"a": 1}, [2]]) == [1, 2]


# --------------------------------------------------------------------------------------------
# Errors and their propagation
# --------------------------------------------------------------------------------------------


def test_error_from_the_last_alternative_body_propagates_its_value():
    assert error_value('. as [$a] ?// $b | error("boom")', [1]) == "boom"


def test_error_from_the_last_alternative_carries_the_value_it_was_given():
    assert error_value(". as [$a] ?// $b | error($b)", [1]) == [1]


def test_outputs_produced_before_an_abandoned_alternative_fails_are_kept():
    program = '[(.[] as [$a] ?// $b | ($a, error("x")))?]'
    assert outputs(program, [[1]]) == [[1, None]]


def test_error_raised_by_the_source_is_not_intercepted():
    assert error_value('error("source") as [$a] ?// $b | $a') == "source"


def test_break_is_not_an_error_and_does_not_advance_to_the_next_alternative():
    program = "[label $out | .[] as [$a] ?// $b | if $a == 1 then break $out else $a end, 9]"
    # The label collects into one array, which is empty: the break ended it with no output.
    assert outputs(program, [[1]]) == [[]]


def test_undefined_variable_in_the_body_is_still_a_compile_error():
    with pytest.raises(CompileError):
        compile_program(". as [$a] ?// $a | $zzz")
