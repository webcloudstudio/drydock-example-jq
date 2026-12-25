"""jq value model: the number representation.

A jq number is an IEEE754 double. A number that came straight from a JSON literal in the input or
the program also remembers its source spelling, so unmodified numbers keep that spelling on
standard output. Any computation yields a plain ``float`` with no spelling.

The behaviour matches a build without decimal-number support, so ``HAVE_DECNUM`` is false.
"""

from __future__ import annotations

from typing import Final

__all__ = ["HAVE_DECNUM", "JNum"]

#: jq was built without decimal-number support: every number is a double.
HAVE_DECNUM: Final = False


class JNum(float):
    """A jq number: a double plus, for an unmodified literal, its source spelling.

    ``literal`` is ``None`` for a number that did not come from a literal. Arithmetic on a
    ``JNum`` returns a plain ``float``, which carries no spelling.
    """

    literal: str | None

    def __new__(cls, value: float, literal: str | None = None) -> JNum:
        number = super().__new__(cls, value)
        number.literal = literal
        return number

    def __repr__(self) -> str:
        if self.literal is None:
            return f"JNum({float(self)!r})"
        return f"JNum({float(self)!r}, {self.literal!r})"
