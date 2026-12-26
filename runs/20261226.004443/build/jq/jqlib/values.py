"""The jq value model.

null -> None, boolean -> bool, number -> float (or JqNumber for a parsed literal),
string -> str, array -> list, object -> dict with str keys in insertion order.
"""

from __future__ import annotations

from typing import Any


class JqNumber(float):
    """A number parsed from literal text.

    The value is the double nearest to the literal (infinite on overflow). The ``literal``
    attribute keeps the source text so it can be printed unchanged until an operation
    produces a new number. Arithmetic on a JqNumber returns a plain float.
    """

    literal: str

    def __new__(cls, literal: str) -> "JqNumber":
        obj = super().__new__(cls, float(literal))
        obj.literal = literal
        return obj


def type_name(value: Any) -> str:
    """Return the jq type name of ``value``."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    raise TypeError(f"not a jq value: {type(value).__name__}")


def is_truthy(value: Any) -> bool:
    """jq truthiness: only null and false are false."""
    return not (value is None or value is False)
