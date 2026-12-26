"""Input consumption, diagnostics, environment access and halting (BLT-012).

:class:`InputSource` is the one stdin stream. The main loop and ``input``/``inputs`` read from it in
turn, so a value one of them takes is not seen again by the other. The program receives it through
the environment key :data:`INPUT_KEY`.

``debug``, ``stderr`` and ``halt_error`` write to standard error. ``halt`` and ``halt_error`` raise
:class:`HaltSignal`, which is not a :class:`JqError`, so ``try`` and ``?`` never catch it.
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Callable, Iterator, Mapping
from typing import Any

from jqlang.errors import HaltSignal, JqError
from jqlang.values import describe, dumps, parse_json_values, type_name

#: Environment key under which the running program finds its :class:`InputSource`.
INPUT_KEY = "*inputs"

#: Returned by :meth:`InputSource.read` when no value remains.
END = object()


class MalformedInput(Exception):
    """Standard input holds malformed JSON. It ends the run with exit status 5 and is never caught by
    ``try``, because it is not a :class:`JqError`."""


class InputSource:
    """The stdin value stream, read lazily one value at a time.

    ``line_number`` is the one-based line on which the most recently read value ends, counting the
    newlines the reader has consumed through the whitespace that follows that value.
    """

    def __init__(self, text: str) -> None:
        self._text = text
        self._values = parse_json_values(text)
        self._counted = 0
        self.line_number = 0

    def read(self) -> Any:
        """The next value, or :data:`END` when the stream is exhausted."""
        try:
            value, end = next(self._values)
        except StopIteration:
            return END
        except ValueError as exc:
            raise MalformedInput(str(exc)) from exc
        self.line_number += self._text.count("\n", self._counted, end)
        self._counted = end
        return value


def _write_stderr(text: str) -> None:
    """Write ``text`` to standard error without adding a newline. Unencodable characters are escaped."""
    safe = text.encode("utf-8", "backslashreplace").decode("utf-8")
    try:
        sys.stderr.write(safe)
        sys.stderr.flush()
    except (OSError, ValueError):
        pass


def _raw_or_compact(value: Any) -> str:
    return value if isinstance(value, str) else dumps(value)


def debug(value: Any) -> Any:
    """Write ``["DEBUG:",<value>]`` compactly with a newline, and pass the input through."""
    _write_stderr(dumps(["DEBUG:", value]) + "\n")
    return value


def stderr(value: Any) -> Any:
    """Write the input to standard error: a string raw, anything else compact, with no newline."""
    _write_stderr(_raw_or_compact(value))
    return value


def env(_value: Any) -> dict[str, str]:
    """The process environment as an object."""
    return dict(os.environ)


def input_filename(_value: Any) -> None:
    """Input always comes from standard input, so there is no file name."""
    return None


def halt(_value: Any) -> None:
    """Stop the program with status 0. Outputs already produced are kept."""
    raise HaltSignal(0)


def halt_error(value: Any, code: Any) -> None:
    """Write the input to standard error (raw if a string, otherwise compact), then stop with ``code``."""
    if type_name(code) != "number":
        raise JqError(f"halt_error/1: number required, not {describe(code)}")
    number = float(code)
    if math.isnan(number) or math.isinf(number):
        raise JqError(f"halt_error/1: {describe(code)} is not a valid exit status")
    _write_stderr(_raw_or_compact(value))
    raise HaltSignal(int(number))


def modulemeta(_value: Any) -> None:
    """Module metadata is not available: this interpreter loads no modules from disk."""
    raise JqError("modulemeta is not supported: no module search path is available")


def _input(args: tuple[Any, ...]) -> Callable[[Any, Mapping[str, Any]], Iterator[Any]]:
    """``input``: the next value from the shared stream, or the error ``"break"`` when none remains."""

    def input_(_value: Any, env: Mapping[str, Any]) -> Iterator[Any]:
        source = env.get(INPUT_KEY)
        item = END if source is None else source.read()
        if item is END:
            raise JqError("break")
        yield item

    return input_


def _input_line_number(args: tuple[Any, ...]) -> Callable[[Any, Mapping[str, Any]], Iterator[Any]]:
    """``input_line_number``: the line on which the most recently read input value ends."""

    def input_line_number(_value: Any, env: Mapping[str, Any]) -> Iterator[Any]:
        source = env.get(INPUT_KEY)
        yield 0 if source is None else source.line_number

    return input_line_number


#: The native builtins keyed by ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {
    "debug/0": debug,
    "stderr/0": stderr,
    "env/0": env,
    "input_filename/0": input_filename,
    "halt/0": halt,
    "halt_error/1": halt_error,
    "modulemeta/0": modulemeta,
}

#: The environment-reading builtins that take the compiled argument filters, keyed ``name/arity``.
FILTERS: dict[str, Callable[[tuple[Any, ...]], Callable[[Any, Mapping[str, Any]], Iterator[Any]]]] = {
    "input/0": _input,
    "input_line_number/0": _input_line_number,
}
