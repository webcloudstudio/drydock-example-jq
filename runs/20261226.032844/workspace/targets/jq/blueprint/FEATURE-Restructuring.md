---
drydock_blueprint_id: 23b61b93-f037-4560-ad93-96f1a09c47c6
drydock_core_id: 23b61b93-f037-4560-ad93-96f1a09c47c6
---
# FEATURE: Array Restructuring

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | The flatten, transpose, reverse and combinations builtins. |

## Purpose

Provide `jqlang.restructuring`: the array restructuring builtins, with the semantics of their definitions in `sources/builtin.jq`.

## Behavior

- `flatten` and `flatten($depth)`
  - Iterate the input with `.[]`, replacing nested arrays by their elements. Objects and scalars are kept as elements.
  - `flatten` has no depth limit. `flatten($depth)` stops descending when the remaining depth equals 0.
  - A negative depth raises `flatten depth must not be negative`.
  - A multi-output depth argument produces one result per depth, in order.
  - Nesting of 10000 levels or more completes without stack failure. Use an explicit stack or an equivalent non-recursive traversal.
- `transpose`
  - Follows `[range(0; map(length)|max // 0) as $i | [.[][$i]]]`.
  - Short rows are padded with `null`. An empty input yields `[]`.
- `reverse`
  - Follows `[.[length - 1 - range(0;length)]]`.
- `combinations`
  - For an input of length 0, emits `[]`.
  - Otherwise emits every combination taking one element from each inner array, with the last position varying fastest.
  - An empty inner array yields no output.
- `combinations(n)`
  - Forms `n` repetitions of the input and applies `combinations`.

## Programmatic Acceptance

=== AC restructuring-flatten-transpose ===
Intent: flatten honours its depth argument, including multi-output depths and the negative depth error, and transpose pads short rows and maps empty input to an empty array.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value) + "\n", capture_output=True, text=True
    )
    print(result.stdout[:2000])
    print(result.stderr[:2000], file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


nested = [1, [2, [3]]]
assert run("flatten", nested) == [[1, 2, 3]]
assert run("flatten(1)", nested) == [[1, 2, [3]]]
assert run("[flatten(0, 1)]", [1, [2]]) == [[[1, [2]], [1, 2]]]

negative = subprocess.run(["./jq", "-c", "flatten(-1)"], input="[1]\n", capture_output=True, text=True)
print(negative.stderr[:2000], file=sys.stderr)
assert negative.returncode == 5, negative.returncode
assert "flatten depth must not be negative" in negative.stderr, negative.stderr

assert run("transpose", [[1, 2], [3]]) == [[[1, 3], [2, None]]]
assert run("transpose", []) == [[]]
=== END AC restructuring-flatten-transpose ===

=== AC restructuring-reverse-combinations ===
Intent: reverse and combinations reproduce the manual examples in order.
Intent: A 10000-level nested array flattens to an empty array without a stack failure.

import itertools
import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout[:2000])
    print(result.stderr[:2000], file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


values = [1, 2, 3, 4]
assert run("reverse", values) == [values[::-1]]

rows = [[1, 2], [3, 4]]
assert run("combinations", rows) == [list(item) for item in itertools.product(*rows)]

pool = [0, 1]
assert run("combinations(2)", pool) == [list(item) for item in itertools.product(pool, repeat=2)]

assert run("reduce range(10000) as $_ ([]; [.]) | flatten", None) == [[]]
=== END AC restructuring-reverse-combinations ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and multiplicity.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
