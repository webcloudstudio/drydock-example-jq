---
drydock_blueprint_id: bcc490a6-604c-4993-b63d-6dc8932217dc
drydock_core_id: bcc490a6-604c-4993-b63d-6dc8932217dc
---
# FEATURE: Math and Numeric Behavior

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Math builtins, non-finite values, double arithmetic and literal preservation. |

## Purpose

Provide jq's math builtins and numeric edge behavior on IEEE754 doubles. A number literal that reaches stdout unmodified keeps its original value.

## Math builtins

Define these with the manual's arities. Multi-argument functions ignore `.` and take the cartesian product over generator arguments, in the same order as other builtins with value arguments.

- Zero arguments, applied to `.`: `acos acosh asin asinh atan atanh cbrt ceil cos cosh erf erfc exp exp10 exp2 expm1 fabs floor gamma j0 j1 lgamma log log10 log1p log2 logb nearbyint rint round significand sin sinh sqrt tan tanh tgamma trunc y0 y1 frexp modf`.
- Two arguments: `atan2 copysign drem fdim fmax fmin fmod hypot jn ldexp nextafter nexttoward pow remainder scalb scalbln yn`.
- Three arguments: `fma`.

Behavior follows the C math library:

- A domain error yields NaN, and a pole or overflow yields a signed infinity. It never raises a Python exception. For example, `-1|sqrt` is NaN, `0|log` is negative infinity and `1000|exp` is infinity.
- `floor`, `ceil`, `trunc`, `round`, `rint` and `nearbyint` pass NaN and infinities through. `round` rounds halves away from zero. `rint` and `nearbyint` round halves to even.
- `gamma` is the log-gamma function, as in glibc. `tgamma` is the gamma function.
- `frexp` yields `[fraction, exponent]`. `modf` yields `[fraction, integer_part]`.
- `fma` rounds once. Compute it exactly (for example with `fractions.Fraction`) when `math.fma` is unavailable, because Python 3.11 is supported.
- A non-number input or argument raises an error in jq's form, such as `string ("a") number required`.
- `j0 j1 jn y0 y1 yn` are not in the standard library. They are defined, and calling one raises a catchable runtime error.

## Classification and constants

- `infinite` and `nan` produce positive infinity and NaN. Both have type `number`.
- `isinfinite`, `isnan` and `isnormal` return `false` for non-numbers.
- `isfinite` follows `sources/builtin.jq`: a number that is not infinite, which includes NaN.
- `normals` and `finites` select as `sources/builtin.jq` defines them.
- `abs` is `if . < 0 then - . else . end`, so a string passes through unchanged. `fabs` is the C function. `length` of a number is its absolute value.
- `have_decnum` and `have_literal_numbers` return `false`.

## Numeric representation

- Arithmetic, negation, comparison, `tostring`, `tojson`, string interpolation and error messages use the double value.
- A literal from the program or stdin that is not modified is written to stdout with its original value, at any nesting depth inside arrays and objects. A literal outside the double range is written in canonical decimal form, the form `str(decimal.Decimal(text))` produces, such as `9E+999999999`, `9.999999999E+999999999` or `1E-999999999`.
- A computed NaN is written as `null`. A computed infinity is written as `1.7976931348623157e+308` with its sign.
- A literal beyond the double range converts to a signed infinity, or to zero on underflow, for computation.
- Double-to-text uses the shortest round-trip digits. It uses exponent form only when the decimal point position is at or below -4, or exceeds the digit count by more than 15. Examples: `13911860366432392`, `12345678909876543000000`, `1e+17`, `0.12345678901234568`.
- NaN as an array index or slice bound follows the slice, path and assignment rules: reading `.[nan]` yields `null`, deleting it changes nothing, and setting it raises `Cannot set array element at NaN index`.
- `fromjson` accepts `NaN` and `-NaN`. Text such as `NaN1` raises `Invalid numeric literal at EOF at line 1, column 4 (while parsing 'NaN1')`.

## Programmatic Acceptance

=== AC math-functions ===
Intent: Representative one, two and three argument functions agree with the C math library on inputs inside their domains.
Suite: scoped

import json
import math
import subprocess
import sys

x = 0.5
unary = ["sin", "cos", "tan", "asin", "acos", "atan", "sinh", "cosh", "tanh", "exp",
         "log", "log2", "log10", "log1p", "expm1", "sqrt", "erf", "erfc", "lgamma", "tgamma"]
python_name = {"tgamma": "gamma"}
binary = [("pow", 2.0, 10.0, math.pow), ("atan2", 1.0, 2.0, math.atan2),
          ("hypot", 3.0, 4.0, math.hypot), ("fmod", 7.5, 2.0, math.fmod),
          ("copysign", 3.0, -1.0, math.copysign), ("fmax", 1.0, 2.0, max),
          ("fmin", 1.0, 2.0, min)]
a, b, c = 2.0, 3.0, 4.0
calls = list(unary)
expected = [getattr(math, python_name.get(n, n))(x) for n in unary]
for name, left, right, function in binary:
    calls.append(f"{name}({left};{right})")
    expected.append(function(left, right))
calls.append(f"fma({a};{b};{c})")
expected.append(a * b + c)
program = "[" + ", ".join(calls) + "]"
result = subprocess.run(["./jq", "-c", program], input=f"{x}\n", capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
actual = json.loads(result.stdout)
assert len(actual) == len(expected), (len(actual), len(expected))
for call, got, want in zip(calls, actual, expected):
    assert math.isclose(got, want, rel_tol=1e-12), (call, got, want)
=== END AC math-functions ===

=== AC math-classification ===
Intent: Domain errors become NaN or infinity, classification builtins answer as specified, and decimal support reports false.
Suite: scoped

import json
import subprocess
import sys

program = (
    "[(infinite|isinfinite), (nan|isnan), (1|isnormal), (0|isnormal), (nan|isfinite),"
    " (infinite|isfinite), have_decnum, have_literal_numbers,"
    " (-1|sqrt|isnan), (0|log|isinfinite), (1000|exp|isinfinite)]"
)
result = subprocess.run(["./jq", "-c", program], input="null\n", capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
actual = json.loads(result.stdout)
assert actual == [True, True, True, False, True, False, False, False, True, True, True], actual
=== END AC math-classification ===

=== AC math-unavailable-and-literals ===
Intent: An unavailable function raises a catchable runtime error, and an unmodified large literal survives output unchanged.
Suite: scoped

import json
import subprocess
import sys

uncaught = subprocess.run(["./jq", "-c", "j0"], input="1\n", capture_output=True, text=True)
print(uncaught.stderr, file=sys.stderr)
assert uncaught.returncode == 5, uncaught.returncode

marker = 7
caught = subprocess.run(["./jq", "-c", f"try j0 catch {marker}"], input="1\n", capture_output=True, text=True)
print(caught.stderr, file=sys.stderr)
assert caught.returncode == 0, caught.returncode
assert json.loads(caught.stdout) == marker, caught.stdout

literal = "100000000000000000001"
kept = subprocess.run(["./jq", "-c", "[.]"], input=literal + "\n", capture_output=True, text=True)
print(kept.stdout)
print(kept.stderr, file=sys.stderr)
assert kept.returncode == 0, kept.returncode
assert json.loads(kept.stdout) == [int(literal)], kept.stdout
=== END AC math-unavailable-and-literals ===

## User Acceptance

- None.

## Guardrails

- Use only the standard library, and never shell out to a system `jq`.
- No math call may end in a Python traceback or exit `1`.
- Do not report `have_decnum` or `have_literal_numbers` as `true`.
