"""Command interface (jqi.cli and the ./jq launcher).

Every test acts on the system (runs ``main`` or the launcher), reads the outputs back as parsed
JSON, and compares them with an expected value or status code. The four declared acceptance
assertions of FEATURE-CommandInterface.md are mirrored first. Failure is observed through exit
statuses and the parsed output; stderr is only checked for presence, never for message wording.
"""

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parent.parent
JQ = APP / "jq"

sys.path.insert(0, str(APP))

from jqi.cli import main  # noqa: E402
from jqi.interp import Halt, JqError, register_builtin  # noqa: E402


def run_main(args, text, stdin_obj=None):
    """Run ``main`` in process; return (exit code, stdout text, stderr text)."""
    out, err = io.StringIO(), io.StringIO()
    stdin = stdin_obj if stdin_obj is not None else io.StringIO(text)
    code = main(list(args), stdin=stdin, stdout=out, stderr=err)
    return code, out.getvalue(), err.getvalue()


def json_lines(text):
    return [json.loads(line) for line in text.splitlines()]


def run_jq(args, text="", env=None):
    """Run the ./jq launcher as a process from the application root."""
    return subprocess.run(
        [str(JQ), *args],
        input=text.encode("utf-8") if isinstance(text, str) else text,
        capture_output=True,
        cwd=APP,
        env=os.environ.copy() if env is None else env,
    )


# ----- register probe builtins once (unique names; the registry is process-wide) -------------


def _probe_halt(value, args, context):
    raise Halt(7)
    yield  # pragma: no cover - makes this a generator


def _probe_take(value, args, context):
    yield next(context.inputs)


def _probe_gate(value, args, context):
    if value == 2:
        raise Halt(4, "stop\n")
    yield value


def _probe_halt_message(value, args, context):
    raise Halt(3, "bye\n")
    yield  # pragma: no cover


def _probe_crash(value, args, context):
    raise RuntimeError("kaboom")
    yield  # pragma: no cover


def _probe_fail_on_two(value, args, context):
    if value == 2:
        raise JqError("x")
    yield value


def _probe_raise_object(value, args, context):
    raise JqError({"a": 1})
    yield  # pragma: no cover


register_builtin("cli_probe_halt", 0, _probe_halt)
register_builtin("cli_probe_take", 0, _probe_take)
register_builtin("cli_probe_gate", 0, _probe_gate)
register_builtin("cli_probe_halt_message", 0, _probe_halt_message)
register_builtin("cli_probe_crash", 0, _probe_crash)
register_builtin("cli_probe_fail_on_two", 0, _probe_fail_on_two)
register_builtin("cli_probe_raise_object", 0, _probe_raise_object)


# ----- declared acceptance assertions (mirrored) ---------------------------------------------


def test_ac_stream_and_output_in_order_and_blank_input_and_bom():
    values = [{"a": 1, "b": [2, 3]}, [4, 5], "x", None]
    text = "\n".join(json.dumps(v, indent=2) for v in values)
    result = run_jq(["-c", "."], text)
    assert result.returncode == 0
    assert [json.loads(line) for line in result.stdout.decode().splitlines()] == values

    for blank in ("", "  \n\t\n"):
        result = run_jq(["-c", "."], blank)
        assert result.returncode == 0
        assert result.stdout == b""

    result = run_jq(["-c", "."], "\ufeff" + json.dumps(values[0]))
    assert result.returncode == 0
    assert json.loads(result.stdout.decode()) == values[0]


def test_ac_exit_codes_compile_runtime_input_and_usage():
    result = run_jq(["-c", "%::wat"], "{")
    assert result.returncode == 3
    assert result.stdout == b""
    assert result.stderr != b""

    result = run_jq(["-c", ".a"], '{"a":1} 5 {"a":2}')
    assert result.returncode == 5
    assert json_lines(result.stdout.decode()) == [1]
    assert b"Traceback" not in result.stderr

    result = run_jq(["-c", "."], "1 {")
    assert result.returncode == 5
    assert json_lines(result.stdout.decode()) == [1]
    assert result.stderr != b""

    for args in ([], ["."], ["-c"], ["-c", ".", "extra"]):
        result = run_jq(args, "1")
        assert result.returncode == 2
        assert result.stdout == b""
        assert result.stderr != b""


def test_ac_interpreter_selection_ignores_unrelated_python_on_path(tmp_path):
    fake = tmp_path / "fake"
    fake.mkdir()
    for name in ("python", "python3"):
        script = fake / name
        script.write_text("#!/bin/sh\nexit 99\n")
        script.chmod(0o755)
    env = {**os.environ, "PATH": str(fake) + os.pathsep + os.environ["PATH"]}
    result = subprocess.run(
        [str(JQ), "-c", "."], input=b"1", capture_output=True, cwd=APP, env=env
    )
    assert result.returncode == 0
    assert json.loads(result.stdout) == 1

    bare = tmp_path / "bare"
    bare.mkdir()
    shutil.copy2(JQ, bare / "jq")
    shutil.copytree(APP / "jqi", bare / "jqi", ignore=shutil.ignore_patterns("__pycache__"))
    result = subprocess.run(
        [str(bare / "jq"), "-c", "."], input=b"1", capture_output=True, env=env
    )
    assert result.returncode == 2
    assert result.stdout == b""
    assert b".venv" in result.stderr


def test_ac_halt_sets_status_and_filters_share_the_input_iterator():
    code, out, err = run_main(["-c", "cli_probe_halt"], "1 2")
    assert code == 7
    assert out == ""

    code, out, err = run_main(["-c", "cli_probe_take"], "1 2 3 4")
    assert code == 0
    assert json_lines(out) == [2, 4]


def test_ac_deep_recursion_over_nested_input_completes():
    depth = 5000
    result = subprocess.run(
        [str(JQ), "-c", ".. | empty"],
        input=("[" * depth + "]" * depth).encode(),
        capture_output=True,
        cwd=APP,
    )
    assert result.returncode == 0
    assert result.stdout == b""


# ----- supporting behaviour ------------------------------------------------------------------


@pytest.mark.parametrize("text", ["", " \n\t ", "\n"])
def test_empty_or_whitespace_input_yields_no_output(text):
    code, out, _ = run_main(["-c", "."], text)
    assert code == 0
    assert out == ""


def test_each_output_is_one_compact_line_in_order():
    code, out, _ = run_main(["-c", ".[]"], "[1,[2],{\"k\":\"v\"}]")
    assert code == 0
    assert out.splitlines() == ["1", "[2]", '{"k":"v"}']
    assert json_lines(out) == [1, [2], {"k": "v"}]


def test_byte_order_mark_is_ignored_in_process():
    code, out, _ = run_main(["-c", "."], "\ufeff{\"a\":1}")
    assert code == 0
    assert json_lines(out) == [{"a": 1}]


def test_compile_error_exits_3_without_reading_stdin():
    class ExplodingInput(io.StringIO):
        def read(self, *args):  # the program must be rejected before any input is read
            raise AssertionError("stdin was read before compilation")

    code, out, err = run_main(["-c", "%::wat"], "", stdin_obj=ExplodingInput())
    assert code == 3
    assert out == ""
    assert err != ""


def test_runtime_error_keeps_earlier_output_and_stops():
    code, out, err = run_main(["-c", "cli_probe_fail_on_two"], "1 2 3")
    assert code == 5
    assert json_lines(out) == [1]
    assert err != ""


def test_malformed_input_keeps_earlier_outputs():
    code, out, err = run_main(["-c", "."], "1 2 {")
    assert code == 5
    assert json_lines(out) == [1, 2]
    assert err != ""


def test_uncaught_error_with_non_string_value_exits_5():
    code, out, err = run_main(["-c", "cli_probe_raise_object"], "1")
    assert code == 5
    assert out == ""
    assert err != ""


@pytest.mark.parametrize("args", [[], ["."], ["-c"], ["-c", ".", "extra"], ["-x", "."]])
def test_bad_arguments_exit_2_and_write_nothing_to_stdout(args):
    code, out, err = run_main(args, "1")
    assert code == 2
    assert out == ""
    assert err != ""


def test_halt_message_is_written_raw_and_status_kept():
    code, out, err = run_main(["-c", "cli_probe_halt_message"], "1")
    assert code == 3
    assert out == ""
    assert err == "bye\n"


def test_halt_keeps_outputs_written_before_it():
    code, out, err = run_main(["-c", "cli_probe_gate"], "1 2 3")
    assert code == 4
    assert json_lines(out) == [1]
    assert err == "stop\n"


def test_unexpected_internal_failure_exits_5_with_one_line_diagnostic():
    code, out, err = run_main(["-c", "cli_probe_crash"], "1")
    assert code == 5
    assert out == ""
    assert len(err.splitlines()) == 1


def test_run_leaves_recursion_limit_and_thread_stack_size_unchanged():
    limit = sys.getrecursionlimit()
    stack = threading.stack_size()
    run_main(["-c", "."], "1")
    assert sys.getrecursionlimit() == limit
    assert threading.stack_size() == stack


def test_non_ascii_text_round_trips_through_the_launcher():
    result = run_jq(["-c", "."], '"héllo ✓"')
    assert result.returncode == 0
    assert json.loads(result.stdout.decode("utf-8")) == "héllo ✓"


def test_launcher_reports_missing_environment_with_setup_hint(tmp_path):
    root = tmp_path / "app"
    root.mkdir()
    shutil.copy2(JQ, root / "jq")
    shutil.copy2(APP / "check_environment.py", root / "check_environment.py")
    shutil.copytree(APP / "jqi", root / "jqi", ignore=shutil.ignore_patterns("__pycache__"))
    result = subprocess.run(
        [str(root / "jq"), "-c", "."], input=b"1", capture_output=True, env={"PATH": "/usr/bin:/bin"}
    )
    assert result.returncode == 2
    assert result.stdout == b""
    assert b"uv venv" in result.stderr
