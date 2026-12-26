"""String search, prefix and suffix, trimming, case and codepoint builtins (BLT-005).

Every offset and length counts Unicode codepoints, which are the characters of a Python ``str``.
Each function takes the input value first and any arguments after it, and raises :class:`JqError`
for a run-time failure. ``join``, ``indices``, ``index``, ``rindex``, ``ltrimstr``, ``rtrimstr``
and ``trimstr`` are jq definitions in :mod:`jqlang.prelude`.
"""

from __future__ import annotations

import math
import string
from collections.abc import Callable
from typing import Any

from jqlang.errors import JqError
from jqlang.values import describe, type_name

#: The codepoints ``trim``, ``ltrim`` and ``rtrim`` remove: U+0009 to U+000D, U+0020, U+0085, U+00A0,
#: U+1680, U+2000 to U+200A, U+2028, U+2029, U+202F, U+205F and U+3000. U+001F is not among them.
_WHITESPACE = "".join(
    chr(code)
    for code in [
        *range(0x0009, 0x000E),
        0x0020,
        0x0085,
        0x00A0,
        0x1680,
        *range(0x2000, 0x200B),
        0x2028,
        0x2029,
        0x202F,
        0x205F,
        0x3000,
    ]
)

_ASCII_DOWN = str.maketrans(string.ascii_uppercase, string.ascii_lowercase)
_ASCII_UP = str.maketrans(string.ascii_lowercase, string.ascii_uppercase)

#: U+FFFD, written for an implode codepoint that cannot be a scalar value.
_REPLACEMENT = 0xFFFD
_MAX_CODEPOINT = 0x10FFFF
_SURROGATES = range(0xD800, 0xE000)


def _text(value: Any, message: str) -> str:
    if not isinstance(value, str):
        raise JqError(message)
    return value


def startswith(value: Any, prefix: Any) -> bool:
    """Whether the string ``value`` begins with the string ``prefix``."""
    if not isinstance(value, str) or not isinstance(prefix, str):
        raise JqError("startswith() requires string inputs")
    return value.startswith(prefix)


def endswith(value: Any, suffix: Any) -> bool:
    """Whether the string ``value`` ends with the string ``suffix``."""
    if not isinstance(value, str) or not isinstance(suffix, str):
        raise JqError("endswith() requires string inputs")
    return value.endswith(suffix)


def trim(value: Any) -> str:
    """``value`` without leading or trailing whitespace codepoints."""
    return _text(value, "trim input must be a string").strip(_WHITESPACE)


def ltrim(value: Any) -> str:
    """``value`` without leading whitespace codepoints."""
    return _text(value, "trim input must be a string").lstrip(_WHITESPACE)


def rtrim(value: Any) -> str:
    """``value`` without trailing whitespace codepoints."""
    return _text(value, "trim input must be a string").rstrip(_WHITESPACE)


def strindices(value: Any, needle: Any) -> list[int]:
    """Every codepoint offset where ``needle`` occurs in ``value``, overlapping occurrences included.
    An empty needle has no occurrences."""
    if not isinstance(value, str):
        raise JqError(f"{describe(value)} cannot be searched, as it is not a string")
    if not isinstance(needle, str):
        raise JqError(f"{describe(needle)} is not a string")
    if not needle:
        return []
    found: list[int] = []
    position = value.find(needle)
    while position != -1:
        found.append(position)
        position = value.find(needle, position + 1)
    return found


def ascii_downcase(value: Any) -> str:
    """``value`` with ASCII capitals lowered. Other characters are unchanged."""
    return _text(value, "ascii_downcase input must be a string").translate(_ASCII_DOWN)


def ascii_upcase(value: Any) -> str:
    """``value`` with ASCII lowercase letters capitalised. Other characters are unchanged."""
    return _text(value, "ascii_upcase input must be a string").translate(_ASCII_UP)


def explode(value: Any) -> list[int]:
    """The codepoints of the string ``value``."""
    return [ord(char) for char in _text(value, "explode input must be a string")]


def implode(value: Any) -> str:
    """The string whose codepoints are the numbers in the array ``value``.

    A NaN or non-number element raises. Fractions truncate toward zero. A value below zero, above
    U+10FFFF, or in the surrogate range becomes U+FFFD.
    """
    if not isinstance(value, list):
        raise JqError("implode input must be an array")
    chars: list[str] = []
    for item in value:
        if type_name(item) != "number" or math.isnan(float(item)):
            raise JqError(f"{describe(item)} can't be imploded, unicode codepoint needs to be numeric")
        number = float(item)
        if math.isinf(number):
            code = _REPLACEMENT
        else:
            code = math.trunc(number)
            if code < 0 or code > _MAX_CODEPOINT or code in _SURROGATES:
                code = _REPLACEMENT
        chars.append(chr(code))
    return "".join(chars)


#: The string builtins keyed by ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {
    "startswith/1": startswith,
    "endswith/1": endswith,
    "trim/0": trim,
    "ltrim/0": ltrim,
    "rtrim/0": rtrim,
    "_strindices/1": strindices,
    "ascii_downcase/0": ascii_downcase,
    "ascii_upcase/0": ascii_upcase,
    "explode/0": explode,
    "implode/0": implode,
}
