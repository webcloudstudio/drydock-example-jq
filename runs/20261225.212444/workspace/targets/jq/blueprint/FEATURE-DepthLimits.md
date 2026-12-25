# FEATURE: Structural Depth Limits

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Deep structures succeed up to the limit and then fail in the way the corpus specifies. |
| Provides    | depth-limits |

## Purpose

Bound structural recursion so deep values give defined results and never crash the interpreter. Evidence: the depth cases at the end of `sources/jq.test`.

## Behavior

The limit is 10000. In the table, a "wrap" is one iteration of `reduce range(N) as $_ ([]; [.])` or `reduce range(N) as $_ ({}; {a: .})`.

| Operation | Succeeds | Fails | Failure behavior |
|---|---|---|---|
| Parsing (`fromjson`, stdin, `input`) | 10000 nested containers | 10001 | Error containing `Exceeds depth limit for parsing` |
| Printing (`tojson`, `tostring`, stdout) | 10001 nested containers | deeper | The container past the limit is written as `<skipped: too deep>`; no error |
| `setpath`, `getpath`, `delpaths` | path of 10000 components | 10001 | Error `Path too deep` |
| `contains`, `inside` | 10000 wraps | 10001 | Error `Containment check too deep` |
| Object merge `*` | 10000 wraps | 10001 | Error `Object merge too deep` |
| `==`, `!=` | 10000 wraps | 10001 | Error `Equality check too deep` |
| Ordering (`sort`, `unique` and other ordering) | 10000 wraps | 10001 | Error `Comparison too deep` |

- Printing counts the outermost container as level 0 and replaces a container whose level is above 10000.
- Path, containment, merge, equality and comparison failures are ordinary jq errors: `try` catches them, and uncaught they exit `5`.
- The limits apply even when both operands are the same stored value. An identity shortcut must not skip the depth check in containment, equality or comparison.
- Containment counts only the levels it actually descends. A very deep value contains `[[]]` successfully.
- Parse failure on stdin follows the malformed-input behavior (exit `5`).
- Values at these depths are processed without Python recursion failure or a crash, using iteration or a sufficient stack and recursion limit. Building them by repeated wrapping must not deep-copy the inner value, so each corpus case finishes within the harness timeout.

## Programmatic Acceptance

=== AC depth-corpus ===
Intent: The corpus depth cases pass without crashing or timing out.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"range\((9999|1000[01])\)"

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
=== END AC depth-corpus ===

=== AC depth-boundaries ===
Intent: Equality and ordering succeed at the limit, and an uncaught overflow is a runtime error.
Requires: executable=python3; scope=test

import json
import os
import subprocess

jq = os.path.abspath("jq")


def run(program, payload):
    result = subprocess.run(
        [jq, "-c", program], input=payload, capture_output=True, text=True, timeout=30
    )
    print(program, result.returncode, result.stderr[:200])
    return result


limit = 10000
for seed, wrap in (("[]", "[.]"), ("{}", "{a: .}")):
    build = f"reduce range({limit}) as $_ ({seed}; {wrap})"
    equal = run(f"({build}) as $x | ({build}) as $y | $x == $y", "null\n")
    assert equal.returncode == 0
    assert json.loads(equal.stdout) is True
    ordered = run(f"({build}) as $x | [$x, $x] | sort | length", "null\n")
    assert ordered.returncode == 0
    assert json.loads(ordered.stdout) == 2

over = f"reduce range({limit + 1}) as $_ ([]; [.])"
uncaught = run(f"({over}) as $x | $x == $x", "null\n")
assert uncaught.returncode == 5
=== END AC depth-boundaries ===

=== AC depth-stdin ===
Intent: Stdin parsing accepts nesting at the limit and rejects one level more.
Requires: executable=python3; scope=test

import os
import subprocess

jq = os.path.abspath("jq")
limit = 10000


def run(depth):
    payload = "[" * depth + "]" * depth
    result = subprocess.run(
        [jq, "-c", "."], input=payload + "\n", capture_output=True, text=True, timeout=30
    )
    print(depth, result.returncode, result.stderr[:200])
    return payload, result


payload, accepted = run(limit)
assert accepted.returncode == 0
assert accepted.stdout.strip() == payload

payload, rejected = run(limit + 1)
assert rejected.returncode == 5
assert rejected.stdout == ""
=== END AC depth-stdin ===

## User Acceptance

- None.

## Guardrails

- No depth case may crash the interpreter, print a Python traceback or exceed the harness timeout.
