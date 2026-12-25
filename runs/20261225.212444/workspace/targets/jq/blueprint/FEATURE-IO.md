# FEATURE: Input, Diagnostic, Halt and Environment Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Input, diagnostic, halt, environment and location builtins. |
| Provides    | io-builtins |

## Purpose

Provide the builtins that touch the input stream, standard error, the process exit status and the process environment. They are registered in the builtin registry, so name and arity resolution works as for any other builtin. Evidence: `sources/jq-manual.txt` sections "I/O", `halt`, `halt_error`, `$__loc__`, `$ENV`; `sources/builtin.jq` (`inputs`, `debug/1`, `halt_error/0`).

## Behavior

### Input stream

- The main loop, `input` and `inputs` consume one shared stream of stdin JSON values. A value consumed by `input` or `inputs` is not run again by the main loop.
- Values are read from stdin as they are needed, in order.
- `input` produces the next value. At end of stream it raises the error value `"break"`, which `try` can catch. Uncaught, it is an ordinary runtime error (exit `5`).
- `inputs` follows `sources/builtin.jq`: it produces all remaining values and ends quietly on `"break"`. Any other error is re-raised.
- Malformed JSON met by `input` or `inputs` is a runtime error.
- `input_filename` produces `null`.
- `input_line_number` produces the 1-based number of the stdin line on which the most recently read value ends.

### Diagnostics

- `debug` writes one line `["DEBUG:",<input>]` in compact JSON to stderr and passes its input through.
- `debug(msgs)` is `(msgs | debug | empty), .`.
- `stderr` writes its input to stderr in raw, compact form with no added newline, and passes its input through. A string is written without quotes.

### Halting

- `halt` stops the program at once with exit `0`.
- `halt_error(code)` writes its input to stderr in raw form (a string without quotes, any other value as compact JSON), adds nothing, and exits with `code`.
- `halt_error/0` is `halt_error(5)`.
- A non-numeric exit code raises an ordinary runtime error.
- Halting is not a jq error. `try`, `?`, `?//` and `//` never intercept it.
- Outputs already produced stay on stdout. No further output is written and no further input value is processed.

### Environment and location

- `env` and `$ENV` produce an object of the process environment variables.
- `$__loc__` produces `{"file":"<top-level>","line":N}`, where `N` is the 1-based program line on which `$__loc__` appears. It works as a term and as the object shorthand `{$__loc__}`.
- `have_literal_numbers` produces `true`.
- `have_decnum` produces `false`.
- `$JQ_BUILD_CONFIGURATION` produces a string. Its content has no required form.

## Programmatic Acceptance

=== AC io-corpus ===
Intent: The corpus cases for input at end of stream, debug and location objects pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(try input|debug$)|\$__loc__"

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
print(tally)
assert sum(tally.values()) > 0, SELECT
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC io-corpus ===

=== AC io-input-stream ===
Intent: input and inputs share the main loop's stream, and line numbers follow the values read.
Requires: executable=python3; scope=test

import json
import os
import subprocess

jq = os.path.abspath("jq")


def run(program, payload):
    result = subprocess.run(
        [jq, "-c", program], input=payload, capture_output=True, text=True, timeout=20
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


values = [10, 20, 30, 40]
payload = "".join(f"{v}\n" for v in values)
assert run("[., input]", payload) == [values[:2], values[2:]]
assert run("[., inputs]", payload) == [values]
assert run("input_line_number", payload) == list(range(1, len(values) + 1))
assert run("input_filename", "1\n") == [None]
=== END AC io-input-stream ===

=== AC io-halt ===
Intent: halt and halt_error stop with their own status, keep earlier output and cannot be caught.
Requires: executable=python3; scope=test

import json
import os
import subprocess

jq = os.path.abspath("jq")


def run(program, payload):
    result = subprocess.run(
        [jq, "-c", program], input=payload, capture_output=True, text=True, timeout=20
    )
    print(program, result.returncode, result.stdout, result.stderr)
    return result


first = 1
halted = run(f"{first}, halt, 2", "null\nnull\n")
assert halted.returncode == 0
assert [json.loads(line) for line in halted.stdout.splitlines()] == [first]

caught = run("try halt catch 3", "null\n")
assert caught.returncode == 0
assert caught.stdout == ""

message = "stopped"
payload = json.dumps(message) + "\n"
for program, status in (("halt_error", 5), ("halt_error(7)", 7), ("try halt_error(1) catch 2", 1)):
    result = run(program, payload)
    assert result.returncode == status, result.returncode
    assert result.stdout == ""
    assert result.stderr == message
=== END AC io-halt ===

=== AC io-diagnostics-env ===
Intent: debug and stderr pass input through, and the environment and feature builtins report state.
Requires: executable=python3; scope=test

import json
import os
import subprocess

jq = os.path.abspath("jq")
probe = "probe-value"
child_env = {**os.environ, "DRYDOCK_IO_PROBE": probe}


def run(program, payload):
    result = subprocess.run(
        [jq, "-c", program],
        input=payload,
        capture_output=True,
        text=True,
        timeout=20,
        env=child_env,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return result


note = "note"
debugged = run(f'debug("{note}")', "5\n")
assert json.loads(debugged.stdout) == 5
assert json.loads(debugged.stderr) == ["DEBUG:", note]

message = "raw"
passed = run("stderr", json.dumps(message) + "\n")
assert json.loads(passed.stdout) == message
assert passed.stderr == message

environment = run("[env.DRYDOCK_IO_PROBE, $ENV.DRYDOCK_IO_PROBE]", "null\n")
assert json.loads(environment.stdout) == [probe, probe]

features = run("[have_literal_numbers, have_decnum, ($JQ_BUILD_CONFIGURATION | type)]", "null\n")
assert json.loads(features.stdout) == [True, False, "string"]

program = "1 |\n$__loc__"
location = json.loads(run(program, "null\n").stdout)
assert location["line"] == program.split("$")[0].count("\n") + 1
assert location["file"] == "<top-level>"
=== END AC io-diagnostics-env ===

## User Acceptance

- None.

## Guardrails

- Diagnostics go to standard error only and never to standard output.
- Halting must not be catchable by any jq error-handling construct.
- Use the Python standard library only.
