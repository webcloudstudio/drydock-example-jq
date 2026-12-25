# FEATURE: Functions

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | User-defined functions, closures, recursion and the embedded jq-source prelude. |
| Depends On  | FEATURE-Variables.md, FEATURE-Conditionals.md |
| Provides    | jq-prelude |
| Phase       | 1 |

## Purpose

Define and call functions as the manual entries "Defining Functions" and "Scoping" describe, using the `FuncDef` productions of `sources/parser.y`.

## Behavior

### Definitions and calls

- `def name: body;` and `def name(p1; p2; ...): body;` can appear wherever the grammar allows, including inside another body and after `,` or `|`.
- A function is identified by name and arity. `f/0` and `f/1` coexist.
- Scope is lexical. A body sees the variables and functions visible at its definition, plus itself. A later redefinition does not change earlier references.
- A user definition shadows a builtin of the same name and arity.
- A call runs the body with the call site's input and yields every output of the body, lazily.

### Parameters

- A plain parameter `p` is a closure over the caller's scope. It is evaluated on each use, against the input at the point of use.
- A `$p` parameter evaluates its argument against the function's input and runs the body once per output, with `$p` bound. With several `$` parameters, the leftmost is the outermost loop. `p` also stays callable as a filter.
- A closure can be passed on to further calls, including recursive ones, and keeps its original scope.

### Recursion and modes

- Direct recursion works, as does recursion from nested definitions. A linear recursion several thousand calls deep completes.
- Calls and parameters work in value mode and in path mode, so a function can appear on the left of an assignment once paths exist.

### Prelude

- The package embeds jq-source definitions of builtins, taken from `sources/builtin.jq`. Nothing under `sources/` is read at run time.
- The first definitions are `map(f)` and `select(f)`. Later stories add their jq-defined builtins to the same prelude.
- Only definitions the program references, directly or through other prelude definitions, are parsed or compiled.
- Prelude names are registered in the builtin registry, so static checks accept them. A prelude body cannot see user definitions.

## Programmatic Acceptance

=== AC functions-conformance ===
Intent: The corpus function cases for arity, redefinition, closures, value parameters, recursion and backtracking pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^def (f|fac|a|id)\b|^def x\(|\$x \| def f: \(100,200\)"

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC functions-conformance ===

=== AC functions-parameters-prelude ===
Intent: Value parameters loop leftmost outermost and stay callable, map and select work and can be shadowed, and deep recursion completes.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value) + "\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    print(result.stdout)
    print(result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


left = [1, 2]
right = [3, 4]
code, values = run("def f($a; $b): [$a, $b]; f(1,2; 3,4)", None)
assert code == 0, code
assert values == [[a, b] for a in left for b in right], values

code, values = run("def f($p): [p, $p]; f(1,2)", None)
assert code == 0, code
assert values == [left + [p] for p in left], values

items = [1, 5, 3, 0, 7]
code, values = run("map(select(. >= 2))", items)
assert code == 0, code
assert values == [[x for x in items if x >= 2]], values

start = 1
code, values = run("def map(f): f; map(. + 1)", start)
assert code == 0, code
assert values == [start + 1], values

depth = 5000
code, values = run("def d: if . < 5000 then . + 1 | d else . end; d", 0)
assert code == 0, code
assert values == [depth], values
=== END AC functions-parameters-prelude ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library, and read no file under `sources/` at run time.
- No Python traceback reaches the user.
