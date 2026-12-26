---
drydock_blueprint_id: 3bff9477-41c5-40e9-bfff-274be87462f5
drydock_core_id: 3bff9477-41c5-40e9-bfff-274be87462f5
---
# FEATURE: Input Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide input, inputs, input_line_number, and input_filename over the shared stdin stream. |

## Purpose

Let a program read further JSON values from the same stream that drives it.

## Behavior

- The command-line driver and `input` share one lazy stream built on `jqlib.jsonin.parse_stream`.
  - A value consumed by `input` is not run again as a top-level input.
  - Values are decoded as they are needed.
- `input` produces the next value. At end of input it raises the error `"break"`, which `try`/`catch` receives as that string. Uncaught, it exits `5`.
- A malformed value reached by `input` raises a run-time error. No Python traceback appears.
- `inputs` follows `sources/builtin.jq`: `try repeat(input) catch if .=="break" then empty else error end`.
  - It must handle many thousands of values without exhausting the Python stack.
- `input_line_number` produces the one-based line number on which the most recently read value ends. If the stream decoder does not expose positions, extend `jqlib.jsonin` without changing its existing results.
- `input_filename` produces `null`, because input comes from stdin.

## Programmatic Acceptance

=== AC input-builtins-corpus ===
Intent: The corpus case for catching input at end of stream passes.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^try input"

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": os.path.abspath("jq")},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC input-builtins-corpus ===

=== AC input-builtins-stream ===
Intent: input and inputs consume the driving stream, so consumed values are not run again.
Intent: Uncaught input at end of stream exits 5, and a long stream is read completely.

import json
import subprocess
import sys


def run(program, stdin, status=0):
    result = subprocess.run(
        ["./jq", "-c", program], input=stdin, capture_output=True, text=True, timeout=10
    )
    print(result.stdout[:2000])
    print(result.stderr[:2000], file=sys.stderr)
    assert result.returncode == status, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run("[., input]", "1 2 3 4\n") == [[1, 2], [3, 4]]
assert run("[inputs]", "1 2 3\n") == [[2, 3]]
assert run("[inputs]", "1\n") == [[]]
assert run("reduce inputs as $i (.; . + $i)", "1 2 3\n") == [6]
assert run("input_line_number", "1\n2\n3\n") == [1, 2, 3]
assert run("input_filename", "1\n") == [None]
assert run("input", "1\n", status=5) == []

count = 20000
stream = "".join(f"{n}\n" for n in range(count))
assert run("[inputs] | length", stream) == [count - 1]
=== END AC input-builtins-stream ===

## User Acceptance

- None.

## Guardrails

- Keep one stream position shared by the driver and the builtins.
- Values produced before an input error remain on stdout.
- Do not read files; stdin is the only input source.
