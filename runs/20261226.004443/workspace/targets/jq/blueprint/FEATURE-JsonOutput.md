---
drydock_blueprint_id: 69d31a02-ada2-421f-b361-09715f14b866
drydock_core_id: 69d31a02-ada2-421f-b361-09715f14b866
---
# FEATURE: JSON Output

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Compact JSON encoding of jq values with literal and double number forms. |

## Purpose

`jqlib.jsonout` turns a jq value into one compact line. Standard output keeps unchanged number literals. `tostring`, `tojson` and error-message dumps use IEEE754 double form.

## Interface

`jqlib.jsonout.dumps(value, literal=True) -> str`

- The result holds no newline and no space outside strings.
- Object keys are written in insertion order.
- Strings escape `"`, `\`, backspace, form feed, newline, carriage return and tab with their short forms. Other characters below U+0020, and U+007F, use `\u00XX`. Other characters are written as is. A lone surrogate is written as U+FFFD.

## Numbers

With `literal=True`, a `JqNumber` is written so that it decodes to the same value as its source literal:

- A literal that already follows the JSON number grammar is written unchanged, including large integers and huge exponents.
- Any other literal is rewritten minimally: drop a leading `+`, drop redundant leading zeros, add `0` before a leading `.`, and drop a `.` with no digits after it.

With `literal=False`, and for every plain `float`, the number is rendered from its double value:

- NaN is `null`.
- An infinity becomes `1.7976931348623157e+308` with its sign.
- Otherwise take the shortest round-trip digits `D` and the decimal point position `P`, so that the value is `0.D * 10^P`.
  - If `P <= -4` or `P > len(D) + 15`, use exponent form: first digit, then `.` and the remaining digits if any, then `e`, the sign of `P - 1`, and at least two exponent digits.
  - Otherwise use plain decimal form, padding with zeros. Integral values have no fraction.
- Negative zero is `-0`.

## Depth

The outermost container is at depth 0. A container at a depth greater than 10000 is written as `<skipped: too deep>` in place of its content. Encoding is iterative.

## Programmatic Acceptance

=== AC json-output-literal ===
Intent: Unchanged number literals reach stdout with the same decoded value, including forms that are not valid JSON as written.

import json
import sys

sys.path.insert(0, ".")
from jqlib.jsonout import dumps
from jqlib.values import JqNumber

for text in ["0.12345678901234567890123456789", "1000000000000000002", "-13911860366432393", "1E+1000", "1.000", "100e-2"]:
    out = dumps(JqNumber(text))
    assert out == text, (text, out)

for text in ["007", ".5", "1.", "+5.43"]:
    out = dumps(JqNumber(text))
    assert json.loads(out) == float(text), (text, out)
=== END AC json-output-literal ===

=== AC json-output-double ===
Intent: Double form renders large, small, integral, infinite and NaN numbers as jq does without decNumber.

import sys

sys.path.insert(0, ".")
from jqlib.jsonout import dumps
from jqlib.values import JqNumber

table = [
    (JqNumber("13911860366432393"), "13911860366432392"),
    (JqNumber("12345678909876543212345"), "12345678909876543000000"),
    (JqNumber("0.12345678901234567890123456789"), "0.12345678901234568"),
    (JqNumber("1E+1000"), "1.7976931348623157e+308"),
    (JqNumber("-1E+1000"), "-1.7976931348623157e+308"),
    (JqNumber("1.000"), "1"),
    (1e17, "1e+17"),
    (1.05e-19, "1.05e-19"),
    (float("nan"), "null"),
]
for value, expected in table:
    out = dumps(value, literal=False)
    assert out == expected, (float(value), out, expected)

assert dumps(float("nan")) == "null"
=== END AC json-output-double ===

=== AC json-output-structure ===
Intent: Containers encode compactly in key order and strings with quotes and control characters stay on one line.

import json
import sys

sys.path.insert(0, ".")
from jqlib.jsonout import dumps

plain = {"b": [True, False, None, []], "a": {}}
compact = json.dumps(plain, separators=(",", ":"))
assert dumps(plain) == compact, dumps(plain)

tricky = {"z": "q\"\\/\b\f\n\r\t\x01\x7f", "y": ["\u03bc"]}
out = dumps(tricky)
assert "\n" not in out and "\r" not in out
decoded = json.loads(out)
assert decoded == tricky, decoded
assert list(decoded) == list(tricky)
=== END AC json-output-structure ===

=== AC json-output-depth ===
Intent: Depth 10000 encodes in full and depth 10001 emits the skip marker, without Python recursion.

import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, ".")
sys.path.insert(0, "sources")
import run_conformance as harness
from jqlib.jsonout import dumps

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
program = next(c.program for c in cases if "try (fromjson) catch" in c.program)
marker = re.findall(r'contains\("([^"]*)"\)', program)[0]

sys.setrecursionlimit(200)
value = []
for _ in range(10000):
    value = [value]
full = dumps(value, literal=False)
assert marker not in full
assert full.count("[") == 10001 and full.count("]") == 10001

deeper = dumps([value], literal=False)
assert marker in deeper
assert deeper.count("[") == 10001, deeper.count("[")
=== END AC json-output-depth ===

## User Acceptance

- None.

## Guardrails

- Never write `NaN` or `Infinity` to output.
- Encoding must not depend on Python recursion depth.
