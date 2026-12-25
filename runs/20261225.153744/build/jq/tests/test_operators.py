"""Operator evaluation (jqi.interp): arithmetic and comparison loop order, and/or, negation, not, //.

Each test compiles and runs a program, reads the outputs back as parsed JSON, and compares them with
the expected values. Failure is observed through the declared signals: CompileError for a rejected
program, JqError (with its value) for a runtime failure, and the path-mode pairs of ``paths``.
The declared acceptance behaviour of FEATURE-Operators.md is mirrored first.
"""

import json

import pytest

from jqi.interp import CompileError, JqError, compile_program
from jqi.jsonio import dumps, parse_stream


def doc(value):
    return next(iter(parse_stream(json.dumps(value))))


def run(program, value):
    """Outputs of ``program`` on ``value`` as parsed JSON."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(doc(value))]


def paths_of(program, value):
    """Path-mode outputs as parsed JSON; a non-path output is None."""
    return [
        None if path is None else json.loads(dumps(path))
        for path, _ in compile_program(program).paths(doc(value))
    ]


def run_error(program, value):
    """The value of the first JqError the program raises on ``value``."""
    with pytest.raises(JqError) as caught:
        list(compile_program(program).run(doc(value)))
    return caught.value.value


# ----- declared acceptance behaviour (mirrors the Programmatic Acceptance in FEATURE-Operators.md)


def test_declared_arithmetic_takes_the_right_operand_as_the_outer_loop():
    doc_value = {"a": [1, 2], "b": [10, 20]}
    assert run(".a[] + .b[]", doc_value) == [x + y for y in doc_value["b"] for x in doc_value["a"]]


def test_declared_boolean_operators_take_the_left_operand_as_the_outer_loop():
    flags = {"a": [True, False], "b": [True, False]}
    expected = []
    for left in flags["a"]:
        expected.extend([right for right in flags["b"]] if left else [False])
    assert run(".a[] and .b[]", flags) == expected


def test_declared_alternative_falls_back_only_when_nothing_truthy_was_produced():
    assert run("(false, null, 1) // 42", None) == [1]
    assert run("empty // 42", None) == [42]
    assert run(".[] // 42", [False, None]) == [42]
    assert run(".[] | not", [True, None, 0]) == [False, True, False]


def test_declared_type_errors_zero_divisors_and_oversized_repetition_exit_at_run_time():
    for program, value in (
        ("1 / .", 0),
        ("1 % .", 0),
        (". + 1", "text"),
        ("-.", "text"),
        (". * 1000000000", "abc"),
    ):
        assert isinstance(run_error(program, value), str)


# ----- arithmetic and comparison -------------------------------------------------------------------


def test_arithmetic_outputs_are_in_right_outer_order():
    assert run("(1,2)+(10,20)", None) == [11, 12, 21, 22]


def test_subtraction_and_multiplication_use_the_same_loop_order():
    assert run("(10,20) - (1,2)", None) == [9, 19, 8, 18]
    assert run("(2,3) * (10,20)", None) == [20, 30, 40, 60]


@pytest.mark.parametrize("program, expected", [
    ("1 == 1.0", True),
    ("1 != 2", True),
    ("\"a\" < \"b\"", True),
    ("null < false", True),
    ("[1,2] >= [1,2]", True),
    ("{\"a\":1} < {\"a\":2}", True),
    ("true == 1", False),
])
def test_comparison_operators_return_booleans(program, expected):
    assert run(program, None) == [expected]


def test_comparison_loop_order_is_right_outer():
    assert run("(1,2) < (0,3)", None) == [False, False, True, True]


def test_remainder_and_division_use_the_declared_arithmetic():
    assert run("25 % 7, 49732 % 472, 1 / 1e-17 > 0", None) == [4, 172, True]


def test_operators_see_the_same_input_on_both_sides():
    assert run(".a + .b", {"a": 2, "b": 3}) == [5]


def test_numeric_addition_of_a_null_field_is_the_other_operand():
    assert run(".a + 1", {}) == [1]


def test_negation_of_a_number_and_of_a_stream():
    assert run("-(1, 2)", None) == [-1, -2]
    assert run("-.", 4) == [-4]


def test_negation_in_path_mode_is_not_a_path():
    assert paths_of("-.", 4) == [None]


def test_binary_operator_in_path_mode_is_not_a_path():
    assert paths_of(".a + 1", {"a": 1}) == [None]


def test_string_array_and_object_operators_at_program_level():
    assert run('"ab" * 2, [1,2,3] - [2], {"a":{"b":1}} * {"a":{"c":2}}', None) == [
        "abab",
        [1, 3],
        {"a": {"b": 1, "c": 2}},
    ]


def test_string_split_at_program_level():
    assert run('"a,b" / ","', None) == [["a", "b"]]


def test_runtime_error_is_raised_when_reached():
    stream = iter(compile_program("1, (1 / 0)").run(doc(None)))
    assert json.loads(dumps(next(stream))) == 1
    with pytest.raises(JqError):
        next(stream)


def test_addition_of_mixed_types_raises_at_run_time_with_jq_message():
    assert run_error(". + 1", "x") == 'string ("x") and number (1) cannot be added'


def test_negation_of_non_number_message():
    assert run_error("-.", [1]) == "array ([1]) cannot be negated"


# ----- and / or ------------------------------------------------------------------------------------


@pytest.mark.parametrize("program, expected", [
    ("true and true", [True]),
    ("true and null", [False]),
    ("false or null", [False]),
    ("null or 0", [True]),
    ("1 and \"\"", [True]),
])
def test_and_or_results_are_booleans(program, expected):
    assert run(program, None) == expected


# Raising is done with a zero division: the builtin ``error`` belongs to a later story.
ZERO_DIVISOR = "number (1) and number (0) cannot be divided because the divisor is zero"


def test_and_short_circuits_the_right_operand_when_left_is_false():
    assert run("false and (1 / 0)", None) == [False]


def test_or_short_circuits_the_right_operand_when_left_is_true():
    assert run("true or (1 / 0)", None) == [True]


def test_and_evaluates_the_right_operand_when_left_is_true():
    assert run_error("true and (1 / 0)", None) == ZERO_DIVISOR


def test_or_evaluates_the_right_operand_when_left_is_false():
    assert run_error("false or (1 / 0)", None) == ZERO_DIVISOR


def test_and_or_left_outer_loop_with_short_circuit():
    assert run("(true, false) and (true, false)", None) == [True, False, False]
    assert run("(false, true) or (true, false)", None) == [True, False, True]


def test_and_or_in_path_mode_are_not_paths():
    assert paths_of("true and .a", {"a": 1}) == [None]
    assert paths_of("false or .a", {"a": 1}) == [None]


# ----- not -----------------------------------------------------------------------------------------


@pytest.mark.parametrize("value, expected", [
    (None, True), (False, True), (True, False), (0, False), ("", False), ([], False),
])
def test_not_negates_truth(value, expected):
    assert run("not", value) == [expected]


def test_not_is_a_zero_arity_builtin_and_takes_no_arguments():
    with pytest.raises(CompileError):
        compile_program("not(1)")


def test_not_streams_over_its_input_stream():
    assert run(".[] | not", [True, None, 0]) == [False, True, False]


# ----- alternative ---------------------------------------------------------------------------------


def test_alternative_streams_every_truthy_output_before_the_right_side():
    assert run("(1, false, 2, null, 3) // 42", None) == [1, 2, 3]


def test_alternative_right_side_runs_only_without_truthy_output():
    assert run("(false, null) // (7, 8)", None) == [7, 8]


def test_alternative_streams_left_output_lazily():
    stream = iter(compile_program("1, ((1 / 0) // 9)").run(doc(None)))
    assert json.loads(dumps(next(stream))) == 1
    with pytest.raises(JqError):
        next(stream)


def test_alternative_propagates_errors_from_the_left_side():
    assert run_error("(1 / 0) // 1", None) == ZERO_DIVISOR


def test_alternative_right_side_is_not_evaluated_when_left_is_truthy():
    assert run("1 // (1 / 0)", None) == [1]


def test_alternative_in_path_mode_keeps_the_paths_of_the_side_that_supplied_outputs():
    assert paths_of(".a // .b", {"a": 1, "b": 2}) == [["a"]]
    assert paths_of(".a // .b", {"a": None, "b": 2}) == [["b"]]
    assert paths_of(".a // .b", {"a": None}) == [["b"]]


def test_alternative_in_path_mode_with_no_path_outputs_is_none():
    assert paths_of("(1 // 2)", None) == [None]


def test_alternative_of_empty_and_empty_is_empty():
    assert run("empty // empty", None) == []
