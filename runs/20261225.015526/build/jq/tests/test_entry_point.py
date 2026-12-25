"""HARN-002: the ``jq`` executable's stdin, stdout and exit-status contract.

Most tests run the real root executable as a subprocess and read back its exit status and parsed
standard output. The internal-failure tests call ``jqi.cli.main`` in process with a patched
collaborator, because the failure cannot be provoked from the outside without a real defect.
"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

import pytest

from jqi import cli

ROOT = Path(__file__).resolve().parent.parent
JQ = str(ROOT / "jq")


def run(args, stdin=""):
    with tempfile.TemporaryDirectory() as cwd:
        result = subprocess.run(
            [JQ, *args],
            input=stdin,
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=60,
        )
    return result.returncode, result.stdout, result.stderr


def parsed(stdout):
    return [json.loads(line) for line in stdout.splitlines()]


# --- the executable itself -------------------------------------------------------------------


def test_executable_is_present_and_executable_at_root():
    assert JQ and os.path.isfile(JQ)
    assert os.access(JQ, os.X_OK)


def test_executable_selects_python3_shebang():
    first = Path(JQ).read_text(encoding="utf-8").splitlines()[0]
    assert first == "#!/usr/bin/env python3"


def test_executable_delegates_to_jqi_cli_main():
    # Importing the package from a copy of the script's location must find jqi beside it.
    code, out, _ = run(["-c", "."], "1")
    assert code == 0 and parsed(out) == [1]


# --- the stdin / stdout contract -------------------------------------------------------------


def test_identity_writes_each_input_value_as_one_compact_line():
    code, out, _ = run(["-c", "."], '"a"\n"b"\n')
    assert code == 0
    assert parsed(out) == ["a", "b"]
    assert out.splitlines() == ['"a"', '"b"']


def test_each_output_is_a_separate_line_in_order():
    code, out, _ = run(["-c", "1, 2, 3"], "null")
    assert code == 0
    assert parsed(out) == [1, 2, 3]
    assert out.splitlines() == ["1", "2", "3"]


def test_empty_stdin_produces_no_output_and_exits_zero():
    code, out, err = run(["-c", "."], "")
    assert code == 0
    assert parsed(out) == []


def test_whitespace_only_stdin_produces_no_output_and_exits_zero():
    code, out, _ = run(["-c", "."], "  \n\t\n")
    assert code == 0
    assert parsed(out) == []


def test_program_runs_once_per_input_value_including_adjacent_values():
    code, out, _ = run(["-c", "."], '1 2 "x"[3]')
    assert code == 0
    assert parsed(out) == [1, 2, "x", [3]]


def test_non_ascii_output_is_utf8_regardless_of_locale():
    code, out, _ = run(["-c", "."], json.dumps("héllo ✓"))
    assert code == 0
    assert parsed(out) == ["héllo ✓"]


# --- bad invocation: exit 2 ------------------------------------------------------------------


@pytest.mark.parametrize("args", [[], ["."], ["-c"], ["-c", ".", "extra"], ["-r", "."]])
def test_bad_invocation_exits_two_with_usage_and_no_output(args):
    code, out, err = run(args, "")
    assert code == 2
    assert out == ""
    assert err.strip()


def test_bad_invocation_does_not_read_stdin_into_output():
    code, out, _ = run(["-r", "."], '"x"')
    assert code == 2
    assert out == ""


# --- compile error: exit 3 -------------------------------------------------------------------


@pytest.mark.parametrize("program", ["(", "1 +", "}"])
def test_compile_error_exits_three_before_reading_input(program):
    code, out, err = run(["-c", program], "{")
    assert code == 3
    assert out == ""
    assert err.strip()


def test_compile_error_writes_no_output_even_with_valid_input():
    code, out, err = run(["-c", "("], '"valid"')
    assert code == 3
    assert parsed(out) == []
    assert len(err.strip().splitlines()) == 1


# --- runtime error: exit 5 -------------------------------------------------------------------


def test_runtime_error_keeps_earlier_output_and_exits_five():
    code, out, err = run(["-c", "., -."], json.dumps("x"))
    assert code == 5
    assert parsed(out) == ["x"]
    assert err.strip()


def test_runtime_error_stops_processing_later_values():
    code, out, _ = run(["-c", "-."], "1 \"x\" 2")
    assert code == 5
    assert parsed(out) == [-1]


def test_runtime_error_diagnostic_is_one_line():
    code, _, err = run(["-c", "-."], '"x"')
    assert code == 5
    assert len(err.strip().splitlines()) == 1


# --- malformed input: exit 5 -----------------------------------------------------------------


def test_malformed_input_exits_five_with_one_line_diagnostic():
    code, out, err = run(["-c", "."], "{")
    assert code == 5
    assert parsed(out) == []
    assert len(err.strip().splitlines()) == 1


def test_malformed_input_after_valid_values_keeps_their_output():
    code, out, _ = run(["-c", "."], '1 2 {')
    assert code == 5
    assert parsed(out) == [1, 2]


def test_non_utf8_input_exits_five():
    with tempfile.TemporaryDirectory() as cwd:
        result = subprocess.run(
            [JQ, "-c", "."],
            input=b'"\xff"',
            capture_output=True,
            cwd=cwd,
            timeout=60,
        )
    assert result.returncode == 5
    assert result.stdout == b""


# --- in-process: internal failures become one diagnostic line, exit 5 -----------------------


@pytest.mark.parametrize("failure", [RecursionError("depth"), RuntimeError("boom")])
def test_internal_failure_during_compile_exits_five_with_one_line(failure):
    err = io.StringIO()
    with mock.patch("jqi.cli.compile_program", side_effect=failure):
        with contextlib.redirect_stderr(err):
            code = cli.main(["-c", "."])
    assert code == 5
    assert len(err.getvalue().strip().splitlines()) == 1


def test_internal_failure_during_evaluation_exits_five_with_one_line():
    def exploding_program(value):
        raise RecursionError("depth")
        yield  # pragma: no cover

    err = io.StringIO()
    stdin = io.TextIOWrapper(io.BytesIO(b"1"), encoding="utf-8")
    with mock.patch("jqi.cli.compile_program", return_value=exploding_program):
        with mock.patch("sys.stdin", stdin), contextlib.redirect_stderr(err):
            code = cli.main(["-c", "."])
    assert code == 5
    assert len(err.getvalue().strip().splitlines()) == 1


def test_usage_returns_two_in_process_and_writes_nothing_to_stdout(capsys):
    assert cli.main(["-r", "."]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.strip()


def test_main_returns_the_status_of_the_worker_thread():
    # A runtime error in the worker must reach main as its return value, not as an exception.
    with mock.patch.object(cli.sys, "stdin", io.TextIOWrapper(io.BytesIO(b'"x"'), encoding="utf-8")):
        assert cli.main(["-c", "-."]) == 5


# --- stack and recursion ---------------------------------------------------------------------


def test_evaluation_runs_on_a_worker_thread():
    seen = []

    def spy(program_text):
        import threading

        seen.append(threading.current_thread().name)
        return 0

    with mock.patch.object(cli, "_run", side_effect=spy):
        assert cli.main(["-c", "."]) == 0
    assert seen == ["jq-evaluation"]


def test_recursion_limit_is_raised_for_evaluation():
    with mock.patch.object(cli, "_run", return_value=0):
        cli.main(["-c", "."])
    assert sys.getrecursionlimit() >= 10_000
