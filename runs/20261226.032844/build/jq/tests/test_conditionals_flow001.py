"""FLOW-001: ``if``/``elif``/``else``, ``empty``, ``select(f)`` and the alternative operator ``//``.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``CompileError`` or ``JqError`` it raises. The executable is exercised by the acceptance checks.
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
# if / elif / else
# --------------------------------------------------------------------------------------------


def test_if_truthy_condition_yields_then_branch():
    assert outputs("if true then 1 else 2 end") == [1]


def test_if_falsy_condition_yields_else_branch():
    assert outputs("if false then 1 else 2 end") == [2]


def test_null_condition_is_falsy_and_zero_is_truthy():
    assert outputs("if null then 1 else 2 end") == [2]
    assert outputs("if 0 then 1 else 2 end") == [1]
    assert outputs('if "" then 1 else 2 end') == [1]
    assert outputs("if [] then 1 else 2 end") == [1]


def test_missing_else_is_identity():
    assert outputs("if false then 1 end", {"a": 5}) == [{"a": 5}]
    assert outputs("if . then 1 end", False) == [False]


def test_condition_runs_once_per_output_in_order():
    assert outputs('if (true, false, true) then "t" else "f" end') == ["t", "f", "t"]


def test_each_branch_receives_the_original_input():
    assert outputs("if . > 1 then . * 10 else . end", 2) == [20]
    assert outputs("if .a then .b else .c end", {"a": False, "b": 1, "c": 3}) == [3]


def test_condition_with_no_outputs_yields_nothing():
    assert outputs("if empty then 1 else 2 end") == []


def test_elif_chooses_first_matching_branch():
    program = 'if . == 1 then "one" elif . == 2 then "two" else "many" end'
    assert outputs(program, 1) == ["one"]
    assert outputs(program, 2) == ["two"]
    assert outputs(program, 3) == ["many"]


def test_elif_without_else_is_identity_when_nothing_matches():
    assert outputs("if false then 1 elif false then 2 end", 9) == [9]


def test_branch_may_produce_many_outputs():
    assert outputs("if true then (1, 2) else 3 end") == [1, 2]


def test_truthy_condition_with_many_outputs_runs_branch_for_each():
    assert outputs("if (1, null) then 0 else 9 end") == [0, 9]


def test_error_in_condition_propagates():
    with pytest.raises(JqError):
        outputs("if (1 / 0) then 1 else 2 end")


def test_error_in_branch_propagates():
    with pytest.raises(JqError):
        outputs("if true then 1 / 0 else 2 end")


def test_if_is_a_term_that_accepts_a_suffix():
    assert outputs("if true then [1, 2] else [3] end | .[1]") == [2]
    assert outputs("[if true then [1, 2] else [3] end][0][1]") == [2]
    assert outputs("[(if false then [1] else [3, 4] end)[]]") == [[3, 4]]


def test_if_accepts_iteration_suffix():
    assert outputs("if true then [1, 2] else [3] end[]") == [1, 2]


def test_unary_minus_applies_to_if():
    assert outputs("-(if true then 4 else 0 end)") == [-4]


def test_if_nested_inside_then_branch():
    assert outputs("if true then if false then 1 else 2 end else 3 end") == [2]


# --------------------------------------------------------------------------------------------
# empty
# --------------------------------------------------------------------------------------------


def test_empty_yields_no_values():
    assert outputs("empty", 1) == []


def test_empty_inside_array_contributes_nothing():
    assert outputs("[1, empty, 2]") == [[1, 2]]


def test_empty_in_comma_list_is_transparent():
    assert outputs("empty, 1, empty, 2") == [1, 2]


# --------------------------------------------------------------------------------------------
# select
# --------------------------------------------------------------------------------------------


def test_select_yields_input_when_condition_is_truthy():
    assert outputs("select(. > 1)", 2) == [2]


def test_select_yields_nothing_when_condition_is_falsy():
    assert outputs("select(. > 1)", 0) == []


def test_select_repeats_input_once_per_truthy_condition_output():
    assert outputs("select(true, false, true)", 4) == [4, 4]


def test_select_treats_null_as_falsy():
    assert outputs("select(null)", 4) == []


def test_select_condition_with_no_outputs_yields_nothing():
    assert outputs("select(empty)", 4) == []


def test_select_filters_array_elements():
    assert outputs("[.[] | select(. >= 2)]", [1, 5, 3, 0, 7]) == [[5, 3, 7]]


def test_select_condition_receives_the_input():
    assert outputs("select(.a == 1)", {"a": 1}) == [{"a": 1}]


def test_select_with_no_arguments_is_not_defined():
    with pytest.raises(CompileError):
        compile_program("select")


def test_select_with_two_arguments_is_not_defined():
    with pytest.raises(CompileError):
        compile_program("select(1; 2)")


def test_error_in_select_condition_propagates():
    with pytest.raises(JqError):
        outputs("select(1 / 0)", 1)


# --------------------------------------------------------------------------------------------
# Alternative operator //
# --------------------------------------------------------------------------------------------


def test_alternative_yields_truthy_left_value():
    assert outputs("1 // 2") == [1]


def test_alternative_falls_back_when_left_is_null_or_false():
    assert outputs("null // 2") == [2]
    assert outputs("false // 2") == [2]


def test_alternative_keeps_every_truthy_left_output_in_order():
    assert outputs("[(false, null, 1, 2) // 42]") == [[1, 2]]


def test_alternative_falls_back_to_every_right_output_including_falsy():
    assert outputs("[(false, null) // (7, false)]") == [[7, False]]


def test_alternative_with_empty_left_uses_right():
    assert outputs("[empty // 42]") == [[42]]


def test_alternative_evaluates_each_left_output_separately():
    assert outputs("[(false, null, 1) | . // 42]") == [[42, 42, 1]]


def test_alternative_does_not_evaluate_right_when_left_is_truthy():
    # The right side would raise if it ran; a truthy left value must prevent that.
    assert outputs("1 // (1 / 0)") == [1]


def test_alternative_left_error_is_not_suppressed_by_fallback():
    # Had the error been swallowed, the fallback 42 would be produced; it must raise instead.
    with pytest.raises(JqError):
        outputs("(1 / 0) // 42")


def test_alternative_left_error_raises_as_run_time_error():
    with pytest.raises(JqError):
        outputs("(1 / 0) // 42")


def test_alternative_left_error_after_truthy_output_keeps_earlier_output():
    seen: list = []
    program = compile_program("(1, (1 / 0)) // 42")
    with pytest.raises(JqError):
        for value in program.run(None):
            seen.append(value)
    assert seen == [1]


def test_alternative_right_error_propagates_when_used():
    with pytest.raises(JqError):
        outputs("null // (1 / 0)")


def test_alternative_is_right_associative():
    assert outputs("null // false // 3") == [3]
    assert outputs("null // (false // 0)") == [0]


def test_alternative_binds_looser_than_addition():
    assert outputs("null // 1 + 2") == [3]


def test_alternative_is_lazy_on_left_stream():
    # The first truthy value stops nothing by itself, but the generator must yield it before
    # the later, erroring output is produced.
    iterator = compile_program("(1, (1 / 0)) // 42").run(None)
    assert next(iterator) == 1
    with pytest.raises(JqError):
        next(iterator)


# --------------------------------------------------------------------------------------------
# Keyword-keyed objects in the same story
# --------------------------------------------------------------------------------------------


def test_keyword_key_if_is_an_ordinary_object_key():
    assert outputs("{if: 0}") == [{"if": 0}]
