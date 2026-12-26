"""FLOW-003: ``reduce`` and ``foreach`` over generator sources and destructuring patterns.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` or ``CompileError`` it raises.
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
# reduce
# --------------------------------------------------------------------------------------------


def test_reduce_sums_the_source_and_emits_the_state_once():
    assert outputs("reduce .[] as $x (0; . + $x)", [1, 2, 3]) == [6]


def test_reduce_over_an_empty_source_emits_the_init_value():
    assert outputs("reduce empty as $x (7; . + 1)") == [7]


def test_reduce_over_an_empty_array_emits_the_init_value():
    assert outputs("reduce .[] as $x (5; . + $x)", []) == [5]


def test_reduce_with_one_source_item_applies_update_once():
    assert outputs("reduce .[] as $x (1; . * $x)", [4]) == [4]


def test_reduce_keeps_the_last_update_output():
    assert outputs("reduce .[] as $x (0; . + $x, . + $x * 10)", [1, 2]) == [30]


def test_reduce_state_is_null_when_update_produces_nothing():
    assert outputs("reduce .[] as $x (0; empty)", [1]) == [None]


def test_reduce_each_init_output_folds_independently_in_order():
    assert outputs("reduce .[] as $x (0, 10; . + $x)", [1, 2]) == [3, 13]


def test_reduce_source_is_evaluated_against_the_original_input():
    assert outputs("reduce .[] as $x (0; . + $x)", [1, 2]) == [3]


def test_reduce_init_and_source_cannot_see_pattern_variables():
    with pytest.raises(CompileError):
        compile_program("reduce ($x) as $x (0; . + $x)")
    with pytest.raises(CompileError):
        compile_program("reduce .[] as $x ($x; . + $x)")


def test_reduce_update_sees_the_pattern_variables():
    assert outputs("reduce .[] as $x (0; . + $x)", [2, 5]) == [7]


def test_reduce_result_can_be_bound_by_a_following_as():
    assert outputs("reduce .[] as $x (0; . + $x) as $total | [$total, $total]", [1, 2]) == [
        [3, 3]
    ]


def test_reduce_over_a_generator_source():
    assert outputs("reduce (1, 2, 3) as $x (0; . + $x)") == [6]


def test_reduce_array_destructuring_pattern():
    assert outputs("reduce .[] as [$i, $j] (0; . + $i * $j)", [[1, 2], [3, 4]]) == [14]


def test_reduce_object_destructuring_pattern():
    assert outputs("reduce .[] as {a: $v} (0; . + $v)", [{"a": 1}, {"a": 2}]) == [3]


def test_reduce_object_shorthand_pattern():
    assert outputs("reduce .[] as {$a} (0; . + $a)", [{"a": 1}, {"a": 2}]) == [3]


def test_reduce_missing_field_destructures_as_null_which_adds_as_identity():
    assert outputs("reduce .[] as {a: $v} (0; . + $v)", [{"b": 1}]) == [0]


def test_reduce_error_in_update_propagates_and_emits_nothing():
    assert error_value('reduce (1, "a") as $x (0; . + $x)') == (
        "number (1) and string (\"a\") cannot be added"
    )


def test_reduce_long_source_folds_without_recursing_per_item():
    items = list(range(50000))
    result = outputs("reduce .[] as $x (0; . + $x)", items)
    assert result == [sum(items)]


# --------------------------------------------------------------------------------------------
# foreach
# --------------------------------------------------------------------------------------------


def test_foreach_emits_the_state_after_each_item():
    assert outputs("[foreach .[] as $x (0; . + $x)]", [1, 2, 3]) == [[1, 3, 6]]


def test_foreach_over_an_empty_source_emits_nothing():
    assert outputs("[foreach empty as $x (0; . + 1)]") == [[]]


def test_foreach_emits_for_every_update_output_in_order():
    assert outputs("[foreach .[] as $x (0; . + $x, . + 100)]", [1, 2]) == [[1, 100, 102, 200]]


def test_foreach_update_input_is_the_state_before_the_item():
    # Both update outputs start from the state 0 before the item, not from the first output.
    assert outputs("[foreach .[] as $x (0; . + $x, . + 100)]", [1]) == [[1, 100]]


def test_foreach_extract_runs_for_each_update_output():
    assert outputs("[foreach .[] as $x (0; . + $x; -.)]", [1, 2]) == [[-1, -3]]


def test_foreach_extract_sees_the_item_variables():
    assert outputs("[foreach .[] as $x (0; . + $x; [., $x])]", [1, 2]) == [
        [[1, 1], [3, 2]]
    ]


def test_foreach_extract_can_emit_several_values():
    assert outputs("[foreach .[] as $x (0; . + $x; ., -.)]", [1]) == [[1, -1]]


def test_foreach_init_outputs_fold_separately():
    assert outputs("[foreach .[] as $x (0, 100; . + $x)]", [1]) == [[1, 101]]


def test_foreach_array_destructuring_pattern():
    assert outputs("[foreach .[] as [$i, $j] (0; . + $i - $j)]", [[1, 2], [3, 4]]) == [
        [-1, -2]
    ]


def test_foreach_object_destructuring_pattern():
    assert outputs("[foreach .[] as {a: $v} (0; . + $v)]", [{"a": 1}, {"a": 2}]) == [[1, 3]]


def test_foreach_extract_sees_the_pattern_variables_of_its_item():
    assert outputs("[foreach .[] as [$a, $b] (0; . + $a; $b)]", [[1, 2], [3, 4]]) == [[2, 4]]


def test_foreach_error_after_outputs_keeps_the_outputs_before_it():
    stream = compile_program('foreach .[] as $x (0; . + $x)').run([1, "a"])
    assert next(stream) == 1
    with pytest.raises(JqError):
        next(stream)


def test_foreach_extract_output_order_follows_the_source():
    assert outputs("foreach (1, 2) as $x (0; . + $x)") == [1, 3]


def test_foreach_long_source_folds_to_completion():
    items = list(range(50000))
    assert outputs("reduce (foreach .[] as $x (0; . + 1)) as $n (0; $n)", items) == [len(items)]


# --------------------------------------------------------------------------------------------
# ?// alternatives in folds
# --------------------------------------------------------------------------------------------


def test_reduce_alternative_pattern_is_used_when_the_first_fails():
    # [1] matches the array pattern; 2 cannot be indexed, so the variable alternative takes it.
    assert outputs("reduce .[] as [$a] ?// $a (0; . + $a)", [[1], 2]) == [3]


def test_reduce_alternatives_bind_every_variable_with_null_for_the_unused_ones():
    assert outputs("reduce .[] as [$a] ?// $b (0; . + ($a // 0) + ($b // 0))", [[5], 7]) == [12]


def test_reduce_last_alternative_errors_propagate():
    # The item ["x"] matches [$a], but 0 + "x" raises, so the second alternative runs. It indexes
    # the array with "a", and that error is raised by the last alternative.
    assert error_value('reduce .[] as [$a] ?// {a: $a} (0; . + $a)', [["x"]]) == (
        'Cannot index array with string ("a")'
    )


def test_foreach_alternative_pattern_is_used_when_the_first_fails():
    assert outputs("[foreach .[] as [$a] ?// $a (0; . + $a)]", [[1], 2]) == [[1, 3]]


def test_foreach_alternative_variables_are_null_when_unbound():
    assert outputs("[foreach .[] as [$a] ?// $b (0; $a, $b)]", [[9], 4]) == [[9, None, None, 4]]


def test_alternative_destructuring_on_as_takes_the_second_pattern_when_the_first_fails():
    assert outputs(".[] as [$a] ?// $a | $a", [[1], 2]) == [1, 2]
