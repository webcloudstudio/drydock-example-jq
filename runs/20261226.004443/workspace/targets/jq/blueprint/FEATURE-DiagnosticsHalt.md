---
drydock_blueprint_id: cb4f8852-eb2a-4888-8c90-2a8998c2e100
drydock_core_id: cb4f8852-eb2a-4888-8c90-2a8998c2e100
---
# FEATURE: Diagnostics and Halting

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide debug, stderr, halt, and halt_error. |

## Purpose

Let a program write diagnostics to stderr and stop execution with a chosen exit status.

## Behavior

### Diagnostics

- `debug` writes the compact JSON array `["DEBUG:",value]` and a newline to stderr, then produces its input unchanged.
- `debug(msgs)` follows `sources/builtin.jq`: `(msgs | debug | empty), .`.
- `stderr` writes its input to stderr with no added newline, then produces its input unchanged. A string is written raw. Any other value is written as compact JSON.

### Halting

- `halt` stops the whole program and exits `0`. No further outputs are produced and no further inputs are run.
- `halt_error(exit_code)` writes its input to stderr in the same raw form as `stderr`, then stops the program with that exit status.
- `halt_error` is `halt_error(5)`.
- A non-number exit code raises a catchable run-time error.
- Neither halt is catchable. `try`, `?`, `//`, `?//`, and `label` do not intercept it. Implement it as a signal separate from jq errors and breaks, handled by the command-line entry point.
- Outputs produced before the halt remain on stdout and are flushed before exit.
- The exit status reaches the process even when evaluation runs on a separate thread.

## Programmatic Acceptance

=== AC diagnostics-debug-corpus ===
Intent: The corpus case for debug passes its input through unchanged.
Suite: scoped
Probe: in-process selection count over sources/jq.test before the selected cases run
Probe Count: json

import json
import os
import re
import sys

SELECT = r"^debug$"

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
probe = [case for case in cases if re.search(SELECT, case.program)]
print(json.dumps({"selector": SELECT, "matched": len(probe)}))
assert len(probe) > 0, f"probe: selector matched no case: {SELECT}"

selected = [case for case in probe if case.line not in excluded]
jq_argv = [os.path.abspath("jq")]
results = [harness.run_case(case, jq_argv, harness.DEFAULT_TIMEOUT) for case in selected]
tally = {
    status: sum(1 for r in results if r.status == status)
    for status in (harness.PASS, harness.FAIL, harness.ERROR, harness.SKIP)
}
print(json.dumps(tally))
for r in results:
    if r.status != harness.PASS:
        print(r.status, r.case.line, r.case.program, r.detail, file=sys.stderr)
assert len(results) > 0, f"selector matched no runnable case: {SELECT}"
assert tally[harness.FAIL] == 0 and tally[harness.ERROR] == 0, tally
=== END AC diagnostics-debug-corpus ===

=== AC diagnostics-stderr ===
Intent: debug writes one labelled JSON array per message to stderr, and stderr writes a string raw.
Intent: Both builtins leave the value on stdout unchanged.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value) + "\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    outputs = [json.loads(line) for line in result.stdout.split("\n") if line]
    return outputs, result.stderr


label = "DEBUG:"

outputs, diagnostics = run("debug(., . + 1)", 2)
assert outputs == [2]
messages = [json.loads(line) for line in diagnostics.split("\n") if line]
assert messages == [[label, 2], [label, 3]]

text = "plain words"
outputs, diagnostics = run("stderr", text)
assert outputs == [text]
assert diagnostics == text
=== END AC diagnostics-stderr ===

=== AC diagnostics-halting ===
Intent: halt and halt_error stop the program with their exit status, keep earlier output, and ignore try.

import json
import subprocess
import sys


def run(program, stdin, status):
    result = subprocess.run(
        ["./jq", "-c", program], input=stdin, capture_output=True, text=True, timeout=10
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == status, result.returncode
    outputs = [json.loads(line) for line in result.stdout.split("\n") if line]
    return outputs, result.stderr


outputs, _ = run("1, halt, 2", "null\n", 0)
assert outputs == [1]

outputs, _ = run("., halt", "1 2\n", 0)
assert outputs == [1]

outputs, _ = run("try halt catch 9", "null\n", 0)
assert outputs == []

text = "stop here"
payload = json.dumps(text) + "\n"

outputs, diagnostics = run("1, halt_error(3), 2", payload, 3)
assert outputs == [1]
assert diagnostics == text

outputs, diagnostics = run("halt_error", payload, 5)
assert outputs == []
assert diagnostics == text

outputs, _ = run("try halt_error(2) catch 9", payload, 2)
assert outputs == []
=== END AC diagnostics-halting ===

## User Acceptance

- None.

## Guardrails

- Diagnostics go only to stderr and never appear on stdout.
- Preserve generator order, so outputs before a halt are written and none after it.
- No Python traceback reaches stderr when a program halts.
