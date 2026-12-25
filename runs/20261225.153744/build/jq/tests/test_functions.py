"""User functions, closures, recursion and the jq-source prelude (jqi.interp, jqi.prelude).

Each test acts on the system (compile and run a program), reads the outputs back as parsed JSON,
and compares them with the expected value. Failure is observed through the declared signals:
CompileError for a rejected program, JqError for a runtime failure, and the process exit status
for the shipped ``./jq`` launcher. The four declared acceptance assertions of FEATURE-Functions.md
are mirrored first.
"""

import json
import subprocess
from pathlib import Path

import pytest

from jqi import interp
from jqi.interp import CompileError, JqError, compile_program
from jqi.jsonio import dumps, parse_stream

APP_ROOT = Path(__file__).resolve().parent.parent


def doc(value):
    """Parse a JSON text into a jq value through the shipped reader."""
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


def cli(program, stdin_text):
    """Run the shipped ``./jq -c`` launcher; return (exit status, stdout values, stderr text)."""
    result = subprocess.run(
        [str(APP_ROOT / "jq"), "-c", program],
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=APP_ROOT,
        timeout=120,  # a runaway that unwinds too slowly fails here instead of hanging
    )
    values = [json.loads(line) for line in result.stdout.splitlines()]
    return result.returncode, values, result.stderr


@pytest.fixture
def isolated_prelude(monkeypatch):
    """A private copy of the prelude table, so a test can add or break entries."""
    monkeypatch.setattr(interp, "PRELUDE_SOURCES", dict(interp.PRELUDE_SOURCES))
    return interp.PRELUDE_SOURCES


# ----- declared acceptance behaviour (mirrors the Programmatic Acceptance in FEATURE-Functions.md)


def test_declared_closures_scope_and_cartesian_product():
    assert run("def twice(f): f | f; 5 | twice(. * 2)", None) == [20]
    assert run("def apply(f): 100 as $x | f; 7 as $x | apply($x)", None) == [7]
    assert run("def pair($a; $b): [$a, $b]; pair(1, 2; 3, 4)", None) == [
        [1, 3], [1, 4], [2, 3], [2, 4]
    ]
    assert run("def f: 1; def g: f; def f: 2; [g, f]", None) == [[1, 2]]


def test_declared_prelude_resolution_and_override():
    assert run("map(select(. >= 2))", [1, 5, 3, 0, 7]) == [[5, 3, 7]]
    assert run("def map(f): 7; map(.)", [1]) == [7]
    assert run("def empty: 5; [select(false)]", None) == [[]]


def test_declared_tail_recursion_to_depth_10000_completes_and_runaway_exits_five():
    deep = "def down: select(. <= 0), (select(. > 0) | . - 1 | down); down"
    code, values, _ = cli(deep, "10000\n")
    assert code == 0
    assert values == [0]

    code, values, stderr = cli("def f: 1 + f; f", "null\n")
    assert code == 5
    assert values == []
    assert "Traceback" not in stderr

    code, values, _ = cli("def f(x): x; f", "null\n")
    assert code == 3
    assert values == []


def test_declared_corpus_functions_redefinition_closure_per_use_and_map():
    assert run("def f(a;b): a + b; f(1;2)", None) == [3]
    assert run("def f: 1; def f: 2; f", None) == [2]
    assert run("def id(x): x; [id(1,2)]", None) == [[1, 2]]
    assert run("def f(x): x | x; 3 | f(. + 1)", None) == [5]
    assert run("map(. == 1)", [1, 2, 1]) == [[True, False, True]]


# ----- definitions and scope ------------------------------------------------------------------


def test_a_definition_is_visible_to_the_rest_of_its_query_only():
    assert run("(def f: 2; f), (def f: 3; f)", None) == [2, 3]
    assert run("def f: 1; (def f: 2; f), f", None) == [2, 1]


def test_a_later_redefinition_does_not_change_an_earlier_body():
    assert run("def f: 1; def g: f; def f: 2; g", None) == [1]


def test_functions_are_identified_by_name_and_arity():
    assert run("def f: 1; def f(x): x + f; f(10)", None) == [11]
    assert run("def f(x): x; def f: 4; [f, f(5)]", None) == [[4, 5]]


def test_a_user_definition_overrides_a_builtin_of_the_same_arity():
    assert run("def not: 5; not", None) == [5]
    assert run("def empty: 1; [empty]", None) == [[1]]


def test_an_earlier_body_keeps_the_builtin_it_saw():
    # g was defined before the user empty, so its body still refers to the builtin empty/0.
    assert run("def g: empty; def empty: 1; [g, empty]", None) == [[1]]


def test_the_closure_sees_the_callers_variables_not_the_callees():
    assert run("5 as $v | def f(g): 1 as $v | g; f($v)", None) == [5]


def test_a_parameter_named_like_a_builtin_shadows_it():
    assert run("def g(empty): empty; [g(1, 2)]", None) == [[1, 2]]


def test_a_parameter_named_like_its_own_function_shadows_it():
    assert run("def f(f): f; 3 | f(. + 1)", None) == [4]


# ----- parameters: closures and $name -----------------------------------------------------------


def test_a_filter_parameter_is_re_evaluated_against_the_input_at_each_use():
    assert run("3 | def f(g): (1, 2) | g; f(. * 10)", None) == [10, 20]


def test_a_filter_parameter_keeps_generator_order_and_multiplicity():
    assert run("def f(g): g, g; [f(1, 2)]", None) == [[1, 2, 1, 2]]


def test_a_value_parameter_is_also_usable_as_a_filter():
    assert run("5 | def f($a): [$a, a]; f(. * 2)", None) == [[10, 10]]


def test_value_parameters_form_a_cartesian_product_with_the_first_outermost():
    assert run("def f($a; $b): [$a, $b]; f(1, 2; 3)", None) == [[1, 3], [2, 3]]
    assert run("def f($a; $b): [$a, $b]; f(1; 3, 4)", None) == [[1, 3], [1, 4]]


def test_a_value_parameter_runs_the_body_once_per_output_of_its_argument():
    assert run("def f($x): $x; [f(1, 2, 3)]", None) == [[1, 2, 3]]


def test_a_filter_argument_with_no_outputs_makes_the_call_empty():
    assert run("def f(g): g; [f(empty)]", None) == [[]]


# ----- recursion ---------------------------------------------------------------------------------


def test_recursion_keeps_each_calls_own_bindings_and_backtracks_into_them():
    program = "def f($x): $x, (select($x < 3) | f($x + 1)); f(0)"
    assert run(program, None) == [0, 1, 2, 3]


def test_recursive_generator_yields_in_order():
    assert run("def f: ., (select(. < 2) | . + 1 | f); 0 | [f]", None) == [[0, 1, 2]]


def test_a_recursive_call_in_tail_position_completes_at_depth_10000():
    # Stops at 10000: the second branch only continues while the input is below the bound.
    program = "def up: select(. >= 10000), (select(. < 10000) | . + 1 | up); 0 | up"
    code, values, _ = cli(program, "null\n")
    assert code == 0
    assert values == [10000]


@pytest.mark.parametrize(
    "program",
    [
        "def f: f; f",
        "def f: 1 + f; f",
        "def f: 1 | f; f",  # a pipe whose left side is still suspended during the recursion
        "def f: select(true) | f; f",
        "def f($x): f($x); 1 | f(.)",  # a $name argument
        "def f: 1 as $x | f; f",  # an as-binding
    ],
)
def test_runaway_recursion_is_a_runtime_error_with_no_output(program):
    code, values, stderr = cli(program, "null\n")
    assert code == 5
    assert values == []
    assert "Traceback" not in stderr


# ----- path mode -------------------------------------------------------------------------------


def test_path_tracking_continues_through_a_user_function():
    assert paths_of("def f: .a; f", {"a": 1}) == [["a"]]


def test_path_tracking_continues_through_a_filter_argument():
    assert paths_of("def f(g): g; f(.a)", {"a": 1}) == [["a"]]


def test_path_tracking_continues_through_a_value_parameter_body():
    assert paths_of("def f($k): .[$k]; f(\"b\")", {"b": 2}) == [["b"]]


def test_path_mode_of_select_keeps_the_input_path():
    assert paths_of("select(.a)", {"a": 1}) == [[]]


# ----- the prelude: map and select ---------------------------------------------------------------


def test_select_yields_its_input_once_for_each_truthy_output():
    assert run("select(true, true)", 5) == [5, 5]
    assert run("select(1, false, null, \"x\")", 5) == [5, 5]
    assert run("select(false, null)", 5) == []


def test_select_passes_the_input_through_unchanged():
    assert run(".[] | select(. > 1)", [1, 2, 3]) == [2, 3]


def test_map_collects_every_output_in_order():
    assert run("map((., .))", [1, 2]) == [[1, 1, 2, 2]]
    assert run("map(. + 1)", []) == [[]]


def test_map_on_a_non_iterable_raises_a_runtime_error():
    with pytest.raises(JqError):
        run("map(.)", 5)


def test_a_user_function_may_call_the_prelude_map():
    assert run("def inc: map(. + 1); [1, 2] | inc", None) == [[2, 3]]


def test_a_prelude_body_does_not_see_a_user_definition_of_a_name_it_uses():
    # The map body calls its own parameter f; the user f/0 is reached only as the argument.
    assert run("def f: 99; [1, 2] | map(f)", None) == [[99, 99]]


def test_a_user_call_in_a_map_argument_uses_the_user_definition_of_select():
    # The select here is the caller's own call, so the user select/1 overrides the builtin.
    assert run("def select(f): 9; [1, 2] | map(select(. > 1))", None) == [[9, 9]]


def test_user_map_overrides_the_prelude_for_later_references_only():
    # g was defined before the user map, so its body still reaches the prelude map.
    assert run("def g: map(.); def map(f): 7; [([1] | g), ([1] | map(.))]", None) == [[[1], 7]]


# ----- prelude loading -----------------------------------------------------------------------------


def test_an_unreferenced_prelude_entry_is_never_parsed(isolated_prelude):
    isolated_prelude[("broken", 0)] = "def broken: ;"  # would fail to parse if it were loaded
    assert run("1 + 1", None) == [2]


def test_a_referenced_prelude_entry_is_compiled_and_its_dependencies_with_it(isolated_prelude):
    isolated_prelude[("twice_map", 1)] = "def twice_map(f): map(map(f));"
    assert run("twice_map(. + 1)", [[1]]) == [[[2]]]


def test_a_prelude_entry_referenced_only_by_a_user_definition_is_still_loaded():
    assert run("def g: map(. * 2); [1, 2] | g", None) == [[2, 4]]


def test_the_prelude_environment_holds_only_referenced_entries(isolated_prelude):
    isolated_prelude[("never_used", 0)] = "def never_used: ;"
    program = compile_program("map(.)")
    assert program._env.keys() == {("map", 1)}
    assert compile_program("1")._env == {}


# ----- static checks and compile errors -----------------------------------------------------------


@pytest.mark.parametrize(
    "program",
    [
        "def f(x): x; f",  # wrong arity at a call
        "def f: 1; f(1)",  # wrong arity, the defined one
        "def f: g; 1",  # undefined name
        "def f($a): $b; f(1)",  # undefined variable in the body
        "def f(a): a; f(b)",  # undefined name in an argument
    ],
)
def test_wrong_arity_and_undefined_names_are_compile_errors(program):
    with pytest.raises(CompileError):
        compile_program(program)


def test_a_wrong_arity_program_exits_three_through_the_launcher():
    code, _, _ = cli("def f(x): x; f", "null\n")
    assert code == 3


def test_a_def_with_no_main_expression_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("def f: 1;")
