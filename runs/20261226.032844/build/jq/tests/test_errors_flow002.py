"""FLOW-002: ``error``, ``try``/``catch`` and the ``?`` operator.

Each test compiles a program, runs it in-process and reads back the outputs as values, or the
``JqError`` it raises. The executable is exercised once through a subprocess for the exit status.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from jqlang.errors import JqError
from jqlang.evaluator import compile_program

JQ = Path(__file__).resolve().parents[1] / "jq"


def outputs(program: str, value: Any = None) -> list:
    return list(compile_program(program).run(value))


def error_value(program: str, value: Any = None):
    with pytest.raises(JqError) as excinfo:
        outputs(program, value)
    return excinfo.value.value


def run_cli(program: str, text: str) -> tuple[int, list]:
    result = subprocess.run(
        [str(JQ), "-c", program], input=text, capture_output=True, text=True, timeout=60
    )
    values = [json.loads(line) for line in result.stdout.splitlines()]
    return result.returncode, values


# --------------------------------------------------------------------------------------------
# error
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("raised", ["x", 0, True, None, [1, 2], {"a": 1}])
def test_error_raises_its_input_as_any_value(raised):
    assert error_value("error", raised) == raised


def test_error_with_message_raises_the_message():
    assert error_value('error("boom")') == "boom"


def test_error_message_with_no_output_raises_nothing():
    assert outputs("error(empty)", None) == []


def test_error_message_raises_only_its_first_output():
    assert error_value("error(1, 2)") == 1


def test_error_message_is_evaluated_against_the_input():
    assert error_value("error(.a)", {"a": "from input"}) == "from input"


# --------------------------------------------------------------------------------------------
# try / catch
# --------------------------------------------------------------------------------------------


def test_catch_receives_the_error_value_as_its_input():
    assert outputs('try error("x") catch .') == ["x"]


def test_catch_receives_a_caught_null_as_null():
    assert outputs("try error catch .", None) == [None]


def test_catch_receives_each_error_type_unchanged():
    assert outputs("try error(1) catch . + 1") == [2]
    assert outputs("try error([1]) catch .[0]") == [1]


def test_outputs_before_the_raise_are_kept():
    assert outputs('try (1, error("x"), 2) catch "handled"') == [1, "handled"]


def test_try_without_catch_discards_the_error():
    assert outputs('try error("x")') == []


def test_question_mark_suppresses_an_error_on_a_non_access_body():
    assert outputs('[(1, error("x"), 2)?]') == [[1]]


def test_question_mark_on_a_non_access_body_is_empty_on_error():
    assert outputs("[(error(1))?]") == [[]]


def test_catch_handler_outputs_each_become_outputs_of_the_expression():
    assert outputs('try error("x") catch (., "again")') == ["x", "again"]


def test_handler_is_run_only_once_for_the_error():
    assert outputs('[try error("x") catch .]') == [["x"]]


def test_error_raised_inside_the_handler_propagates_outward():
    assert error_value('try error("x") catch error("y")') == "y"


def test_error_in_the_handler_is_not_caught_by_the_same_try():
    assert outputs('try (try error("x") catch error("y")) catch .') == ["y"]


def test_catch_is_not_applied_to_errors_raised_downstream():
    # The inner try yields 1 and 2. The outer handler sees the error raised after 2 is yielded.
    program = (
        'try ((try (1, 2) catch "inner") | if . == 2 then error("down") else . end) catch .'
    )
    assert outputs(program) == [1, "down"]


def test_uncaught_error_keeps_outputs_produced_before_it():
    stream = compile_program('1, error("down"), 2').run(None)
    assert next(stream) == 1
    with pytest.raises(JqError) as excinfo:
        next(stream)
    assert excinfo.value.value == "down"


def test_handler_boundary_is_reestablished_on_each_resumption():
    stream = compile_program('try (1, error("x"), 2) catch "handled"').run(None)
    assert next(stream) == 1
    assert next(stream) == "handled"
    with pytest.raises(StopIteration):
        next(stream)


# --------------------------------------------------------------------------------------------
# Precedence
# --------------------------------------------------------------------------------------------


def test_try_binds_its_operand_as_in_the_grammar():
    assert outputs("1 + try 2 catch 3 + 4") == [7]


def test_try_as_an_alternative_operand_yields_the_alternative_when_empty():
    assert outputs("try error(0) // 1") == [1]


def test_try_in_an_object_value_is_one_value_per_output():
    assert outputs('{x: try 1, y: try error catch 2, z: if true then 3 end}') == [
        {"x": 1, "y": 2, "z": 3}
    ]


def test_negated_question_mark_error_is_not_suppressed_by_the_question_mark():
    assert outputs('try -.? catch .', "foo") == ['string ("foo") cannot be negated']


def test_negation_of_a_try_expression_yields_the_negated_output():
    assert outputs("[-try .]", 1) == [[-1]]


# --------------------------------------------------------------------------------------------
# Message values seen through catch
# --------------------------------------------------------------------------------------------


def test_negating_a_string_reports_the_type_and_value():
    assert outputs("try -. catch .", "foo") == ['string ("foo") cannot be negated']


def test_subtracting_strings_reports_both_operands():
    assert outputs("try (.-.) catch .", "x") == ['string ("x") and string ("x") cannot be subtracted']


def test_indexing_a_number_with_a_string_reports_the_key():
    assert outputs('try (1 | .a) catch .') == ['Cannot index number with string ("a")']


def test_division_by_zero_reports_the_divisor_message():
    assert outputs("try (1 / 0) catch .") == [
        "number (1) and number (0) cannot be divided because the divisor is zero"
    ]


def test_remainder_by_zero_reports_the_remainder_message():
    assert outputs("try (1 % 0) catch .") == [
        "number (1) and number (0) cannot be divided (remainder) because the divisor is zero"
    ]


def test_long_operand_is_truncated_to_29_bytes_with_an_ellipsis():
    # Closing quote present: keep 25 bytes (the opening quote and 24 characters), then "..." and
    # the closing quote, giving a 29-byte dump.
    dump = '"' + "x" * 24 + '..."'
    assert outputs("try (. - .) catch .", "x" * 40) == [
        f"string ({dump}) and string ({dump}) cannot be subtracted"
    ]


def test_repeat_string_result_too_long_is_a_catchable_error():
    assert outputs('try ("x" * 1e10) catch .') == ["Repeat string result too long"]


# --------------------------------------------------------------------------------------------
# Uncaught errors and the command-line exit status
# --------------------------------------------------------------------------------------------


def test_uncaught_null_error_has_null_value():
    assert error_value("error(null)") is None


def test_uncaught_error_exits_five_and_keeps_earlier_outputs():
    code, values = run_cli('1, error("down"), 2', "null")
    assert code == 5
    assert values == [1]


def test_caught_error_exits_zero():
    code, values = run_cli('try error("x") catch .', "null")
    assert code == 0
    assert values == ["x"]


def test_uncaught_null_error_exits_five_without_a_diagnostic():
    result = subprocess.run(
        [str(JQ), "-c", "error(null)"], input="null", capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 5
    assert result.stdout == ""
    assert result.stderr == ""

