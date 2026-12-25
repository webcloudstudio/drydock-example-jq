---
drydock_blueprint_id: b92ee140-86c7-49b4-ae9e-6eeb5880dd39
drydock_core_id: b92ee140-86c7-49b4-ae9e-6eeb5880dd39
---
# FEATURE: Runtime Input, Diagnostics, Halting and Environment

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Builtins that read further inputs, write diagnostics, halt, and expose the environment and build facts. |
| Depends On  | FEATURE-GeneratorControl.md, FEATURE-Conversion.md, FEATURE-CommandInterface.md |
| Provides    | jq runtime IO builtins |
| Phase       | 1 |

## Purpose

Connect jq programs to the command runner: the shared stdin stream, stderr, the process exit status and the process environment.

## Trigger

A jq program run by `./jq -c` calls one of the builtins below.

## Behavior

### Input

- The runner and `input` consume the same stdin value stream. A value read by `input` is not given to the program again.
- `input` returns the next value. At end of stream it raises the catchable error `break`.
- `inputs` is defined as in `sources/builtin.jq` and yields all remaining values.
- A malformed value reached by `input` raises a runtime error carrying the parse diagnostic.
- `input_filename` returns `<stdin>`.
- `input_line_number` returns the 1-based line on which the most recently read input value ends.

### Diagnostics

- `debug` writes `["DEBUG:",value]` as one compact line to stderr and passes its input through.
- `debug(msgs)` is `(msgs | debug | empty), .`.
- `stderr` writes its input to stderr and passes it through. Strings are written raw, other values as compact JSON, with no added newline.

### Halting

| Call | Effect |
|---|---|
| `halt` | Stop with no further output and no further inputs; exit `0`. |
| `halt_error` | Write the input to stderr as `stderr` does; exit `5`. |
| `halt_error(code)` | The same, exiting with `code`. A non-numeric `code` raises a catchable error. |

Halting is not a jq error. `try`, `?`, `//` and `label` cannot intercept it. Outputs written before the halt are kept. The exit status reaches the process even though evaluation runs on the large-stack thread.

### Environment and build facts

- `env` and `$ENV` are objects of the process environment variables.
- `$__loc__` is `{"file":"<top-level>","line":N}`, where `N` is the program line holding the token.
- `have_decnum` and `have_literal_numbers` return `false`.
- `$JQ_BUILD_CONFIGURATION` is a string describing this interpreter.
- `$ENV` and `$JQ_BUILD_CONFIGURATION` are predefined bindings, so the static checks accept them.
- `modulemeta` raises a catchable runtime error and reads no file.

## Programmatic Acceptance

=== AC runtime-io-corpus ===
Intent: The corpus cases for input, debug, $__loc__ and the number build predicate pass; cases needing later ordering builtins are left to their own stories.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"\$__loc__|^debug$|try input catch|^(?!.*unique).*have_decnum"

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
=== END AC runtime-io-corpus ===

=== AC runtime-input-stream ===
Intent: input and inputs share the runner's stdin stream, so consumed values are not processed twice, and the end of the stream is the error break.
Requires: executable=python3; scope=test

import json
import subprocess
import sys

cases = [
    ("[., input]", [1, 2, 3, 4], [[1, 2], [3, 4]]),
    ("[inputs]", [1, 2, 3], [[2, 3]]),
    ("reduce inputs as $i (.; . + $i)", [1, 2, 3], [6]),
    ("[try input catch .]", [1], [["break"]]),
    ("input_line_number", [7, 8, 9], [1, 2, 3]),
]
for program, values, expected in cases:
    source = "".join(json.dumps(value) + "\n" for value in values)
    result = subprocess.run(["./jq", "-c", program], input=source, capture_output=True, text=True)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    actual = [json.loads(line) for line in result.stdout.splitlines()]
    assert actual == expected, actual
=== END AC runtime-input-stream ===

=== AC runtime-halting ===
Intent: halt and halt_error stop all output and later inputs, set the documented exit status, and cannot be caught.
Requires: executable=python3; scope=test

import json
import subprocess
import sys

cases = [
    ("1, halt, 2", 0, [1]),
    ("., halt", 0, [10]),
    ("try halt catch 1", 0, []),
    ("1, halt_error, 2", 5, [1]),
    ("try halt_error(7) catch 1", 7, []),
    ("(halt_error(1))?, 2", 1, []),
]
source = "10\n20\n"
for program, status, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=source, capture_output=True, text=True)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == status, (program, result.returncode)
    actual = [json.loads(line) for line in result.stdout.splitlines()]
    assert actual == expected, actual

message = "boom"
result = subprocess.run(
    ["./jq", "-c", "halt_error"], input=json.dumps(message), capture_output=True, text=True
)
print(result.returncode, result.stdout, result.stderr)
assert result.returncode == 5, result.returncode
assert result.stdout == ""
assert result.stderr == message, result.stderr
=== END AC runtime-halting ===

=== AC runtime-environment-diagnostics ===
Intent: The environment is visible through env and $ENV, the diagnostic builtins pass values through, and the build facts and modulemeta behave as planned.
Requires: executable=python3; scope=test

import json
import os
import subprocess
import sys

value = "probe-value"
environment = {**os.environ, "JQI_PROBE": value}
cases = [
    ("[env.JQI_PROBE, $ENV.JQI_PROBE]", None, [[value, value]]),
    ('debug("m", .) | . + 1', 2, [3]),
    ("stderr", 2, [2]),
    ("[have_decnum, have_literal_numbers]", None, [[False, False]]),
    ("$JQ_BUILD_CONFIGURATION | type", None, ["string"]),
    ("try (modulemeta | false) catch true", "c", [True]),
    ("1 as $a |\n$__loc__ | .line", None, [2]),
]
for program, given, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(given),
        capture_output=True, text=True, env=environment,
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    actual = [json.loads(line) for line in result.stdout.splitlines()]
    assert actual == expected, actual
=== END AC runtime-environment-diagnostics ===

## User Acceptance

- None.

## Guardrails

- `modulemeta` never reads the filesystem.
- Diagnostics go to stderr only; they never appear on stdout.
- Do not modify any file under `sources/`.
