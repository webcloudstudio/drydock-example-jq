"""End-to-end tests: run the ./jq executable and read back its exit status and stdout.

Negative paths are asserted on exit status and on the absence of output. Run-time failure
behaviour is also driven in-process through ``jqlang.cli._evaluate`` with a scripted filter.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
from pathlib import Path

import pytest

from jqlang import cli
from jqlang.errors import JqError
from jqlang.evaluator import Program, compile_program
from jqlang.values import MAX_DEPTH

APP_ROOT = Path(__file__).resolve().parents[1]
JQ = str(APP_ROOT / "jq")


def run_jq(args, data: bytes, cwd):
    return subprocess.run(
        [JQ, *args],
        input=data,
        capture_output=True,
        cwd=str(cwd),
        timeout=120,
    )


def lines_of(result) -> list[str]:
    text = result.stdout.decode("utf-8")
    assert text == "" or text.endswith("\n"), text
    return text.splitlines()


@pytest.fixture
def scratch(tmp_path):
    """An unrelated working directory, so nothing depends on the current directory."""
    return tmp_path


def test_identity_writes_one_compact_line_per_input(scratch):
    result = run_jq(["-c", "."], b'{"b":[1,true,null],"a":{"c":"x"}}\n[]\n"s"\n', scratch)
    assert result.returncode == 0
    assert lines_of(result) == ['{"b":[1,true,null],"a":{"c":"x"}}', "[]", '"s"']


@pytest.mark.parametrize("prefix", [b"", b"\xef\xbb\xbf"])
def test_leading_byte_order_mark_is_ignored(scratch, prefix):
    result = run_jq(["-c", "."], prefix + b"[1, 2]", scratch)
    assert result.returncode == 0
    assert lines_of(result) == ["[1,2]"]


def test_identity_round_trips_escapes_and_unicode(scratch):
    text = '"caf\\u00e9 \\"q\\" \\\\ \\n \\ud83d\\ude00"'
    result = run_jq(["-c", "."], text.encode("utf-8"), scratch)
    assert result.returncode == 0
    (line,) = lines_of(result)
    assert json.loads(line) == json.loads(text)


def test_numbers_keep_their_input_literal(scratch):
    result = run_jq(["-c", "."], b"[1.50, 1e2, .5]", scratch)
    assert result.returncode == 0
    assert lines_of(result) == ["[1.50,1e2,0.5]"]


def test_empty_input_produces_no_output_and_succeeds(scratch):
    result = run_jq(["-c", "."], b"", scratch)
    assert result.returncode == 0
    assert result.stdout == b""


def test_nesting_at_the_limit_round_trips(scratch):
    nested = "[" * MAX_DEPTH + "]" * MAX_DEPTH
    result = run_jq(["-c", "."], nested.encode("ascii"), scratch)
    assert result.returncode == 0
    assert lines_of(result) == [nested]


def test_far_deeper_input_exits_five_without_a_crash(scratch):
    deep = ("[" * 100000 + "]" * 100000).encode("ascii")
    result = run_jq(["-c", "."], deep, scratch)
    assert result.returncode == 5
    assert result.stdout == b""


def test_values_before_malformed_input_are_kept_and_the_run_exits_five(scratch):
    result = run_jq(["-c", "."], b"1 2 [", scratch)
    assert result.returncode == 5
    assert lines_of(result) == ["1", "2"]


def test_invalid_utf8_input_exits_five(scratch):
    result = run_jq(["-c", "."], b'"\xff"', scratch)
    assert result.returncode == 5
    assert result.stdout == b""


@pytest.mark.parametrize("program", ["}", "1 +", 'include "a"; .'])
def test_program_that_does_not_compile_exits_three_with_no_output(scratch, program):
    result = run_jq(["-c", program], b"null", scratch)
    assert result.returncode == 3
    assert result.stdout == b""


def test_compile_failure_is_reported_before_malformed_input_is_read(scratch):
    result = run_jq(["-c", "}"], b"}", scratch)
    assert result.returncode == 3


def test_missing_program_is_a_usage_error(scratch):
    result = run_jq(["-c"], b"null", scratch)
    assert result.returncode == 2
    assert result.stdout == b""


def test_unsupported_option_is_a_usage_error(scratch):
    result = run_jq(["-r", "."], b"null", scratch)
    assert result.returncode == 2


def test_executable_runs_from_an_unrelated_directory(tmp_path):
    other = tmp_path / "elsewhere"
    other.mkdir()
    result = run_jq(["-c", "."], b"[3]", other)
    assert result.returncode == 0
    assert lines_of(result) == ["[3]"]


def test_executable_is_marked_executable():
    assert os.access(JQ, os.X_OK)


def test_no_traceback_escapes_on_a_run_time_style_failure(scratch):
    result = run_jq(["-c", "."], b"[" * 20000, scratch)
    assert result.returncode == 5
    assert b"Traceback" not in result.stderr


# --------------------------------------------------------------------------------------------
# In-process: a run-time failure partway through the inputs
# --------------------------------------------------------------------------------------------


def _failing_on_string(value, env):
    if value == "bad":
        raise JqError("cannot use bad")
    yield value


def test_run_time_error_is_reported_and_later_inputs_still_run():
    stdin = io.BytesIO(b'1 "bad" 2')
    stdout = io.BytesIO()
    status = cli._evaluate(Program(_failing_on_string), stdin, stdout)
    assert status == 5
    assert stdout.getvalue().decode("utf-8").splitlines() == ["1", "2"]


def test_unexpected_exception_exits_five_instead_of_propagating():
    def crashing(value, env):
        raise RecursionError("simulated resource failure")
        yield  # pragma: no cover

    stdout = io.BytesIO()
    status = cli._evaluate(Program(crashing), io.BytesIO(b"1"), stdout)
    assert status == 5
    assert stdout.getvalue() == b""


def test_identity_program_through_the_evaluate_function():
    stdout = io.BytesIO()
    status = cli._evaluate(compile_program("."), io.BytesIO(b"[1] {}"), stdout)
    assert status == 0
    assert stdout.getvalue() == b"[1]\n{}\n"
