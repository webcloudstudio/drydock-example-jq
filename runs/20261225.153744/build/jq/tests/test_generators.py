"""Generator control (jqi.interp: label/break, limit, skip, first, last, nth, isempty, range, while,
until, repeat, recurse).

Each test compiles and runs a program, reads the outputs back as parsed JSON, and compares them with
the expected value. Errors are observed as JqError carrying the jq value, or as an in-program
``try ... catch``. The declared acceptance assertions of FEATURE-GeneratorControl.md are mirrored
first, through the shipped ``./jq -c`` launcher where they run a program from the command line.
"""

import json
import subprocess
from pathlib import Path

import pytest

from jqi.interp import JqError, compile_program
from jqi.jsonio import dumps, parse_stream

APP_ROOT = Path(__file__).resolve().parent.parent


def doc(value):
    """Parse a JSON text into a jq value through the shipped reader."""
    return next(iter(parse_stream(json.dumps(value))))


def run(program, value=None):
    """Outputs of ``program`` on ``value`` (null by default) as parsed JSON."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(doc(value))]


def error_of(program, value=None):
    """The jq value of the error ``program`` raises on ``value``, consuming all outputs."""
    with pytest.raises(JqError) as caught:
        list(compile_program(program).run(doc(value)))
    return caught.value.value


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


# ----- declared acceptance assertions (FEATURE-GeneratorControl.md) -------------------------------


def test_ctl003_a_break_passes_through_try_and_unwinds_to_its_lexical_label():
    assert run("[label $out | try (1, break $out, 2) catch 9]", None) == [[1]]
    assert run("def g(f): label $x | f, 3; [label $x | g(break $x), 4]", None) == [[]]


def test_ctl003_repeat_recurse_and_selectors_follow_the_manual_examples():
    assert cli("[limit(3; repeat(. * 2))]", "1\n") == (0, [[2, 2, 2]])
    assert cli("[repeat(. * 2, error)?]", "1\n") == (0, [[2]])
    assert cli("recurse(. * .; . < 20)", "2\n") == (0, [2, 4, 16])
    tree = {"a": 0, "b": [1]}
    assert cli("[recurse]", json.dumps(tree) + "\n") == (0, [[tree, 0, [1], 1]])
    assert cli("[first(empty), last(empty), nth(5; empty)]", "null\n") == (0, [[]])
    assert cli("[first, last, nth(1)]", "[10, 20, 30]\n") == (0, [[10, 30, 20]])


def test_ctl003_long_streams_run_100000_single_output_steps_without_exhausting_the_stack():
    steps = 100000
    cases = [
        (f"last(range({steps}))", steps - 1),
        (f"0 | until(. >= {steps}; . + 1)", steps),
        (f"last(0 | while(. < {steps}; . + 1))", steps - 1),
        (f"last(limit({steps}; repeat(1)))", 1),
        (f"last(0 | recurse(if . < {steps} then . + 1 else empty end))", steps),
    ]
    for program, expected in cases:
        assert cli(program, "null\n") == (0, [expected]), program


# ----- label and break ------------------------------------------------------------------------------


def test_break_keeps_the_outputs_produced_before_it():
    assert run("[label $out | 1, 2, break $out, 3]", None) == [[1, 2]]


def test_break_ends_only_its_own_label_and_the_enclosing_stream_continues():
    assert run("[(label $a | 1, break $a, 2), 3]", None) == [[1, 3]]


def test_same_name_inner_label_does_not_capture_an_outer_break():
    assert run("[label $x | (label $x | 1), 2, break $x, 3]", None) == [[1, 2]]


def test_try_does_not_catch_a_break():
    assert run("[label $out | (try break $out catch 9), 5]", None) == [[]]


def test_optional_does_not_catch_a_break():
    assert run("[label $out | (break $out)?, 5]", None) == [[]]


def test_break_from_a_function_argument_reaches_the_caller_label():
    assert run("def f(g): g; [label $out | f(1, break $out, 2)]", None) == [[1]]


def test_label_body_is_evaluated_again_for_each_input():
    assert run("[.[] | label $out | ., break $out]", [1, 2]) == [[1, 2]]


def test_unlabelled_error_still_propagates_out_of_a_label():
    assert error_of("label $out | error(\"boom\")") == "boom"


def test_label_paths_pass_through_to_the_body():
    program = compile_program("label $out | .a | (., break $out)")
    assert [(path, value) for path, value in program.paths(doc({"a": 7}))] == [(["a"], 7)]


# ----- limit, skip, first, last, nth, isempty -----------------------------------------------------


def test_limit_zero_yields_nothing_and_does_not_run_the_generator():
    assert run("[limit(0; error)]", None) == [[]]


def test_limit_takes_the_first_n_outputs_and_stops_reading():
    assert run("[limit(1; 1, error)]", None) == [[1]]
    assert run("[limit(3; .[])]", [11, 22, 33, 44]) == [[11, 22, 33]]


def test_limit_with_several_counts_is_a_cartesian_product_with_the_count_outer():
    assert run("[limit(2,1; 5,6,7)]", None) == [[5, 6, 5]]


def test_negative_limit_raises_its_message():
    assert error_of("limit(-1; 1)") == "limit doesn't support negative count"


def test_skip_drops_the_first_n_outputs():
    assert run("[skip(3; .[])]", [1, 2, 3, 4, 5]) == [[4, 5]]
    assert run("[skip(3; .[])]", [1]) == [[]]


def test_skip_zero_yields_every_output():
    assert run("[skip(0; 1, 2)]", None) == [[1, 2]]


def test_negative_skip_raises_its_message():
    assert error_of("skip(-1; 1)") == "skip doesn't support negative count"


def test_first_of_a_generator_stops_before_a_later_error():
    assert run("first(1, error(\"x\"))", None) == [1]


def test_first_of_an_empty_stream_yields_nothing():
    assert run("[first(empty)]", None) == [[]]


def test_last_yields_the_final_output_or_nothing_when_empty():
    assert run("last(1, 2, 3)", None) == [3]
    assert run("[last(empty)]", None) == [[]]


def test_first_last_and_nth_with_no_argument_index_the_input():
    assert run("[first, last, nth(1)]", [10, 20, 30]) == [[10, 30, 20]]


def test_nth_selects_by_zero_based_position_or_yields_nothing():
    assert run("nth(1; 0, 1, error(\"foo\"))", None) == [1]
    assert run("[nth(5; range(3))]", None) == [[]]


def test_nth_with_several_indices_is_a_cartesian_product():
    assert run("[nth(5,7; range(9;0;-1))]", None) == [[4, 2]]


def test_negative_nth_raises_its_message():
    assert error_of("nth(-1; 1)") == "nth doesn't support negative indices"


def test_isempty_is_true_only_for_an_empty_stream():
    assert run("isempty(empty), isempty(1)", None) == [True, False]


def test_isempty_does_not_read_past_the_first_output():
    assert run("isempty(1, error(\"x\"))", None) == [False]


# ----- range ----------------------------------------------------------------------------------------


def test_range_one_argument_counts_from_zero_excluding_the_end():
    assert run("[range(10)]", None) == [list(range(10))]
    assert run("[range(0)]", None) == [[]]


def test_range_two_arguments_have_the_earlier_bound_as_the_outer_loop():
    assert run("[range(0,1;3,4)]", None) == [[0, 1, 2, 0, 1, 2, 3, 1, 2, 1, 2, 3]]


def test_range_three_arguments_step_by_the_given_amount():
    assert run("[range(0;10;3)]", None) == [[0, 3, 6, 9]]
    assert run("[range(0;-5;-1)]", None) == [[0, -1, -2, -3, -4]]


def test_range_with_a_step_against_the_direction_is_empty():
    assert run("[range(0;10;-1)]", None) == [[]]


def test_range_with_a_zero_step_yields_nothing():
    assert run("[range(0;10;0)]", None) == [[]]


def test_range_with_three_argument_cartesian_product_is_ordered_from_upto_by():
    assert run("[range(0,1,2;4,3,2;2,3)]", None) == [
        [0, 2, 0, 3, 0, 2, 0, 0, 0, 1, 3, 1, 1, 1, 1, 1, 2, 2, 2, 2]
    ]


def test_range_with_a_non_numeric_bound_raises_its_message():
    assert error_of("range(\"a\"; 3)") == "Range bounds must be numeric"
    assert error_of("range(0; null)") == "Range bounds must be numeric"


def test_range_one_argument_takes_each_output_of_its_bound():
    assert run("[range(2,3)]", None) == [[0, 1, 0, 1, 2]]


# ----- while, until, repeat ----------------------------------------------------------------------


def test_while_yields_the_input_and_each_update_while_the_condition_holds():
    assert run("[1 | while(. < 20; . * 2)]", None) == [[1, 2, 4, 8, 16]]


def test_until_applies_the_update_until_the_condition_holds():
    assert run("[1 | until(. > 20; . * 2)]", None) == [[32]]


def test_until_is_the_input_when_the_condition_already_holds():
    assert run("[5 | until(. > 1; . * 2)]", None) == [[5]]


def test_while_with_a_condition_that_is_false_at_once_is_empty():
    assert run("[1 | while(false; . + 1)]", None) == [[]]


def test_repeat_outputs_the_argument_on_the_same_input_again_and_again():
    assert run("[limit(3; repeat(. * 2))]", 1) == [[2, 2, 2]]


def test_repeat_stops_at_the_first_error_of_its_argument():
    assert run("[repeat(. * 2, error)?]", 1) == [[2]]


# ----- recurse --------------------------------------------------------------------------------------


def test_recurse_one_argument_yields_the_input_then_each_recursive_result_in_order():
    assert run("[2 | recurse(if . < 3 then . + 1 else empty end)]", None) == [[2, 3]]


def test_recurse_with_a_condition_keeps_only_the_recursive_results_that_pass_it():
    assert run("recurse(. * .; . < 20)", 2) == [2, 4, 16]


def test_recurse_with_a_condition_yields_the_input_even_if_it_fails_the_condition():
    assert run("[recurse(. + 1; . < 0)]", 5) == [[5]]


def test_recurse_zero_argument_visits_every_container_child_in_document_order():
    tree = {"a": 0, "b": [1]}
    assert run("[recurse]", tree) == [[tree, 0, [1], 1]]


def test_recurse_paths_are_the_paths_of_the_recursive_results():
    program = compile_program("recurse(.[]?)")
    assert [path for path, _ in program.paths(doc({"a": [1]}))] == [[], ["a"], ["a", 0]]


def test_recurse_visits_a_deep_chain_without_exhausting_the_stack():
    depth = 5000
    nested = None
    for _ in range(depth):
        nested = [nested]
    count = run("reduce recurse as $node (0; . + 1)", nested)
    assert count == [depth + 1]


def test_limit_reads_an_error_when_its_count_needs_the_next_output_through_the_launcher():
    assert cli("[limit(2; 1, error(\"no\"))]", "null\n")[0] == 5
