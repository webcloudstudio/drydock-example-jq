---
drydock_blueprint_id: d87757e1-9123-43a3-a500-8209ec714686
drydock_core_id: d87757e1-9123-43a3-a500-8209ec714686
---
# FEATURE: JSON Values

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | jq value model, JSON reader and writer, number formatting and the runtime error type. |
| Depends On  | ARCHITECTURE.md |
| Provides    | jqi.values, jqi.jsonio.parse_stream, jqi.jsonio.dumps |
| Phase       | 1 |

## Purpose

Every later stage represents, reads, writes and describes jq values through these two modules.

## Value Model

| jq type | Python representation |
|---|---|
| null | `None` |
| boolean | `bool` |
| number | `float`, or `jqi.values.Number` (a `float` subclass) |
| string | `str` |
| array | `list` |
| object | `dict` with string keys in insertion order |

- Filters treat values as immutable. No stage mutates a list or dict it received.
- Booleans are never equal to numbers.
- `Number(text)` is the double parsed from `text` and keeps `text` in `.literal`. Arithmetic on it returns a plain `float`, which drops the literal.

## `jqi.values`

| Name | Contract |
|---|---|
| `Number(text)` | Literal-preserving number |
| `type_name(v)` | `null`, `boolean`, `number`, `string`, `array` or `object` |
| `equal(a, b)` | Structural jq equality, traversed with an explicit stack; object key order is ignored |
| `format_number(x)` | Text of a double |
| `truncated_dump(v)` | Compact dump cut for error messages |
| `describe(v)` | `type_name(v)`, a space, then `truncated_dump(v)` in parentheses |
| `JqError(value)` | Exception carrying any jq value in `.value` |

### Number Formatting

`format_number` follows jq's double formatting:

- Take the shortest round-trip digits. Let `n` be the digit count and `p` the decimal point position.
- If `p <= -4` or `p > n + 15`, use exponential form: one digit, an optional fraction, `e`, a sign and at least two exponent digits.
- Otherwise use plain form, padding with zeros. Integral values have no `.0`.
- NaN is `null`. Infinities are `1.7976931348623157e+308` with their sign.

### Truncated Dumps

The dump is formatted from doubles and measured in UTF-8 bytes. A dump of at most 29 bytes is unchanged. A longer one keeps the longest prefix of whole code points that, together with the suffix, fits in 29 bytes. The suffix is `..."` for a string, `...]` for an array, `...}` for an object and `...` otherwise.

## `jqi.jsonio`

| Name | Contract |
|---|---|
| `parse_stream(text)` | Lazy iterator over whitespace-separated JSON values; raises `JqError` at the first malformed value, after yielding the earlier ones |
| `parse_value(text)` | Exactly one value, otherwise `JqError` |
| `parse_number(text)` | `Number` when the whole string is a jq number, otherwise `None` |
| `dumps(value, literals=True)` | Compact JSON text |

### Reader

- Uses an explicit stack, not recursion.
- Ignores a leading byte order mark.
- Accepts `nan`, `inf` and `infinity` in any letter case with an optional sign, so `NaN`, `-NaN` and `Infinity` are read. Payload forms such as `NaN1` are rejected.
- `parse_number` also accepts a leading `+` and a leading or trailing decimal point. It accepts no surrounding whitespace.
- Numbers are returned as `Number`.
- A duplicate object key keeps its first position and takes the last value.
- Surrogate pairs combine. A lone surrogate becomes U+FFFD.
- A container opened inside 10000 open containers raises `Exceeds depth limit for parsing`.
- The error value is a string in jq's form: the reason, ` at line L, column C`, with `at EOF` before the position when input ended the token. `parse_value` appends ` (while parsing '<text>')`. A bad token is reported at the column of the delimiter that ended it, or of its last character at end of input. Examples are in `sources/jq.test`.

### Writer

- Uses an explicit stack, not recursion.
- With `literals=True` (program output), a `Number` whose literal is valid JSON number syntax is written as that literal, including one beyond double range. Every other number uses `format_number`.
- With `literals=False` (used by `tostring`, `tojson` and error messages), every number uses `format_number`.
- Strings escape `"`, `\`, control characters and U+007F. Other code points are written unescaped.
- A value nested more than 10000 levels below the root is written as `<skipped: too deep>`.

## Programmatic Acceptance

Intent: Compact text with unmodified literals, including one beyond double range, is written back unchanged.
Intent: The trailing zeros, the 1E+1000 literal beyond double range and the 17-digit integer each need the literal kept, so a formatted rewrite changes the text.

=== AC json-roundtrip ===
"""
Intent: Compact text with unmodified literals, including one beyond double range, is written back unchanged.
Intent: The fixtures keep trailing zeros, a 1E+1000 literal beyond double range and a 17-digit integer, so the writer must reproduce the source text rather than format_number output.
"""

import sys

sys.path.insert(0, ".")
from jqi import jsonio

for source in ['{"b":[1.000,true,false,null,"x"],"a":{}}', "[1E+1000,13911860366432393,100e-2]"]:
    written = jsonio.dumps(jsonio.parse_value(source))
    assert written == source, (source, written)
=== END AC json-roundtrip ===

Intent: A stream of values after a byte order mark is read lazily, yielding good values before a bad one.
Intent: The BOM-prefixed mixed values and the truncated trailing array check that good values are yielded before the error.

=== AC json-stream ===
"""
Intent: A stream of values after a byte order mark is read lazily, yielding good values before a bad one.
Intent: The mixed scalar, array and object forms exercise the separator handling, and the truncated trailing array checks that the earlier values are yielded before JqError is raised.
"""

import sys

sys.path.insert(0, ".")
from jqi import jsonio
from jqi.values import JqError

values = list(jsonio.parse_stream("\ufeff1 [2]\n{\"k\":3}"))
assert values == [1.0, [2.0], {"k": 3.0}], values

stream = jsonio.parse_stream("1 [2,")
assert next(stream) == 1.0
try:
    next(stream)
except JqError:
    pass
else:
    raise AssertionError("truncated array was accepted")
=== END AC json-stream ===

Intent: Doubles format as jq does across the plain and exponential thresholds and for non-finite values, so an off-by-one in the exponent test changes a fixture's text.
Intent: The fixtures sit on each threshold, 1e15 plain and 1e16 and 1e17 exponential, and 1e-5 and 1.05e-19 exponential, so an off-by-one in the p comparison changes the expected text.

=== AC json-number-format ===
"""
Intent: Doubles format as jq does, across the plain and exponential thresholds and non-finite values; an off-by-one in the exponent test changes a fixture's text.
Intent: The fixtures sit on each threshold, 1e15 plain and 1e16 and 1e17 exponential, and 1e-5 and 1.05e-19 exponential, so an off-by-one in the p comparison changes the expected text.
"""

import sys

sys.path.insert(0, ".")
from jqi import jsonio

table = [
    (float("12345678909876543212345"), "12345678909876543000000"),
    (1e17, "1e+17"),
    (1e16, "1e+16"),
    (1e15, "1000000000000000"),
    (1.05e-19, "1.05e-19"),
    (1e-5, "1e-05"),
    (0.0001, "0.0001"),
    (3.0, "3"),
    (-2.5, "-2.5"),
    (float("inf"), "1.7976931348623157e+308"),
    (float("-inf"), "-1.7976931348623157e+308"),
    (float("nan"), "null"),
]
for number, expected in table:
    written = jsonio.dumps(number)
    assert written == expected, (number, written, expected)
=== END AC json-number-format ===

Intent: Arithmetic and literals=False drop the literal, while plain output keeps it.
Intent: The fixture "1.000" keeps its trailing zeros only while it is still a Number, so the three arithmetic forms show that the literal is lost once a float result is produced.

=== AC json-literal-drop ===
"""
Intent: Arithmetic and literals=False drop the literal, while plain output keeps it; the fixture 1.000 shows the literal survives only while the value is still a Number.
Intent: The fixture 1.000 keeps its trailing zeros only while it is still a Number, so the arithmetic forms show that the literal is lost once a float result is produced.
"""

import sys

sys.path.insert(0, ".")
from jqi import jsonio

literal = "1.000"
number = jsonio.parse_value(literal)
assert jsonio.dumps(number) == literal
assert jsonio.dumps(number, literals=False) == "1"
assert jsonio.dumps(number + 0) == "1"
assert jsonio.dumps(-number) == "-1"
=== END AC json-literal-drop ===

Intent: NaN and Infinity forms are read, then written as null and the signed maximum double.
Intent: The fixture mixes signed and unsigned NaN and both infinities, so the reader's case-insensitive forms and the writer's sign handling are each checked in one array.

=== AC json-nonfinite ===
"""
Intent: NaN and Infinity forms are read, then written as null and the signed maximum double; the mixed-sign fixture checks the reader's case-insensitive forms and the writer's sign handling.
Intent: The mixed NaN and Infinity fixture checks reader case-insensitivity and writer sign handling in one array.
"""

import math
import sys

sys.path.insert(0, ".")
from jqi import jsonio

values = jsonio.parse_value("[NaN,-NaN,Infinity,-Infinity]")
assert math.isnan(values[0]) and math.isnan(values[1]), values
assert values[2] == math.inf and values[3] == -math.inf, values
written = jsonio.dumps(values)
assert written == "[null,null,1.7976931348623157e+308,-1.7976931348623157e+308]", written
assert math.isnan(jsonio.parse_value("nan"))
=== END AC json-nonfinite ===

Intent: Malformed and NaN payload texts raise JqError, with the line and column the corpus shows.
Intent: The NaN1 and NaN10 fixtures fail at the column of their last character, and the single-quoted object fails at its bad token, so each pins a column rule.

=== AC json-errors ===
"""
Intent: Malformed and NaN payload texts raise JqError with the line and column the corpus shows; NaN1 and NaN10 fail at their last character, and the single-quoted object fails at its bad token.
Intent: The payload fixtures NaN1 and NaN10 must fail at the column of their last character, and the object with single quotes fails at its colon-adjacent token, which pins the reporting rule for bad tokens.
"""

import re
import sys

sys.path.insert(0, ".")
from jqi import jsonio
from jqi.values import JqError

def failure(text):
    try:
        jsonio.parse_value(text)
    except JqError as error:
        return error.value
    raise AssertionError(("accepted", text))

for text in ["[1,", "[1,]", '{"a"}', "tru", "1 2"]:
    failure(text)

for text, column in [("NaN1", 4), ("NaN10", 5), ("{'a': 123}", 5)]:
    message = failure(text)
    found = re.search(r"line (\d+), column (\d+)", message)
    assert found, message
    assert (int(found[1]), int(found[2])) == (1, column), message
    assert text in message, message
=== END AC json-errors ===

Intent: parse_number accepts jq number strings and returns None for padded or trailing text.
Intent: The accepted fixtures include a leading plus, a leading decimal point and a trailing-zero-free decimal, and the rejected fixtures include surrounding spaces, a trailing letter and the empty string, which is where a lax check would wrongly succeed.

=== AC json-parse-number ===
"""
Intent: parse_number accepts jq number strings and returns None for padded or trailing text; the empty string is the case a lax check would wrongly accept.
Intent: The accepted leading-plus and leading-point fixtures and the padded, trailing-letter and empty rejected fixtures each mark one side of the rule.
"""

import sys

sys.path.insert(0, ".")
from jqi import jsonio

for text in ["+5.43", ".89", "-876", "6.7"]:
    assert jsonio.parse_number(text) == float(text), text
for text in [" 4", "5 ", "2a", ""]:
    assert jsonio.parse_number(text) is None, repr(text)
=== END AC json-parse-number ===

Intent: The reader accepts 10000 nested containers and rejects one more; the writer skips past its limit.
Intent: The boundary fixtures sit exactly at 10000 and 10001 levels, so an off-by-one in either the reader or the writer changes the outcome of one of the two assertions.

=== AC json-depth ===
"""
Intent: The reader accepts 10000 nested containers and rejects one more, and the writer skips past its limit; the fixtures sit exactly on 10000 and 10001 levels.
Intent: The 10000 and 10001 level fixtures sit exactly on the reader and writer limit, so an off-by-one changes one assertion.
"""

import sys

sys.path.insert(0, ".")
from jqi import jsonio
from jqi.values import JqError

limit = "[" * 10000 + "]" * 10000
assert jsonio.dumps(jsonio.parse_value(limit)) == limit
try:
    jsonio.parse_value("[" * 10001 + "]" * 10001)
except JqError:
    pass
else:
    raise AssertionError("over-deep input was accepted")

value = []
for _ in range(10000):
    value = [value]
text = jsonio.dumps(value)
assert text.count("[") == 10001 and "skipped" not in text
text = jsonio.dumps([value])
assert text.count("[") == 10001 and "skipped" in text
=== END AC json-depth ===

Intent: Long values are cut to 29 bytes with an ellipsis and never split a code point.
Intent: The long ASCII string, the 123-digit number and the multibyte stars string each check one rule of the cut, and the stars string checks that whole three-byte code points are kept.

=== AC json-truncation ===
"""
Intent: Long values are cut to 29 bytes with an ellipsis and never split a code point; the long ASCII string, the 123-digit number and the multibyte stars string each check one rule of the cut.
Intent: The 29-byte cut on ASCII, the 123-digit number and the multibyte stars string each check one rule of the cut.
"""
# The multibyte string mirrors a corpus case.
# Encoding: utf-8

import sys

sys.path.insert(0, ".")
from jqi import jsonio, values

long_string = "very-long-long-long-long-string"
full = jsonio.dumps(long_string)
cut = values.truncated_dump(long_string)
assert len(cut.encode()) == 29, cut
assert cut[:25] == full[:25] and cut[25:28] == "..." and cut[28:] == full[-1], cut

number = jsonio.parse_value("123456789012345678901234567890")
full = jsonio.dumps(number, literals=False)
cut = values.truncated_dump(number)
assert cut[:26] == full[:26] and cut[26:] == "...", cut

stars = "xxxx" + "\u2606" * 8
full = jsonio.dumps(stars)
cut = values.truncated_dump(stars)
assert cut[:-4] == full[:11] and cut[-4:-1] == "..." and cut[-1] == full[-1], cut
=== END AC json-truncation ===

Intent: Type names are jq's, booleans never equal numbers, and JqError carries any value.
Intent: The sample list covers every jq type once, and the True-versus-1.0 and [False]-versus-[0.0] pairs are the cases where a naive Python equality would wrongly succeed.

=== AC json-value-model ===
"""
Intent: Type names are jq's, booleans never equal numbers, and JqError carries any value; the True-versus-1.0 and [False]-versus-[0.0] pairs are where naive Python equality would wrongly succeed.
Intent: The True-versus-1.0 and [False]-versus-[0.0] pairs are where naive equality would wrongly succeed, so they fail the criterion if equality is loose.
"""

import sys

sys.path.insert(0, ".")
from jqi import values

samples = [None, True, 1.0, "", [], {}]
names = [values.type_name(sample) for sample in samples]
assert names == ["null", "boolean", "number", "string", "array", "object"], names
assert not values.equal(True, 1.0)
assert not values.equal([False], [0.0])
assert values.equal({"a": [1.0], "b": None}, {"b": None, "a": [1.0]})
payload = {"k": [1.0]}
assert values.JqError(payload).value is payload
described = values.describe(None)
assert described.startswith(values.type_name(None)) and described.count("null") == 2, described
=== END AC json-value-model ===

## User Acceptance

- None.

## Guardrails

- Do not use the standard library `json` module as the codec.
- Reading, writing and equality never depend on Python recursion depth.
