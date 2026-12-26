"""PATH-003: plain, update and compound assignment operators.

Each test runs a program in-process and reads back the outputs it yields or the ``JqError`` it
raises. Values are compared as parsed JSON structures, never as text.
"""

from __future__ import annotations

import copy

import pytest

from jqlang.errors import CompileError, JqError
from jqlang.evaluator import compile_program


def outputs(program: str, value=None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value=None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


# --------------------------------------------------------------------------------------------
# Plain assignment: =
# --------------------------------------------------------------------------------------------


def test_plain_assignment_sets_a_field():
    assert outputs('.a = 1', {}) == [{"a": 1}]


def test_plain_assignment_replaces_an_existing_field():
    assert outputs('.message = "goodbye"', {"message": "hello"}) == [{"message": "goodbye"}]


def test_plain_assignment_takes_its_value_from_the_original_input():
    assert outputs(".foo = .bar", {"bar": 42}) == [{"foo": 42, "bar": 42}]


def test_plain_assignment_yields_one_result_per_right_hand_output():
    assert outputs(".a = (1, 2)", {}) == [{"a": 1}, {"a": 2}]


def test_plain_assignment_with_no_right_hand_output_yields_nothing():
    assert outputs(".a = empty", {"a": 1}) == []


def test_plain_assignment_sets_every_left_hand_path_to_each_output():
    assert outputs("(.a, .b) = range(3)") == [{"a": n, "b": n} for n in range(3)]


def test_plain_assignment_to_every_array_element():
    assert outputs(".[] = 1", [1, 2]) == [[1, 1]]


def test_plain_assignment_leaves_the_original_value_intact():
    original = {"a": {"b": 1}}
    snapshot = copy.deepcopy(original)
    assert outputs("(.a.b = 3), .", original) == [{"a": {"b": 3}}, snapshot]
    assert original == snapshot


def test_plain_assignment_to_a_nested_array_index_pads_with_null():
    assert outputs(".[2][3] = 1", []) == [[None, None, [None, None, None, 1]]]


def test_plain_assignment_to_a_negative_index_counts_from_the_end():
    assert outputs(".[-1] = 5", [0, 1, 2]) == [[0, 1, 5]]


def test_plain_assignment_to_a_slice_replaces_the_range():
    assert outputs(".[2:4] = [\"x\"]", [0, 1, 2, 3, 4, 5]) == [[0, 1, "x", 4, 5]]


def test_plain_assignment_through_a_function_parameter():
    assert outputs("def x: .[1,2]; x=10", [0, 1, 2, 3]) == [[0, 10, 10, 3]]


# --------------------------------------------------------------------------------------------
# Update assignment: |=
# --------------------------------------------------------------------------------------------


def test_update_applies_the_function_to_the_field():
    assert outputs(".foo |= .+1", {"foo": 42}) == [{"foo": 43}]


def test_update_uses_only_the_first_output_of_the_function():
    assert outputs(".a |= (. + 1, . + 100)", {"a": 1}) == [{"a": 2}]


def test_update_does_not_pull_past_the_first_output_of_the_function():
    # The second output would raise; the first output alone must be enough.
    assert outputs(".a |= (1, error(\"never\"))", {"a": 0}) == [{"a": 1}]


def test_update_with_no_output_deletes_the_path():
    assert outputs(".a |= empty", {"a": 1, "b": 2}) == [{"b": 2}]


def test_update_deletes_every_empty_array_element_together():
    assert outputs("(.[] | select(. >= 2)) |= empty", [1, 2, 3]) == [[1]]


def test_update_deletes_several_elements_against_the_original_indexes():
    assert outputs(".[] |= select(. % 2 == 0)", [1, 2, 3, 4, 6]) == [[2, 4, 6]]


def test_update_with_empty_on_an_explicit_index_list():
    assert outputs(".foo[1,4,2,3] |= empty", {"foo": [0, 1, 2, 3, 4, 5]}) == [
        {"foo": [0, 5]}
    ]


def test_update_applies_to_every_element_in_order():
    assert outputs(".[] |= . + 1", [1, 2, 3]) == [[2, 3, 4]]


def test_update_at_a_path_into_a_new_nested_structure():
    assert outputs(".[0].a |= {\"old\": ., \"new\": (. + 1)}", [{"a": 1, "b": 2}]) == [
        [{"a": {"old": 1, "new": 2}, "b": 2}]
    ]


def test_update_on_an_object_with_a_null_key_value_keeps_the_null():
    assert outputs(".a |= .", {"a": None}) == [{"a": None}]


def test_update_of_an_empty_path_set_returns_the_input():
    assert outputs(".[] |= .+1", []) == [[]]


def test_update_leaves_the_original_value_intact():
    original = [1, 2, 3]
    snapshot = copy.deepcopy(original)
    assert outputs(".[] |= . * 10", original) == [[10, 20, 30]]
    assert original == snapshot


def test_update_with_a_null_output_sets_null_rather_than_deleting():
    assert outputs(".a |= null", {"a": 1}) == [{"a": None}]


def test_update_error_propagates_and_can_be_caught():
    assert outputs("try (.a |= error(\"boom\")) catch .", {"a": 1}) == ["boom"]


def test_update_error_propagates_without_a_catch():
    assert error_value(".a |= error(\"boom\")", {"a": 1}) == "boom"


def test_update_with_a_function_parameter_closes_over_the_caller():
    assert outputs("def inc(x): x |= .+1; inc(.[].a)", [{"a": 1}, {"a": 2}]) == [
        [{"a": 2}, {"a": 3}]
    ]


def test_update_on_a_recursive_descent_selection():
    assert outputs(
        "(.. | select(type == \"object\" and has(\"b\") and (.b | type) == \"array\") | .b) |= .[0]",
        {"b": [1, 2], "c": {"b": [3, 4]}},
    ) == [{"b": 1, "c": {"b": 3}}]


# --------------------------------------------------------------------------------------------
# Compound assignment: op= for + - * / %
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "program, expected",
    [
        (".[] += 2", [3, 5, 7]),
        (".[] -= 2", [-1, 1, 3]),
        (".[] *= 2", [2, 6, 10]),
        (".[] /= 2", [0.5, 1.5, 2.5]),
        (".[] %= 2", [1, 1, 1]),
    ],
)
def test_compound_operator_applies_to_each_element(program, expected):
    assert outputs(program, [1, 3, 5]) == [expected]


def test_compound_operator_yields_one_result_per_right_hand_output():
    assert outputs(".[] += 2, .[] *= 2", [1, 3, 5]) == [[3, 5, 7], [2, 6, 10]]


def test_compound_operator_takes_its_operand_from_the_original_input():
    assert outputs(".foo += .foo", {"foo": 2}) == [{"foo": 4}]


def test_compound_operator_runs_once_per_right_hand_output():
    assert outputs(".a += (1, 10)", {"a": 0}) == [{"a": 1}, {"a": 10}]


def test_compound_operator_with_no_right_hand_output_yields_nothing():
    assert outputs(".a += empty", {"a": 0}) == []


def test_compound_operator_arithmetic_error_propagates_and_can_be_caught():
    assert outputs("try (.a /= 0) catch .", {"a": 1}) == [
        "number (1) and number (0) cannot be divided because the divisor is zero"
    ]


def test_compound_operator_on_a_missing_field_uses_null():
    assert outputs(".a += 1", {}) == [{"a": 1}]


def test_compound_operator_with_a_string_operand():
    assert outputs(".a += \"x\"", {"a": "y"}) == [{"a": "yx"}]


# --------------------------------------------------------------------------------------------
# Alternative assignment: //=
# --------------------------------------------------------------------------------------------


def test_alternative_assignment_replaces_null():
    assert outputs(".a //= 5", {"a": None}) == [{"a": 5}]


def test_alternative_assignment_replaces_false():
    assert outputs(".a //= 5", {"a": False}) == [{"a": 5}]


def test_alternative_assignment_keeps_a_truthy_value():
    assert outputs(".a //= 5", {"a": 1}) == [{"a": 1}]


def test_alternative_assignment_over_every_element():
    assert outputs(".[] //= .[0]", [1, None, False]) == [[1, 1, 1]]


def test_alternative_assignment_keeps_falsy_right_hand_output_when_applied():
    assert outputs(".a //= (false, 2)", {"a": None}) == [{"a": False}, {"a": 2}]


# --------------------------------------------------------------------------------------------
# Negative paths
# --------------------------------------------------------------------------------------------


def test_assignment_to_a_non_path_raises_a_run_time_error():
    assert error_value("1 = 2", None) == "Invalid path expression with result 1"


def test_update_of_a_non_path_left_side_raises_a_run_time_error():
    assert error_value("(1 | .) |= 2", None) == "Invalid path expression with result 1"


def test_assignment_to_a_negative_index_out_of_bounds_raises():
    assert error_value(".foo[-1] = 0", None) == "Out of bounds negative array index"


def test_assignment_to_a_too_large_index_raises():
    assert error_value(".[999999999] = 0", None) == "Array index too large"


def test_assignment_error_inside_try_is_caught():
    assert outputs("try (.[999999999] = 0) catch .", None) == ["Array index too large"]


def test_assignment_with_an_unknown_function_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program(".a = nosuchfunction")


def test_assignment_precedence_is_non_associative():
    with pytest.raises(CompileError):
        compile_program(".a = .b = 1")


def test_assignment_inside_a_path_expression_is_invalid():
    assert error_value("path(.a = 1)", {}) == "Invalid path expression with result {\"a\":1}"
