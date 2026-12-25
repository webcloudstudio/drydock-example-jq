"""Builtin registry, keyed by ``(name, arity)``.

A builtin implementation follows the filter contract of ``ARCHITECTURE.md``. It is an object with:

- ``values(args, value, env)``: yields each output in order. ``args`` is a tuple of compiled
  filters, one per parameter, each usable with ``.values`` and ``.paths``.
- ``paths(args, value, path, env)`` (optional): path mode, yielding ``(output, path)`` pairs. When
  absent, the compiler derives path mode from ``values`` with ``path`` set to ``None``.
"""

from __future__ import annotations

from typing import Any, Protocol

__all__ = ["Builtin", "lookup", "register"]


class Builtin(Protocol):
    def values(self, args: tuple[Any, ...], value: Any, env: Any) -> Any: ...


_REGISTRY: dict[tuple[str, int], Any] = {}


def register(name: str, arity: int, impl: Any) -> None:
    """Record ``impl`` for ``name`` with ``arity`` parameters. Registering a key twice is an error."""
    key = (name, arity)
    if key in _REGISTRY:
        raise ValueError(f"builtin {name}/{arity} is already registered")
    _REGISTRY[key] = impl


def lookup(name: str, arity: int) -> Any | None:
    """Return the implementation for ``name``/``arity``, or ``None`` when no such builtin exists."""
    return _REGISTRY.get((name, arity))
