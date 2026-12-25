# FEATURE: Errors and Try-Catch

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Raise, catch and suppress errors without losing earlier outputs or catching downstream errors. |

## Purpose

Implement `error`, `error(msg)`, `try`, `try ... catch` and `?`. The story provides `try-catch`, using `jq-error` and `conditionals`.

## Behavior

### Raising

- `error` raises its input as the error value. `error(msg)` is `msg | error`.
- The error value is any jq value and is carried unchanged. Errors raised by operators and builtins carry their message string.
- An uncaught error ends the program with exit `5` after the outputs already written.
- An uncaught error whose value is `null` ends the current input's output stream without a diagnostic and does not by itself cause a failing exit, as upstream does. A caught `null` error reaches the handler as `null`.

### Catching

- `try body catch handler` yields the outputs of `body`. When `body` raises, `handler` runs with the error value as its input and its outputs follow the earlier ones. After an error `body` produces nothing further.
- `try body` without `catch`, and `body?`, produce nothing in place of the error.
- Only the production of the next output of `body` is guarded. The evaluator obtains a value inside the guard and yields it outside, so an error raised downstream of the `try` is never caught by it.
- Errors raised by the handler propagate to the next enclosing `try`.
- `try` catches jq errors only. Label breaks, halts and internal control signals pass through it.
- For optional index and iteration forms such as `t.a?`, only the indexing or iteration step is suppressed. Errors from evaluating `t` propagate.

## Programmatic Acceptance

=== AC try-catch-corpus ===
Intent: The error, try-catch and optional corpus cases owned by this story pass, including nested handlers and downstream errors.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(try error\(0\)|1, try error|1 \+ try|\.\[\] \| try error catch|\[\.\[\]\|try if|\[-try |try -\.\?|\{x: try 1|\[\.\[\]\|\(\.a, \.a\)\?|\[\[\.\[\]\|\[\.a,\.a\]\]\?|\[\.\[\]\|\.foo\?|\[\.\[\]\|\.\[\]\?\]|\[if error|try \["OK", \(\.\[\] \| error|try \(\(?try error catch|"foo" \| try|\.\[\]\|\(try |try \(\["hi"|try \([01][/%])'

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
=== END AC try-catch-corpus ===

=== AC try-catch-values ===
Intent: Outputs before an error are kept, the body stops at the error, and the handler receives the error value unchanged.

import json
import os
import subprocess


def run(program, value):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


data = {"a": 1, "b": 2, "m": "boom"}
assert run("try (.a, error(.m), .b) catch .", data) == [data["a"], data["m"]]
assert run("try (.a, error(.m), .b)", data) == [data["a"]]
assert run("try error catch .a", data) == [data["a"]]
assert run("try error(.) catch .", data) == [data]
assert run("[(.a, error(.m), .b)?]?", data) == []
assert run("try error(null) catch .", data) == [None]
=== END AC try-catch-values ===

=== AC try-catch-propagation ===
Intent: Downstream errors, handler errors and uncaught errors are not swallowed; an uncaught null error ends quietly.

import json
import os
import subprocess


def run(program):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(None),
        capture_output=True,
        text=True,
    )
    print(program, result.stdout, result.stderr)
    outputs = [json.loads(line) for line in result.stdout.splitlines()]
    return result.returncode, outputs


assert run('try (1, 2) catch 3 | error("late")') == (5, [])
assert run('try error("a") catch error("b")') == (5, [])
assert run('1, error("x"), 2') == (5, [1])
assert run("1, error(null), 2") == (0, [1])
=== END AC try-catch-propagation ===

## User Acceptance

- None.

## Guardrails

- Guard only the production of the next output of a `try` body; never yield from inside the guard.
- Preserve partial output before a runtime error, with exit `5` for an uncaught error and `3` only for compile failures.
- Diagnostics go to standard error only; no Python traceback reaches the user.
- Do not modify any file under `sources/`.
