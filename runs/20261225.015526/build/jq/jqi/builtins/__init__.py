"""Builtin registry and the native builtins.

Importing this package registers the native builtins in ``core``.
"""

from jqi.builtins import core as _core
from jqi.builtins.registry import Builtin, lookup, register

__all__ = ["Builtin", "lookup", "register"]
