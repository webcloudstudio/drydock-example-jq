---
drydock_blueprint_id: 990c9cca-bb23-4c6d-a8a5-8a00780ac05e
drydock_core_id: 990c9cca-bb23-4c6d-a8a5-8a00780ac05e
---
# FEATURE: Strings

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | String literal escapes and interpolation. |
| Depends On  | FEATURE-Arithmetic.md |
| Provides    | jqlang.interpolation |
| Phase       | 1 |

## Purpose

Lex and evaluate string literals as `sources/lexer.l` (the `IN_QQSTRING` states) and `sources/parser.y` (`String`, `QQString`) define them (story LANG-003).

## Escapes

| Escape | Value |
|---|---|
| `\"` `\\` `\/` | the character itself |
| `\b` `\f` `\n` `\r` `\t` | the matching control character |
| `\uXXXX` | the codepoint of exactly four hex digits |
| `\uD8xx\uDCxx` (high then low surrogate) | one supplementary codepoint |
| `\(` | starts an interpolation |

Any other escape, or `\u` without four hex digits, is a compile error (exit `3`). Unescaped characters, including raw newlines, are literal. An unterminated string is a compile error.

## Interpolation

- `\( Query )` holds a full query. It may contain parentheses, brackets, braces and further interpolated strings. The lexer tracks a nesting stack so that only the matching `)` ends the interpolation.
- Each output is converted as `tostring` does: strings stay unchanged and every other value becomes its compact JSON text.
- A format prefix (`@name "..."`) applies the named format to each interpolated output only, never to the literal text. This feature provides the format dispatch and `@text`. The other formats are delivered by FEATURE-Formats.md.
- An interpolation that yields nothing makes the whole string yield nothing.
- With several multi-output interpolations, the **later** (rightmost) one is the outer loop. `"\(1,2)-\(3,4)"` yields `1-3`, `2-3`, `1-4`, `2-4`.
- An interpolated string is valid wherever `String` appears in the grammar, including object keys, shorthand `{"a$\(1+1)"}` and `."..."` field access.

## Programmatic Acceptance

=== AC lang-003-corpus ===
Intent: The interpreter evaluates the corpus escape and interpolation programs and rejects the invalid escape.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(?:"inter|"Aa|"u\\vw"|"\\u0000|\{"a",b,)'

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
assert tally["pass"] > 0, tally
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC lang-003-corpus ===

=== AC lang-003-interpolation ===
Intent: Interpolation converts non-strings to JSON text, keeps strings unchanged, nests and orders multiple outputs.

import json
import subprocess


def run(program, stdin):
    result = subprocess.run(["./jq", "-c", program], input=stdin, capture_output=True, text=True, timeout=10)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    return [json.loads(line) for line in result.stdout.splitlines()]


payload = {"k": [1, None, True]}
encoded = run(r'"\(.)"', json.dumps(payload))
assert len(encoded) == 1
assert json.loads(encoded[0]) == payload

text = "plain text"
assert run(r'"\(.)"', json.dumps(text)) == [text]

assert run(r'"a\("b\(1+1)c")d"', "null") == ["ab2cd"]
assert run(r'@text "v=\(.)"', "7") == ["v=7"]
assert run(r'"\(1,2)-\(3,4)"', "null") == ["1-3", "2-3", "1-4", "2-4"]
=== END AC lang-003-interpolation ===

=== AC lang-003-invalid-escape ===
Intent: Unknown or short escapes and unterminated strings are compile errors with exit 3.

import subprocess

for program in [r'"\q"', r'"\u12"', r'"abc', r'"\(1"']:
    result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True, timeout=10)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 3, program
    assert result.stdout == "", program
=== END AC lang-003-invalid-escape ===

## User Acceptance

- None.

## Guardrails

- Invalid escapes are rejected at compile time, never at run time.
- A format prefix never escapes the literal parts of a string.
