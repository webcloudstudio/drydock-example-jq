"""Command runner (jqi.cli): argument check, compile, input/output loop, and exit codes.

``main(argv=None, stdin=None, stdout=None, stderr=None) -> int`` is the only public entry point.
``argv`` excludes the program name; a ``None`` stream selects the process stream, read and written
as UTF-8. Exit statuses:

- 0: the program compiled and ran to completion over every input;
- 2: argument misuse (anything other than ``-c PROGRAM``);
- 3: the program did not compile (nothing has been read from stdin);
- 5: a runtime error, malformed input, or an unexpected internal failure;
- otherwise the status carried by ``halt`` / ``halt_error``.

Outputs are flushed as they are written, so output produced before a failure survives it. Evaluation
runs in a thread with a large stack and a raised recursion limit; no traceback is ever shown.
"""

from __future__ import annotations

import sys
import threading
from typing import Callable, TextIO

from jqi.interp import CompileError, Context, Halt, JqError, Program, compile_program
from jqi.jsonio import dumps, parse_stream
from jqi.values import describe

__all__ = ["main", "USAGE", "EXIT_OK", "EXIT_USAGE", "EXIT_COMPILE", "EXIT_RUNTIME"]

USAGE = "usage: jq -c PROGRAM"
EXIT_OK = 0
EXIT_USAGE = 2
EXIT_COMPILE = 3
EXIT_RUNTIME = 5

_STACK_SIZES = (512 * 1024 * 1024, 128 * 1024 * 1024, 32 * 1024 * 1024)
_RECURSION_LIMIT = 200_000


def main(argv: list[str] | None = None, stdin: TextIO | None = None,
         stdout: TextIO | None = None, stderr: TextIO | None = None) -> int:
    """Run ``jq -c PROGRAM`` over stdin and return the exit status."""
    args = list(sys.argv[1:] if argv is None else argv)
    stdin = _resolve(stdin, sys.stdin, "strict")
    stdout = _resolve(stdout, sys.stdout, "backslashreplace")
    stderr = _resolve(stderr, sys.stderr, "backslashreplace")

    outcome = {"code": EXIT_RUNTIME}

    def evaluate() -> None:
        outcome["code"] = _execute(args, stdin, stdout, stderr)

    _run_with_large_stack(evaluate)
    return outcome["code"]


def _resolve(stream: TextIO | None, default: TextIO, errors: str) -> TextIO:
    """The caller's stream, or the process stream switched to UTF-8 when none was given."""
    if stream is not None:
        return stream
    reconfigure: Callable | None = getattr(default, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8", errors=errors)
    return default


def _run_with_large_stack(target: Callable[[], None]) -> None:
    """Run ``target`` in a thread with a large stack and a raised recursion limit."""
    previous_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(previous_limit, _RECURSION_LIMIT))
    previous_size = None
    for size in _STACK_SIZES:
        try:
            previous_size = threading.stack_size(size)
            break
        except (ValueError, RuntimeError):
            continue
    try:
        thread = threading.Thread(target=target, name="jq-eval", daemon=True)
        try:
            thread.start()
        except RuntimeError:  # the platform refused a thread: run on the caller's stack
            target()
        else:
            thread.join()
    finally:
        if previous_size is not None:
            threading.stack_size(previous_size)
        sys.setrecursionlimit(previous_limit)


def _execute(args: list[str], stdin: TextIO, stdout: TextIO, stderr: TextIO) -> int:
    if len(args) != 2 or args[0] != "-c":
        _diagnose(stderr, USAGE)
        return EXIT_USAGE
    try:
        program = compile_program(args[1])
    except CompileError as error:
        _diagnose(stderr, f"jq: error: {error}")
        return EXIT_COMPILE
    except Exception as error:  # an unexpected failure while compiling is an internal failure
        _internal(stderr, error)
        return EXIT_RUNTIME
    return _run(program, stdin, stdout, stderr)


def _run(program: Program, stdin: TextIO, stdout: TextIO, stderr: TextIO) -> int:
    try:
        inputs = parse_stream(stdin.read())
        context = Context(inputs=inputs, err=stderr)
        for value in inputs:
            for output in program.run(value, context):
                stdout.write(dumps(output) + "\n")
                stdout.flush()
        return EXIT_OK
    except Halt as halt:
        if halt.message is not None:
            stderr.write(halt.message)
            stderr.flush()
        return halt.code
    except JqError as error:
        _diagnose(stderr, f"jq: error: {_message(error.value)}")
        return EXIT_RUNTIME
    except RecursionError:  # runaway recursion in the program: a runtime error, never a traceback
        _diagnose(stderr, "jq: error: recursion depth exceeded")
        return EXIT_RUNTIME
    except Exception as error:
        _internal(stderr, error)
        return EXIT_RUNTIME


def _message(value: object) -> str:
    if isinstance(value, str):
        return value
    return f"{describe(value)} (not a string)"


def _internal(stream: TextIO, error: Exception) -> None:
    detail = " ".join(str(error).split())
    text = type(error).__name__ if not detail else f"{type(error).__name__}: {detail}"
    _diagnose(stream, f"jq: internal error: {text}")


def _diagnose(stream: TextIO, text: str) -> None:
    stream.write(text + "\n")
    stream.flush()
