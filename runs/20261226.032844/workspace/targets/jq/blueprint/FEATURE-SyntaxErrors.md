---
drydock_blueprint_id: 0136f1cf-1cdc-4587-8280-30025d93af50
drydock_core_id: 0136f1cf-1cdc-4587-8280-30025d93af50
---
# FEATURE: Syntax Errors

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Reject syntactically invalid programs with exit 3 before any input is evaluated. |

## Purpose

Make every lexical and grammatical error a compile failure.

## Status

Planned.

## Trigger

A program that does not match the grammar of `sources/parser.y` or contains an invalid token.

## Sequence

1. Lex and parse the program.
2. On the first error, raise `CompileError`.
3. Write a diagnostic to stderr and exit 3. stdin is not evaluated.

## Routes

- None.

## Reads

- The program argument.

## Writes

- A diagnostic on stderr.

## Behavior

The following are compile errors, following the error productions of `sources/parser.y` and `INVALID_CHARACTER` handling in `sources/lexer.l`:

- An unknown character, such as `~` or a lone `@`.
- Mismatched or unclosed `()`, `[]` or `{}`.
- An unterminated string or interpolation.
- An unterminated `if`, or `try ... catch` without a handler.
- An empty array or object pattern.
- An unparenthesized object key expression, such as `{1+2:3}` or `{.a:1}`.
- A parenthesized object key without a value.
- `break` without a `$label`.
- `.` followed by an unsupported form, such as `. a`.
- Chained non-associative operators, such as `1 == 2 == 3` or `.a = .b = .c`.
- A program with no main expression, including an empty program or only definitions.

Diagnostic wording is not part of the contract.

## Programmatic Acceptance

=== AC syntax-corpus ===
Intent: The interpreter rejects the invalid programs of the supplied corpus at compile time.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(?:\{|\}|\{1\+2:3\}|\. as \[\] \| null|\. as \{\} \| null|%::wat)$"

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
=== END AC syntax-corpus ===

=== AC syntax-rejections ===
Intent: Each invalid form exits 3 with no output, even when stdin is malformed, so compilation happens first.

import subprocess

programs = [
    "",
    "def f: 1;",
    "(",
    ")",
    "[1",
    "]",
    "(1]",
    "{a:1",
    '"abc',
    r'"a\(1',
    "~",
    "@",
    "if . then 1",
    "try . catch",
    "break",
    "break foo",
    ".[",
    ". a",
    "..a",
    "1 == 2 == 3",
    ".a = .b = .c",
    "{.a:1}",
    "{(.a)}",
    ". as [] | .",
    ". as {} | .",
]
for program in programs:
    result = subprocess.run(["./jq", "-c", program], input="{", capture_output=True, text=True)
    print(repr(program), result.returncode, result.stderr)
    assert result.returncode == 3, program
    assert result.stdout == "", program
=== END AC syntax-rejections ===

## User Acceptance

- None.

## Guardrails

- Do not reproduce or depend on upstream diagnostic text.
- A syntax error never exits 5 and never produces output.
