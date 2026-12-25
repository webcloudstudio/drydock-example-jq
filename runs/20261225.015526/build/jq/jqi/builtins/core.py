"""Native builtins that belong to the generator core: ``empty`` for now.

Each implementation is an object following the contract in ``jqi.builtins.registry``.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from jqi.builtins.registry import register

__all__ = ["Empty"]


class Empty:
    """``empty``: yields no outputs, in either mode."""

    def values(self, args: tuple[Any, ...], value: Any, env: Any) -> Iterator[Any]:
        return iter(())

    def paths(self, args: tuple[Any, ...], value: Any, path: Any, env: Any) -> Iterator[Any]:
        return iter(())


register("empty", 0, Empty())
