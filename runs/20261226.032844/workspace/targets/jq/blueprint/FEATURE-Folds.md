---
drydock_blueprint_id: d1a6cff2-533e-45c7-bbd0-7b18d88fe70b
drydock_core_id: d1a6cff2-533e-45c7-bbd0-7b18d88fe70b
---
# FEATURE: Folds

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Evaluate reduce and foreach over generator sources and destructuring patterns. |

## Purpose

Provide `jqlang.folds`: the `reduce` and `foreach` forms of `sources/parser.y`, evaluated in the generator model on top of bindings and conditionals.

```
reduce SOURCE as PATTERNS (INIT; UPDATE)
foreach SOURCE as PATTERNS (INIT; UPDATE)
foreach SOURCE as PATTERNS (INIT; UPDATE; EXTRACT)
```

`SOURCE` is an `Expr` production, not a full `Query`.

## Trigger

Evaluation of a `reduce` or `foreach` node against one input value.

## Sequence

1. Evaluate `INIT` against the input. Each output starts an independent fold, in order.
2. For each fold, evaluate `SOURCE` against the original input and take its items one at a time.
3. For each item, bind `PATTERNS`, then evaluate `UPDATE` with the current state as `.`.
4. `reduce`: the state becomes each `UPDATE` output in turn, so the last one is kept. The state is `null` when `UPDATE` produces nothing. After the source is exhausted, emit the state once.
5. `foreach`: for every `UPDATE` output, set the state to that output and emit every output of `EXTRACT`, with that output as `.` and the item variables still bound. An omitted `EXTRACT` is `.`.
6. A source with no items makes `reduce` emit the init value and `foreach` emit nothing.

## Rules

- Iterating the source uses no recursion per item, so source length never grows the stack.
- Pattern variables are visible in `UPDATE` and `EXTRACT` only. `INIT` and `SOURCE` cannot see them.
- The loop variable is any pattern the binding facility accepts, including array and object destructuring and `?//` alternatives. Folds use the shared pattern matcher and do not implement their own.
- Outputs emitted before a runtime error stay on stdout, and the process exits `5`.
- A fold result can be bound by a following `as`.

## Reads

- The input value and the lexical variable scope.

## Writes

- None.

## Programmatic Acceptance

=== AC folds-corpus ===
Intent: reduce and foreach fold their sources in order and bind destructuring patterns.

import json
import subprocess
import sys


def run(program, text):
    result = subprocess.run(
        ["./jq", "-c", program], input=text, capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


result = run("reduce .[] as $x (0; . + $x)", json.dumps([1, 2, 3]) + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == 6, result.stdout

result = run("[foreach .[] as $x (0; . + $x)]", json.dumps([1, 2, 3]) + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == [1, 3, 6], result.stdout

result = run("[foreach .[] as [$a, $b] (0; . + $a)]", json.dumps([[1, 2], [3, 4]]) + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == [1, 4], result.stdout

result = run("reduce .[] as {a: $v} (0; . + $v)", json.dumps([{"a": 1}, {"a": 2}]) + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == 3, result.stdout
=== END AC folds-corpus ===

=== AC folds-state ===
Intent: Each init output folds separately, the last update output is the state, and foreach emits for every update output.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=60,
    )
    print(program, result.returncode, result.stdout[:2000])
    print(result.stderr[:2000], file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


cases = [
    ("reduce .[] as $x (0, 10; . + $x)", [1, 2], [3, 13]),
    ("reduce .[] as $x (0; . + $x, . + $x * 10)", [1, 2], [30]),
    ("reduce empty as $x (7; . + 1)", None, [7]),
    ("reduce .[] as $x (0; empty)", [1], [None]),
    ("[foreach .[] as $x (0; . + $x, . + 100)]", [1, 2], [[1, 100, 102, 200]]),
    ("[foreach empty as $x (0; . + 1)]", None, [[]]),
]
for program, value, expected in cases:
    code, values = run(program, value)
    assert code == 0, (program, code)
    assert values == expected, (program, values)

code, values = run("foreach .[] as $x (0; . + $x)", [1, "a"])
assert code == 5, code
assert values == [1], values
=== END AC folds-state ===

=== AC folds-long-source ===
Intent: A long source is folded to completion, showing that fold length does not grow the stack.

import json
import subprocess
import sys

items = list(range(100000))


def run(program):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(items),
        capture_output=True,
        text=True,
        timeout=60,
    )
    print(program, result.returncode, result.stdout[:2000])
    print(result.stderr[:2000], file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return json.loads(result.stdout)


assert run("reduce .[] as $x (0; . + $x)") == sum(items)
assert run("reduce (foreach .[] as $x (0; . + 1)) as $n (0; $n)") == len(items)
=== END AC folds-long-source ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking and partial output.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
