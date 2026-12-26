---
drydock_blueprint_id: 87de5521-e7b4-478b-be01-4f06c07cb203
drydock_core_id: 87de5521-e7b4-478b-be01-4f06c07cb203
---
# FEATURE: Input, Diagnostics, Environment and Halting

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Input consumption, diagnostic output, environment access and halting. |

## Purpose

Implement `input`, `inputs`, `debug`, `debug(msgs)`, `stderr`, `env`, `$ENV`, `$__loc__`, `input_filename`, `input_line_number`, `$JQ_BUILD_CONFIGURATION`, `halt`, `halt_error`, `halt_error(code)` and `modulemeta`.

## Input

- `input` and `inputs` read from the same stdin stream as the main loop. A value they consume is not run again by the main loop.
- `input` raises the error `"break"` when no value remains. `inputs` yields every remaining value and then ends without error.
- `inputs` does not require any loop or limiting builtin from another feature. Its behavior matches `sources/builtin.jq`: a `"break"` error ends the stream and any other error propagates.
- Values are read lazily. Outputs produced before malformed stdin is reached are kept, and the malformed input exits `5`.
- `input_filename` yields `null`.
- `input_line_number` yields the one-based line on which the most recently read input value ends.

## Diagnostics

All output in this section goes to stderr, and `.` passes through unchanged.

- `debug` writes `["DEBUG:",<value>]` compactly, followed by a newline.
- `debug(msgs)` is `(msgs | debug | empty), .`.
- `stderr` writes `.` raw and compact, with no newline. A string is written without quotes.

## Environment

- `env` and `$ENV` yield an object of the process environment variables.
- `$JQ_BUILD_CONFIGURATION` is an empty string.
- `$__loc__` yields `{"file":"<top-level>","line":N}`, where `N` is the one-based program line of the token. It also works as an object construction shorthand under the key `__loc__`.

## Halting

- `halt` stops the whole program, including remaining inputs, and exits `0`. Outputs already produced are kept.
- `halt_error` and `halt_error(code)` write `.` to stderr, raw for a string and compact JSON otherwise, with no added newline. They exit with `code`, default `5`. A non-number code raises a runtime error.
- `try`, `catch`, `?` and `label` never intercept `halt` or `halt_error`.
- stdout is flushed before exit.

## Modules

`modulemeta` is defined and raises a catchable runtime error. It never reads the filesystem.

## Programmatic Acceptance

=== AC io-corpus ===
Intent: Input consumption, debug output and source location follow the Input and Diagnostics sections.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import subprocess
import sys

# Names the programs for the plan-time listing probe; the assertions below exercise them directly.
SELECT = r"^try input catch \.$|^debug$|\$__loc__"


def run(program, payload):
    result = subprocess.run(
        ["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=30
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


cases = [
    ("try input catch .", "1\n2\n", [2]),
    ("try input catch .", "1\n", ["break"]),
    ("$__loc__", "null\n", [{"file": "<top-level>", "line": 1}]),
    ("{$__loc__}", "null\n", [{"__loc__": {"file": "<top-level>", "line": 1}}]),
    ("debug(1)", "5\n", [5]),
]
for program, payload, expected in cases:
    result = run(program, payload)
    assert result.returncode == 0, (program, result.returncode)
    values = [json.loads(line) for line in result.stdout.splitlines()]
    assert values == expected, (program, values)

debugged = run("debug", "5\n")
assert debugged.returncode == 0, debugged.returncode
assert [json.loads(line) for line in debugged.stdout.splitlines()] == [5]
assert debugged.stderr == '["DEBUG:",5]\n', debugged.stderr
=== END AC io-corpus ===

=== AC io-input-stream ===
Intent: input and inputs share the main loop's stdin stream, and exhaustion of input is a runtime error.
Suite: scoped

import json
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


items = [1, 2, 3, 4]
payload = "\n".join(str(item) for item in items) + "\n"
code, values = run("[., input]", payload)
assert code == 0, code
assert values == [items[0:2], items[2:4]], values
code, values = run("[., inputs]", payload)
assert code == 0, code
assert values == [items], values
code, values = run("input_line_number", payload)
assert code == 0, code
assert values == list(range(1, len(items) + 1)), values
code, values = run("input", "1\n")
assert code == 5, code
assert values == [], values
=== END AC io-input-stream ===

=== AC io-halting ===
Intent: halt and halt_error stop all processing with their exit statuses, raw stderr text, and no interception by try.
Suite: scoped

import json
import subprocess
import sys


def run(program, payload="1 2 3\n"):
    result = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


halted = run("., halt")
assert halted.returncode == 0, halted.returncode
assert [json.loads(line) for line in halted.stdout.splitlines()] == [1], halted.stdout

guarded = run("try halt catch 2")
assert guarded.returncode == 0, guarded.returncode
assert guarded.stdout == "", guarded.stdout

message = "boom"
status = 7
explicit = run(f'try ("{message}" | halt_error({status})) catch .')
assert explicit.returncode == status, explicit.returncode
assert explicit.stdout == "", explicit.stdout
assert explicit.stderr == message, explicit.stderr

default = run(f'"{message}" | halt_error')
assert default.returncode == 5, default.returncode
assert default.stderr == message, default.stderr
=== END AC io-halting ===

=== AC io-environment ===
Intent: Environment variables, source location, fixed stdin-only values and unsupported module metadata behave as specified.
Suite: scoped

import json
import os
import subprocess
import sys

value = "probe-value"
program = "env.UAT_PROBE, $ENV.UAT_PROBE, input_filename, $JQ_BUILD_CONFIGURATION,\n$__loc__.line"
result = subprocess.run(
    ["./jq", "-c", program], input="null\n", capture_output=True, text=True,
    env={**os.environ, "UAT_PROBE": value},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
values = [json.loads(line) for line in result.stdout.splitlines()]
line_number = program.count("\n") + 1
assert values == [value, value, None, "", line_number], values

meta = subprocess.run(["./jq", "-c", "modulemeta"], input='"c"\n', capture_output=True, text=True)
print(meta.stderr, file=sys.stderr)
assert meta.returncode == 5, meta.returncode

passed = subprocess.run(["./jq", "-c", 'debug("note"), stderr'], input="5\n", capture_output=True, text=True)
print(passed.stderr, file=sys.stderr)
assert passed.returncode == 0, passed.returncode
assert [json.loads(line) for line in passed.stdout.splitlines()] == [5, 5], passed.stdout
=== END AC io-environment ===

## User Acceptance

- None.

## Guardrails

- Never read files or the network for input or module metadata.
- Diagnostics never go to stdout.
- `halt` and `halt_error` are not jq errors and cannot be caught.
