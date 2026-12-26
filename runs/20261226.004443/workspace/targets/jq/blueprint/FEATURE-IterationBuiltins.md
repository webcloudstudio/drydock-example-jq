---
drydock_blueprint_id: 43aea1fd-4f22-4e3d-8696-2a973df2432d
drydock_core_id: 43aea1fd-4f22-4e3d-8696-2a973df2432d
---
# FEATURE: Iteration and Recursion Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide range, while, until, repeat, recurse, and walk as generators that follow jq's definitions. |

## Purpose

Supply the builtins that produce streams by iteration or recursion. `sources/builtin.jq` defines their semantics, and `sources/jq-manual.txt` gives their examples. They may live in the bundled jq prelude (`jqlib.prelude`) or be native code. Nothing is read from `sources/` at run time.

## Behavior

### range

- `range($x)` is `range(0; $x)`.
- `range($init; $upto)` produces numbers from `$init`, adding 1, while the value is below `$upto`.
- `range($init; $upto; $by)` counts up while the value is below `$upto` when `$by > 0`. It counts down while the value is above `$upto` when `$by < 0`. It produces nothing when `$by == 0`.
- Arguments that produce several values form a cartesian product. The first argument is the outermost loop and the last is the innermost.

### while, until, repeat

- `while(cond; update)` is `def _while: if cond then ., (update | _while) else empty end; _while;`.
- `until(cond; next)` is `def _until: if cond then . else (next | _until) end; _until;`.
- `repeat(exp)` is `def _repeat: exp, _repeat; _repeat;`. `exp` receives the same input on every round. An error from `exp` ends the stream and propagates.
- When `cond`, `update`, or `next` produces several values, the outputs keep the order and number that the recursive definitions give.

### recurse

- `recurse(f)` is `def r: ., (f | r); r;`.
- `recurse(f; cond)` is `def r: ., (f | select(cond) | r); r;`.
- `recurse` is `recurse(.[]?)`.

### walk

- `walk(f)` applies `f` bottom up: children are walked first, then `f` is applied to the rebuilt value.
- Arrays collect every output of every element, as `map` does.
- Objects keep only the first output for each value, as `map_values` does. A key whose value produces no output is removed.
- When `f` produces several values at the top level, `walk` produces all of them.

### Resource behavior

- `range`, `while`, `until`, `repeat`, and `recurse` use constant Python stack depth for long loops in which each step produces at most one value.
- Outputs are produced lazily. A consumer that stops reading stops the loop.

## Programmatic Acceptance

=== AC iteration-corpus-slice ===
Intent: The corpus cases for range, while, until, and walk that need only capabilities built so far all pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\[range\([0-9;,-]+\)\]$|^\[range\((5|10)\)\] \| \.\[|^\[while|^\[?walk\((\.|1|\.,1)\)|until\("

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
=== END AC iteration-corpus-slice ===

=== AC iteration-recurse-repeat ===
Intent: recurse in all three arities and repeat ended by an error produce the streams shown in the manual.

import json
import subprocess
import sys

tree = {"foo": [{"foo": []}, {"foo": [{"foo": []}]}]}
mixed = {"a": 0, "b": [1]}
cases = [
    ("recurse(.foo[])", tree, [tree, tree["foo"][0], tree["foo"][1], tree["foo"][1]["foo"][0]]),
    ("recurse", mixed, [mixed, mixed["a"], mixed["b"], mixed["b"][0]]),
    ("recurse(. * .; . < 20)", 2, [2, 4, 16]),
    ("[repeat(.*2, error)?]", 1, [[2]]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value) + "\n",
        capture_output=True, text=True, timeout=30,
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    outputs = [json.loads(line) for line in result.stdout.splitlines()]
    assert outputs == expected, (program, outputs)
=== END AC iteration-recurse-repeat ===

=== AC iteration-long-loops ===
Intent: Loops of 100000 single-output steps in range, while, until, and recurse finish without exhausting the stack.

import json
import subprocess
import sys

count = 100000
cases = [
    ("reduce range(%d) as $x (0; $x)" % count, count - 1),
    ("0 | until(. >= %d; . + 1)" % count, count),
    ("reduce (0 | while(. < %d; . + 1)) as $x (0; $x)" % count, count - 1),
    ("reduce (0 | recurse(. + 1; . < %d)) as $x (0; $x)" % count, count - 1),
]
for program, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input="null\n",
        capture_output=True, text=True, timeout=60,
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    assert json.loads(result.stdout) == expected, (program, result.stdout)
=== END AC iteration-long-loops ===

## User Acceptance

- None.

## Guardrails

- Follow the definitions in `sources/builtin.jq` for ordering and multiplicity.
- Do not materialize an infinite or long stream before producing its first value.
- Do not read any file under `sources/` at run time.
