---
drydock_blueprint_id: 382047ab-15f1-4d68-8b03-f0f9c10fd24b
drydock_core_id: 382047ab-15f1-4d68-8b03-f0f9c10fd24b
---
# FEATURE: Object Construction

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Construct objects with cartesian products over keys and values. |
| Depends On  | ARCHITECTURE.md, FEATURE-Access.md |
| Provides    | jqi.ops.objects |
| Phase       | 1 |

## Purpose

Compile the `Object` node in `jqi.ops.objects`.

## Behavior

- Supported keys: identifier, keyword, string, parenthesized query, variable, and the shorthands of each.
- A shorthand with no value indexes the input by the produced key, using `jqi.ops.access`. The key is evaluated only once.
- `{$x}` uses the variable's name as key. `{$x: v}` uses the variable's value as key. Variables resolve through the compiler scope. Until bindings exist, an unbound variable is a compile error.
- Every key and value filter receives the same input as the object expression.
- Multiple outputs give the cartesian product, one object per combination. The leftmost pair varies slowest. Within a pair, the key varies slower than the value.
- If any key or value yields nothing, no object is produced.
- A later duplicate key wins and keeps the position of its first appearance.
- A non-string key raises a runtime error. Rejecting a constant non-string key at compile time belongs to LANG-003.
- Keys keep insertion order on output.

## Programmatic Acceptance

=== AC objects-corpus-slice ===
Intent: The corpus object construction cases that need only this and earlier stories pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\{\}$|^\[\{\}\]$|^\{a: 1\}$|^\{a,b,\(\.d\):\.a,e:\.b\}$|^\{x: \(1,2\)\},\{x:3\} \| \.x$|^\{if:0,and:1,or:2,"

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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC objects-corpus-slice ===

=== AC objects-product-and-keys ===
Intent: Multi-output keys and values give the ordered product, duplicates and shorthands behave as specified, and non-string keys raise.
Requires: executable=python3; scope=test

import itertools
import json
import subprocess

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]

keys, firsts, seconds = ["a", "b"], ["p", "q"], ["x", "y"]
data = {"k": keys, "f": firsts, "s": seconds}
expected = [{k: f, "c": s} for k, f, s in itertools.product(keys, firsts, seconds)]
assert run("{(.k[]): .f[], c: .s[]}", data) == (0, expected)

code, out = run("{a: .x, b: .x, a: .y}", {"x": "p", "y": "q"})
assert code == 0 and out == [{"a": "q", "b": "p"}]
assert list(out[0]) == ["a", "b"]

source = {"a": "p", "b c": "q"}
assert run('{a, "b c"}', source) == (0, [source])

inner = "v"
assert run("{out: .a | .b}", {"a": {"b": inner}}) == (0, [{"out": inner}])
assert run("{a: empty}", None) == (0, [])

assert run("{(.k): 1}", {"k": 1}) == (5, [])
assert run("{$nope}", None) == (3, [])
=== END AC objects-product-and-keys ===

## User Acceptance

- None.

## Guardrails

- Preserve generator order and multiplicity.
- Never mutate an input object.
- Do not modify any file under `sources/`.
