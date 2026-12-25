---
drydock_blueprint_id: 585cb895-1a3b-4915-b064-7ed3baf67fe7
drydock_core_id: 585cb895-1a3b-4915-b064-7ed3baf67fe7
---
# FEATURE: Format Filters

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | The @ format filters, format/1 and formatted string interpolation. |
| Depends On  | FEATURE-Conversion.md |
| Provides    | jq format filters |
| Phase       | 1 |

## Purpose

Add `format($name)` with the formats `text`, `json`, `html`, `uri`, `urid`, `csv`, `tsv`, `sh`, `base64` and `base64d`. `@name` is `format("name")`, matching the lowering in `sources/parser.y`.

## Formatted interpolation

In `@name "text \(q) text"`, the literal segments are copied unchanged. Each output of `q` is passed through `format("name")` before concatenation. A plain string uses `text`. Multiple outputs combine in the same order as plain interpolation.

## Formats

| Format | Behavior |
|---|---|
| `text` | Same as `tostring` |
| `json` | Same as `tojson` |
| `html` | `tostring`, then replace `<`, `>`, `&`, `'`, `"` with `&lt;`, `&gt;`, `&amp;`, `&apos;`, `&quot;` |
| `uri` | `tostring`, then percent-encode every UTF-8 byte outside `A-Z a-z 0-9 - _ . ~`, with uppercase hex |
| `urid` | `tostring`, then decode every `%XX`; `+` is unchanged; a malformed escape or invalid UTF-8 is an error |
| `csv` | Array input only; comma-joined; strings are quoted with `"` doubled; numbers and booleans are bare; `null` and NaN are empty |
| `tsv` | Array input only; tab-joined; strings escape LF, CR, TAB and backslash as `\n`, `\r`, `\t`, `\\`; other scalars as for `csv` |
| `sh` | A string is single-quoted with `'` written as `'\''`; other scalars are bare; an array is space-joined |
| `base64` | `tostring`, UTF-8 encode, RFC 4648 with padding |
| `base64d` | `tostring`, decode, accepting missing padding; invalid characters or a single leftover character are errors; invalid UTF-8 is replaced with U+FFFD |

## Errors

All of these are catchable runtime errors:

- An unknown format name, as in `nope is not a valid format`. `@nope` compiles and fails only when it runs.
- A non-array input to `csv` or `tsv`.
- A nested array or object inside a `csv` or `tsv` row.
- An object, or a nested array or object, given to `sh`.
- Invalid input to `urid` or `base64d`.

## Programmatic Acceptance

=== AC formats-corpus ===
Intent: Every corpus case that starts with a format filter passes, covering all formats and formatted interpolation.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^@"

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": f"{os.getcwd()}/jq"},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC formats-corpus ===

=== AC formats-round-trip ===
Intent: Shell, CSV, TSV, URI and base64 output can be read back by standard parsers to the original values.

import base64
import csv
import io
import json
import shlex
import subprocess
import sys
import urllib.parse


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


text = "it's a \"b\", c & d\\e"
words = [text, "x y"]
assert shlex.split(run("@sh", words)) == words

row = [text, 7, True, None]
assert next(csv.reader(io.StringIO(run("@csv", row)))) == [text, str(row[1]), "true", ""]

cells = ["a\tb", "c\nd", "e\\f", "g\rh"]
fields = run("@tsv", cells).split("\t")
assert [field.encode("ascii").decode("unicode_escape") for field in fields] == cells

assert run("@uri", text) == urllib.parse.quote(text, safe="")
assert run("@uri | @urid", text) == text
assert run("@base64", text) == base64.b64encode(text.encode("ascii")).decode("ascii")
assert run('format("base64") | format("base64d")', text) == text
assert run(r'@uri "q=\(.)"', text).split("=", 1) == ["q", urllib.parse.quote(text, safe="")]
=== END AC formats-round-trip ===

=== AC formats-errors ===
Intent: An unknown format or unsupported input is a runtime error that try can catch.

import json
import subprocess
import sys

cases = [("@nope", "a"), ("@csv", "a"), ("@tsv", [[1]]), ("@sh", {"a": 1}), ("@base64d", "!!!!")]
for program, value in cases:
    payload = json.dumps(value)
    uncaught = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True)
    print(uncaught.stdout)
    print(uncaught.stderr, file=sys.stderr)
    assert uncaught.returncode == 5, (program, uncaught.returncode)
    caught = subprocess.run(["./jq", "-c", f"try {program} catch 0"], input=payload, capture_output=True, text=True)
    print(caught.stdout)
    print(caught.stderr, file=sys.stderr)
    assert caught.returncode == 0, (program, caught.returncode)
    assert json.loads(caught.stdout) == 0, program
=== END AC formats-errors ===

## User Acceptance

- None.

## Guardrails

- Only interpolated results are escaped, never the literal segments of a format string.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
