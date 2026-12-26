"""The ``@`` format strings (BLT-008).

Each format maps one value to text. The same functions serve the bare filter ``@name`` and the
interpolation prefix ``@name "...\\(.)..."``, where only the interpolated values are formatted. A name
with no format raises at run time, so the program still compiles.
"""

from __future__ import annotations

import base64
import binascii
import math
import re
from collections.abc import Callable
from typing import Any
from urllib.parse import quote

from jqlang.conversions import tojson, tostring
from jqlang.errors import JqError
from jqlang.values import describe, dumps, type_name

#: Unreserved characters that ``@uri`` leaves as they are. Letters and digits are always kept.
_URI_SAFE = "-_.~"

_HTML = str.maketrans({"<": "&lt;", ">": "&gt;", "&": "&amp;", "'": "&apos;", '"': "&quot;"})

_HEX = re.compile(r"[0-9A-Fa-f]{2}")
_BASE64_BODY = re.compile(r"[A-Za-z0-9+/]*")


def fmt_text(value: Any) -> str:
    """``@text``, which is ``tostring``."""
    return tostring(value)


def fmt_json(value: Any) -> str:
    """``@json``, which is ``tojson``."""
    return tojson(value)


def fmt_html(value: Any) -> str:
    """``@html``: ``tostring``, then ``<``, ``>``, ``&``, ``'`` and ``"`` become entities."""
    return tostring(value).translate(_HTML)


def fmt_uri(value: Any) -> str:
    """``@uri``: ``tostring``, then every UTF-8 byte outside the unreserved set is percent-encoded."""
    return quote(tostring(value), safe=_URI_SAFE, encoding="utf-8", errors="surrogatepass")


def fmt_urid(value: Any) -> str:
    """``@urid``: decode ``%XX`` sequences as UTF-8. ``+`` is left as it is."""
    data = tostring(value).encode("utf-8", "surrogatepass")
    decoded = bytearray()
    index = 0
    while index < len(data):
        if data[index] != 0x25:
            decoded.append(data[index])
            index += 1
            continue
        digits = data[index + 1 : index + 3].decode("ascii", "replace")
        if not _HEX.fullmatch(digits):
            raise JqError(f"{describe(tostring(value))} is not a valid URI-encoded string")
        decoded.append(int(digits, 16))
        index += 3
    try:
        return decoded.decode("utf-8")
    except UnicodeDecodeError:
        raise JqError(f"{describe(tostring(value))} is not valid UTF-8 once decoded") from None


def _csv_field(item: Any) -> str:
    kind = type_name(item)
    if kind == "null":
        return ""
    if kind == "boolean":
        return "true" if item else "false"
    if kind == "number":
        return "" if math.isnan(float(item)) else dumps(item)
    if kind == "string":
        return '"' + item.replace('"', '""') + '"'
    raise JqError(f"{describe(item)} is not valid in a csv row")


def fmt_csv(value: Any) -> str:
    """``@csv``: an array as one comma-separated row. Strings are quoted, null and NaN are empty."""
    if not isinstance(value, list):
        raise JqError(f"{describe(value)} cannot be csv-formatted, only an array can be")
    return ",".join(_csv_field(item) for item in value)


def _tsv_field(item: Any) -> str:
    kind = type_name(item)
    if kind == "null":
        return ""
    if kind == "boolean":
        return "true" if item else "false"
    if kind == "number":
        return dumps(item)
    if kind == "string":
        return (
            item.replace("\\", "\\\\")
            .replace("\t", "\\t")
            .replace("\n", "\\n")
            .replace("\r", "\\r")
        )
    raise JqError(f"{describe(item)} is not valid in a tsv row")


def fmt_tsv(value: Any) -> str:
    """``@tsv``: an array as one tab-separated row, with tab, newline, carriage return and backslash
    escaped in strings."""
    if not isinstance(value, list):
        raise JqError(f"{describe(value)} cannot be tsv-formatted, only an array can be")
    return "\t".join(_tsv_field(item) for item in value)


def _sh_word(item: Any) -> str:
    kind = type_name(item)
    if kind == "string":
        return "'" + item.replace("'", "'\\''") + "'"
    if kind in ("number", "boolean", "null"):
        return dumps(item)
    raise JqError(f"{describe(item)} can not be escaped for shell")


def fmt_sh(value: Any) -> str:
    """``@sh``: strings are single-quoted, scalars bare, and an array is its words joined by spaces."""
    if isinstance(value, list):
        return " ".join(_sh_word(item) for item in value)
    return _sh_word(value)


def fmt_base64(value: Any) -> str:
    """``@base64``: ``tostring``, then RFC 4648 encoding of its UTF-8 bytes."""
    return base64.b64encode(tostring(value).encode("utf-8", "surrogatepass")).decode("ascii")


def fmt_base64d(value: Any) -> str:
    """``@base64d``: ``tostring``, then RFC 4648 decoding to UTF-8. Missing padding is accepted."""
    text = tostring(value)
    body = text.rstrip("=")
    if not _BASE64_BODY.fullmatch(body) or len(body) % 4 == 1:
        raise JqError(f"{describe(text)} is not valid base64 data")
    padded = body + "=" * (-len(body) % 4)
    try:
        raw = base64.b64decode(padded, validate=True)
    except binascii.Error:
        raise JqError(f"{describe(text)} is not valid base64 data") from None
    return raw.decode("utf-8", "replace")


#: Format functions keyed by name, without the ``@``.
FORMATS: dict[str, Callable[[Any], str]] = {
    "text": fmt_text,
    "json": fmt_json,
    "html": fmt_html,
    "uri": fmt_uri,
    "urid": fmt_urid,
    "csv": fmt_csv,
    "tsv": fmt_tsv,
    "sh": fmt_sh,
    "base64": fmt_base64,
    "base64d": fmt_base64d,
}


def format_value(name: str) -> Callable[[Any], str]:
    """The function for format ``name``. An unknown name gives a function that raises when called."""
    formatter = FORMATS.get(name)
    if formatter is not None:
        return formatter

    def unknown(_value: Any) -> str:
        raise JqError(f"{name} is not a valid format")

    return unknown
