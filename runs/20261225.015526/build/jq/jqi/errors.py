"""Errors and control signals shared by the front end and the evaluator.

``CompileError`` is raised for a program that cannot be compiled: a lexical failure here, and later
syntactic or static failures. It is never a runtime error.

``JqError`` is a runtime error. Its ``value`` attribute carries the jq value that was raised, so
``try``/``catch`` can hand it on unchanged.

``BreakSignal`` and ``HaltSignal`` are control signals, not errors: ``BreakSignal`` unwinds to the
``label`` that owns it, and ``HaltSignal`` ends the program with an exit status.
"""

from __future__ import annotations

from typing import Any

__all__ = [
    "BreakSignal",
    "CompileError",
    "HaltSignal",
    "JqError",
    "describe",
    "describe_value",
    "type_name",
]

#: A value dump of at most this many UTF-8 bytes is shown whole by ``describe``.
_DESCRIBE_WHOLE_BYTES = 29
#: The dump budget for a string, array or object, which keeps its closing character after ``...``.
_DESCRIBE_CONTAINER_BYTES = 25
#: The dump budget for any other value, which has no closing character.
_DESCRIBE_SCALAR_BYTES = 26


class CompileError(Exception):
    """A jq program that cannot be compiled. The message is a diagnostic for standard error."""


class JqError(Exception):
    """A jq runtime error carrying the jq value that was raised."""

    def __init__(self, value: Any) -> None:
        super().__init__(value)
        self.value = value

    def __str__(self) -> str:
        if isinstance(self.value, str):
            return self.value
        return describe_value(self.value)


class BreakSignal(Exception):
    """Unwinds the evaluation to the ``label`` that owns it. ``label`` is an identity token."""

    def __init__(self, label: object) -> None:
        super().__init__("break")
        self.label = label


class HaltSignal(Exception):
    """Ends the program with the exit status ``status``."""

    def __init__(self, status: int) -> None:
        super().__init__(status)
        self.status = status


def type_name(value: Any) -> str:
    """Return the jq type name of ``value``. A boolean is ``boolean``, never ``number``."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def describe(value: Any) -> str:
    """Render an operand for an error message: its jq type, a space, and a parenthesized dump.

    The dump is compact JSON with every number written from its double. A dump of at most 29
    UTF-8 bytes is shown whole. A longer dump is cut to the longest prefix of whole codepoints
    within the byte budget and followed by ``...``. A string, array or object has a budget of 25
    bytes and keeps its closing ``"``, ``]`` or ``}`` after the ``...``. Any other value has a
    budget of 26 bytes.
    """
    from jqi.encoder import dumps

    text = dumps(value, literals=False)
    if _utf8_length(text) <= _DESCRIBE_WHOLE_BYTES:
        shown = text
    else:
        closing = _closing_character(value)
        budget = _DESCRIBE_CONTAINER_BYTES if closing else _DESCRIBE_SCALAR_BYTES
        shown = _prefix_within(text, budget) + "..." + closing
    return f"{type_name(value)} ({shown})"


def _closing_character(value: Any) -> str:
    if isinstance(value, str):
        return '"'
    if isinstance(value, list):
        return "]"
    if isinstance(value, dict):
        return "}"
    return ""


def _utf8_length(text: str) -> int:
    return len(text.encode("utf-8", "surrogatepass"))


def _prefix_within(text: str, budget: int) -> str:
    """The longest prefix of whole codepoints whose UTF-8 length is at most ``budget`` bytes."""
    kept: list[str] = []
    used = 0
    for codepoint in text:
        size = _utf8_length(codepoint)
        if used + size > budget:
            break
        kept.append(codepoint)
        used += size
    return "".join(kept)


def describe_value(value: Any) -> str:
    """Return a short diagnostic such as ``string ("abc")``, for standard error only."""
    from jqi.encoder import dumps

    text = dumps(value)
    if len(text) > 11:
        text = text[:10] + "..."
    return f"{type_name(value)} ({text})"
