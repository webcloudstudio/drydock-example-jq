"""Public package for the standalone jq interpreter."""

from .errors import CompileError, RuntimeError

__all__ = ["CompileError", "RuntimeError"]
