---
drydock_blueprint_id: d4752572-88c9-4032-9bc3-79561d0c30ed
drydock_core_id: d4752572-88c9-4032-9bc3-79561d0c30ed
---
# FEATURE: Functions

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Define and call jq functions with lexical closures, and load a package-owned prelude written in jq. |
| Depends On  | FEATURE-Bindings.md, FEATURE-Conditionals.md, FEATURE-ErrorHandling.md |
| Provides    | jqi.prelude |
| Phase       | 1 |

## Purpose

Support `def` in every position the grammar allows, and give later stories a place to define builtins in jq.

## Behavior

### Definition and resolution

- `def name: body;` and `def name(p1; p2; ...): body;` define a function for the expression that follows.
- A function is identified by name and arity together.
- Resolution is lexical. A call refers to the nearest earlier definition that is visible where the call is written.
- A redefinition affects only later references. A function that already refers to the earlier definition keeps it.
- A function can call itself. Definitions can be nested inside bodies, parentheses and arguments.
- A user definition hides a prelude or native builtin of the same name and arity. Other arities are unaffected.
- A function body sees the variables, parameters and functions visible at its definition, not those at its call site.

### Parameters

- A filter parameter is a closure. It is evaluated at each use against the input current at that use, with the bindings of the call site. It may yield any number of values.
- A `$name` parameter is shorthand for a filter parameter `name` followed by `name as $name | body`. Both `$name` and `name` are usable in the body.
- With several `$name` parameters, the first parameter is the outer loop.

### Recursion

Recursion returns its outputs lazily and in order. Recursion a few thousand calls deep or less must not surface Python's `RecursionError`; the limits at the corpus boundaries belong to the depth-limit story.

### Prelude

- The package owns a jq-language prelude file, loaded by `jqi.prelude`. Its definitions follow the semantics of `sources/builtin.jq`.
- The package never reads anything under `sources/` at run time.
- This story defines `map(f)` as `[.[] | f]` and `select(f)` as `if f then . else empty end`.
- Only the prelude definitions a program reaches, directly or through other prelude definitions, are compiled. This keeps process startup short.

## Interfaces

- `jqi.prelude` makes prelude definitions resolvable by name and arity, alongside native builtins registered through `jqi.builtins.register`.
- Later stories add builtins by adding definitions to the prelude file.
- Prelude definitions resolve their own references against the prelude and native builtins only, so a user definition never changes what a prelude function does.

## Programmatic Acceptance

=== AC functions-corpus ===
Intent: The corpus cases for user-defined functions, closures, arity, redefinition and recursion pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^def f: \. \+ 1;|^def f: \(1000,2000\)|^def f\(a;b;c;d;e;f\)|^def f\(a;b;c;d;e;f;g|^def a: 0;|^def fac:|^def f\(x\): x \| x;|^def f: \.\+1; def g|^def id\(x\)|^def f: 1; def g: f|^def x\(a;b\)|^\[\[20,10\]|^map\(\. == 1\)$|^map\(try \.a\[\]'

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
=== END AC functions-corpus ===

=== AC functions-parameters ===
Intent: Filter parameters are closures over the call site, and `$` parameters bind each value with the first parameter as the outer loop.

import itertools
import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


code, out = run("def f(g): 5 | g; 10 as $n | f(. + $n)", 1)
assert code == 0
assert out == [5 + 10]

first = [1, 2]
second = [3, 4]
code, out = run("def f($a; $b): [$a, $b]; f(1, 2; 3, 4)", None)
assert code == 0
assert out == [list(pair) for pair in itertools.product(first, second)]

code, out = run("def g($v): [$v, v]; g(.)", 9)
assert code == 0
assert out == [[9, 9]]
=== END AC functions-parameters ===

=== AC functions-resolution ===
Intent: Redefinition affects only later references, arities are distinct, a user definition hides a builtin, and a generator can recurse.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


code, out = run("def f: 1; def g: f; def f: 2; [g, f]", None)
assert code == 0
assert out == [[1, 2]]

items = [1]
code, out = run("def map: 9; [map, map(.)]", items)
assert code == 0
assert out == [[9, items]]

start = 200
code, out = run("def down: if . > 0 then ., (. - 1 | down) else . end; [down]", start)
assert code == 0
assert out == [list(range(start, -1, -1))]
=== END AC functions-resolution ===

=== AC functions-prelude ===
Intent: `map` and `select` work in a copy of the application that has no `sources` directory, so the prelude is owned by the package.

import json
import os
import shutil
import subprocess
import sys
import tempfile

items = [1, 2, 3, 4]
with tempfile.TemporaryDirectory() as scratch:
    app = os.path.join(scratch, "app")
    shutil.copytree(
        ".",
        app,
        symlinks=True,
        ignore=shutil.ignore_patterns("sources", ".venv", ".git", "__pycache__", ".pytest_cache"),
    )
    result = subprocess.run(
        [os.path.join(app, "jq"), "-c", "map(. * 2), map(select(. > 2)), [.[] | select(empty)]"],
        input=json.dumps(items),
        capture_output=True,
        text=True,
        cwd=app,
        timeout=30,
    )
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
out = [json.loads(line) for line in result.stdout.split("\n") if line]
assert out == [[n * 2 for n in items], [n for n in items if n > 2], []]
=== END AC functions-prelude ===

## User Acceptance

- None.

## Guardrails

- Never read `sources/` from the delivered package.
- Do not use a third-party jq implementation or a system `jq` executable.
- Preserve generator ordering and backtracking through function calls.
