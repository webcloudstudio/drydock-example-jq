"""Command-line entry point: ``jq -c <program>``.

``main(argv)`` is the whole of the product's interface. It accepts exactly ``-c <program>``, compiles
the program once, then runs it for each JSON input value in order, writing each output as one
compact line. The exit status is:

- 0: the program ran to completion (including empty input);
- 2: a bad invocation (usage on standard error, nothing on standard output);
- 3: the program did not compile;
- 5: an uncaught runtime error, malformed input, or an internal failure.

Evaluation runs in a worker thread with an enlarged stack and a raised recursion limit, so that
deep recursion in a program becomes a diagnostic rather than a crash. Diagnostics go to standard
error only, as one line.
"""

from __future__ import annotations

import sys
import threading

from jqi.compiler import compile_program
from jqi.decoder import JsonError, read_values
from jqi.encoder import dumps
from jqi.errors import BreakSignal, CompileError, HaltSignal, JqError

__all__ = ["main"]

USAGE = "usage: jq -c <program>"

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_COMPILE = 3
EXIT_RUNTIME = 5

# Candidate thread stack sizes, largest first. The largest one the platform accepts is used.
_STACK_SIZES = (1024 << 20, 512 << 20, 256 << 20, 64 << 20, 16 << 20)
_RECURSION_LIMIT = 200_000


def main(argv: list[str]) -> int:
    """Run the program named by ``argv`` (``["-c", program]``) and return the exit status."""
    if len(argv) != 2 or argv[0] != "-c":
        _diagnose(USAGE)
        return EXIT_USAGE
    program = argv[1]

    outcome: list[int] = []

    def work() -> None:
        outcome.append(_run(program))

    _enlarge_stack()
    thread = threading.Thread(target=work, name="jq-evaluation")
    try:
        thread.start()
    except RuntimeError:
        # The platform refused the enlarged stack: evaluate on the calling thread instead.
        work()
    else:
        thread.join()
    return outcome[0] if outcome else EXIT_RUNTIME


def _run(program_text: str) -> int:
    """Compile, then evaluate each input value. Runs inside the worker thread."""
    try:
        program = compile_program(program_text)
    except CompileError as error:
        _diagnose(f"jq: error: {_one_line(str(error))}")
        return EXIT_COMPILE
    except Exception as error:  # internal failure, including RecursionError
        return _internal(error)

    try:
        text = sys.stdin.buffer.read().decode("utf-8")
    except UnicodeDecodeError as error:
        _diagnose(f"jq: error: input is not valid UTF-8: {_one_line(str(error))}")
        return EXIT_RUNTIME
    except Exception as error:
        return _internal(error)

    try:
        for value in read_values(text):
            for output in program(value):
                _write(dumps(output))
    except HaltSignal as halt:
        return halt.status
    except JqError as error:
        _diagnose(f"jq: error (at <stdin>:0): {_one_line(str(error))}")
        return EXIT_RUNTIME
    except BreakSignal:
        _diagnose("jq: error (at <stdin>:0): break")
        return EXIT_RUNTIME
    except JsonError as error:
        _diagnose(f"jq: error: malformed input: {_one_line(str(error))}")
        return EXIT_RUNTIME
    except Exception as error:  # an internal failure, including recursion exhaustion
        return _internal(error)
    return EXIT_OK


def _write(text: str) -> None:
    """Write one output as a UTF-8 line and flush it at once."""
    stream = sys.stdout.buffer
    stream.write((text + "\n").encode("utf-8"))
    stream.flush()


def _internal(error: BaseException) -> int:
    """Report an unexpected failure as one diagnostic line and return the runtime status."""
    _diagnose(f"jq: error: internal failure: {type(error).__name__}: {_one_line(str(error))}")
    return EXIT_RUNTIME


def _diagnose(message: str) -> None:
    sys.stderr.write(message + "\n")
    sys.stderr.flush()


def _one_line(text: str) -> str:
    """Collapse ``text`` onto one line so that every diagnostic is a single line."""
    return " ".join(text.split())


def _enlarge_stack() -> None:
    """Raise the thread stack size and recursion limit for the evaluation thread."""
    for size in _STACK_SIZES:
        try:
            threading.stack_size(size)
        except (ValueError, RuntimeError):
            continue
        sys.setrecursionlimit(_RECURSION_LIMIT)
        return
    # No larger stack is accepted: keep the default stack and a conservative limit.
    threading.stack_size(0)
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 10_000))
