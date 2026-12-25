"""Conditionals, error, try/catch and the ``?`` operator (jqi.interp, FEATURE-Conditionals).

Each test acts on the system (compile and run a program), reads the outputs back as parsed JSON,
and compares them with the expected value. Failure is observed through the declared signals:
CompileError for a rejected program, JqError for a runtime failure, Break and Halt for the control
signals that try must never catch, and the process exit status for the shipped ``./jq`` launcher.
The two declared acceptance assertions of FEATURE-Conditionals.md are mirrored first.
"""

import json
import subprocess
from pathlib import Path

import pytest

from jqi import interp
from jqi.interp import Break, Builtin, CompileError, Halt, JqError, compile_program, error_value
from jqi.jsonio import dumps, parse_stream

APP_ROOT = Path(__file__).resolve().parent.parent


def doc(value):
    """Parse a JSON value through the shipped reader."""
    return next(iter(parse_stream(json.dumps(value))))


def run(program, value=None, context=None):
    """Outputs of ``program`` on ``value`` as parsed JSON."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(doc(value), context)]


def paths_of(program, value):
    """Path-mode outputs as parsed JSON; a non-path output is None."""
    out = []
    for path, _ in compile_program(program).paths(doc(value)):
        out.append(None if path is None else json.loads(dumps(path)))
    return out


def raised(program, value=None):
    """The jq value of the JqError that ``program`` raises on ``value``."""
    with pytest.raises(JqError) as caught:
        run(program, value)
    return error_value(caught.value)


def cli(program, stdin_text):
    """Run the shipped ``./jq -c`` launcher; return (exit status, stdout values, stderr text)."""
    result = subprocess.run(
        [str(APP_ROOT / "jq"), "-c", program],
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=APP_ROOT,
        timeout=120,
    )
    values = [json.loads(line) for line in result.stdout.splitlines()]
    return result.returncode, values, result.stderr


@pytest.fixture
def boom(monkeypatch):
    """Install a test-only builtin ``boom/0`` whose body is set by the test. It is removed again
    after the test, so the registry is unchanged for other tests."""
    state = {"signal": None}

    def fire(value, args, context):
        raise state["signal"]
        yield  # pragma: no cover - makes this a generator

    monkeypatch.setitem(interp._BUILTINS, ("boom", 0), Builtin("boom", 0, fire))
    return state


# ----- the declared acceptance assertions (mirrored) ----------------------------------------------


def test_try_keeps_earlier_outputs_and_hands_the_error_to_the_handler():
    assert run("[try (1, error(2), 3) catch (. + 10)]") == [[1, 12]]


def test_question_mark_keeps_outputs_before_the_error():
    assert run("[(1, error(2), 3)?]") == [[1]]


def test_handler_receives_the_whole_error_value_unchanged():
    payload = {"a": [1, None]}
    assert run("try error(.) catch .", payload) == [payload]


def test_if_with_several_condition_outputs_runs_each_branch_on_the_input():
    assert run("[if 1, false then 2 end]", 9) == [[2, 9]]


def test_error_downstream_of_try_is_uncaught_and_exits_five():
    code, values, _ = cli("try (1, 2) catch 7 | if . == 2 then error(.) else . end", "null\n")
    assert code == 5
    assert values == [1]


# ----- conditionals -------------------------------------------------------------------------------


def test_if_takes_the_then_branch_for_a_truthy_condition():
    assert run("if true then 1 else 2 end") == [1]


def test_if_takes_the_else_branch_for_false():
    assert run("if false then 1 else 2 end") == [2]


def test_if_takes_the_else_branch_for_null():
    assert run("if null then 1 else 2 end") == [2]


def test_zero_empty_string_and_empty_array_are_truthy():
    assert run("[if 0 then 1 else 2 end, if \"\" then 1 else 2 end, if [] then 1 else 2 end]") == [[1, 1, 1]]


def test_only_null_and_false_are_falsy_so_a_false_condition_takes_else():
    assert run("[if false then 1 else 2 end, if null then 1 else 2 end]") == [[2, 2]]


def test_if_branches_each_receive_the_original_input():
    assert run("if .a then .b else .c end", {"a": True, "b": 1, "c": 2}) == [1]
    assert run("if .a then .b else .c end", {"a": False, "b": 1, "c": 2}) == [2]


def test_missing_else_is_identity_when_condition_is_false():
    assert run("if false then 1 end", 9) == [9]


def test_missing_else_is_identity_when_condition_is_true():
    assert run("if true then 1 end", 9) == [1]


def test_empty_condition_yields_no_output():
    assert run("[if empty then 1 else 2 end]") == [[]]


def test_condition_with_several_outputs_yields_one_result_per_output_in_order():
    assert run("[if (true, false, true) then \"a\" else \"b\" end]") == [["a", "b", "a"]]


def test_elif_chooses_the_first_truthy_branch():
    assert run("if 1 == 2 then \"a\" elif 2 == 2 then \"b\" elif true then \"c\" else \"d\" end") == ["b"]


def test_elif_falls_through_to_else_when_no_branch_matches():
    assert run("if false then 1 elif false then 2 else 3 end") == [3]


def test_elif_without_else_is_identity_when_nothing_matches():
    assert run("if false then 1 elif false then 2 end", 7) == [7]


def test_if_inside_an_object_constructor_produces_its_branch_value():
    assert run("{x: (if true then 1 else 2 end)}") == [{"x": 1}]


def test_if_inside_a_pipe_receives_the_piped_value():
    assert run("[.[] | if . > 1 then . * 10 else . end]", [1, 2, 3]) == [[1, 20, 30]]


def test_nested_if_chooses_branches_at_each_level():
    assert run("if true then if false then 1 else 2 end else 3 end") == [2]


def test_if_condition_outputs_stay_in_generator_order_with_branch_outputs():
    assert run("[if (true, false) then (1, 2) else (3, 4) end]") == [[1, 2, 3, 4]]


# ----- try / catch --------------------------------------------------------------------------------


def test_try_without_error_yields_every_output_of_the_body():
    assert run("[try (1, 2, 3) catch 9]") == [[1, 2, 3]]


def test_try_stops_its_body_at_the_first_error_and_does_not_resume_it():
    assert run("[try (1, error(2), 3) catch .]") == [[1, 2]]


def test_try_handler_output_follows_the_outputs_before_the_error():
    assert run("[try (1, error(\"x\")) catch \"caught\"]") == [[1, "caught"]]


def test_try_handler_runs_once_even_when_it_yields_several_values():
    assert run("[try error(1) catch (., . + 1)]") == [[1, 2]]


def test_try_without_catch_behaves_as_catch_empty():
    assert run("[try error(1)]") == [[]]


def test_try_without_catch_keeps_outputs_before_the_error():
    assert run("[try (1, error(2), 3)]") == [[1]]


def test_question_mark_is_try_without_catch():
    assert run("[(1, error(2), 3)?]") == [[1]]


def test_question_mark_on_an_error_free_body_yields_all_outputs():
    assert run("[(1, 2)?]") == [[1, 2]]


def test_question_mark_on_an_indexing_error_yields_nothing():
    assert run(".a?", 5) == []


def test_question_mark_on_iteration_error_yields_nothing():
    assert run("[.[]?]", 5) == [[]]


def test_try_catches_an_operator_error_and_hands_the_message_string_to_the_handler():
    message = run("try (1 + \"a\") catch .")
    assert len(message) == 1
    assert isinstance(message[0], str)
    assert "cannot be added" in message[0]


def test_try_catches_an_indexing_error_with_the_message_string():
    assert run("try (5 | .a) catch .") == ["Cannot index number with string (\"a\")"]


def test_error_value_null_reaches_the_handler_as_null():
    assert run("[try error(null) catch .]") == [[None]]


def test_error_with_string_handler_concatenates_the_message():
    assert run('[try error("x") catch . + "!"]') == [["x!"]]


def test_error_with_a_number_is_caught_as_that_number():
    assert run("try error(42) catch . + 1") == [43]


def test_error_with_an_array_is_caught_as_that_array():
    assert run("try error([1, 2]) catch .[1]") == [2]


def test_error_with_a_boolean_is_caught_as_that_boolean():
    assert run("try error(false) catch .") == [False]


def test_error_of_empty_message_raises_nothing():
    assert run("[try error(empty) catch 1]") == [[]]


def test_error_with_several_messages_raises_the_first():
    assert run("try error(1, 2) catch .") == [1]


def test_error_zero_raises_its_input_value():
    assert run("try (5 | error) catch .") == [5]


def test_error_one_raises_its_argument_not_its_input():
    assert run("try (5 | error(\"m\")) catch .") == ["m"]


def test_uncaught_error_carries_the_error_value_to_the_caller():
    assert raised("error({\"k\": 1})") == {"k": 1}


def test_error_in_the_handler_is_not_caught_by_the_same_try():
    assert raised("try error(1) catch error(2)") == 2


def test_error_in_the_handler_of_a_nested_try_is_caught_by_the_outer_try():
    assert run("try (try error(1) catch error(2)) catch .") == [2]


def test_try_inside_try_catches_the_inner_error_first():
    assert run("try (try error(1) catch (. + 10)) catch 99") == [11]


def test_try_catches_only_errors_raised_by_its_body_not_by_a_later_pipe_stage():
    assert raised("try (1, 2) catch 7 | if . == 2 then error(.) else . end", None) == 2


def test_error_downstream_of_try_is_not_caught_by_try_even_while_body_is_suspended():
    # The body (1, 2) is still suspended when the pipe stage raises; try must not catch it.
    assert raised("(try (1, 2) catch 7) | error(.)") == 1


def test_error_downstream_of_try_inside_an_array_constructor_is_uncaught():
    assert raised("[try (1, 2) catch 7 | error(.)]") == 1


def test_try_in_path_mode_keeps_the_body_path_and_handler_output_is_not_a_path():
    assert paths_of("try .a.b catch .", {"a": {"b": 1}}) == [["a", "b"]]
    assert paths_of("try error(1) catch .", None) == [None]


def test_if_in_path_mode_keeps_the_path_of_the_chosen_branch():
    assert paths_of("if .a then .b else .c end", {"a": True, "b": 1, "c": 2}) == [["b"]]
    assert paths_of("if .a then .b else .c end", {"a": False, "b": 1, "c": 2}) == [["c"]]


def test_if_in_path_mode_with_missing_else_keeps_the_input_path():
    assert paths_of("if false then .b end", {"a": 1}) == [[]]


# ----- control signals are never caught -----------------------------------------------------------


def test_try_does_not_catch_a_break_signal(boom):
    boom["signal"] = Break(object())
    with pytest.raises(Break):
        run("try boom catch 1")


def test_try_does_not_catch_a_halt_signal(boom):
    boom["signal"] = Halt(5, "stopped")
    with pytest.raises(Halt) as caught:
        run("try boom catch 1")
    assert caught.value.code == 5


def test_question_mark_does_not_catch_a_halt_signal(boom):
    boom["signal"] = Halt(7, None)
    with pytest.raises(Halt) as caught:
        run("boom?")
    assert caught.value.code == 7


# ----- compile errors and exit statuses -----------------------------------------------------------


def test_unclosed_if_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("if 1 then 2")


def test_if_without_then_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("if 1 2 end")


def test_unclosed_if_exits_three_and_reads_no_input():
    code, values, _ = cli("if 1 then 2", "")
    assert code == 3
    assert values == []


def test_uncaught_error_exits_five_and_keeps_earlier_output():
    code, values, _ = cli("(1, error(\"boom\"), 3)", "null\n")
    assert code == 5
    assert values == [1]


def test_uncaught_null_error_exits_five_with_no_output():
    code, values, _ = cli("error(null)", "null\n")
    assert code == 5
    assert values == []


def test_caught_error_exits_zero():
    code, values, _ = cli("[try error(null) catch .]", "null\n")
    assert code == 0
    assert values == [[None]]


def test_error_one_with_non_string_value_exits_five_with_diagnostic_on_stderr_only():
    code, values, stderr = cli("error(42)", "null\n")
    assert code == 5
    assert values == []
    assert stderr.strip() != ""
