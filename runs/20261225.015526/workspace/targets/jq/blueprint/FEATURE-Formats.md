---
drydock_blueprint_id: d8f11368-0cb1-41ab-bd7b-88b758c5060e
drydock_core_id: d8f11368-0cb1-41ab-bd7b-88b758c5060e
---
# FEATURE: Format Strings

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | The jq format filters and format-prefixed string interpolation. |
| Depends On  | FEATURE-Conversions.md |
| Provides    | jq-formats |
| Phase       | 1 |

## Purpose

Escape and encode values with `@text @json @html @uri @urid @csv @tsv @sh @base64 @base64d`.

## Behavior

Each name works as a filter and as a string prefix. In `@name "literal \(expr)"` the literal text is copied unchanged and each interpolated output is formatted. This extends `jqi.ops.interpolate`, keeping its multi-output ordering.

| Format | Rule |
|--------|------|
| `@text` | Same as `tostring`. |
| `@json` | Same as `tojson`. |
| `@html` | `tostring`, then `<` `>` `&` `'` `"` become `&lt;` `&gt;` `&amp;` `&apos;` `&quot;`. |
| `@uri` | `tostring`, then every UTF-8 byte outside `A-Z a-z 0-9 - _ . ~` becomes `%XX` in upper-case hex. |
| `@urid` | `tostring`, then `%XX` sequences are decoded as UTF-8. A malformed sequence raises. |
| `@csv` | Input is an array. Strings are double-quoted with `"` doubled. Numbers and booleans are written plain, `null` and NaN are empty. Fields are joined by `,`. |
| `@tsv` | Input is an array. In strings, tab, line feed, carriage return, backslash and NUL become `\t` `\n` `\r` `\\` `\0`. Other values follow `@csv`. Fields are joined by a tab. |
| `@sh` | A string is wrapped in single quotes, with each `'` written as `'\''`. Numbers, booleans and `null` are written plain. An array gives its elements joined by spaces. |
| `@base64` | `tostring`, UTF-8 encoded, then RFC 4648 base64 with padding. |
| `@base64d` | `tostring`, then base64 decoded; missing padding is accepted. Invalid input raises. Bytes that are not UTF-8 decode to replacement characters. |

### Errors

These raise a catchable runtime error (`jqi.errors.JqError`):

- `@csv` or `@tsv` on a non-array, or on an array holding an array or object.
- `@sh` on an object, or on an array holding an array or object.
- Malformed `@urid` or `@base64d` input.
- An unknown format name, raised when it is evaluated.

## Tests

The project test suite covers each format with each input type, including non-ASCII strings.

## Programmatic Acceptance

=== AC formats-corpus ===
Intent: The corpus cases that start with a format name pass.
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
Intent: Each escaped form decodes back to the original string with an independent standard-library decoder.

import base64
import html
import json
import shlex
import string
import subprocess
import sys
from urllib.parse import unquote

source = "a b&c<d>'e\"f/g?h"
result = subprocess.run(
    ["./jq", "-c", "@uri, @base64, @html, @sh"],
    input=json.dumps(source),
    capture_output=True,
    text=True,
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
uri, b64, escaped, shell = [json.loads(line) for line in result.stdout.split("\n") if line]
assert unquote(uri) == source
assert set(uri) <= set(string.ascii_letters + string.digits + "-_.~%")
assert b64 == base64.b64encode(source.encode()).decode()
assert html.unescape(escaped) == source
assert not set("<>'\"") & set(escaped)
assert shlex.split(shell) == [source]
=== END AC formats-round-trip ===

=== AC formats-rows ===
Intent: CSV output parses back to the row fields, and TSV escapes keep tabs, newlines and backslashes inside their fields.

import csv
import json
import re
import subprocess
import sys

texts = ["a,b", 'q"u', "t\tn\nr\rs\\"]
row = texts + [5, True, None]
expected = texts + ["5", "true", ""]
result = subprocess.run(
    ["./jq", "-c", "@csv, @tsv"], input=json.dumps(row), capture_output=True, text=True
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
as_csv, as_tsv = [json.loads(line) for line in result.stdout.split("\n") if line]
assert next(csv.reader(as_csv.splitlines(keepends=True))) == expected
assert "\n" not in as_tsv and "\r" not in as_tsv
codes = {"t": "\t", "n": "\n", "r": "\r", "\\": "\\"}
fields = [re.sub(r"\\(.)", lambda m: codes[m.group(1)], f) for f in as_tsv.split("\t")]
assert fields == expected, fields
=== END AC formats-rows ===

=== AC formats-prefix ===
Intent: A format prefix leaves the literal text alone and escapes only the interpolated value.

import json
import shlex
import subprocess
import sys
from urllib.parse import unquote

source = "O'Hara's Ale & more"
result = subprocess.run(
    ["./jq", "-c", r'@sh "echo \(.)", @uri "q=\(.)"'],
    input=json.dumps(source),
    capture_output=True,
    text=True,
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
shell, query = [json.loads(line) for line in result.stdout.split("\n") if line]
assert shlex.split(shell) == ["echo", source]
prefix = "q="
assert query.startswith(prefix)
assert unquote(query[len(prefix):]) == source
=== END AC formats-prefix ===

=== AC formats-errors ===
Intent: Unsupported input types and malformed encodings raise runtime errors.

import subprocess
import sys

cases = [
    ("@csv", '"a"'),
    ("@csv", "[[1]]"),
    ("@tsv", "1"),
    ("@sh", "{}"),
    ("@urid", '"%zz"'),
    ("@base64d", '"!!!"'),
]
for program, stdin in cases:
    result = subprocess.run(["./jq", "-c", program], input=stdin, capture_output=True, text=True)
    print(program, stdin, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 5, (program, stdin)
    assert result.stdout == ""
=== END AC formats-errors ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library.
- Never invoke a shell to produce `@sh` output.
