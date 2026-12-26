"""Tests for the generator evaluation contract and the identity program."""

from __future__ import annotations

import inspect

import pytest

from jqlang.errors import BreakSignal, CompileError, ControlSignal, HaltSignal, JqError
from jqlang.evaluator import Program, compile_program


def test_identity_compiles_to_a_program():
    assert isinstance(compile_program("."), Program)


def test_identity_tolerates_surrounding_whitespace():
    assert list(compile_program(" .\n").run(5)) == [5]


@pytest.mark.parametrize(
    "value",
    [None, True, 0, -1.5, "text", [], {}, {"a": [1, 2]}, [[{"b": None}]]],
)
def test_identity_yields_exactly_the_input_once(value):
    assert list(compile_program(".").run(value)) == [value]


def test_identity_yields_the_input_object_itself():
    value = {"a": [1, 2]}
    (output,) = compile_program(".").run(value)
    assert output is value


def test_run_returns_an_ordered_iterator_that_is_its_own_iterator():
    stream = compile_program(".").run({"a": [1, 2]})
    assert iter(stream) is stream
    assert inspect.isgenerator(stream)


def test_run_is_lazy_and_a_consumer_can_stop_early():
    stream = compile_program(".").run(1)
    assert next(stream) == 1
    with pytest.raises(StopIteration):
        next(stream)


@pytest.mark.parametrize(
    "source",
    ["}", 'include "a"; .', "$x", "1 .", "1 +"],
)
def test_other_programs_are_rejected_at_compile_time(source):
    with pytest.raises(CompileError) as excinfo:
        compile_program(source)
    assert excinfo.value.message


def test_compile_error_is_distinct_from_a_run_time_error():
    assert not issubclass(CompileError, JqError)
    assert not issubclass(JqError, CompileError)


def test_jq_error_carries_its_raised_value():
    error = JqError("boom")
    assert error.value == "boom"
    assert JqError({"code": 1}).value == {"code": 1}


def test_control_signals_are_not_jq_errors():
    assert issubclass(BreakSignal, ControlSignal)
    assert issubclass(HaltSignal, ControlSignal)
    assert not issubclass(ControlSignal, JqError)
    assert not issubclass(BreakSignal, JqError)
    assert not issubclass(HaltSignal, JqError)


def test_break_signal_keeps_its_label_and_halt_keeps_its_code():
    assert BreakSignal("out").label == "out"
    assert HaltSignal(3).code == 3
    assert HaltSignal().code == 0


def test_a_filter_can_raise_after_yielding_earlier_outputs():
    def failing(value, env):
        yield value
        raise JqError("later failure")

    stream = Program(failing).run(7)
    assert next(stream) == 7
    with pytest.raises(JqError) as excinfo:
        next(stream)
    assert excinfo.value.value == "later failure"
