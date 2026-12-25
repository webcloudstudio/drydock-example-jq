---
drydock_blueprint_id: e2446f48-c4aa-4a1a-be03-0ad0b0e9a780
drydock_core_id: e2446f48-c4aa-4a1a-be03-0ad0b0e9a780
---
# FEATURE: Early Exit

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Exit generators early with label and break, limit, skip, first, last, nth, isempty, any and all. |
| Depends On  | FEATURE-Folds.md, FEATURE-Sequences.md, FEATURE-Inspection.md |
| Provides    | jq-early-exit |
| Phase       | 1 |

## Purpose

Story FLOW-004 implements lexical labels and the builtins that stop a generator. Definitions follow `sources/builtin.jq` and build on `jq-folds`, `jq-sequences` and `jq-inspection-builtins`.

## Behavior

### label and break

- `label $name | body` emits the outputs of `body` until `break $name` runs. It then ends without error.
- Every entry into a label creates a unique identity. `break` unwinds only to the entry it lexically refers to, including across recursive calls.
- Outputs emitted before the `break` are kept.
- `break` with no visible label is a compile error with exit 3. It is verified with the static checks.

### Builtins

| Builtin | Semantics |
|---|---|
| `limit($n; g)` | The first `$n` outputs of `g`. Zero yields nothing and `g` is not run. |
| `skip($n; g)` | The outputs of `g` after the first `$n`. Zero yields all of them. |
| `first(g)` | The first output of `g`, or nothing |
| `last(g)` | The last output of `g`, or nothing when `g` is empty |
| `nth($n; g)` | The output at index `$n` of `g`, or nothing |
| `first`, `last`, `nth($n)` | `.[0]`, `.[-1]`, `.[$n]` |
| `isempty(g)` | `true` when `g` has no output |
| `any`, `any(c)`, `any(g; c)` | `true` when some condition output is truthy |
| `all`, `all(c)`, `all(g; c)` | `true` when no condition output is false or null |

- A count argument that yields several values evaluates the builtin once per value, in order.
- A generator is never advanced beyond the value needed, so a later error is not reached.
- Negative counts raise `limit doesn't support negative count`, `skip doesn't support negative count` and `nth doesn't support negative indices`.

## Programmatic Acceptance

=== AC flow004-corpus ===
Intent: The corpus label, limit, skip, first, nth, isempty, any and all cases pass, including short-circuiting and error messages.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\[\(label \$here|^\[label \$out|^\[ label \$if|^\[limit\(|^try limit\(|^\[skip\(|^try skip\(|^nth\(|^\[nth\(|^\[first\(|^first\(|^isempty\(|^any\(true|^any\(not|^all\(false|^all\(not|^\[any,all\]|^\. as \$dot\|(any|all)\("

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
=== END AC flow004-corpus ===

=== AC flow004-labels-and-laziness ===
Intent: Each break unwinds only to its own label entry, and consumers never pull values they do not need.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value),
        capture_output=True, text=True, timeout=60,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


assert run("[label $a | 1, (label $b | 2, break $a), 3]", None) == (0, [[1, 2]])
assert run("[label $a | (label $b | 1, break $b, 2), 3]", None) == (0, [[1, 3]])
recursive = "def f($n): label $out | if $n > 0 then ($n, f($n - 1), $n) else break $out end; [f(2)]"
assert run(recursive, None) == (0, [[2, 1, 1, 2]])
assert run("limit(2; 1, 2, error)", None) == (0, [1, 2])
assert run("[first(try (1, 2) catch 3)]", None) == (0, [[1]])
assert run("first(range(0; 1000000000))", None) == (0, [0])
assert run("[first(empty), last(empty), nth(5; empty)]", None) == (0, [[]])
assert run("[range(.)] | [first, last, nth(5)]", 10) == (0, [[0, 9, 5]])
assert run("nth(-1; 1)", None) == (5, [])
assert run("limit(-1; 1)", None) == (5, [])
=== END AC flow004-labels-and-laziness ===

## User Acceptance

- None.

## Guardrails

- A break signal never appears as a Python traceback.
- Preserve partial output produced before an error or a break.
- Do not edit any file under `sources/`.
