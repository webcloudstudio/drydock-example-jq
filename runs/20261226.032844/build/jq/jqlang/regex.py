"""Splitting and regular expressions (BLT-006).

Patterns are matched by the standard library's :mod:`re`, behind a translation of the Oniguruma
(Perl NT) constructs that jq patterns use. A construct that ``re`` cannot reproduce exactly raises
a run-time error rather than matching differently. Offsets and lengths count codepoints, which is
how ``re`` indexes a ``str``.

:func:`split_literal` is ``split/1``. :func:`match_impl` is ``_match_impl/3``, the primitive under
``test``, ``match``, ``capture``, ``scan``, ``splits``, ``sub`` and ``gsub``. Those wrappers are jq
definitions in :mod:`jqlang.prelude`.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from jqlang.errors import JqError
from jqlang.values import describe

#: Flags that jq accepts. ``g`` and ``n`` are applied here; the others map to :mod:`re` flags.
_KNOWN_FLAGS = frozenset("gixnsmp")

#: POSIX bracket classes whose ASCII meaning ``re`` reproduces exactly inside a character set.
_POSIX_CLASSES = {"digit": "0-9", "xdigit": "0-9A-Fa-f"}

_INLINE_OPTIONS = re.compile(r"\(\?([imsx]*)(?:-([imsx]*))?\)")


def split_literal(value: Any, separator: Any) -> list[str]:
    """``split/1``: split the input on the literal string ``separator``. An empty separator yields one
    string per codepoint, and an empty input yields no strings."""
    if not isinstance(value, str) or not isinstance(separator, str):
        raise JqError("split input and separator must be strings")
    if value == "":
        return []
    if separator == "":
        return list(value)
    return value.split(separator)


def translate(pattern: str, extended: bool) -> str:
    """Rewrite Oniguruma syntax into the equivalent :mod:`re` syntax.

    ``(?<name>...)`` becomes ``(?P<name>...)`` and ``\\k<name>`` a named back reference. An inline
    option such as ``(?i)`` applies to the end of its enclosing group, so it is rewritten as a
    scoped group that runs to that point. ``\\h``, ``\\z`` and ``\\Z`` take their Oniguruma meaning,
    and the POSIX classes ``digit`` and ``xdigit`` are expanded. Any other POSIX class, and ``\\H``
    inside a set, raise rather than translate wrongly.
    """
    out: list[str] = []
    #: Scoped groups opened by inline options, counted per open group. The root is index 0.
    closers: list[int] = [0]
    in_set = False
    index = 0
    length = len(pattern)
    while index < length:
        char = pattern[index]
        if char == "\\":
            index = _escape(pattern, index, in_set, out)
            continue
        if in_set:
            if char == "[" and pattern.startswith("[:", index):
                end = pattern.find(":]", index + 2)
                name = pattern[index + 2 : end] if end >= 0 else ""
                if name in _POSIX_CLASSES:
                    out.append(_POSIX_CLASSES[name])
                    index = end + 2
                    continue
                if name:
                    raise JqError(f"POSIX bracket [:{name}:] is not supported by this regex engine")
            if char == "]":
                in_set = False
            out.append(char)
            index += 1
            continue
        if char == "[":
            in_set = True
            out.append(char)
            index += 1
            if index < length and pattern[index] == "^":
                out.append("^")
                index += 1
            if index < length and pattern[index] == "]":
                out.append("]")
                index += 1
            continue
        if extended and char == "#":
            end = pattern.find("\n", index)
            end = length if end < 0 else end
            out.append(pattern[index:end])
            index = end
            continue
        if char == "(":
            index = _open_group(pattern, index, closers, out)
            continue
        if char == ")":
            if len(closers) > 1:
                out.append(")" * closers.pop() + ")")
            else:
                out.append(")")
            index += 1
            continue
        out.append(char)
        index += 1
    out.append(")" * closers[0])
    return "".join(out)


def _escape(pattern: str, index: int, in_set: bool, out: list[str]) -> int:
    """Translate the escape at ``index`` into ``out``. Return the index after it."""
    if index + 1 >= len(pattern):
        out.append("\\")
        return index + 1
    code = pattern[index + 1]
    if code == "k" and pattern.startswith("<", index + 2):
        end = pattern.find(">", index + 3)
        if end < 0:
            raise JqError("invalid backref: missing '>' in \\k<name>")
        out.append(f"(?P={pattern[index + 3 : end]})")
        return end + 1
    if code == "h":
        out.append("0-9a-fA-F" if in_set else "[0-9a-fA-F]")
        return index + 2
    if code == "H":
        if in_set:
            raise JqError("\\H inside a character set is not supported by this regex engine")
        out.append("[^0-9a-fA-F]")
        return index + 2
    if code == "z" and not in_set:
        out.append(r"\Z")
        return index + 2
    if code == "Z" and not in_set:
        out.append(r"(?=\n?\Z)")
        return index + 2
    out.append("\\" + code)
    return index + 2


def _open_group(pattern: str, index: int, closers: list[int], out: list[str]) -> int:
    """Translate the group opening at ``index``. Return the index after its opening text."""
    if pattern.startswith("(?<", index) and not pattern.startswith(("(?<=", "(?<!"), index):
        out.append("(?P<")
        closers.append(0)
        return index + 3
    if pattern.startswith("(?", index):
        match = _INLINE_OPTIONS.match(pattern, index)
        if match is not None and (match.group(1) or match.group(2)):
            on = match.group(1)
            off = match.group(2)
            spec = on + (f"-{off}" if off else "")
            out.append(f"(?{spec}:")
            closers[-1] += 1
            return match.end()
    closers.append(0)
    out.append("(")
    return index + 1


def _compile(pattern: str, flags: str) -> re.Pattern[str]:
    options = 0
    if "i" in flags:
        options |= re.IGNORECASE
    if "x" in flags:
        options |= re.VERBOSE
    if "m" in flags or "p" in flags:
        options |= re.DOTALL
    if "s" not in flags and "p" not in flags:
        options |= re.MULTILINE
    translated = translate(pattern, extended="x" in flags)
    try:
        return re.compile(translated, options)
    except re.error as exc:
        raise JqError(f"{pattern} (at offset {exc.pos or 0}) is not a valid regex: {exc.msg}") from exc


def _parse_flags(flags: Any) -> str:
    if flags is None:
        return ""
    if not isinstance(flags, str):
        raise JqError(f"{describe(flags)} is not a string")
    for char in flags:
        if char not in _KNOWN_FLAGS:
            raise JqError(f"{flags} is not a valid modifier string")
    return flags


def _group_names(pattern: re.Pattern[str]) -> dict[int, str]:
    return {index: name for name, index in pattern.groupindex.items()}


def _match_object(match: re.Match[str], names: dict[int, str]) -> dict[str, Any]:
    captures: list[dict[str, Any]] = []
    for group in range(1, match.re.groups + 1):
        start, end = match.span(group)
        if start == -1:
            captures.append({"offset": -1, "length": 0, "string": None, "name": names.get(group)})
        else:
            captures.append(
                {
                    "offset": start,
                    "length": end - start,
                    "string": match.group(group),
                    "name": names.get(group),
                }
            )
    start, end = match.span()
    return {
        "offset": start,
        "length": end - start,
        "string": match.group(0),
        "captures": captures,
    }


def match_impl(value: Any, regex: Any, flags: Any, testonly: Any) -> Any:
    """``_match_impl(re; flags; testonly)``. With ``testonly`` true, return whether there is a match.
    Otherwise return an array of match objects, one per match with ``g`` or the first without."""
    if not isinstance(value, str):
        raise JqError(f"{describe(value)} cannot be matched, as it is not a string")
    if not isinstance(regex, str):
        raise JqError(f"{describe(regex)} cannot be matched, as it is not a string")
    flag_text = _parse_flags(flags)
    compiled = _compile(regex, flag_text)
    keep_empty = "n" not in flag_text
    matches = compiled.finditer(value) if "g" in flag_text else _first(compiled, value)
    found = [match for match in matches if keep_empty or match.end() > match.start()]
    if testonly is True:
        return bool(found)
    names = _group_names(compiled)
    return [_match_object(match, names) for match in found]


def _first(compiled: re.Pattern[str], value: str) -> list[re.Match[str]]:
    match = compiled.search(value)
    return [] if match is None else [match]


#: Regular expression builtins keyed ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {
    "split/1": split_literal,
    "_match_impl/3": match_impl,
}
