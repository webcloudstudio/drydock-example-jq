---
drydock_blueprint_id: 70a9d3e6-007e-4a0b-837e-dc64748d7ee1
drydock_core_id: 70a9d3e6-007e-4a0b-837e-dc64748d7ee1
---
# FEATURE: JSON Input

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Lazy decoding of a JSON text stream into jq values with jq's error messages. |

## Purpose

`jqlib.jsonin` decodes JSON with its own incremental parser. The same stream serves the command line, `input`, `inputs` and `fromjson`.

## Interface

`jqlib.jsonin.parse_stream(text: str)` returns an iterator over the whitespace-separated top-level values of `text`.

- It is lazy. A value is decoded only when requested, so valid values before an error are yielded first.
- The returned object has an attribute `line`: the 1-based line on which the most recently yielded value ended.
- An empty or all-whitespace text yields nothing.
- Values follow the model in `ARCHITECTURE.md`. Duplicate object keys keep the first position and the last value.

## Accepted Forms

- A single leading byte order mark (U+FEFF) is skipped.
- Whitespace is space, tab, carriage return and newline.
- Values need no whitespace between them where a structural character or quote separates them.
- `true`, `false`, `null`.
- Numbers: an optional sign, then digits with an optional fraction, or a fraction alone, then an optional exponent. Each becomes `JqNumber` with the token text as `literal`.
- `NaN` and `Infinity`, matched without regard to case, with an optional sign. They become plain `float` values. `NaN` followed by digits is invalid.
- Strings use JSON escapes. A surrogate pair becomes one code point and a lone surrogate becomes U+FFFD. A raw control character below U+0020 is an error.

## Errors

Every error raises `JqRuntimeError` whose `value` is a string of this form:

`<reason> at line L, column C (while parsing '<text>')`

At end of input the form is `<reason> at EOF at line L, column C (while parsing '<text>')`. `<text>` is the whole input text.

- Lines start at 1. The column counts the characters consumed on the current line, including the one that exposed the error.
- A bare token (number, keyword or other unquoted run) is collected up to the next delimiter (whitespace, structural character or quote) and validated there. The column is that of the delimiter, or of the last character at end of input.

| Condition | Reason |
|---|---|
| Token starting with `'` | `Invalid string literal; expected ", but got '` |
| Bad token starting with `t`, `f` or `nu` | `Invalid literal` |
| Any other bad token | `Invalid numeric literal` |
| Nesting deeper than 10000 containers | `Exceeds depth limit for parsing` |
| Unterminated string | `Unfinished string` |
| Unclosed array or object | `Unfinished JSON term` |
| Missing or misplaced separator or closer | A short reason naming the problem |

## Limits

10000 nested containers parse. 10001 raise the depth error. The parser uses an explicit stack and does not depend on the Python recursion limit.

## Programmatic Acceptance

=== AC json-input-stream ===
Intent: Several values decode lazily in order, number literals keep their text, and line numbers follow the values.

import sys

sys.path.insert(0, ".")
from jqlib.errors import JqRuntimeError
from jqlib.jsonin import parse_stream

values = list(parse_stream('1 "a"[true,false,null]{"k":2,"j":{}}\n'))
assert values == [1.0, "a", [True, False, None], {"k": 2.0, "j": {}}], values
assert list(values[3]) == ["k", "j"]
assert list(parse_stream(" \n\t")) == []

literals = ["0.12345678901234567890123456789", "13911860366432393", "1E+1000", "100e-2", "1.000"]
numbers = list(parse_stream(" ".join(literals)))
assert [n.literal for n in numbers] == literals

stream = parse_stream("1\n2\n\n3\n")
seen = []
for value in stream:
    seen.append((value, stream.line))
assert seen == [(1.0, 1), (2.0, 2), (3.0, 4)], seen

partial = parse_stream("1 {")
assert next(partial) == 1.0
try:
    next(partial)
except JqRuntimeError:
    pass
else:
    raise AssertionError("unfinished object was accepted")
=== END AC json-input-stream ===

=== AC json-input-special ===
Intent: A leading byte order mark is skipped and the NaN and Infinity forms decode, including the lowercase spelling.

import math
import sys

sys.path.insert(0, ".")
from jqlib.jsonin import parse_stream

word = "mark"
assert list(parse_stream("\ufeff" + '"' + word + '"')) == [word]

nans = list(parse_stream("NaN -NaN nan"))
assert len(nans) == 3 and all(math.isnan(v) for v in nans), nans
assert list(parse_stream("Infinity -Infinity")) == [float("inf"), float("-inf")]
assert math.isnan(list(parse_stream('{"a":nan}'))[0]["a"])
=== END AC json-input-special ===

=== AC json-input-errors ===
Intent: Invalid texts raise the messages that the staged corpus records for NaN payloads and single-quoted strings.

import json
import math
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, ".")
sys.path.insert(0, "sources")
import run_conformance as harness
from jqlib.errors import JqRuntimeError
from jqlib.jsonin import parse_stream

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
by_program = {case.program: case for case in cases}


def message_for(text):
    try:
        list(parse_stream(text))
    except JqRuntimeError as error:
        return error.value
    raise AssertionError(f"accepted: {text!r}")


nan_case = by_program[r".[] | try (fromjson | isnan) catch ."]
texts = json.loads(nan_case.stdin)
expected = [json.loads(line) for line in nan_case.expected]
assert len(texts) == len(expected) and len(texts) > 2
for text, want in zip(texts, expected):
    if want is True:
        assert math.isnan(next(iter(parse_stream(text)))), text
    else:
        got = message_for(text)
        assert got == want, (text, got, want)

quote_case = by_program[r"try fromjson catch ."]
text = json.loads(quote_case.stdin)
want = json.loads(quote_case.expected[0])
got = message_for(text)
assert got == want, (got, want)
=== END AC json-input-errors ===

=== AC json-input-depth ===
Intent: Ten thousand nested containers parse without Python recursion and one more raises the depth error.

import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, ".")
sys.path.insert(0, "sources")
import run_conformance as harness
from jqlib.errors import JqRuntimeError
from jqlib.jsonin import parse_stream

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
program = next(c.program for c in cases if "try (fromjson) catch" in c.program)
phrase = re.findall(r'contains\("([^"]*)"\)', program)[-1]

limit = 10000
sys.setrecursionlimit(200)
value = next(iter(parse_stream("[" * limit + "]" * limit)))
depth = 1
while value:
    value = value[0]
    depth += 1
assert depth == limit, depth

try:
    list(parse_stream("[" * (limit + 1) + "]" * (limit + 1)))
except JqRuntimeError as error:
    assert phrase in error.value, error.value[:200]
else:
    raise AssertionError("over-deep input was accepted")
=== END AC json-input-depth ===

## User Acceptance

- None.

## Guardrails

- Do not use the standard `json` module to decode program input.
- The parser must not depend on Python recursion depth.
- A decode failure is a `JqRuntimeError`, never another exception or a traceback.
