---
drydock_blueprint_id: b2ce8a78-3bf6-46ca-a55e-567c0147c69c
drydock_core_id: b2ce8a78-3bf6-46ca-a55e-567c0147c69c
---
# FEATURE: Generator Control

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | label/break and the builtins that bound, generate and repeat streams. |
| Depends On  | FEATURE-Reductions.md |
| Provides    | jq generator control builtins |
| Phase       | 1 |

## Purpose

Add early termination and the generator builtins that depend on it.

## label and break

- Each evaluation of `label $name | body` creates a unique break signal.
- `break $name` refers to the lexically visible label, including from inside a filter argument or a nested function.
- The signal unwinds only to its own label, which then produces no further output. Outputs already produced are kept.
- `try`, `catch` and `?` never catch it.

## Builtins

Follow `sources/builtin.jq`. Definitions may live in the jqi prelude or be native. Native code is allowed where it is needed for stack or speed limits.

| Builtin | Behavior |
|---|---|
| `limit($n; g)` | First `$n` outputs of `g`. `0` yields nothing and does not run `g`. Negative raises `limit doesn't support negative count`. |
| `skip($n; g)` | Outputs of `g` after the first `$n`. Negative raises `skip doesn't support negative count`. |
| `first(g)` | First output of `g`, or nothing. |
| `last(g)` | Last output of `g`, or nothing when `g` is empty. |
| `nth($n; g)` | Output number `$n` from zero, or nothing. Negative raises `nth doesn't support negative indices`. |
| `first`, `last`, `nth($n)` | `.[0]`, `.[-1]`, `.[$n]`. |
| `isempty(g)` | `true` when `g` has no output, else `false`. |
| `range($n)`, `range($a; $b)`, `range($a; $b; $step)` | Numbers from the start, excluding the end. A zero step yields nothing. A non-numeric bound raises `Range bounds must be numeric`. |
| `while(cond; update)` | `.` and successive updates while `cond` holds. |
| `until(cond; next)` | Applies `next` until `cond` holds, then yields. |
| `repeat(f)` | Outputs of `f` on the same input, again and again, until an error or break. |
| `recurse`, `recurse(f)`, `recurse(f; cond)` | `.` then the recursive results of `f`. `recurse` is `recurse(.[]?)`. |

- A value argument with several outputs produces a cartesian product, with the earlier argument as the outer loop.
- No builtin reads past what it needs. `first(1, error("x"))` yields `1` and succeeds.
- `while`, `until`, `repeat`, `recurse` and `range` use constant stack depth for single-output steps and long ranges.
- `recurse` stays transparent to path mode.

## Range and core indexing

`range` output feeds slicing and indexing. A non-integer slice start rounds down, a non-integer end rounds up, and a non-integer read index truncates.

## Corpus coverage

The scoped criterion covers label, range, limit, skip, first, last, nth, isempty, while and until cases, and the float-slice cases that needed `range`. The corpus has no direct case for `repeat` or `recurse`, so finite examples from the manual cover them. Cases that also need assignment, math, date, SQL-style or collection builtins belong to those stories.

## Programmatic Acceptance

=== AC ctl003-labels ===
Intent: A break passes through try and unwinds to its lexical label, even when another label of the same name is inside it.

import json
import subprocess
import sys

cases = [
    ("[label $out | try (1, break $out, 2) catch 9]", [[1]]),
    ("def g(f): label $x | f, 3; [label $x | g(break $x), 4]", [[]]),
]
for program, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input="null\n", capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    observed = [json.loads(line) for line in result.stdout.split("\n") if line]
    assert observed == expected, (program, observed)
=== END AC ctl003-labels ===

=== AC ctl003-repeat-recurse-and-selectors ===
Intent: repeat and recurse follow the manual examples, and empty streams make first, last and nth yield nothing.

import json
import subprocess
import sys

tree = {"a": 0, "b": [1]}
cases = [
    ("[limit(3; repeat(. * 2))]", 1, [[2, 2, 2]]),
    ("[repeat(. * 2, error)?]", 1, [[2]]),
    ("recurse(. * .; . < 20)", 2, [2, 4, 16]),
    ("[recurse]", tree, [[tree, tree["a"], tree["b"], tree["b"][0]]]),
    ("[first(empty), last(empty), nth(5; empty)]", None, [[]]),
    ("[first, last, nth(1)]", [10, 20, 30], [[10, 30, 20]]),
]
for program, value, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    observed = [json.loads(line) for line in result.stdout.split("\n") if line]
    assert observed == expected, (program, observed)
=== END AC ctl003-repeat-recurse-and-selectors ===

=== AC ctl003-long-streams ===
Intent: range, until, while, repeat and recurse run 100000 single-output steps without exhausting the stack.

import json
import subprocess
import sys

steps = 100000
cases = [
    (f"last(range({steps}))", steps - 1),
    (f"0 | until(. >= {steps}; . + 1)", steps),
    (f"last(0 | while(. < {steps}; . + 1))", steps - 1),
    (f"last(limit({steps}; repeat(1)))", 1),
    (f"last(0 | recurse(if . < {steps} then . + 1 else empty end))", steps),
]
for program, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input="null\n", capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr[-2000:], file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    observed = [json.loads(line) for line in result.stdout.split("\n") if line]
    assert observed == [expected], (program, observed)
=== END AC ctl003-long-streams ===

=== AC ctl003-corpus-generators ===
Intent: The corpus label, range, limit, skip, nth, isempty, while and until cases that need no later capability pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^\[\(label \$here|^\. as \$foo \| break \$foo$|^\[label \$out \| foreach|^\[ label \$if \||^\[range\((0|3,5)|^\[range\(10\)\] \| \.\[1\.[257]:|^\[\[range\(10\)\] \| \.\[1\.1,1\.5,1\.7\]\]$|^\[while\(|^\[\.\[\]\|\[\.,1\]\|until\(|^\[foreach range\(5\)|^\[limit\(|^try (limit|skip)\(-1;|^\[skip\(|^nth\(1;|^\[first\(range|^\[nth\(|^first\(1,error|^first\(\.\?,\.\?\)$|^isempty\(|^"x" \* range\(0; 12; 2\)'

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
assert sum(tally.values()) > 0, SELECT
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC ctl003-corpus-generators ===

## User Acceptance

- None.

## Guardrails

- Never let `try` catch a label break.
- Never read more of a generator than the result requires.
- Never materialize a range or repeated stream before yielding.
- Preserve generator order and multiplicity.
