---
drydock_blueprint_id: 48a9653a-8350-4bbf-9c52-67629625ad51
drydock_core_id: 48a9653a-8350-4bbf-9c52-67629625ad51
---
# FEATURE: Input, Diagnostics and Introspection

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Provide input, diagnostic, halting, environment and introspection builtins. |
| Depends On  | FEATURE-EarlyExit.md, FEATURE-Conversions.md, FEATURE-EntryPoint.md |
| Provides    | jq-introspection |
| Phase       | 1 |

## Purpose

Provide the builtins that reach outside the current value: the input stream, standard error, process exit, the environment and facts about the interpreter.

## Trigger

A program uses one of the builtins below.

## Behavior

Native builtins are registered through `jqi.builtins.register`. jq-source definitions go in `jqi.prelude`.

### Input

- `input` reads the next value from the same reader the entry point uses (`jqi.decoder.read_values`). A value consumed by `input` is not run again as a top-level input.
- `input` past the last value raises the catchable error `break`.
- `inputs` is `def inputs: try repeat(input) catch if .=="break" then empty else error end;`.
- `input_line_number` is the 1-based line on which the most recently read input value ends. If the reader does not expose this, extend it without changing the values it yields.
- `input_filename` is `null`, because input is standard input.

### Diagnostics

- `debug` writes the compact line `["DEBUG:",<input>]` and a newline to stderr, then passes its input through.
- `debug(msgs)` is `def debug(msgs): (msgs | debug | empty), .;`.
- `stderr` writes its input to stderr with no added newline: a string raw, any other value as compact JSON. It passes its input through.

### Halting

- `halt` stops the whole run with exit status 0.
- `halt_error` is `def halt_error: halt_error(5);`.
- `halt_error(code)` writes its input to stderr (a string raw, `null` as nothing, any other value as compact JSON) and stops with that exit status. A non-number code is a runtime error.
- Halting is not a jq error. `try`, `?`, `?//`, `label` and the entry point's internal-failure handler never intercept it.
- Outputs produced before the halt are flushed. No further output is written and no further input is processed.

### Environment and introspection

- `env` and `$ENV` are objects of the process environment, with string values. `$ENV` is a predefined variable and must not be rejected by compile-time checks.
- `$__loc__` is `{"file":"<top-level>","line":N}`, where `N` is the 1-based line of the token in the program text. This holds in object shorthand `{$__loc__}`.
- `builtins` returns an array of `name/arity` strings for every builtin, both native and prelude, including special forms exposed as functions. Names starting with `_` are excluded. It is derived from the registry and prelude at run time, so builtins added later appear without editing a list.
- `have_decnum` and `have_literal_numbers` are `false`.
- `modulemeta` raises a catchable runtime error, because no module loader exists.

## Reads

Standard input through the shared reader, the process environment, the builtin registry and the prelude.

## Writes

Stdout values, stderr diagnostics and the process exit status.

## Programmatic Acceptance

=== AC introspection-corpus ===
Intent: The corpus cases for input, debug, $__loc__ and builtins pass through the supplied harness.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^try input catch \.$|^debug$|\$__loc__|^builtins\||^all\(builtins"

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC introspection-corpus ===

=== AC introspection-input ===
Intent: input and inputs share the entry point's reader, so consumed values are not run again.

import json
import subprocess
import sys


def run(program, stdin):
    result = subprocess.run(
        ["./jq", "-c", program], input=stdin, capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run("[., input]", "1 2 3 4") == [[1, 2], [3, 4]]
assert run("[., inputs]", "1 2 3") == [[1, 2, 3]]
assert run("input_line_number", "7\n8\n") == [1, 2]
=== END AC introspection-input ===

=== AC introspection-halt ===
Intent: halt and halt_error stop all output with the required status, and try cannot intercept them.

import subprocess
import sys


def run(program, stdin):
    result = subprocess.run(
        ["./jq", "-c", program], input=stdin, capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


halted = run("1, halt, 2", "null null")
assert halted.returncode == 0, halted.returncode
assert halted.stdout.split() == ["1"], halted.stdout

message = "boom"
coded = run("try halt_error(1) catch 9", f'"{message}"')
assert coded.returncode == 1, coded.returncode
assert coded.stdout == "", coded.stdout
assert coded.stderr == message, coded.stderr

default = run("halt_error, 2", f'"{message}"')
assert default.returncode == 5, default.returncode
assert default.stdout == "", default.stdout
=== END AC introspection-halt ===

=== AC introspection-diagnostics ===
Intent: debug and stderr write only to stderr and pass their input to stdout unchanged.

import json
import subprocess
import sys


def run(program, stdin):
    result = subprocess.run(
        ["./jq", "-c", program], input=stdin, capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return result


message = "note"
raw = run("stderr", json.dumps(message))
assert json.loads(raw.stdout) == message
assert raw.stderr == message, raw.stderr

traced = run("debug", "5")
assert json.loads(traced.stdout) == 5
assert json.loads(traced.stderr) == ["DEBUG:", 5]
=== END AC introspection-diagnostics ===

=== AC introspection-environment ===
Intent: Environment, location, capability flags, builtin listing and modulemeta behave as specified.

import json
import os
import subprocess
import sys

value = "on"


def run(program):
    result = subprocess.run(
        ["./jq", "-c", program],
        input="null",
        capture_output=True,
        text=True,
        timeout=30,
        env={**os.environ, "DRYDOCK_PROBE": value},
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


def outputs(program):
    result = run(program)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert outputs("[env.DRYDOCK_PROBE, $ENV.DRYDOCK_PROBE]") == [[value, value]]
assert outputs("\n$__loc__ | .line") == [2]
assert outputs("[have_decnum, have_literal_numbers, input_filename]") == [[False, False, None]]
names = outputs("builtins")[0]
assert "length/0" in names and "input/0" in names and "halt_error/1" in names, names
assert not [name for name in names if name.startswith("_")]
assert outputs("try modulemeta catch 1") == [1]
uncaught = run("modulemeta")
assert uncaught.returncode == 5, uncaught.returncode
=== END AC introspection-environment ===

## User Acceptance

- None.

## Guardrails

- Diagnostics never reach stdout.
- Do not read any file or module from disk for `modulemeta` or `input`.
