"""Command-line handling: arguments, stdin and stdout, evaluation thread and exit status.

Exit status:

- ``0`` the program compiled and ran to completion;
- ``2`` the command line was not usable (no program, or an unsupported option);
- ``3`` the program did not compile;
- ``5`` the program raised at run time, the input was malformed, or an internal resource failed.

The program compiles before any input is read. Outputs are written and flushed as they are
produced, so values produced before a later error are kept. Diagnostics go to standard error.
"""

from __future__ import annotations

import re
import sys
import threading
from typing import BinaryIO

from jqlang.errors import CompileError, HaltSignal, JqError
from jqlang.evaluator import Program, compile_program
from jqlang.io_builtins import END, InputSource, MalformedInput
from jqlang.values import describe, dumps

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_COMPILE_ERROR = 3
EXIT_RUNTIME_ERROR = 5

_MIB = 1024 * 1024
#: Thread stack sizes to try, largest first. The first size the platform accepts is used.
_STACK_SIZES = (512 * _MIB, 256 * _MIB, 64 * _MIB, 16 * _MIB, 4 * _MIB)
#: Conservative C-stack budget per Python frame, used to size the recursion limit.
_BYTES_PER_FRAME = 8 * 1024
_DEFAULT_RECURSION_LIMIT = 1000

_USAGE = "usage: jq -c PROGRAM < input.json"

#: A whole option word: ``-`` or ``--``, an ASCII letter, then letters, digits or hyphens. Anything
#: else that starts with a dash, such as ``-1``, ``-.`` or ``-try .``, is a program.
_OPTION_WORD = re.compile(r"--?[A-Za-z][A-Za-z0-9-]*")


def main(argv: list[str]) -> int:
    """Run the interpreter on ``argv`` (without the program name) and return the exit status."""
    source, problem = _parse_arguments(argv)
    if problem is not None:
        _diagnostic(problem)
        return EXIT_USAGE
    try:
        program = compile_program(source or "")
    except CompileError as exc:
        _diagnostic(f"jq: error: {exc.message}")
        return EXIT_COMPILE_ERROR
    return _run_on_large_stack(program)


def _parse_arguments(argv: list[str]) -> tuple[str | None, str | None]:
    """Return ``(program, problem)``. ``-c`` is accepted and is already the output mode."""
    program: str | None = None
    for arg in argv:
        if arg == "-c":
            continue
        if _OPTION_WORD.fullmatch(arg):
            return None, f"jq: error: unsupported option {arg!r}; {_USAGE}"
        if program is not None:
            return None, f"jq: error: unexpected argument {arg!r}; {_USAGE}"
        program = arg
    if program is None:
        return None, _USAGE
    return program, None


def _run_on_large_stack(program: Program) -> int:
    """Evaluate on a thread with a large stack, falling back to smaller stacks if refused."""
    outcome = {"status": EXIT_RUNTIME_ERROR}

    def target() -> None:
        outcome["status"] = _evaluate(program, sys.stdin.buffer, sys.stdout.buffer)

    for size in _STACK_SIZES:
        try:
            threading.stack_size(size)
            sys.setrecursionlimit(max(_DEFAULT_RECURSION_LIMIT, size // _BYTES_PER_FRAME))
            thread = threading.Thread(target=target, name="jq-evaluation")
            thread.start()
        except (ValueError, RuntimeError, MemoryError):
            continue
        thread.join()
        return int(outcome["status"])

    # No thread could be started with a large stack. Evaluate on the current thread instead.
    sys.setrecursionlimit(_DEFAULT_RECURSION_LIMIT)
    _diagnostic("jq: warning: could not start an evaluation thread; using the main thread")
    target()
    return int(outcome["status"])


def _evaluate(program: Program, stdin: BinaryIO, stdout: BinaryIO) -> int:
    """Read stdin, run ``program`` on each JSON input, and write each output as one line.

    The main loop and ``input``/``inputs`` share one :class:`InputSource`. ``halt`` and
    ``halt_error`` end the run with their status, after the outputs already written are flushed.
    """
    try:
        data = stdin.read()
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            _diagnostic(f"jq: error: input is not valid UTF-8: {exc}")
            return EXIT_RUNTIME_ERROR

        status = EXIT_OK
        source = InputSource(text)
        index = 0
        while True:
            try:
                value = source.read()
            except MalformedInput as exc:
                _diagnostic(f"jq: error (at <stdin>:{index}): malformed JSON input: {exc}")
                return EXIT_RUNTIME_ERROR
            if value is END:
                return status
            index += 1
            try:
                for output in program.run(value, source):
                    stdout.write((dumps(output) + "\n").encode("utf-8"))
                    stdout.flush()
            except JqError as exc:
                # An uncaught error whose value is null ends this input with no diagnostic.
                if exc.value is not None:
                    _diagnostic(f"jq: error (at <stdin>:{index}): {_error_text(exc.value)}")
                status = EXIT_RUNTIME_ERROR
            except HaltSignal as halt:
                stdout.flush()
                return halt.code
            except MalformedInput as exc:
                _diagnostic(f"jq: error (at <stdin>:{index}): malformed JSON input: {exc}")
                return EXIT_RUNTIME_ERROR
    except Exception as exc:  # resource failures and anything unexpected: never a traceback
        _diagnostic(f"jq: error: internal failure: {type(exc).__name__}: {exc}")
        return EXIT_RUNTIME_ERROR


def _error_text(value: object) -> str:
    if isinstance(value, str):
        return value
    return f"{describe(value)} (not a string)"


def _diagnostic(message: str) -> None:
    """Write one line to standard error. Escapes anything the stream cannot encode."""
    safe = message.encode("utf-8", "backslashreplace").decode("utf-8")
    try:
        sys.stderr.write(safe + "\n")
        sys.stderr.flush()
    except (OSError, ValueError):
        pass
