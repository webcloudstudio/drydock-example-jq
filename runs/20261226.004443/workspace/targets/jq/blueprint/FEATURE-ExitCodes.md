---
drydock_blueprint_id: 771c7900-58a6-4666-9407-f905d5ec1a3e
drydock_core_id: 771c7900-58a6-4666-9407-f905d5ec1a3e
---
# FEATURE: Exit Codes

| Field | Value |
|---|---|
| Version | 20261226 V1 |
| Description | Exit statuses and diagnostics that distinguish success, compile failure and run-time failure. |

## Purpose

The harness grades on the exit status of `./jq -c '<program>'`. This story makes that contract hold on every path, using the error types in `jqlib.errors`.

## Behavior

| Outcome | Exit |
|---|---|
| The program compiled and ran to completion over all input | `0` |
| Any compile failure: lexical, syntax or static | `3` |
| An uncaught run-time error | `5` |
| Invalid JSON on stdin, including input beyond the parsing depth limit | `5` |

- The program is compiled before any input is read. A program that does not compile exits `3` whatever stdin holds, and writes nothing to stdout.
- Outputs produced before a raise are written and flushed to stdout before the process exits `5`.
- Diagnostics go to stderr only. Their text is not part of the contract.
- No path ends in a Python traceback.
  - A recursion, memory or internal failure while compiling is a compile failure and exits `3`.
  - The same failure while running exits `5`.
- Failures raised inside the evaluation thread reach the main thread and set the exit status there. An uncaught thread exception must never end in exit `0` or `1`.
- The recursion limit stays consistent with the thread stack size, so deep recursion raises a Python exception instead of crashing the process.
- The missing-program usage status defined by the command-line entry story is unchanged.

## Programmatic Acceptance

=== AC exit-codes-corpus ===
Intent: Corpus programs with lexical and syntax errors are rejected at compile time.
Suite: scoped
Probe: the corpus must contain at least one program matching SELECT before the run
Probe Count: lines

import os
import re
import subprocess
import sys

SELECT = r'^(\{|\}|%::wat|\. as \[\] \| null|\. as \{\} \| null)$|^"u\\vw"$'

sys.path.insert(0, "sources")
import run_conformance as harness

probe_cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
probe_matched = [case.program for case in probe_cases if re.search(SELECT, case.program)]
print(f"probe: {len(probe_matched)} corpus programs match {SELECT}")
assert len(probe_matched) > 0, f"probe: selector matched no corpus case: {SELECT}"


def run(program, stdin, status):
    proc = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=stdin,
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, proc.returncode, proc.stdout[:200], proc.stderr[:500])
    assert proc.returncode == status, (program, proc.returncode)
    return proc


for program in ("{", "1 +", "%::wat"):
    proc = run(program, "null", 3)
    assert proc.stdout == "", program

assert run("{", "{", 3).stdout == ""
partial = run("1, .a", "1", 5)
assert [__import__("json").loads(line) for line in partial.stdout.splitlines()] == [1]
=== END AC exit-codes-corpus ===

=== AC exit-codes-contract ===
Intent: Success, compile failure, run-time failure and bad input map to 0, 3 and 5, with earlier outputs kept.
Suite: scoped

import json
import os
import subprocess


def run(program, stdin):
    proc = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=stdin,
        capture_output=True,
        text=True,
        timeout=60,
    )
    print(program[:40], proc.returncode, proc.stdout[:200], proc.stderr[:500])
    return proc


ok = run(".", "1")
assert ok.returncode == 0
assert json.loads(ok.stdout) == 1

partial = run("1, .a", "1")
assert partial.returncode == 5
assert [json.loads(line) for line in partial.stdout.splitlines()] == [1]

broken = run("{", "{")
assert broken.returncode == 3
assert broken.stdout == ""

assert run(".", "{").returncode == 5
assert run(".", "[" * 100000 + "]" * 100000).returncode == 5

deep = run("[" * 20000, "null")
assert deep.returncode == 3
assert deep.stdout == ""
=== END AC exit-codes-contract ===

## User Acceptance

- None.

## Guardrails

- Keep compile failures distinct from run-time failures using exit statuses `3` and `5`.
- Never write diagnostics to stdout.
- Do not modify any file under `sources/`.
