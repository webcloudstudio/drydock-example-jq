"""CORE-001: the generator core (jqi.compiler, jqi.builtins, jqi.errors, jqi.ops.arithmetic).

Each test compiles a program, runs it on an input, and compares the returned values with the
expected values. Error tests check the exception type and the value it carries, never a message.
"""

import pytest

from jqi.builtins import lookup, register
from jqi.builtins import registry
from jqi.compiler import Filter, _compile, compile_program
from jqi.errors import BreakSignal, CompileError, HaltSignal, JqError, type_name
from jqi.ops.arithmetic import is_number, negate
from jqi.parser import parse
from jqi.values import JNum


def run(program, value=None):
    return list(compile_program(program)(value))


# --- identity, literals ----------------------------------------------------------------------


def test_identity_yields_its_input_once():
    assert run(".", "s") == ["s"]


def test_identity_yields_a_structured_input_unchanged():
    assert run(".", {"a": [1, None]}) == [{"a": [1, None]}]


def test_literal_number_yields_its_value():
    assert run("1") == [1]


def test_literal_number_keeps_its_source_spelling():
    (only,) = run("1.50")
    assert isinstance(only, JNum)
    assert only.literal == "1.50"


def test_literal_string_ignores_its_input():
    assert run('"x"', "ignored") == ["x"]


@pytest.mark.parametrize("program, expected", [("true", True), ("false", False), ("null", None)])
def test_literal_keyword_yields_its_value(program, expected):
    (only,) = run(program)
    assert only is expected


def test_boolean_literal_is_not_a_number():
    (only,) = run("true")
    assert type_name(only) == "boolean"


def test_each_literal_in_a_comma_sequence_is_yielded_in_order():
    assert run("true, false, null") == [True, False, None]


# --- empty -----------------------------------------------------------------------------------


def test_empty_yields_nothing():
    assert run("empty", "s") == []


def test_empty_in_a_collection_gives_an_empty_array():
    assert run("[empty]", "s") == [[]]


def test_empty_in_a_comma_sequence_contributes_nothing():
    assert run("1, empty, 2") == [1, 2]


def test_empty_in_a_pipe_yields_nothing_for_every_input():
    assert run("(1, 2) | empty") == []


# --- pipe ------------------------------------------------------------------------------------


def test_pipe_runs_the_right_side_once_per_left_output():
    assert run('("a","b") | (., "z")') == ["a", "z", "b", "z"]


def test_pipe_of_identity_is_identity():
    assert run(". | .", "s") == ["s"]


def test_pipe_of_two_comma_streams_multiplies_them():
    assert run("(.,.) | (.,.)", "s") == ["s"] * 4


def test_pipe_feeds_each_output_into_the_right_side():
    assert run("1, 2 | -.") == [-1, -2]


def test_pipe_chains_each_output_through_both_stages():
    assert run("1, 2 | - - .") == [1, 2]


# --- comma -----------------------------------------------------------------------------------


def test_comma_yields_left_then_right():
    assert run("1, 2, 3") == [1, 2, 3]


def test_comma_of_identity_yields_the_input_twice():
    assert run(".,.", "s") == ["s", "s"]


def test_comma_with_a_nested_comma_keeps_order():
    assert run("1, (2, 3), 4") == [1, 2, 3, 4]


# --- array collection ------------------------------------------------------------------------


def test_empty_brackets_collect_an_empty_array():
    assert run("[]", "s") == [[]]


def test_collection_gathers_every_output_into_one_array():
    assert run("[.,.]", "s") == [["s", "s"]]


def test_collection_of_a_stream_keeps_order():
    assert run("[1, 2, 3]") == [[1, 2, 3]]


def test_nested_collection_is_an_array_inside_an_array():
    assert run("[[2]]") == [[[2]]]


def test_collection_of_nothing_is_an_empty_array_not_no_output():
    assert run("[empty]") == [[]]


def test_collection_of_a_piped_stream_is_one_array():
    assert run("[(1, 2) | -.]") == [[-1, -2]]


# --- negation --------------------------------------------------------------------------------


def test_negation_of_a_positive_number():
    assert run("-1") == [-1]


def test_double_negation_restores_the_number():
    assert run("- - 1") == [1]


def test_negation_of_zero_is_zero():
    (only,) = run("-0")
    assert only == 0
    assert is_number(only)


def test_negation_of_an_input_number():
    assert run("-.", 4.0) == [-4]


def test_negation_yields_a_plain_float_without_a_source_spelling():
    (only,) = run("-1.50")
    assert type(only) is float
    assert only == -1.5


def test_negation_of_a_string_raises():
    with pytest.raises(JqError):
        run("-.", "s")


def test_negation_of_null_raises():
    with pytest.raises(JqError):
        run("-null")


def test_negation_of_a_boolean_raises_because_a_boolean_is_not_a_number():
    with pytest.raises(JqError):
        run("-true")


def test_negation_of_an_array_raises():
    with pytest.raises(JqError):
        run("-[1]")


def test_negation_applies_to_each_output_in_order():
    assert run("-(1, 2, 3)") == [-1, -2, -3]


def test_negate_helper_rejects_a_bool_even_though_bool_is_an_int_subclass():
    with pytest.raises(JqError):
        negate(True)


# --- laziness and partial output -------------------------------------------------------------


def test_a_value_yielded_before_a_later_error_is_delivered():
    outputs = compile_program('"a", -.')("s")
    assert next(outputs) == "a"
    with pytest.raises(JqError):
        next(outputs)


def test_consumer_can_stop_before_a_later_error_is_evaluated():
    outputs = compile_program("1, -.")("s")
    assert next(outputs) == 1
    outputs.close()


def test_pipe_delivers_outputs_before_a_later_error():
    outputs = compile_program('("a", 1) | (., -.)')(None)
    assert next(outputs) == "a"
    with pytest.raises(JqError):
        next(outputs)


def test_program_is_reusable_for_each_input():
    program = compile_program(".")
    assert list(program("a")) == ["a"]
    assert list(program("b")) == ["b"]


def test_program_is_compiled_once_and_yields_lazily():
    program = compile_program("1, 2")
    stream = program(None)
    assert next(stream) == 1
    assert next(stream) == 2


# --- compile errors --------------------------------------------------------------------------


@pytest.mark.parametrize("program", ["nosuch", "nosuch(1)", "empty(.)", "length(1, 2, 3)"])
def test_unregistered_name_or_arity_is_a_compile_error(program):
    with pytest.raises(CompileError):
        compile_program(program)


def test_unbound_variable_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program("$nope")


def test_unimplemented_node_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program('"\\(1)"')


def test_syntax_error_is_a_compile_error_raised_at_compile_time():
    with pytest.raises(CompileError):
        compile_program("1 +")


def test_module_without_imports_compiles_to_its_body():
    assert run("module {}; 3") == [3]


def test_module_with_imports_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program('import "a" as a; 1')


def test_include_directive_is_a_compile_error():
    with pytest.raises(CompileError):
        compile_program('include "a"; 1')


# --- path mode (contract used by PATH-001) ----------------------------------------------------


def _paths(program, value, path=()):
    return list(_compile(parse(program)).paths(value, path, {}))


def test_identity_path_mode_yields_the_input_with_its_path():
    assert _paths(".", "s", ("k",)) == [("s", ("k",))]


def test_literal_path_mode_yields_its_output_without_a_path():
    assert _paths("1", "s") == [(1, None)]


def test_pipe_path_mode_threads_the_path_through_identity():
    assert _paths(". | .", {"a": 1}, ("x",)) == [({"a": 1}, ("x",))]


def test_pipe_path_mode_drops_the_path_after_a_literal():
    assert _paths(". | 1", "s", ()) == [(1, None)]


def test_comma_path_mode_concatenates_both_sides():
    assert _paths(". , 1", "s", ()) == [("s", ()), (1, None)]


def test_empty_path_mode_yields_nothing():
    assert _paths("empty", "s") == []


def test_compiled_filter_exposes_values_and_paths():
    compiled = _compile(parse("."))
    assert isinstance(compiled, Filter)
    assert list(compiled.values("s", {})) == ["s"]


# --- builtin registry -----------------------------------------------------------------------


class _Constant:
    def values(self, args, value, env):
        yield "constant"


@pytest.fixture
def scratch_builtin():
    key = ("core_test_scratch", 1)
    yield key
    registry._REGISTRY.pop(key, None)


def test_lookup_of_an_unknown_name_and_arity_is_none():
    assert lookup("definitely_not_a_builtin", 0) is None


def test_registered_builtin_is_found_by_name_and_arity(scratch_builtin):
    impl = _Constant()
    register(scratch_builtin[0], scratch_builtin[1], impl)
    assert lookup(scratch_builtin[0], scratch_builtin[1]) is impl


def test_lookup_distinguishes_arity(scratch_builtin):
    register(scratch_builtin[0], scratch_builtin[1], _Constant())
    assert lookup(scratch_builtin[0], 2) is None


def test_registering_the_same_key_twice_is_an_error(scratch_builtin):
    register(scratch_builtin[0], scratch_builtin[1], _Constant())
    with pytest.raises(ValueError):
        register(scratch_builtin[0], scratch_builtin[1], _Constant())


def test_empty_is_registered_with_arity_zero():
    assert lookup("empty", 0) is not None


def test_a_registered_builtin_is_callable_from_a_program(scratch_builtin):
    register(scratch_builtin[0], scratch_builtin[1], _Constant())
    assert run("core_test_scratch(.)", "s") == ["constant"]


# --- error values and control signals ---------------------------------------------------------


def test_jq_error_carries_the_value_it_was_given():
    assert JqError("s").value == "s"


def test_jq_error_carries_a_structured_value():
    assert JqError({"a": [1]}).value == {"a": [1]}


def test_jq_error_str_is_the_message_for_a_string_value():
    assert str(JqError("boom")) == "boom"


def test_break_signal_carries_its_label():
    token = object()
    assert BreakSignal(token).label is token


def test_halt_signal_carries_its_exit_status():
    assert HaltSignal(5).status == 5


def test_halt_and_break_are_not_runtime_errors():
    assert not issubclass(HaltSignal, JqError)
    assert not issubclass(BreakSignal, JqError)


@pytest.mark.parametrize(
    "value, name",
    [(None, "null"), (True, "boolean"), (False, "boolean"), (1.0, "number"), (JNum(2.0, "2"), "number"),
     ("s", "string"), ([], "array"), ({}, "object")],
)
def test_type_name_of_each_jq_type(value, name):
    assert type_name(value) == name
