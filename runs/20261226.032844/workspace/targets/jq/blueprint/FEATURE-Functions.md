---
drydock_blueprint_id: ff8750b5-742c-4c19-a780-4fb71c20b388
drydock_core_id: ff8750b5-742c-4c19-a780-4fb71c20b388
---
# FEATURE: Functions

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | User-defined functions, closures, value parameters, recursion and the jq-source prelude. |
| Depends On  | FEATURE-Bindings.md, FEATURE-Conditionals.md |
| Provides    | jqlang.functions, jqlang.prelude |
| Phase       | 1 |

## Purpose

Support `def` with lexical resolution, and carry builtins written in jq inside the product.

## Behavior

### Definitions

- `def name: body;` and `def name(p1; p2; ...): body;` follow `sources/parser.y`, and may appear wherever the grammar accepts a `FuncDef`, including inside other definitions and subexpressions.
- A function is identified by name and arity. `f` and `f(a)` are different functions.
- A call resolves lexically to the nearest preceding definition of that name and arity.
- A body can refer to earlier definitions, itself and its parameters, never to later definitions.
- A redefinition affects only later references. Earlier closures keep the definition they resolved.
- Each call evaluates `body` against the caller's current input, and yields every output of `body`.

### Parameters

- A filter parameter `p` is a closure: the argument expression together with the caller's lexical environment. Each use of `p` runs it against the input at the point of use.
- A value parameter `$p` behaves as `def f(p): p as $p | body`. The function body runs once for each output of the argument, and `p` stays callable as a filter.
- With several value parameters, the first is the outermost loop.
- Parameter names shadow outer functions of the same name with arity zero.

### Recursion

Functions may recurse and nest. Each invocation has its own environment, so backtracking into an earlier invocation sees its own bindings. Deep recursion follows the evaluation model in ARCHITECTURE.md. The limits are settled by the robustness story.

### Prelude

- The package `jqlang/` carries jq source for builtins defined in jq.
- The prelude is parsed with the product parser and is visible to every program.
- User definitions shadow prelude definitions of the same name and arity. Prelude bodies are not affected by user definitions.
- This story seeds it with `def map(f): [.[] | f];`. Later builtin stories add definitions taken from `sources/builtin.jq`.
- `sources/builtin.jq` is never read at run time.

## Programmatic Acceptance

=== AC functions-corpus ===
Intent: Function definitions resolve by name and arity and support closures, value parameters, redefinition, backtracking, recursion and map.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import subprocess
import sys

# Names the programs for the plan-time listing probe; the assertions below exercise them directly.
SELECT = r'^def (?:f|a|id|fac)\b|^def x\(a;b\)|^\[\[20,10\]|^map\(\. == 1\)$'


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


cases = [
    ("def f: 1; def f(a): 2; [f, f(0)]", None, [[1, 2]]),
    ("def f: 1; def g: f; def f: 2; g", None, [1]),
    ("def f(g): 10 | g; 1 | f(. + 1)", None, [11]),
    ("def f($x): [x, $x]; [f(1, 2)]", None, [[[1, 2, 1], [1, 2, 2]]]),
    ("def f($a; $b): [$a, $b]; [f(1, 2; 3, 4)]", None, [[[1, 3], [1, 4], [2, 3], [2, 4]]]),
    ("def f: (1, 2); [f, f]", None, [[1, 2, 1, 2]]),
    ("def fac: if . <= 1 then 1 else . * (. - 1 | fac) end; 5 | fac", None, [120]),
    ("def f: def g: 3; g; f", None, [3]),
    ("def g: 9; def f(g): g; f(1)", None, [1]),
    ("def x(a; b): a + b; x(1; 2)", None, [3]),
    ("map(. + 1)", [1, 2], [[2, 3]]),
]
for program, value, expected in cases:
    code, values = run(program, value)
    assert code == 0, (program, code)
    assert values == expected, (program, values)
=== END AC functions-corpus ===

=== AC functions-prelude ===
Intent: The prelude map works from an unrelated directory, and a user definition of map shadows it.

import json
import os
import subprocess
import tempfile

product = os.path.abspath("jq")
items = [1, 2]
marker = 7

with tempfile.TemporaryDirectory() as elsewhere:
    result = subprocess.run(
        [product, "-c", "map(. + 1)"],
        input=json.dumps(items),
        capture_output=True,
        text=True,
        cwd=elsewhere,
    )
    print(result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    assert json.loads(result.stdout) == [item + 1 for item in items]

    result = subprocess.run(
        [product, "-c", f"def map(f): {marker}; map(.)"],
        input=json.dumps(items),
        capture_output=True,
        text=True,
        cwd=elsewhere,
    )
    print(result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    assert json.loads(result.stdout) == marker
=== END AC functions-prelude ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity and backtracking across function calls and returns.
- The product never reads any file under `sources/` at run time.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
