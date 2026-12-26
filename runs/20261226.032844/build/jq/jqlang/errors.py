"""Exception types shared by the jq interpreter.

``CompileError`` and ``JqError`` are the two failures a program can meet. Control signals such as
``break`` and ``halt`` are separate types under :class:`ControlSignal`, so a handler written for
``JqError`` never catches them.
"""

from __future__ import annotations

from typing import Any


class CompileError(Exception):
    """The program does not compile. The CLI exits 3."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class JqError(Exception):
    """A run-time error. ``value`` is the raised jq value; a built-in error carries a string."""

    def __init__(self, value: Any) -> None:
        super().__init__(value)
        self.value = value


class ControlSignal(Exception):
    """Base for non-error control transfers. ``JqError`` handlers never catch these."""


class BreakSignal(ControlSignal):
    """Unwinds to the ``label`` that introduced it."""

    def __init__(self, label: object) -> None:
        super().__init__(label)
        self.label = label


class HaltSignal(ControlSignal):
    """Stops the program. ``code`` is the exit status requested by ``halt_error``/``halt``."""

    def __init__(self, code: int = 0) -> None:
        super().__init__(code)
        self.code = code
