"""BLT-012: input, diagnostics, environment and halting builtins.

In-process tests compile a program and read back its outputs as values, or the ``JqError`` it
raises. Exit statuses, standard error and the stdin stream are read back through the ``./jq``
executable, which is the public interface.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

from jqlang.errors import HaltSignal, JqError
from jqlang.evaluator import compile_program
from jqlang.io_builtins import END, InputSource, MalformedInput

JQ = str(Path(__file__).resolve().parents[1] / "jq")


def run_jq(program: str, payload: str, env: dict | None = None):
    return subprocess.run(
        [JQ, "-c", program],
        input=payload,
        capture_output=True,
        text=True,
        timeout=60,
        env=env,
    )


def values_of(text: str) -> list:
    return [json.loads(line) for line in text.splitlines()]


# --------------------------------------------------------------------------------------------
# InputSource
# --------------------------------------------------------------------------------------------


def test_input_source_yields_values_in_order_then_end():
    source = InputSource("1 2\n3")
    assert [source.read(), source.read(), source.read()] == [1, 2, 3]
    assert source.read() is END


def test_input_source_line_number_counts_newlines_through_trailing_whitespace():
    source = InputSource("1\n2\n3\n")
    assert [source.read() for _ in range(3)] == [1, 2, 3]
    assert source.line_number == 3


def test_input_source_raises_malformed_input_after_the_values_before_it():
    source = InputSource("1 [")
    assert source.read() == 1
    with pytest.raises(MalformedInput):
        source.read()


# --------------------------------------------------------------------------------------------
# input and inputs
# --------------------------------------------------------------------------------------------


def test_input_and_main_loop_share_one_stream_through_the_executable():
    result = run_jq("[., input]", "1\n2\n3\n4\n")
    assert result.returncode == 0
    assert values_of(result.stdout) == [[1, 2], [3, 4]]


def test_inputs_yields_every_remaining_value_without_error():
    result = run_jq("[., inputs]", "1\n2\n3\n")
    assert result.returncode == 0
    assert values_of(result.stdout) == [[1, 2, 3]]


def test_input_with_no_value_left_raises_break_catchable_by_try():
    result = run_jq("try input catch .", "1\n")
    assert result.returncode == 0
    assert values_of(result.stdout) == ["break"]


def test_input_with_no_value_left_is_uncaught_runtime_error():
    result = run_jq("input", "1\n")
    assert result.returncode == 5
    assert result.stdout == ""


def test_input_line_number_is_the_line_where_the_last_value_ends():
    result = run_jq("input_line_number", "1\n2\n3\n")
    assert values_of(result.stdout) == [1, 2, 3]


def test_input_filename_is_null():
    assert outputs_of("input_filename", None) == [None]


def test_malformed_stdin_keeps_earlier_outputs_and_exits_five():
    result = run_jq(".", "1 2 [")
    assert result.returncode == 5
    assert values_of(result.stdout) == [1, 2]


def test_malformed_stdin_read_by_input_exits_five_and_is_not_caught_by_try():
    result = run_jq('try input catch "caught"', "1 [")
    assert result.returncode == 5
    assert result.stdout == ""


# --------------------------------------------------------------------------------------------
# debug, stderr
# --------------------------------------------------------------------------------------------


def test_debug_writes_labelled_compact_value_to_stderr_and_passes_input_through():
    result = run_jq("debug", "5\n")
    assert result.returncode == 0
    assert values_of(result.stdout) == [5]
    assert result.stderr == '["DEBUG:",5]\n'


def test_debug_with_message_writes_message_to_stderr_and_outputs_only_the_input():
    result = run_jq('debug("note")', "5\n")
    assert result.returncode == 0
    assert values_of(result.stdout) == [5]
    assert result.stderr == '["DEBUG:","note"]\n'


def test_stderr_writes_strings_raw_without_newline_and_passes_input_through():
    result = run_jq("stderr", '"hi"\n')
    assert result.returncode == 0
    assert values_of(result.stdout) == ["hi"]
    assert result.stderr == "hi"


def test_stderr_writes_other_values_compactly():
    result = run_jq("stderr", '{"a":1}\n')
    assert result.stderr == '{"a":1}'


# --------------------------------------------------------------------------------------------
# env and $ENV
# --------------------------------------------------------------------------------------------


def test_env_and_dollar_env_yield_the_process_environment(tmp_path):
    env = {**os.environ, "UAT_BLT012_PROBE": "probe-value"}
    result = subprocess.run(
        [JQ, "-c", "env.UAT_BLT012_PROBE, $ENV.UAT_BLT012_PROBE"],
        input="null\n",
        capture_output=True,
        text=True,
        cwd=str(tmp_path),
        env=env,
    )
    assert result.returncode == 0
    assert values_of(result.stdout) == ["probe-value", "probe-value"]


def test_jq_build_configuration_is_an_empty_string():
    assert outputs_of("$JQ_BUILD_CONFIGURATION", None) == [""]


def test_dollar_loc_gives_file_and_line_and_works_as_object_shorthand():
    assert outputs_of("$__loc__", None) == [{"file": "<top-level>", "line": 1}]
    assert outputs_of("{$__loc__}", None) == [{"__loc__": {"file": "<top-level>", "line": 1}}]


# --------------------------------------------------------------------------------------------
# halt and halt_error
# --------------------------------------------------------------------------------------------


def test_halt_stops_remaining_inputs_and_exits_zero_keeping_outputs():
    result = run_jq(".,halt", "1 2 3\n")
    assert result.returncode == 0
    assert values_of(result.stdout) == [1]


def test_halt_inside_try_is_not_caught():
    result = run_jq("try halt catch 2", "1\n")
    assert result.returncode == 0
    assert result.stdout == ""


def test_halt_error_writes_raw_string_and_exits_with_code():
    result = run_jq('try ("boom" | halt_error(7)) catch .', "1\n")
    assert result.returncode == 7
    assert result.stdout == ""
    assert result.stderr == "boom"


def test_halt_error_default_code_is_five_and_writes_compact_non_string():
    result = run_jq("halt_error", "[1]\n")
    assert result.returncode == 5
    assert result.stderr == "[1]"


def test_halt_error_with_non_number_code_is_a_runtime_error_not_a_halt():
    result = run_jq('halt_error("x")', "1\n")
    assert result.returncode == 5


def test_halt_signal_is_not_a_jq_error():
    assert not issubclass(HaltSignal, JqError)


def test_modulemeta_is_a_catchable_runtime_error():
    assert outputs_of('try modulemeta catch "caught"', "c") == ["caught"]
    with pytest.raises(JqError):
        outputs_of("modulemeta", "c")


def outputs_of(program: str, value) -> list:
    return list(compile_program(program).run(value))
