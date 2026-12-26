"""Type, length, key, membership and containment builtins (BLT-001).

``type``, ``length``, ``utf8bytelength``, ``keys``, ``keys_unsorted``, ``has`` and ``contains``.
``in`` and ``inside`` are jq definitions in :mod:`jqlang.prelude`. Each function takes the input
value first and any arguments after it, and raises :class:`JqError` for a run-time failure.
"""

from __future__ import annotations

from collections.abc import Callable, Generator
from typing import Any

from jqlang import ordering
from jqlang.errors import JqError
from jqlang.values import describe, type_name

#: Deepest comparison that :func:`contains` makes. The root comparison is at depth 0.
MAX_CONTAINMENT_DEPTH = 10000


def type_of(value: Any) -> str:
    """The jq type name of ``value``."""
    return type_name(value)


def length(value: Any) -> Any:
    """Codepoints of a string, absolute value of a number, size of an array or object, and 0 for
    null. Booleans have no length."""
    if value is None:
        return 0
    if isinstance(value, bool):
        raise JqError(f"{describe(value)} has no length")
    if isinstance(value, (int, float)):
        return abs(value)
    return len(value)


def utf8bytelength(value: Any) -> int:
    """The UTF-8 byte count of a string. Lone surrogates count as the three bytes they would take
    as escaped code points."""
    if not isinstance(value, str):
        raise JqError(f"{describe(value)} only strings have UTF-8 byte length")
    return len(value.encode("utf-8", "surrogatepass"))


def keys_unsorted(value: Any) -> list[Any]:
    """Object keys in insertion order, or the indices of an array."""
    if isinstance(value, dict):
        return list(value.keys())
    if isinstance(value, list):
        return list(range(len(value)))
    raise JqError(f"{describe(value)} has no keys")


def keys(value: Any) -> list[Any]:
    """Object keys in codepoint order, or the indices of an array."""
    if isinstance(value, dict):
        return sorted(value.keys())
    return keys_unsorted(value)


def has(value: Any, key: Any) -> bool:
    """Whether an object has a string key, or an array has an index. Null has nothing. A NaN,
    negative or out-of-range index is absent."""
    if value is None:
        return False
    if isinstance(value, dict) and isinstance(key, str):
        return key in value
    if isinstance(value, list) and type_name(key) == "number":
        return 0 <= float(key) < len(value)
    raise JqError(f"Cannot check whether {type_name(value)} has a {type_name(key)} key")


def contains(value: Any, argument: Any) -> bool:
    """Whether ``value`` contains ``argument``. Operands of different kinds raise; nested operands
    of different kinds are not contained."""
    if _kind(value) != _kind(argument):
        raise JqError(
            f"{describe(value)} and {describe(argument)} cannot have their containment checked"
        )
    return _contains_pairs(value, argument)


def _kind(value: Any) -> str:
    """The jq kind of a value. ``true`` and ``false`` are distinct kinds, as in jq."""
    if value is True:
        return "true"
    if value is False:
        return "false"
    return type_name(value)


_Frame = Generator[tuple[Any, Any, int], bool, bool]


def _contains_pairs(root_value: Any, root_argument: Any) -> bool:
    """Run the containment comparison without recursion.

    Each container comparison is a generator frame. It yields the child pair it needs decided and
    receives that pair's result. The driver keeps the frames on an explicit stack, so the depth of
    the value never depends on the Python recursion limit.
    """
    first = _open_pair(root_value, root_argument, 0)
    if isinstance(first, bool):
        return first
    stack: list[_Frame] = [first]
    reply: bool | None = None
    while True:
        frame = stack[-1]
        try:
            child_pair = frame.send(reply)  # type: ignore[arg-type]
        except StopIteration as finished:
            stack.pop()
            reply = bool(finished.value)
            if not stack:
                return reply
            continue
        child = _open_pair(*child_pair)
        if isinstance(child, bool):
            reply = child
        else:
            stack.append(child)
            reply = None


def _open_pair(value: Any, argument: Any, depth: int) -> bool | _Frame:
    """Decide a pair that needs no descent, or return the frame that decides a container pair."""
    if depth > MAX_CONTAINMENT_DEPTH:
        raise JqError("Containment check too deep")
    if _kind(value) != _kind(argument):
        return False
    if isinstance(argument, dict):
        return _object_frame(value, argument, depth)
    if isinstance(argument, list):
        return _array_frame(value, argument, depth)
    if isinstance(argument, str):
        return argument in value
    return ordering.equal(value, argument)


def _object_frame(value: dict[str, Any], argument: dict[str, Any], depth: int) -> _Frame:
    """Every key of the argument must exist in the value, and its value must contain the
    argument's value."""
    for key, wanted in argument.items():
        if key not in value:
            return False
        contained = yield (value[key], wanted, depth + 1)
        if not contained:
            return False
    return True


def _array_frame(value: list[Any], argument: list[Any], depth: int) -> _Frame:
    """Every element of the argument must be contained in some element of the value."""
    for wanted in argument:
        for candidate in value:
            if (yield (candidate, wanted, depth + 1)):
                break
        else:
            return False
    return True


#: The inspection builtins keyed by ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {
    "type/0": type_of,
    "length/0": length,
    "utf8bytelength/0": utf8bytelength,
    "keys/0": keys,
    "keys_unsorted/0": keys_unsorted,
    "has/1": has,
    "contains/1": contains,
}
