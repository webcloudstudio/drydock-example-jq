---
drydock_blueprint_id: 052843d1-98f9-4704-b4ff-1d9ba82da4c9
drydock_core_id: 052843d1-98f9-4704-b4ff-1d9ba82da4c9
---
# FEATURE: Format Strings

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | The jq format filters and their use with interpolated string literals. |
| Depends On  | FEATURE-Interpolation.md, FEATURE-Conversion.md |
| Phase       | 2 |

## Purpose

Provide `@text`, `@json`, `@html`, `@uri`, `@urid`, `@csv`, `@tsv`, `@sh`, `@base64`, `@base64d`, and `format/1`, as `sources/jq-manual.txt` states.

## Behavior

### Invocation

- `@name` alone applies the format to the input.
- `@name "text \(expr)"` leaves the literal text unchanged and applies the format to each interpolated value. A generator expression yields one string per value.
- `format("name")` behaves the same as `@name`.
- An unknown format name is a run-time error, not a compile error.

### Formats

| Format | Rule |
|---|---|
| `@text` | Same as `tostring`. |
| `@json` | Same as `tojson`. |
| `@html` | `tostring`, then `<`, `>`, `&`, `'`, `"` become `&lt;`, `&gt;`, `&amp;`, `&apos;`, `&quot;`. |
| `@uri` | `tostring`, then every UTF-8 byte outside `A-Z a-z 0-9 - _ . ~` becomes `%XX` with uppercase hex. |
| `@urid` | Decodes `%XX` sequences as UTF-8. A malformed sequence raises a run-time error. |
| `@csv` | Input must be an array. Strings are double quoted with inner quotes doubled. Numbers and booleans are written plainly. `null` and NaN are empty. Fields are joined by `,`. |
| `@tsv` | Input must be an array. In strings, line feed, carriage return, tab, and backslash become `\n`, `\r`, `\t`, `\\`. Other scalars follow `@csv`. Fields are joined by a tab. |
| `@sh` | Strings are single quoted, with each `'` written as `'\''`. Other scalars are written as JSON. Array elements are joined by spaces. |
| `@base64` | `tostring`, UTF-8 encoded, then RFC 4648 base64. |
| `@base64d` | Decodes RFC 4648 base64 to a UTF-8 string, accepting omitted padding. Invalid base64 raises a run-time error. |

- `@csv` and `@tsv` raise a run-time error on a non-array input or on a nested array or object element.
- `@sh` raises a run-time error on an object, or on an array holding an array or object.
- All format errors are catchable with `try`.

## Programmatic Acceptance

=== AC formats-corpus-slice ===
Intent: The corpus cases that apply a format filter pass.
Suite: scoped
Probe: the corpus must contain at least one program matching SELECT before the run
Probe Count: lines
Requires: executable=python3; scope=test

import json
import os
import re
import subprocess
import sys

SELECT = r"^@"

sys.path.insert(0, "sources")
import run_conformance as harness

probe_cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
probe_matched = [case.program for case in probe_cases if re.search(SELECT, case.program)]
print(f"probe: {len(probe_matched)} corpus programs match {SELECT}")
assert len(probe_matched) > 0, f"probe: selector matched no corpus case: {SELECT}"


def run(program, text):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=text,
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout, result.stderr[:500])
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


assert run("@text", '[1,"a"]') == ['[1,"a"]']
assert run("@html", '"<&>"') == ["&lt;&amp;&gt;"]
assert run("@csv", '["a\\"b",1,null,true]') == ['"a""b",1,,true']
assert run("@sh", '["it\'s", 1]') == ["'it'\\''s' 1"]
assert run("@uri", '"a b~"') == ["a%20b~"]
assert run("@urid", '"a%20b"') == ["a b"]
assert run("@base64", '"hello"') == ["aGVsbG8="]
assert run("@base64d", '"aGVsbG8"') == ["hello"]
assert run('@base64 "v=\\(.)"', '"hi"') == ["v=aGk="]
=== END AC formats-corpus-slice ===

=== AC format-function-round-trip ===
Intent: format/1 selects a format by name and base64 decoding reverses encoding.
Requires: executable=python3; scope=test

import base64
import json
import subprocess

text = "This is a message"
result = subprocess.run(
    ["./jq", "-c", 'format("base64"), (@base64 | @base64d)'],
    input=json.dumps(text),
    capture_output=True,
    text=True,
    timeout=30,
)
print(result.stdout)
print(result.stderr)
assert result.returncode == 0, result.returncode
outputs = [json.loads(line) for line in result.stdout.splitlines()]
encoded = base64.b64encode(text.encode("ascii")).decode("ascii")
assert outputs == [encoded, text], outputs
=== END AC format-function-round-trip ===

=== AC format-errors-are-runtime ===
Intent: Unknown format names and inputs a format cannot render fail at run time with exit 5.
Requires: executable=python3; scope=test

import subprocess

cases = [
    ("@nosuchformat", "1"),
    ("@csv", "1"),
    ("@tsv", "[[1]]"),
    ("@sh", "{}"),
    ("@urid", '"%zz"'),
]
for program, text in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=text, capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 5, (program, result.returncode)
=== END AC format-errors-are-runtime ===

## User Acceptance

- None.

## Guardrails

- Never format the literal text of an interpolated string.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
