---
drydock_blueprint_id: 603d798e-3e32-431c-b192-c18a4888d03c
drydock_core_id: 603d798e-3e32-431c-b192-c18a4888d03c
---
# FEATURE: Numbers and Output

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | jq number representation and compact JSON encoding of values. |
| Depends On  | ARCHITECTURE.md |
| Provides    | jqi.values.JNum, jqi.encoder.dumps |
| Phase       | 1 |

## Purpose

Represent numbers so that unmodified literals keep their spelling on standard output while every operation behaves as IEEE754 double arithmetic.

## Number Representation

`jqi.values.JNum(value, literal=None)` is a subclass of `float`.

- The float value is the IEEE754 double of the number.
- `literal` is the source spelling. It is set only for a number that came from an unmodified literal, and is `None` otherwise.
- Arithmetic on a `JNum` yields a plain `float`, which is a computed number with no literal.
- A boolean is never a number.

The behaviour is that of a build without decimal-number support: `have_decnum` is false.

## Encoding

`jqi.encoder.dumps(value, *, literals=True)` returns the compact JSON text of one value as a `str`.

- `literals=True` is the standard output form. A `JNum` whose literal is a valid JSON number is written in that spelling.
- `literals=False` is the form used by `tojson`, `tostring` and error text. Every number is written from its double.
- An `int` that is not a `bool` is accepted and treated as a computed number.

### Formatting a double

- NaN is written as `null`.
- Infinity is written as the largest finite double with its sign.
- Negative zero is written as `-0`.
- Otherwise use the shortest digits that round-trip, `d1…dn`, with the value equal to `0.d1…dn × 10^p`.
- Use exponent form only when `p <= -4` or `p > n + 15`. The form is `d1[.d2…dn]e±XX`, with a sign and at least two exponent digits, for example `1e+17` or `1e-05`.
- Otherwise use plain decimal form, with no trailing `.0`.

### Structure and strings

- There is no whitespace between tokens. Object members keep insertion order.
- Strings escape `"`, `\`, backspace, form feed, newline, carriage return and tab with their short forms. Other characters below U+0020, and U+007F, use `\u00XX`. All other characters are written as themselves.
- Encoding does not use Python recursion.
- The outermost value has depth 0 and each array or object adds one for its members. A value at a depth greater than 10000 is replaced by the unquoted marker `<skipped: too deep>`.

## Programmatic Acceptance

=== AC numbers-literal-preservation ===
Intent: A valid JSON literal keeps its spelling in stdout form, while the tojson form and arithmetic use the double.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.encoder import dumps
from jqi.values import JNum

big = "1000000000000000002"
number = JNum(float(big), big)
assert number.literal == big
assert dumps(number) == big
assert dumps([number]) == "[" + big + "]"
assert dumps(number, literals=False) == "1e+18"

precise = "13911860366432393"
value = JNum(float(precise), precise)
assert dumps(value - 10) == str(int(float(precise) - 10))
assert dumps(value, literals=False) == str(int(float(precise)))

huge = "1E+1000"
overflow = JNum(float(huge), huge)
assert dumps(overflow) == huge
assert dumps(overflow, literals=False) == repr(sys.float_info.max)
=== END AC numbers-literal-preservation ===

=== AC numbers-double-format ===
Intent: Computed doubles use jq's plain or exponent form, and NaN, infinity and non-JSON spellings are normalized.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.encoder import dumps
from jqi.values import JNum

assert dumps(100.0) == str(100)
assert dumps(5) == str(5)
assert dumps(1e15) == str(10**15)
assert dumps(1e16) == "1e+16"
assert dumps(1e17) == "1e+17"
assert dumps(0.0001) == "0.0001"
assert dumps(0.00001) == "1e-05"
assert dumps(-1.5) == "-1.5"
assert dumps(-0.0) == "-0"
assert dumps(float("nan")) == "null"
assert dumps(float("inf")) == repr(sys.float_info.max)
assert dumps(float("-inf")) == repr(-sys.float_info.max)
assert dumps(JNum(float("nan"), "NaN")) == "null"
assert dumps(JNum(float("inf"), "Infinity")) == repr(sys.float_info.max)
assert dumps(JNum(float("1."), "1.")) == str(1)
=== END AC numbers-double-format ===

=== AC numbers-compact-structure ===
Intent: Values encode compactly in insertion order, booleans stay booleans and control characters are escaped.

import json
import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.encoder import dumps

value = {"b": [1.0, True, False, None, "x"], "a": {}, "c": []}
plain = {"b": [1, True, False, None, "x"], "a": {}, "c": []}
assert dumps(value) == json.dumps(plain, separators=(",", ":"))

text = "q\"b\\s/\b\f\n\r\t\x00\x01"
assert dumps(text) == json.dumps(text)

delete = "\x7f"
encoded = dumps(delete)
assert delete not in encoded
assert json.loads(encoded) == delete
=== END AC numbers-compact-structure ===

=== AC numbers-deep-encoding ===
Intent: Deep arrays encode without recursion failure, and only a value deeper than 10000 is replaced by the marker.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.encoder import dumps

value = []
for _ in range(10000):
    value = [value]
limit = 10001
assert dumps(value) == "[" * limit + "]" * limit

text = dumps([value])
assert text.startswith("[" * limit)
assert text.endswith("]" * limit)
middle = text[limit:-limit]
assert "skipped" in middle and "deep" in middle, middle
=== END AC numbers-deep-encoding ===

## User Acceptance

- None.

## Guardrails

- Never write a preserved spelling that is not valid JSON.
- Never use a literal spelling for arithmetic, comparison, `tojson`, `tostring` or error text.
- Do not treat a boolean as a number.
