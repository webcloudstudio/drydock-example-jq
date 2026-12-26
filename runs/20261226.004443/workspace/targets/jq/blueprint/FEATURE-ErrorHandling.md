---
drydock_blueprint_id: 2ef1e1d3-3732-4f49-a973-8fed47001d37
drydock_core_id: 2ef1e1d3-3732-4f49-a973-8fed47001d37
---
# FEATURE: Error Handling

| Field | Value |
|---|---|
| Version | 20261226 V1 |
| Description | Raising and catching jq errors with error, try/catch and the optional operator. |

## Purpose

Implement `error/0`, `error/1`, `try E`, `try E catch H` and `E?` as generator operations, registered in the builtin registry where they are builtins.

## Behavior

- `error` raises its input as the error value. `error(msg)` is `msg | error`. The value may be any jq value.
- `try E catch H` yields the outputs of `E` as they are produced. When `E` raises, `H` runs with the error value as its input, its outputs follow, and `E` is not resumed.
- `try E` without `catch`, and `E?`, use `empty` as the handler.
- Only errors raised while `E` is producing are caught. An error raised downstream of the `try` passes through, including while `E` still has outputs pending.
- Errors raised by `H` propagate.
- Run-time errors raised by built-in operations are caught the same way, and the handler receives jq's message string.
- `break` and `halt` signals pass through `try` untouched. Compile errors and interpreter resource failures are not catchable jq errors.
- A caught `null` error value is delivered to the handler as `null`, as the corpus case `.[] | try error catch .` requires.
- An uncaught `error(null)` writes no value.

## Programmatic Acceptance

=== AC error-handling-corpus ===
Intent: The corpus cases for raising and catching errors pass.
Suite: scoped
Probe: in-process selection count over sources/jq.test before the selected cases run
Probe Count: json

import json
import os
import re
import sys

SELECT = r'^1, try error\(2\), 3$|^\.\[\] \| try error catch \.$|^"foo" \| try'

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
=== END AC error-handling-corpus ===

=== AC error-handling-streams ===
Intent: try keeps earlier outputs, stops the body, passes any error value and ignores downstream errors.
Suite: scoped

import json
import os
import subprocess


def run(program, value, status=0):
    proc = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, proc.returncode, proc.stdout, proc.stderr)
    assert proc.returncode == status, (program, proc.returncode)
    return [json.loads(line) for line in proc.stdout.splitlines()]


assert run('try (1, 2, error("x"), 3) catch .', None) == [1, 2, "x"]
assert run('[(1, error("x"), 2)?]', None) == [[1]]
assert run('[try (1, error("x"), 2)]', None) == [[1]]
payload = {"code": 7}
assert run("try error catch .", payload) == [payload]
assert run("try error(.) catch .", payload) == [payload]
assert run("[.[] | .a?]", [{}, True, {"a": 1}]) == [[None, 1]]
assert run("try error(null) catch .", 1) == [None]
assert run('try .v catch "c" | .a', {"v": 1}, status=5) == []
assert run('try error("a") catch error', None, status=5) == []
assert run("error(null)", 1, status=5) == []
=== END AC error-handling-streams ===

=== AC error-handling-access-messages ===
Intent: Access errors reach the handler with jq's message text, supplied beside each value as the expectation.
Suite: scoped

import json
import os
import subprocess

cases = [
    (".v.a", 1, 'Cannot index number with string ("a")'),
    (".v[]", 123, "Cannot iterate over number (123)"),
    (".v[1.5]", "foobar", "Cannot index string with number (1.5)"),
    (".v[1]", {"hi": "hello"}, "Cannot index object with number (1)"),
]
for access, value, message in cases:
    program = f"try {access} catch ., .want"
    proc = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps({"v": value, "want": message}),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, proc.returncode, proc.stdout, proc.stderr)
    assert proc.returncode == 0, proc.returncode
    outputs = [json.loads(line) for line in proc.stdout.splitlines()]
    assert outputs == [message, message], outputs
=== END AC error-handling-access-messages ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking and partial output.
- Never let `try` swallow a downstream error, a `break` or a `halt`.
- Do not modify any file under `sources/`.
