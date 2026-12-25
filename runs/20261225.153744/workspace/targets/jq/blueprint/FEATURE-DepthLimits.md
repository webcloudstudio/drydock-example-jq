---
drydock_blueprint_id: 6daa87da-6e1d-4231-91f6-b4e58916fc50
drydock_core_id: 6daa87da-6e1d-4231-91f6-b4e58916fc50
---
# FEATURE: Depth Limits

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Bounded handling of deeply nested values and paths with catchable errors. |
| Depends On  | FEATURE-JsonValues.md, FEATURE-Conversion.md, FEATURE-Paths.md, FEATURE-Ordering.md, FEATURE-ArraySearch.md, FEATURE-Assignment.md |
| Provides    | jq depth limits |
| Phase       | 1 |

## Purpose

Operations on very deep values succeed up to the limit and fail in a defined way beyond it, never with a crash or a Python traceback.

## Trigger

A jq program builds, reads, writes, compares or merges a deeply nested value, or uses a very long path.

## Behavior

The limit is `10000`. The root value is at level 0, and each array or object adds one level for its children.

| Operation | Succeeds | Beyond the limit |
|---|---|---|
| JSON writing (stdout, `tojson`, `tostring`, `@json`) | Values at level 10000 or less | A value at a level above 10000 is written as `<skipped: too deep>` |
| JSON parsing (stdin, `fromjson`) | Up to 10000 open containers | Refused with `Exceeds depth limit for parsing` |
| `setpath`, `getpath`, `delpaths` | Paths of length 10000 or less | Error `Path too deep` |
| `contains`, `inside` | Recursion down to level 10000 | Error `Containment check too deep` |
| Recursive object merge `*` | Recursion down to level 10000 | Error `Object merge too deep` |
| `==`, `!=` | Recursion down to level 10000 | Error `Equality check too deep` |
| Ordering (`<`, `sort`, `unique`, grouping, extrema, search) | Recursion down to level 10000 | Error `Comparison too deep` |

- Every error in the table is an ordinary runtime error: `try` catches it, and uncaught it exits `5`.
- Refused stdin input writes a diagnostic to stderr and exits `5`.
- A depth error is raised even when both operands are the same object in memory. Do not use an identity shortcut that skips the check.
- `flatten` and value construction work on the deepest values the table allows.
- Use explicit stacks or depth counters. Do not rely on `RecursionError` to detect a limit.
- Each corpus case completes within the harness's default per-case timeout.

## Programmatic Acceptance

=== AC depth-limits-corpus ===
Intent: Every corpus boundary case for writing, parsing, paths, containment, merge, equality and ordering passes on both sides of the limit.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"range\((9999|10000|10001)\)"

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
=== END AC depth-limits-corpus ===

=== AC depth-limits-inside-and-uncaught ===
Intent: Equality, ordering and containment succeed at the deepest permitted level, and uncaught depth errors and over-deep stdin input exit 5 without output.
Requires: executable=python3; scope=test

import json
import subprocess
import sys

limit = 10000
deep = f"(reduce range({limit}) as $_ ([]; [.]))"
over = f"(reduce range({limit + 1}) as $_ ([]; [.]))"
inside = "[" * limit + "]" * limit
beyond = "[" * (limit + 1) + "]" * (limit + 1)
cases = [
    (f"{deep} as $x | {deep} as $y | $x == $y", "null", 0, [True]),
    (f"{deep} as $x | [$x, $x] | sort | length", "null", 0, [2]),
    (f"{deep} as $x | $x | contains($x)", "null", 0, [True]),
    ("length", inside, 0, [1]),
    ("length", beyond, 5, []),
    (f"{over} as $x | $x == $x", "null", 5, []),
    (f"setpath([range({limit + 1}) | 0]; 0)", "null", 5, []),
]
for program, source, status, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=source, capture_output=True, text=True, timeout=10
    )
    print(program, result.returncode, result.stdout[:200])
    print(result.stderr[:500], file=sys.stderr)
    assert result.returncode == status, (program, result.returncode)
    actual = [json.loads(line) for line in result.stdout.splitlines()]
    assert actual == expected, actual
=== END AC depth-limits-inside-and-uncaught ===

## User Acceptance

- None.

## Guardrails

- No depth case may crash the interpreter or print a Python traceback.
- Keep compile failures distinct from runtime failures using exit codes 3 and 5.
- Do not modify any file under `sources/`.
