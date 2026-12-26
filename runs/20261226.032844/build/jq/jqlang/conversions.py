"""Conversions between strings, numbers, booleans and JSON text (BLT-007).

``tostring``, ``tojson``, ``tonumber``, ``toboolean`` and ``fromjson``. Every function takes the
input value first and any arguments after it, and raises :class:`JqError` for a run-time failure.

Numbers are written and read as IEEE754 doubles: this kit does not keep decimal literals, so
``tojson`` ignores the literal text of a number that was read from input.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from jqlang.errors import JqError
from jqlang.values import (
    MAX_DEPTH,
    JsonSyntaxError,
    describe,
    dumps,
    parse_json_text,
    type_name,
)

#: A string that :func:`tonumber` accepts: an optional sign, digits with an optional point and
#: fraction, or a point with digits, then an optional exponent. Whitespace and NUL are refused.
_NUMBER_TEXT = re.compile(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")

#: Characters that end a token in JSON text, used to place a parse error's column.
_DELIMITERS = frozenset(" \t\r\n[]{},:")


def tostring(value: Any) -> str:
    """A string is returned unchanged; any other value becomes its compact JSON text."""
    if isinstance(value, str):
        return value
    return tojson(value)


def tojson(value: Any) -> str:
    """The compact JSON text of ``value``. Numbers use doubles; NaN is ``null``; infinities are
    clamped; a value nested deeper than :data:`MAX_DEPTH` is written as the skipped marker."""
    return dumps(value, doubles=True, print_depth=MAX_DEPTH)


def tonumber(value: Any) -> Any:
    """A number is returned unchanged. A string holding one number converts; anything else raises."""
    if type_name(value) == "number":
        return value
    if isinstance(value, str) and _NUMBER_TEXT.fullmatch(value):
        return float(value)
    raise JqError(f"{describe(value)} cannot be parsed as a number")


def toboolean(value: Any) -> bool:
    """A boolean is returned unchanged. The strings ``true`` and ``false`` convert; anything else
    raises."""
    if isinstance(value, bool):
        return value
    if value == "true":
        return True
    if value == "false":
        return False
    raise JqError(f"{describe(value)} cannot be parsed as a boolean")


def fromjson(value: Any) -> Any:
    """Parse the single JSON text held by a string. Parse errors use jq's message form."""
    if not isinstance(value, str):
        raise JqError(f"{describe(value)} only strings can be parsed")
    try:
        return parse_json_text(value)
    except JsonSyntaxError as exc:
        raise JqError(_parse_message(value, exc)) from None


def _parse_message(text: str, exc: JsonSyntaxError) -> str:
    """Return ``<reason> at line L, column C (while parsing '<text>')``, with `` at EOF`` added
    when the offending token runs to the end of the text. A fault jq reports without a position
    is ``<reason> (while parsing '<text>')``.

    The column is that of the delimiter that ends the offending token, which is how jq reports
    it. At the end of the text it is the number of characters.
    """
    if not exc.located:
        return f"{exc.reason} (while parsing '{text}')"
    start = min(exc.offset, len(text))
    end = start
    while end < len(text) and text[end] not in _DELIMITERS:
        end += 1
    at_eof = end >= len(text)
    line = text.count("\n", 0, end) + 1
    line_start = text.rfind("\n", 0, end) + 1
    column = end - line_start + (0 if at_eof else 1)
    eof_text = " at EOF" if at_eof else ""
    return f"{exc.reason}{eof_text} at line {line}, column {column} (while parsing '{text}')"


#: The conversion builtins keyed by ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {
    "tostring/0": tostring,
    "tojson/0": tojson,
    "tonumber/0": tonumber,
    "toboolean/0": toboolean,
    "fromjson/0": fromjson,
}
