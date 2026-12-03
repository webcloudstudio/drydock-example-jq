import io

import pytest

from jq_interpreter.command import main
from jq_interpreter.errors import RuntimeError as JqRuntimeError
from jq_interpreter.evaluator import evaluate
from jq_interpreter.parser import parse


def test_literals_and_empty_are_generators():
    value = {"item": [1, 2]}
    assert list(evaluate(parse("true"), value)) == [True]
    assert list(evaluate(parse("null"), value)) == [None]
    assert list(evaluate(parse("1"), value)) == [1]
    assert list(evaluate(parse("empty"), value)) == []
    assert list(evaluate(parse("-1"), value)) == [-1]


def test_comma_evaluates_each_branch_against_original_input():
    value = {"item": [1, 2]}
    assert list(evaluate(parse("., ."), value)) == [value, value]
    assert list(evaluate(parse("1, 2"), value)) == [1, 2]


def test_pipe_runs_downstream_once_per_upstream_value():
    assert list(evaluate(parse("1, 2 | ."), 7)) == [1, 2]
    assert list(evaluate(parse("(1, 2) | empty"), 7)) == []


def test_array_constructor_collects_all_outputs_and_empty():
    assert list(evaluate(parse("[1, 2, empty]"), None)) == [[1, 2]]
    assert list(evaluate(parse("[empty]"), None)) == [[]]


def test_object_constructor_uses_shorthand_and_generator_combinations():
    value = {"a": "one", "b": "two"}
    assert list(evaluate(parse("{a, b: .a}"), value)) == [{"a": "one", "b": "one"}]
    assert list(evaluate(parse("{(.a, .b): 0}"), value)) == [
        {"one": 0}, {"two": 0}
    ]


def test_collection_lookup_iteration_and_missing_values():
    value = {"items": [10, 20], "name": "abc"}
    assert list(evaluate(parse(".items[1]"), value)) == [20]
    assert list(evaluate(parse(".items[-1]"), value)) == [20]
    assert list(evaluate(parse(".items[9]"), value)) == [None]
    assert list(evaluate(parse(".items[]"), value)) == [10, 20]
    assert list(evaluate(parse(".missing"), value)) == [None]


def test_collection_slices_support_omitted_and_negative_bounds():
    value = [0, 1, 2, 3]
    assert list(evaluate(parse(".[:2]"), value)) == [[0, 1]]
    assert list(evaluate(parse(".[-2:]"), value)) == [[2, 3]]
    assert list(evaluate(parse(".[1:3]"), value)) == [[1, 2]]
    assert list(evaluate(parse("\"abcd\"[1:3]"), None)) == ["bc"]


def test_generator_is_lazy_and_keeps_values_before_runtime_error():
    stream = iter(evaluate(parse("., error"), 7))
    assert next(stream) == 7
    with pytest.raises(JqRuntimeError):
        next(stream)


def test_command_emits_compact_values_and_returns_runtime_status():
    output = io.StringIO()
    errors = io.StringIO()
    assert main(["-c", "1, ."], io.StringIO("7\n"), output, errors) == 0
    assert output.getvalue().splitlines() == ["1", "7"]

    output = io.StringIO()
    assert main(["-c", "., error"], io.StringIO("7\n"), output, errors) == 5
    assert output.getvalue().splitlines() == ["7"]


def test_command_accepts_a_leading_input_bom():
    output = io.StringIO()
    assert main(["-c", "."], io.StringIO('\ufeff"byte order mark"\n'), output, io.StringIO()) == 0
    assert output.getvalue().splitlines() == ['"byte order mark"']


def test_arithmetic_supports_jq_collection_and_null_rules():
    assert list(evaluate(parse("null + 2"), None)) == [2]
    assert list(evaluate(parse("[1, 2] + [3]"), None)) == [[1, 2, 3]]
    assert list(evaluate(parse('{"a": 1} + {"b": 2}'), None)) == [{"a": 1, "b": 2}]
    assert list(evaluate(parse("[1, 2, 1] - [1]"), None)) == [[2]]
    assert list(evaluate(parse('"ab" * 3'), None)) == ["ababab"]


def test_comparison_distinguishes_boolean_and_numeric_values():
    assert list(evaluate(parse("1 == 1.0, true == 1, [1] == [1.0]"), None)) == [True, False, True]
    assert list(evaluate(parse("null < false, false < 0, 0 < \"x\""), None)) == [True, True, True]
    assert list(evaluate(parse('{"b": 1} < {"a": 9}'), None)) == [False]


def test_binary_filters_form_combinations_in_jq_order():
    assert list(evaluate(parse("(1, 2) + (10, 20)"), None)) == [11, 21, 12, 22]


def test_boolean_and_defined_or_short_circuit():
    assert list(evaluate(parse("false and error"), None)) == [False]
    assert list(evaluate(parse("true or error"), None)) == [True]
    assert list(evaluate(parse("null // 7"), None)) == [7]
    assert list(evaluate(parse("4 // error"), None)) == [4]


def test_if_selects_branches_for_each_condition_output_and_defaults_to_identity():
    assert list(evaluate(parse("[if 1,null,2 then 3 else 4 end]"), None)) == [[3, 4, 3]]
    assert list(evaluate(parse("[if false then 3 end]"), "input")) == [["input"]]
    assert list(evaluate(parse("[if false then 3 elif true then 4 else 5 end]"), None)) == [[4]]


def test_optional_suppresses_only_errors_and_alternative_uses_all_usable_values():
    assert list(evaluate(parse("error(0)?"), None)) == []
    assert list(evaluate(parse("(null, false, 2) // 7"), None)) == [2]
    assert list(evaluate(parse("(empty, null) // 7"), None)) == [7]


def test_try_catch_preserves_partial_output_and_passes_error_value_to_handler():
    assert list(evaluate(parse("try (., error(0)) catch ."), "before")) == ["before", 0]
    assert list(evaluate(parse("try error(0) // 1"), None)) == [1]
    assert list(evaluate(parse("try error(\"boom\") catch ."), None)) == ["boom"]
    assert list(evaluate(parse("try error catch ."), "input")) == ["input"]


@pytest.mark.parametrize("source", ["1 / 0", '"x" + 1', "1 % 0"])
def test_invalid_operator_combinations_are_runtime_errors(source):
    with pytest.raises(JqRuntimeError):
        list(evaluate(parse(source), None))


def test_control_predicates_and_decimal_abs_match_jq_streams():
    assert list(evaluate(parse("[until(.[0] < 1; [.[0] - 1, .[1] * .[0]])]"), [3, 1])) == [[[0, 6]]]
    assert list(evaluate(parse("isempty(empty), isempty(1, error(\"x\"))"), None)) == [True, False]
    assert list(evaluate(parse("map(abs)"), [0.1, 1000000000000000002])) == [[0.1, 1000000000000000002]]
