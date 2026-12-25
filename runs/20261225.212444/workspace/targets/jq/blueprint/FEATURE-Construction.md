# FEATURE: Value Construction

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Object and array construction with cartesian products over generators. |
| Depends On  | FEATURE-CliErrors.md |
| Provides    | constructors |
| Phase       | 1 |

## Purpose

Implement every object construction form of `sources/parser.y`, and keep array collection correct when its elements are multi-output expressions.

## Key forms

| Form | Meaning |
|---|---|
| `{name: v}` | Identifier key |
| `{if: v}` | Keyword key. Every keyword listed in `sources/parser.y` is allowed. |
| `{"s": v}` | String key, which may contain interpolation |
| `{(k): v}` | Key computed by the expression `k` against the input |
| `{name}`, `{if}`, `{"s"}` | Shorthand for the key with the value of `.["name"]` on the input |
| `{$x}`, `{$x: v}` | Variable key forms, exercised by the binding stories |
| `{$__loc__}` | Location shorthand, exercised by the I/O story |

A value expression may use `|`. A value using `,` must be parenthesized. `{}` yields an empty object. A trailing comma is handled as the grammar defines.

## Behavior

- Each pair evaluates its key and value against the constructor's input.
- Multiple key or value outputs produce one object per combination. The leftmost pair is the outermost loop. Within a pair, the key loop encloses the value loop.
- A pair with no output makes the constructor produce nothing.
- A computed key that is not a string at run time raises `Cannot use <type> (<dump>) as object key`.
- A constant non-string key is a compile error, as FEATURE-StaticChecks.md defines.
- A duplicate key keeps its first position and takes the last value.
- Constructed objects preserve insertion order.

## Programmatic Acceptance

=== AC eval-construct-corpus ===
Intent: The corpus object and array construction cases that need only core evaluation pass, including keyword keys and rejected keys.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(\{a: 1\}|\{a,b,\(|\[\[2\]\]|\[\{\}\]|\[\.\[\]\]|\{x: \(1,2\)\}|\{if:0|\{\(0\)|\{1\+2|\{non_const)"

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
=== END AC eval-construct-corpus ===

=== AC eval-construct-products ===
Intent: Multi-output values form products with the leftmost pair outermost, duplicate keys keep their first position, and a non-string key raises.

import json
import subprocess


def run(program, document):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(document),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    values = [json.loads(line) for line in result.stdout.splitlines()]
    return result.returncode, values


lists = {"p": [1, 2], "q": [3, 4]}
code, values = run("{a: .p[], b: .q[]}", lists)
assert code == 0
assert values == [{"a": p, "b": q} for p in lists["p"] for q in lists["q"]]

fields = {"x": 1, "y": 2, "z": 3}
code, values = run("{a: .x, b: .y, a: .z}", fields)
assert code == 0
assert [list(value.items()) for value in values] == [[("a", fields["z"]), ("b", fields["y"])]]

named = {"k": "dyn", "v": [5, 6]}
code, values = run("{(.k): .v[]}", named)
assert code == 0
assert values == [{named["k"]: item} for item in named["v"]]

code, values = run("{a: .p[], b: empty}", lists)
assert code == 0
assert values == []

code, values = run("{(.k): 1}", {"k": 5})
assert code == 5
assert values == []
=== END AC eval-construct-products ===

## User Acceptance

- None.

## Guardrails

- Preserve the number and order of constructed objects.
- Do not sort object keys during construction or output.
- Do not modify any file under `sources/`.
