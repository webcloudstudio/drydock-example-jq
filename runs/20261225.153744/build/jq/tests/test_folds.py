"""Folds (jqi.interp: ``reduce`` and ``foreach``).

Each test compiles and runs a program, reads the outputs back as parsed JSON, and compares them with
the expected value. Errors are observed as JqError carrying the jq value, or as an in-program
``try ... catch``. The declared acceptance assertions of FEATURE-Reductions.md are mirrored first.
"""

import json
import subprocess
from pathlib import Path

from jqi.interp import JqError, compile_program
from jqi.jsonio import dumps, parse_stream

APP_ROOT = Path(__file__).resolve().parent.parent


def doc(value):
    """Parse a JSON text into a jq value through the shipped reader."""
    return next(iter(parse_stream(json.dumps(value))))


def run(program, value=None):
    """Outputs of ``program`` on ``value`` (null by default) as parsed JSON."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(doc(value))]


def cli(program, stdin_text):
    """Run the shipped ``./jq -c`` launcher; return (exit status, stdout values as parsed JSON)."""
    result = subprocess.run(
        [str(APP_ROOT / "jq"), "-c", program],
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=APP_ROOT,
    )
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


# ----- declared acceptance assertions (FEATURE-Reductions.md) -------------------------------------


def test_ctl002_fold_semantics_mirrors_the_acceptance_cases():
    assert run("reduce (1, 2, 3) as $x (0; . + $x, . + $x * 10)") == [60]
    assert run("[foreach (1, 2) as $x (0; . + $x, . + $x * 10)]") == [[1, 10, 12, 30]]
    assert run("reduce (1, 2) as $x (0, 100; . + $x)") == [3, 103]


def test_ctl002_foreach_yields_before_a_later_source_error_through_the_cli():
    code, out = cli("foreach (1, 2, error(3)) as $x (0; . + $x)", "null\n")
    assert code == 5
    assert out == [1, 3]


def test_ctl002_reduce_over_a_hundred_thousand_items_completes_through_the_cli():
    items = list(range(100000))
    result = subprocess.run(
        [str(APP_ROOT / "jq"), "-c", "reduce .[] as $x (0; . + $x)"],
        input=json.dumps(items),
        capture_output=True,
        text=True,
        cwd=APP_ROOT,
    )
    assert result.returncode == 0
    assert [json.loads(line) for line in result.stdout.splitlines()] == [sum(items)]


# ----- reduce ----------------------------------------------------------------------------------


def test_reduce_over_an_empty_source_yields_the_init_value():
    assert run("reduce empty as $x (7; . + $x)") == [7]


def test_reduce_with_no_update_output_sets_the_state_to_null():
    assert run("reduce (1, 2) as $x (0; empty)") == [None]


def test_reduce_keeps_only_the_last_update_output_for_each_item():
    # item 1: state 0 -> last output 100; item 2: state 100 -> outputs 102, 200; the last is kept.
    assert run("reduce (1, 2) as $x (0; . + $x, . + 100)") == [200]


def test_reduce_update_receives_the_state_as_its_input():
    assert run("reduce (1, 2, 3) as $x (0; . * 10 + $x)") == [123]


def test_reduce_yields_the_final_state_once_per_init_output():
    assert run("reduce (1, 2) as $x (10, 20; . + $x)") == [13, 23]


def test_reduce_destructures_each_item_with_array_and_object_patterns():
    assert run("reduce ([1, 2], [3, 4]) as [$a, $b] (0; . + $a * $b)") == [14]
    assert run('reduce ({"a": 2}, {"a": 5}) as {a: $v} (0; . + $v)') == [7]


def test_reduce_alternative_patterns_bind_the_first_matching_shape():
    assert run('reduce ([1], {"a": 2}) as [$a] ?// {a: $a} (0; . + $a)') == [3]


def test_reduce_nested_inside_update_uses_its_own_pattern_variables():
    assert run("reduce (1, 2) as $x (0; reduce (1, 2, 3) as $y (.; . + $x * $y))") == [18]


def test_reduce_source_error_propagates_after_partial_folding():
    assert run('try reduce (1, error("boom")) as $x (0; . + $x) catch .') == ["boom"]


def test_reduce_update_error_propagates():
    assert run('try reduce (1, 2) as $x (0; error("u")) catch .') == ["u"]


def test_reduce_result_is_not_a_path():
    outputs = list(compile_program("reduce (1, 2) as $x (0; . + $x)").paths(doc(None)))
    assert outputs == [(None, 3)]


# ----- foreach ---------------------------------------------------------------------------------


def test_foreach_without_extract_yields_every_state():
    assert run("[foreach (1, 2) as $x (0; . + $x)]") == [[1, 3]]


def test_foreach_extract_runs_on_each_state():
    assert run("[foreach (1, 2) as $x (0; . + $x; . * 10)]") == [[10, 30]]


def test_foreach_extract_sees_the_pattern_variables():
    assert run("[foreach (1, 2) as $x (0; . + $x; $x)]") == [[1, 2]]


def test_foreach_extract_may_produce_several_outputs_per_state():
    assert run("[foreach (1, 2) as $x (0; . + $x; ., -.)]") == [[1, -1, 3, -3]]


def test_foreach_over_an_empty_source_yields_nothing():
    assert run("[foreach empty as $x (0; . + $x)]") == [[]]


def test_foreach_without_update_output_yields_nothing_and_resets_state_to_null():
    assert run("[foreach (1, 2, 3) as $x (0; if $x == 1 then empty else . + $x end)]") == [[2, 5]]


def test_foreach_multiple_update_outputs_carry_the_last_one_to_the_next_item():
    assert run("[foreach (1, 2) as $x (0; (. + $x, . - $x); .)]") == [[1, -1, 1, -3]]


def test_foreach_runs_once_for_each_init_output():
    assert run("[foreach (1, 2) as $x (0, 10; . + $x)]") == [[1, 3, 11, 13]]


def test_foreach_destructures_each_item():
    assert run("[foreach ([1, 2], [5, 6]) as [$a, $b] (0; . + $a - $b)]") == [[-1, -2]]


def test_foreach_yields_extract_outputs_before_a_later_source_error():
    assert run('[try (foreach (1, 2, error("x")) as $x (0; . + $x)) catch .]') == [[1, 3, "x"]]


def test_foreach_over_a_hundred_thousand_items_completes():
    items = list(range(100000))
    outputs = list(compile_program("foreach .[] as $x (0; . + $x)").run(doc(items)))
    assert len(outputs) == len(items)
    assert outputs[-1] == sum(items)


def test_foreach_result_is_not_a_path():
    outputs = list(compile_program("foreach (1, 2) as $x (0; . + $x)").paths(doc(None)))
    assert outputs == [(None, 1), (None, 3)]


def test_reduce_over_a_source_that_is_itself_a_fold_composes():
    assert run("reduce (foreach (1, 2, 3) as $x (0; . + $x)) as $s (0; . + $s)") == [10]
