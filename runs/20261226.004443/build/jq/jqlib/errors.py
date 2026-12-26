"""Error types and control signals shared by every pipeline stage."""

from __future__ import annotations

from typing import Any


class JqCompileError(Exception):
    """The program did not compile. Raised before any input is evaluated."""

    exit_code = 3

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class JqRuntimeError(Exception):
    """A run-time error carrying an arbitrary jq value."""

    exit_code = 5

    def __init__(self, value: Any) -> None:
        super().__init__(value)
        self.value = value


class BreakSignal(Exception):
    """Control signal for ``break $label``. Not a jq error; never caught by ``try``."""

    def __init__(self, label: str) -> None:
        super().__init__(label)
        self.label = label


class HaltSignal(Exception):
    """Control signal for ``halt`` and ``halt_error``. Not a jq error."""

    def __init__(self, exit_code: int = 0, message: str | None = None) -> None:
        super().__init__(exit_code, message)
        self.exit_code = exit_code
        self.message = message
