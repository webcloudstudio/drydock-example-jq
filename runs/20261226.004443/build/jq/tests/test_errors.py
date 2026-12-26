import pytest

from jqlib.errors import BreakSignal, HaltSignal, JqCompileError, JqRuntimeError


def test_runtime_error_carries_value_and_exit_status_5():
    payload = {"k": [1.0, None]}
    error = JqRuntimeError(payload)
    assert isinstance(error, Exception)
    assert error.value == payload
    assert error.exit_code == 5


def test_compile_error_carries_message_and_exit_status_3():
    error = JqCompileError("bad")
    assert isinstance(error, Exception)
    assert error.message == "bad"
    assert error.exit_code == 3


def test_break_signal_carries_label():
    assert BreakSignal("out").label == "out"


def test_halt_signal_carries_exit_code_and_message():
    halt = HaltSignal(exit_code=7, message="bye")
    assert halt.exit_code == 7
    assert halt.message == "bye"


def test_halt_signal_defaults_to_zero_and_no_message():
    halt = HaltSignal()
    assert halt.exit_code == 0
    assert halt.message is None


@pytest.mark.parametrize("signal", [BreakSignal, HaltSignal])
def test_control_signals_are_not_jq_errors(signal):
    assert issubclass(signal, Exception)
    assert not issubclass(signal, (JqRuntimeError, JqCompileError))
