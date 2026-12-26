"""FLOW-005: range, while, until, repeat and recurse.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises.
"""

from __future__ import annotations

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


# --------------------------------------------------------------------------------------------
# range
# --------------------------------------------------------------------------------------------


def test_range_one_argument_counts_from_zero_excluding_the_bound():
    assert outputs("[range(3)]") == [[0, 1, 2]]


def test_range_with_zero_bound_is_empty():
    assert outputs("[range(0)]") == [[]]


def test_range_two_arguments_counts_by_one():
    assert outputs("[range(3; 6)]") == [[3, 4, 5]]


def test_range_three_arguments_steps_by_the_third():
    assert outputs("[range(0; 10; 3)]") == [[0, 3, 6, 9]]


def test_range_with_negative_step_counts_down():
    assert outputs("[range(0; -5; -1)]") == [[0, -1, -2, -3, -4]]


def test_range_with_zero_step_is_empty():
    assert outputs("[range(0; 10; 0)]") == [[]]


def test_range_wrong_direction_step_is_empty():
    assert outputs("[range(0; 10; -1)]") == [[]]


def test_range_multi_output_arguments_vary_first_argument_slowest():
    assert outputs("[range(0,1; 3,4)]") == [[0, 1, 2, 0, 1, 2, 3, 1, 2, 1, 2, 3]]


def test_range_three_arguments_nest_init_outermost():
    assert outputs("[range(0,1; 4,5; 1,2)]") == [
        [0, 1, 2, 3, 0, 2, 0, 1, 2, 3, 4, 0, 2, 4, 1, 2, 3, 1, 3, 1, 2, 3, 4, 1, 3]
    ]


def test_range_non_numeric_bound_is_a_runtime_error():
    assert error_value('range("a")') == "Range bounds must be numeric"


def test_range_one_argument_repeats_per_output_of_the_bound():
    assert outputs("[range(2,3)]") == [[0, 1, 0, 1, 2]]


# --------------------------------------------------------------------------------------------
# while and until
# --------------------------------------------------------------------------------------------


def test_while_emits_each_value_that_satisfies_the_condition():
    assert outputs("[while(.<100; .*2)]", 1) == [[1, 2, 4, 8, 16, 32, 64]]


def test_while_with_branching_update_is_depth_first():
    assert outputs("[while(. < 3; . + 1, . + 2)]", 0) == [[0, 1, 2, 2]]


def test_while_with_false_condition_is_empty():
    assert outputs("[while(false; .)]", 1) == [[]]


def test_until_returns_first_value_that_satisfies_the_condition():
    assert outputs("[.,1] | until(.[0] < 1; [.[0] - 1, .[1] * .[0]]) | .[1]", 4) == [24]


def test_until_returns_input_when_condition_already_holds():
    assert outputs("until(. > 0; . + 1)", 5) == [5]


# --------------------------------------------------------------------------------------------
# repeat
# --------------------------------------------------------------------------------------------


def test_repeat_yields_each_output_of_its_argument_then_repeats():
    assert outputs("[limit(3; repeat(. * 2))]", 1) == [[2, 2, 2]]


def test_repeat_stops_at_an_error_caught_outside():
    assert outputs("[repeat(. * 2, error)?]", 1) == [[2]]


# --------------------------------------------------------------------------------------------
# recurse
# --------------------------------------------------------------------------------------------


def test_recurse_zero_arguments_walks_containers_in_pre_order():
    tree = {"a": 0, "b": [1]}
    assert outputs("[recurse]", tree) == [[tree, 0, [1], 1]]


def test_recurse_zero_arguments_on_a_scalar_yields_the_scalar():
    assert outputs("[recurse]", 4) == [[4]]


def test_recurse_one_argument_follows_each_output():
    assert outputs("[recurse(if . < 3 then . + 1 else empty end)]", 0) == [[0, 1, 2, 3]]


def test_recurse_two_arguments_stops_below_failing_values():
    assert outputs("[recurse(. * .; . < 20)]", 2) == [[2, 4, 16]]


def test_recurse_two_arguments_explores_a_child_once_per_truthy_condition():
    assert outputs("[recurse(.[]?; true, true)]", [1]) == [[[1], 1, 1]]


def test_recurse_error_propagates_from_the_step():
    assert error_value("recurse(error(\"stop\"))", 1) == "stop"


# --------------------------------------------------------------------------------------------
# Long single-output chains do not grow the Python stack
# --------------------------------------------------------------------------------------------


def test_long_until_chain_completes():
    assert outputs("until(. >= 20000; . + 1)", 0) == [20000]


def test_long_while_chain_counts_every_step():
    assert outputs("reduce while(. < 20000; . + 1) as $x (0; . + 1)", 0) == [20000]


def test_long_recurse_chain_counts_every_step():
    program = "reduce recurse(if . < 20000 then . + 1 else empty end) as $x (0; . + 1)"
    assert outputs(program, 0) == [20001]


def test_long_repeat_chain_under_limit_completes():
    assert outputs("last(limit(20000; repeat(.)))", 7) == [7]


# --------------------------------------------------------------------------------------------
# nan
# --------------------------------------------------------------------------------------------


def test_nan_is_a_number_that_orders_before_every_number():
    values = outputs("[nan < 0, nan > 0]")
    assert values == [[True, False]]
