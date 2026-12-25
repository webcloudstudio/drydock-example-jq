"""Variables and destructuring (jqi.interp: ``$name``, ``E as P | body``, ``?//``).

Each test acts on the system (compile and run a program), reads the outputs back as parsed JSON,
and compares them with the expected value. Failure is observed through the declared signals:
CompileError for a rejected program, JqError (with its value) for a runtime failure, Break and
Halt for control signals. The declared acceptance assertions of FEATURE-Bindings.md are mirrored
first.
"""

import json
import subprocess
from pathlib import Path

import pytest

from jqi import interp
from jqi.interp import (
    Break,
    CompileError,
    Halt,
    JqError,
    compile_program,
    register_builtin,
)
from jqi.jsonio import dumps, parse_stream

APP_ROOT = Path(__file__).resolve().parent.parent


def doc(value):
    """Parse a JSON text into a jq value through the shipped reader."""
    return next(iter(parse_stream(json.dumps(value))))


def run(program, value, context=None):
    """Outputs of ``program`` on ``value`` as parsed JSON."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(doc(value), context)]


def paths_of(program, value):
    """Path-mode outputs as parsed JSON; a non-path output is None."""
    out = []
    for path, _ in compile_program(program).paths(doc(value)):
        out.append(None if path is None else json.loads(dumps(path)))
    return out


def cli(program, stdin_text):
    """Run the shipped ``./jq -c`` launcher; return (exit status, stdout values as parsed JSON)."""
    result = subprocess.run(
        [str(APP_ROOT / "jq"), "-c", program],
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=APP_ROOT,
    )
    values = [json.loads(line) for line in result.stdout.splitlines()]
    return result.returncode, values


@pytest.fixture
def clean_registries(monkeypatch):
    """Restore the builtin and node registries after a test that registers into them."""
    monkeypatch.setattr(interp, "_BUILTINS", dict(interp._BUILTINS))
    monkeypatch.setattr(interp, "_COMPILERS", dict(interp._COMPILERS))


# ----- declared acceptance behaviour (mirrors the Programmatic Acceptance in FEATURE-Bindings.md)


def test_declared_patterns_bind_by_position_key_and_scope():
    doc_value = {"foo": 10, "bar": 200}
    assert run(".bar as $x | .foo | . + $x", doc_value) == [doc_value["foo"] + doc_value["bar"]]
    assert run(". as $i | [(. * 2 | . as $i | $i), $i]", 5) == [[10, 5]]
    assert run(". as [$a, $b] | [$b, $a]", [1]) == [[None, 1]]

    nested = {"a": 1, "b": [2, {"d": 3}]}
    assert run(". as {$a, $b: [$c, {$d}]} | [$a, $b, $c, $d]", nested) == [
        [nested["a"], nested["b"], 2, 3]
    ]
    assert run('. as {("a" + "b"): $v} | $v', {"ab": 7}) == [7]
    assert run(".[] as $x | $x, .[0]", [4, 5]) == [4, 4, 5, 4]
    assert run('1 as $x | "k" as $y | {$x, $y: 2}', None) == [{"x": 1, "k": 2}]


def test_declared_alternatives_move_on_and_last_error_propagates():
    assert run(". as [$a] ?// [$b] | $b, $a.x, 1", [3]) == [None, 3, None, 1]
    assert run(". as {$a} ?// [$b] | [$a, $b]", [3]) == [[None, 3]]


def test_declared_alternatives_last_error_exits_five_with_no_output():
    code, out = cli(". as [$a] ?// [$b] | .x", "[3]")
    assert code == 5
    assert out == []


def test_declared_path_mode_reads_source_by_value_and_body_tracks_paths():
    observed = paths_of(".k as $k | .[$k]", {"k": "b", "b": 2})
    assert observed == [["b"]]


# ----- variables ---------------------------------------------------------------------------


def test_variable_yields_its_bound_value():
    assert run("1 as $x | $x", None) == [1]


def test_variable_bound_to_the_whole_input_when_pattern_is_a_name():
    assert run(". as $v | $v", {"a": [1]}) == [{"a": [1]}]


def test_variable_body_sees_the_original_input_not_the_bound_value():
    assert run("5 as $x | .", 9) == [9]


def test_inner_binding_shadows_outer_only_inside_its_body():
    assert run("1 as $x | (2 as $x | $x), $x", None) == [2, 1]


def test_inner_binding_of_same_name_in_parentheses_does_not_leak_past_them():
    assert run("1 as $x | (2 as $x | $x) | $x", None) == [1]


def test_source_sees_outer_scope_not_the_binding_it_introduces():
    assert run("1 as $x | ($x as $x | $x + 1), $x", None) == [2, 1]


def test_source_outputs_each_drive_a_separate_body_run_in_order():
    assert run("(1,2) as $x | ($x, $x * 10)", None) == [1, 10, 2, 20]


def test_nested_sources_iterate_outer_then_inner():
    assert run("(1,2) as $x | (3,4) as $y | [$x,$y]", None) == [[1, 3], [1, 4], [2, 3], [2, 4]]


def test_variable_of_source_with_no_outputs_runs_body_zero_times():
    assert run("empty as $x | 1", None) == []


def test_variable_undefined_at_compile_time_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("$nope")


def test_variable_out_of_scope_after_its_body_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("(1 as $x | $x), $x")


# ----- array patterns ----------------------------------------------------------------------


def test_array_pattern_binds_elements_by_position():
    assert run(". as [$a, $b] | [$a, $b]", [1, 2, 3]) == [[1, 2]]


def test_array_pattern_missing_element_binds_null():
    assert run(". as [$a, $b, $c] | [$a, $b, $c]", [1]) == [[1, None, None]]


def test_array_pattern_on_empty_array_binds_null():
    assert run(". as [$a] | $a", []) == [None]


def test_array_pattern_on_null_input_binds_null():
    assert run(". as [$a, $b] | [$a, $b]", None) == [[None, None]]


def test_array_pattern_on_object_raises_jq_error():
    with pytest.raises(JqError):
        run(". as [$a] | $a", {"x": 1})


def test_array_pattern_on_number_raises_jq_error():
    with pytest.raises(JqError):
        run(". as [$a] | $a", 3)


def test_nested_array_pattern_destructures_inside_array():
    assert run(". as [[$a], $b] | [$a, $b]", [[1], 2]) == [[1, 2]]


def test_empty_array_pattern_is_a_syntax_error():
    with pytest.raises(CompileError):
        compile_program(". as [] | 1")


# ----- object patterns ---------------------------------------------------------------------


def test_object_pattern_bare_variable_binds_member_of_same_name():
    assert run(". as {$a} | $a", {"a": 4}) == [4]


def test_object_pattern_bare_variable_missing_member_binds_null():
    assert run(". as {$a} | $a", {"b": 4}) == [None]


def test_object_pattern_bare_variable_and_name_key_bind_two_members():
    assert run(". as {$a, b: $c} | [$a, $c]", {"a": 1, "b": 2}) == [[1, 2]]


def test_object_pattern_keyword_key_binds_member():
    assert run(". as {if: $x} | $x", {"if": 9}) == [9]


def test_object_pattern_string_key_binds_member():
    assert run('. as {"a b": $x} | $x', {"a b": 3}) == [3]


def test_object_pattern_variable_with_sub_pattern_binds_both():
    assert run(". as {$a: [$b]} | [$a, $b]", {"a": [4]}) == [[[4], 4]]


def test_object_pattern_on_null_input_binds_null():
    assert run(". as {$a} | $a", None) == [None]


def test_object_pattern_on_array_raises_jq_error():
    with pytest.raises(JqError):
        run(". as {$a} | $a", [1])


def test_object_pattern_computed_key_is_evaluated_against_input():
    assert run('. as {("a" + "b"): $v} | $v', {"ab": 7}) == [7]


def test_object_pattern_computed_key_with_several_outputs_gives_one_binding_each():
    assert run('. as {("a","b"): $v} | $v', {"a": 1, "b": 2}) == [1, 2]


def test_object_pattern_computed_key_uses_outer_variable_not_pattern_variable():
    # The key ($k) is read from the scope enclosing the pattern, so the $k bound by the first
    # element of the pattern ("a") does not change the key.
    assert run('"b" as $k | . as [$k, {($k): $v}] | $v', ["a", {"b": 5}]) == [5]


def test_object_pattern_computed_key_input_is_the_destructured_value():
    assert run(". as {(.k): $v} | $v", {"k": "z", "z": 6}) == [6]


def test_object_pattern_key_that_is_not_a_string_raises_jq_error():
    with pytest.raises(JqError):
        run(". as {(1,2): $v} | $v", {"a": 1})


def test_object_pattern_non_string_constant_key_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program(". as {(1): $v} | $v")


# ----- the ?// destructuring alternative ---------------------------------------------------


def test_alternative_variables_of_unmatched_alternative_are_null():
    assert run(". as [$a] ?// {b: $c} | [$a, $c]", [5]) == [[5, None]]


def test_alternative_falls_through_to_second_when_first_fails_to_match():
    assert run(". as [$a] ?// {b: $c} | [$a, $c]", {"b": 2}) == [[None, 2]]


def test_alternative_first_match_wins_and_later_alternatives_are_not_tried():
    assert run(". as [$a] ?// [$b] | [$a, $b]", [3]) == [[3, None]]


def test_alternative_is_tried_separately_for_each_source_output():
    # The first output [1] matches the first alternative; the second output 2 fails it and falls
    # through to the variable alternative.
    assert run(".[] as [$a] ?// $a | [$a]", [[1], 2]) == [[1], [2]]


def test_alternative_outputs_before_a_body_error_are_kept_and_next_alternative_runs():
    # Alternative one yields 3 and then fails on 3.x; alternative two binds $a to null (the
    # unmatched name) and $b to the input, so it yields null twice.
    assert run(". as [$a] ?// $b | ($a, $a.x)", [3]) == [3, None, None]


def test_alternative_all_failing_propagates_last_error():
    with pytest.raises(JqError):
        run(". as {$a} ?// [$b] | .x", 3)


def test_alternative_all_failing_exit_status_is_runtime_error():
    code, out = cli(". as {$a} ?// [$b] | .x", "3")
    assert code == 5
    assert out == []


def test_alternative_last_error_is_the_error_of_the_last_alternative():
    # Alternative one matches and then fails in its body; alternative two fails while matching.
    # Only the last alternative's error escapes.
    with pytest.raises(JqError) as caught:
        run(". as [$a] ?// {$b} | .x", [3])
    assert caught.value.value == 'Cannot index array with string ("b")'


def test_alternative_with_sole_pattern_behaves_like_plain_as():
    assert run(". as [$a] ?// $a | $a", [3]) == [3]


def test_alternative_consumer_error_propagates_and_does_not_retry(clean_registries):
    """An error raised after the binding, by the consumer of its output, is never retried as a
    failed alternative. The consumer runs `boom`, which fails with a value of its own."""
    seen = []

    def boom(value, args, context):
        seen.append(value)
        raise JqError("boom")
        yield  # pragma: no cover - makes boom a generator like the other builtins

    register_builtin("boom", 0, boom)
    with pytest.raises(JqError) as caught:
        run("(. as {$a} ?// [$b] | $a) | boom", {"a": 1})
    assert caught.value.value == "boom"
    assert seen == [1]


def test_alternative_break_is_not_treated_as_a_failed_alternative(clean_registries):
    calls = []

    def stop(value, args, context):
        calls.append(value)
        raise Break("here")
        yield  # pragma: no cover

    register_builtin("stop", 0, stop)
    with pytest.raises(Break):
        run(". as [$a] ?// [$b] | stop", [3])
    assert calls == [[3]]


def test_alternative_halt_is_not_treated_as_a_failed_alternative(clean_registries):
    calls = []

    def halt_now(value, args, context):
        calls.append(value)
        raise Halt(5, "stop")
        yield  # pragma: no cover

    register_builtin("halt_now", 0, halt_now)
    with pytest.raises(Halt):
        run(". as [$a] ?// [$b] | halt_now", [3])
    assert calls == [[3]]


# ----- path mode ---------------------------------------------------------------------------


def test_path_mode_source_is_evaluated_by_value_and_body_keeps_path():
    assert paths_of(".a as $v | .b", {"a": 1, "b": 2}) == [["b"]]


def test_path_mode_bound_variable_is_not_a_path():
    assert paths_of("1 as $x | $x", {}) == [None]


def test_path_mode_identity_body_keeps_the_input_path():
    assert paths_of(". as $x | .a", {"a": 3}) == [["a"]]


def test_path_mode_alternative_body_reports_the_path_of_the_matching_alternative():
    assert paths_of(". as [$a] ?// {$a} | .a", {"a": 3}) == [["a"]]


def test_path_mode_bind_over_several_source_outputs_reports_one_path_each():
    assert paths_of("(\"a\",\"b\") as $k | .[$k]", {"a": 1, "b": 2}) == [["a"], ["b"]]


# ----- laziness and ordering ---------------------------------------------------------------


def test_bind_yields_outputs_lazily_and_in_order():
    stream = compile_program("(1,2,3) as $x | $x").run(doc(None))
    assert json.loads(dumps(next(stream))) == 1
    assert json.loads(dumps(next(stream))) == 2
    assert json.loads(dumps(next(stream))) == 3
    with pytest.raises(StopIteration):
        next(stream)


# ----- cli ---------------------------------------------------------------------------------


def test_cli_binding_program_exits_zero_and_prints_each_output():
    code, out = cli(".[] as $x | $x * 2", "[1,2]")
    assert code == 0
    assert out == [2, 4]


def test_cli_program_with_bad_variable_exits_three_without_output():
    code, out = cli("$missing", "1")
    assert code == 3
    assert out == []
