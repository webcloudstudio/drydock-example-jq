"""Math builtins and numeric edge behaviour (BLT-009).

The one, two and three argument C math functions of the manual, plus the classification builtins
``infinite``, ``isinfinite``, ``isnan`` and ``isnormal``, and ``fabs``, ``have_decnum`` and
``have_literal_numbers``. ``nan`` lives in :mod:`jqlang.loops`, and ``abs``, ``isfinite``,
``normals`` and ``finites`` are jq definitions in :mod:`jqlang.prelude`.

Every function follows the C library rather than Python's exceptions. A domain error yields NaN,
a pole or an overflow yields a signed infinity, and no call raises a Python exception. A
non-number input or argument raises :class:`JqError` in jq's message form. The Bessel functions
``j0 j1 jn y0 y1 yn`` are not in the standard library; they are defined and raise when called.

Each entry is keyed ``name/arity``. Zero-arity functions take the input; multi-argument functions
ignore it and receive their argument values, product order as in the other builtins.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable
from fractions import Fraction
from typing import Any

from jqlang.errors import JqError
from jqlang.values import describe, type_name

INF = math.inf
NAN = math.nan

#: Exponent bound used when scaling. Any double is either zeroed or infinite well inside it.
_SCALE_LIMIT = 100000


def _number(value: Any) -> float:
    """The double value of a jq number, or a :class:`JqError` in jq's form."""
    if type_name(value) != "number":
        raise JqError(f"{describe(value)} number required")
    return float(value)


def _finite(x: float) -> bool:
    return not (math.isinf(x) or math.isnan(x))


def _is_odd_integer(y: float) -> bool:
    return _finite(y) and y == math.floor(y) and int(y) % 2 != 0


def _is_integer(y: float) -> bool:
    return _finite(y) and y == math.floor(y)


def _guard(function: Callable[[float], float], overflow: Callable[[float], float] | None = None):
    """Wrap a math function so a domain error gives NaN and an overflow gives ``overflow(x)``
    (positive infinity unless stated)."""

    def guarded(x: float) -> float:
        try:
            return function(x)
        except ValueError:
            return NAN
        except OverflowError:
            return overflow(x) if overflow is not None else INF

    return guarded


def _applied(function: Callable[..., float]) -> Callable[..., float]:
    """A zero-argument builtin: the function of the input's double value."""

    def builtin(value: Any) -> float:
        return function(_number(value))

    return builtin


def _with_arguments(function: Callable[..., Any]) -> Callable[..., Any]:
    """A builtin with value arguments: ignores the input, converts each argument to a double."""

    def builtin(_value: Any, *arguments: Any) -> Any:
        return function(*(_number(argument) for argument in arguments))

    return builtin


def _unavailable(name: str) -> Callable[..., Any]:
    """A function the standard library cannot compute. Calling it raises a catchable error."""

    def builtin(_value: Any, *_arguments: Any) -> Any:
        raise JqError(f"{name} is not available: the Bessel functions are not implemented")

    return builtin


# --------------------------------------------------------------------------------------------
# One-argument functions
# --------------------------------------------------------------------------------------------


def _integral(function: Callable[[float], int]) -> Callable[[float], float]:
    """Round to an integral value, keeping the sign of the input so a zero result keeps it too.
    NaN and infinities pass through."""

    def rounded(x: float) -> float:
        if x == 0 or not _finite(x):
            return x
        return math.copysign(float(function(x)), x)

    return rounded


def _round_half_away(x: float) -> float:
    """C ``round``: halves go away from zero."""
    if x == 0 or not _finite(x):
        return x
    magnitude = abs(x)
    whole = math.floor(magnitude)
    if magnitude - whole >= 0.5:
        whole += 1
    return math.copysign(float(whole), x)


def _log(x: float) -> float:
    if x == 0:
        return -INF
    return _guard(math.log)(x)


def _log_base(function: Callable[[float], float]) -> Callable[[float], float]:
    def logarithm(x: float) -> float:
        if x == 0:
            return -INF
        return _guard(function)(x)

    return logarithm


def _log1p(x: float) -> float:
    if x == -1:
        return -INF
    return _guard(math.log1p)(x)


def _atanh(x: float) -> float:
    if x == 1:
        return INF
    if x == -1:
        return -INF
    return _guard(math.atanh)(x)


def _sinh_overflow(x: float) -> float:
    return math.copysign(INF, x)


def _exp10(x: float) -> float:
    return _guard(lambda y: math.pow(10.0, y))(x)


def _lgamma(x: float) -> float:
    """Log-gamma, as glibc's ``lgamma`` and jq's ``gamma``. Poles at zero and the negative
    integers are positive infinity."""
    if math.isnan(x):
        return x
    if math.isinf(x) or (x <= 0 and _is_integer(x)):
        return INF
    return _guard(math.lgamma)(x)


def _tgamma(x: float) -> float:
    """The gamma function. A zero input gives a signed infinity; a negative integer gives NaN."""
    if math.isnan(x):
        return x
    if x == 0:
        return math.copysign(INF, x)
    if math.isinf(x):
        return INF if x > 0 else NAN
    if x < 0 and _is_integer(x):
        return NAN
    return _guard(math.gamma)(x)


def _logb(x: float) -> float:
    """The unbiased exponent: floor(log2(|x|)). Zero gives negative infinity."""
    if x == 0:
        return -INF
    if not _finite(x):
        return abs(x)
    _mantissa, exponent = math.frexp(x)
    return float(exponent - 1)


def _significand(x: float) -> float:
    """The mantissa scaled into [1, 2), keeping the sign."""
    if x == 0 or not _finite(x):
        return x
    mantissa, _exponent = math.frexp(x)
    return 2.0 * mantissa


def _frexp(x: float) -> list[float]:
    mantissa, exponent = math.frexp(x)
    return [mantissa, float(exponent)]


def _modf(x: float) -> list[float]:
    fraction, integer = math.modf(x)
    return [fraction, integer]


#: Single-argument functions. Each takes the input's double and returns a double or a pair.
_UNARY: dict[str, Callable[[float], Any]] = {
    "acos": _guard(math.acos),
    "acosh": _guard(math.acosh),
    "asin": _guard(math.asin),
    "asinh": math.asinh,
    "atan": math.atan,
    "atanh": _atanh,
    "cbrt": math.cbrt,
    "ceil": _integral(math.ceil),
    "cos": _guard(math.cos),
    "cosh": _guard(math.cosh),
    "erf": math.erf,
    "erfc": math.erfc,
    "exp": _guard(math.exp),
    "exp10": _exp10,
    "exp2": _guard(math.exp2),
    "expm1": _guard(math.expm1),
    "floor": _integral(math.floor),
    "gamma": _lgamma,
    "lgamma": _lgamma,
    "tgamma": _tgamma,
    "log": _log,
    "log10": _log_base(math.log10),
    "log1p": _log1p,
    "log2": _log_base(math.log2),
    "logb": _logb,
    "nearbyint": _integral(round),
    "rint": _integral(round),
    "round": _round_half_away,
    "significand": _significand,
    "sin": _guard(math.sin),
    "sinh": _guard(math.sinh, _sinh_overflow),
    "sqrt": _guard(math.sqrt),
    "tan": _guard(math.tan),
    "tanh": math.tanh,
    "trunc": _integral(math.trunc),
    "frexp": _frexp,
    "modf": _modf,
}


# --------------------------------------------------------------------------------------------
# Two- and three-argument functions
# --------------------------------------------------------------------------------------------


def _pow(x: float, y: float) -> float:
    """C ``pow``. A zero base to a negative power is a pole; a negative base to a non-integer
    power is NaN; overflow is infinity with the sign the result would have."""
    try:
        return math.pow(x, y)
    except ValueError:
        if x == 0 and y < 0:
            negative = math.copysign(1.0, x) < 0 and _is_odd_integer(y)
            return -INF if negative else INF
        return NAN
    except OverflowError:
        negative = x < 0 and _is_odd_integer(y)
        return -INF if negative else INF


def _ldexp(x: float, exponent: float) -> float:
    """``x * 2**exponent``, with the exponent truncated toward zero. Overflow gives a signed
    infinity and underflow a signed zero."""
    if math.isnan(x):
        return x
    if math.isnan(exponent):
        return NAN
    bound = float(_SCALE_LIMIT)
    clamped = int(max(-bound, min(bound, exponent)))
    try:
        return math.ldexp(x, clamped)
    except OverflowError:
        return math.copysign(INF, x)


def _scalb(x: float, exponent: float) -> float:
    """C ``scalb``: a non-integer exponent is a domain error."""
    if math.isnan(x):
        return x
    if math.isnan(exponent) or (_finite(exponent) and not _is_integer(exponent)):
        return NAN
    return _ldexp(x, exponent)


def _scalbln(x: float, exponent: float) -> float:
    """C ``scalbln``: the exponent is truncated to an integer."""
    return _ldexp(x, exponent)


def _fdim(x: float, y: float) -> float:
    if math.isnan(x) or math.isnan(y):
        return NAN
    return x - y if x > y else 0.0


def _fmax(x: float, y: float) -> float:
    """C ``fmax``: a NaN argument yields the other."""
    if math.isnan(x):
        return y
    if math.isnan(y):
        return x
    return max(x, y)


def _fmin(x: float, y: float) -> float:
    """C ``fmin``: a NaN argument yields the other."""
    if math.isnan(x):
        return y
    if math.isnan(y):
        return x
    return min(x, y)


def _fmod(x: float, y: float) -> float:
    """C ``fmod``: a zero divisor or an infinite dividend is a domain error."""
    try:
        return math.fmod(x, y)
    except ValueError:
        return NAN


def _remainder(x: float, y: float) -> float:
    """IEEE remainder. A zero divisor or an infinite dividend is a domain error."""
    try:
        return math.remainder(x, y)
    except ValueError:
        return NAN


def _hypot(x: float, y: float) -> float:
    return math.hypot(x, y)


def _fma(x: float, y: float, z: float) -> float:
    """``x * y + z`` with one rounding. Finite operands are computed exactly."""
    if not (_finite(x) and _finite(y) and _finite(z)):
        return x * y + z
    exact = Fraction(x) * Fraction(y) + Fraction(z)
    if exact == 0:
        return x * y + z
    try:
        return float(exact)
    except OverflowError:
        return INF if exact > 0 else -INF


def _nextafter(x: float, y: float) -> float:
    return math.nextafter(x, y)


_BINARY: dict[str, Callable[..., Any]] = {
    "atan2": math.atan2,
    "copysign": math.copysign,
    "drem": _remainder,
    "fdim": _fdim,
    "fmax": _fmax,
    "fmin": _fmin,
    "fmod": _fmod,
    "hypot": _hypot,
    "ldexp": _ldexp,
    "nextafter": _nextafter,
    "nexttoward": _nextafter,
    "pow": _pow,
    "remainder": _remainder,
    "scalb": _scalb,
    "scalbln": _scalbln,
}


# --------------------------------------------------------------------------------------------
# Classification and constants
# --------------------------------------------------------------------------------------------


def infinite(_value: Any) -> float:
    """Positive infinity. The input is ignored."""
    return INF


def isinfinite(value: Any) -> bool:
    """Whether a number is infinite. Non-numbers are not."""
    return type_name(value) == "number" and math.isinf(float(value))


def isnan(value: Any) -> bool:
    """Whether a number is NaN. Non-numbers are not."""
    return type_name(value) == "number" and math.isnan(float(value))


def isnormal(value: Any) -> bool:
    """Whether a number is normal: finite, non-zero and not subnormal. Non-numbers are not."""
    if type_name(value) != "number":
        return False
    magnitude = abs(float(value))
    return _finite(magnitude) and magnitude >= sys.float_info.min


def have_decnum(_value: Any) -> bool:
    """This implementation keeps doubles, not decimal numbers."""
    return False


def have_literal_numbers(_value: Any) -> bool:
    """Literal text is kept for unmodified numbers, but the feature flag reports false."""
    return False


def _fabs(value: Any) -> float:
    return math.fabs(_number(value))


#: The math and numeric builtins keyed by ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {}

for _name, _function in _UNARY.items():
    BUILTINS[f"{_name}/0"] = _applied(_function)
BUILTINS["fabs/0"] = _fabs
for _name in ("j0", "j1", "y0", "y1"):
    BUILTINS[f"{_name}/0"] = _unavailable(f"{_name}/0")
BUILTINS["jn/2"] = _unavailable("jn/2")
BUILTINS["yn/2"] = _unavailable("yn/2")
for _name, _function in _BINARY.items():
    BUILTINS[f"{_name}/2"] = _with_arguments(_function)
BUILTINS["fma/3"] = _with_arguments(_fma)
BUILTINS["infinite/0"] = infinite
BUILTINS["isinfinite/0"] = isinfinite
BUILTINS["isnan/0"] = isnan
BUILTINS["isnormal/0"] = isnormal
BUILTINS["have_decnum/0"] = have_decnum
BUILTINS["have_literal_numbers/0"] = have_literal_numbers
