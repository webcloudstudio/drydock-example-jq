"""FLOW-004: ``label``/``break`` and the generator-limiting builtins.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises. The executable is exercised once through a subprocess for the exit status.
"""

from __future__ import annotations

import json
import subprocess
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
# label and break
# --------------------------------------------------------------------------------------------


def test_label_without_break_passes_its_outputs_through():
    assert outputs("[label $out | 1, 2]") == [[1, 2]]


def test_break_ends_the_label_with_no_further_output():
    assert outputs("[label $out | 1, break $out, 2]") == [[1]]


def test_break_unwinds_only_to_its_own_label():
    assert outputs("[label $a | (label $b | 1, break $b, 2), 3]") == [[1, 3]]


def test_break_to_an_outer_label_ends_the_inner_one_as_well():
    assert outputs("[(label $a | (label $b | 1, break $a, 2), 3), 4]") == [[1, 4]]


def test_inner_label_of_the_same_name_shadows_the_outer_one():
    assert outputs("[label $a | 1, (label $a | 2, break $a), 3]") == [[1, 2, 3]]


def test_break_inside_a_recursive_function_is_not_confused_between_activations():
    program = "def f($n): label $out | if $n == 0 then break $out else (f($n - 1), $n) end; [f(3)]"
    assert outputs(program) == [[1, 2, 3]]


def test_break_from_a_closure_argument_unwinds_to_the_caller_label():
    program = "def g(x): label $l | x, 2; [label $out | g(1, break $out), 3]"
    assert outputs(program) == [[1]]


def test_break_is_not_caught_by_try_or_the_suffix():
    assert outputs("[label $out | try (1, break $out) catch 2, 3]") == [[1]]
    assert outputs("[label $out | (1, break $out)?, 3]") == [[1]]


def test_break_to_a_label_that_is_not_in_scope_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("break $nowhere")


def test_break_after_the_label_has_ended_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("(label $out | 1), break $out")


# --------------------------------------------------------------------------------------------
# limit, skip and count arguments
# --------------------------------------------------------------------------------------------


def test_limit_zero_yields_nothing():
    assert outputs("[limit(0; 1, 2)]") == [[]]


def test_limit_yields_its_first_n_outputs():
    assert outputs("[limit(2; 1, 2, 3)]") == [[1, 2]]


def test_limit_stops_an_infinite_generator():
    assert outputs("[limit(3; def f: ., (. + 1 | f); f)]", 0) == [[0, 1, 2]]


def test_limit_does_not_pull_past_its_last_output():
    assert outputs('[limit(2; 1, 2, error("x"))]') == [[1, 2]]


def test_limit_with_several_counts_runs_once_per_count():
    assert outputs("[limit(1,2; 1,2,3)]") == [[1, 1, 2]]


def test_negative_limit_raises_the_source_message():
    assert error_value("limit(-1; 1)") == "limit doesn't support negative count"


def test_skip_drops_the_first_n_outputs():
    assert outputs("[skip(1; 1, 2, 3)]") == [[2, 3]]


def test_skip_zero_passes_every_output_through():
    assert outputs("[skip(0; 1, 2)]") == [[1, 2]]


def test_negative_skip_raises_the_source_message():
    assert error_value("skip(-1; 1)") == "skip doesn't support negative count"


# --------------------------------------------------------------------------------------------
# first, last, nth, isempty
# --------------------------------------------------------------------------------------------


def test_first_of_a_generator_stops_at_its_first_output():
    assert outputs('[first(1, error("x"))]') == [[1]]


def test_first_of_an_infinite_generator_terminates():
    assert outputs("[first(def f: ., (. + 1 | f); 0)]") == [[0]]


def test_first_of_an_empty_generator_yields_nothing():
    assert outputs("[first(empty)]") == [[]]


def test_first_without_argument_is_element_zero():
    assert outputs("[first]", [4, 5, 6]) == [[4]]


def test_last_yields_the_final_output():
    assert outputs("[last(1, 2, 3)]") == [[3]]


def test_last_of_an_empty_generator_yields_nothing():
    assert outputs("[last(empty)]") == [[]]


def test_last_without_argument_is_the_last_element():
    assert outputs("[last]", [4, 5, 6]) == [[6]]


def test_nth_yields_the_output_at_the_index_from_zero():
    assert outputs("[nth(1; 1, 2, 3)]") == [[2]]


def test_nth_past_the_end_yields_nothing():
    assert outputs("[nth(5; empty)]") == [[]]


def test_nth_without_generator_indexes_the_input():
    assert outputs("[nth(1)]", [4, 5, 6]) == [[5]]


def test_negative_nth_raises_the_source_message():
    assert error_value("nth(-1; 1)") == "nth doesn't support negative indices"


def test_isempty_is_true_for_no_output_and_false_otherwise():
    assert outputs("[isempty(empty), isempty(1)]") == [[True, False]]


def test_isempty_stops_at_the_first_output():
    assert outputs('isempty(1, error("x"))') == [False]


# --------------------------------------------------------------------------------------------
# any and all
# --------------------------------------------------------------------------------------------


def test_any_stops_at_the_first_truthy_result():
    assert outputs('[any(true, error("x"); .)]') == [[True]]


def test_all_stops_at_the_first_falsy_result():
    assert outputs('[all(false, error("x"); .)]') == [[False]]


def test_any_and_all_over_the_input_elements():
    assert outputs("[any, all]", [False, True]) == [[True, False]]


def test_any_and_all_over_an_empty_input_are_false_and_true():
    assert outputs("[any, all]", []) == [[False, True]]


def test_any_and_all_with_a_condition_over_the_input_elements():
    assert outputs("[any(. > 1), all(. > 1)]", [1, 2]) == [[True, False]]


# --------------------------------------------------------------------------------------------
# Exit status
# --------------------------------------------------------------------------------------------


def test_limit_program_exits_zero_with_its_values_on_the_executable():
    result = subprocess.run(
        [str(JQ), "-c", "[limit(2; 1, 2, 3)]"],
        input="null",
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0
    assert [json.loads(line) for line in result.stdout.splitlines()] == [[1, 2]]


def test_negative_limit_on_the_executable_exits_five():
    result = subprocess.run(
        [str(JQ), "-c", "limit(-1; 1)"],
        input="null",
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 5
