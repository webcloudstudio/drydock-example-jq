---
drydock_blueprint_id: 9da0d154-9228-4597-9d7f-6c5826b30274
drydock_core_id: 9da0d154-9228-4597-9d7f-6c5826b30274
---
# FEATURE: Bindings

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Lexical variable binding, destructuring patterns and the ?// destructuring alternative. |
| Depends On  | FEATURE-EvalCore.md, FEATURE-Construction.md, FEATURE-Operators.md |
| Provides    | jq pattern binding |
| Phase       | 1 |

## Purpose

Bind values and their parts to lexical variables.

## Behavior

### Binding

- `E as P | body` runs `body` once for each output of `E`, with the original input of the whole expression.
- Bindings are immutable and lexically scoped. An inner binding of the same name shadows the outer one only inside its own body.
- `$name` yields the bound value.

### Patterns

| Pattern | Binds |
|---|---|
| `$a` | the whole value |
| `[P, ...]` | element `i` of the value to the `i`th pattern; a missing element binds `null` |
| `{name: P}`, `{keyword: P}`, `{"s": P}` | member `name` |
| `{$a}` | member `a` to `$a` |
| `{$a: P}` | member `a` to `$a`, and the same member to `P` |
| `{(Q): P}` | the member named by each output of `Q` |

- Lookups use the ordinary index rules, so `null` yields `null` and a wrong type raises `JqError`.
- A computed key or interpolated key is evaluated with the value being destructured as its input. Several outputs give one binding set each, in order.

### Destructuring alternative

`E as P1 ?// P2 ?// ... | body`:

- Every variable named in any alternative is visible in `body` and starts as `null`.
- Alternatives are tried left to right, separately for each output of `E`.
- A `JqError` from matching, or raised while `body` produces outputs, moves to the next alternative.
- Outputs already produced are kept.
- An error from the last alternative propagates.
- `Break` and `Halt` are never treated as a failed alternative.
- Only errors raised by the match or the body are retried. An error raised by the consumer of an output must propagate; where the generator structure cannot tell them apart, tag errors at the boundary where outputs leave the binding.

### Shared matcher

One pattern matcher serves `as`, `reduce` and `foreach`. It takes a pattern and a value and yields environments.

### Path mode

`E` is evaluated by value. `body` keeps path tracking.

## Programmatic Acceptance

=== AC bindings-patterns ===
Intent: Variables keep the original input for the body, patterns bind by position and key, and shadowing is lexical.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.splitlines()]


doc = {"foo": 10, "bar": 200}
assert run(".bar as $x | .foo | . + $x", doc) == [doc["foo"] + doc["bar"]]
assert run(". as $i | [(. * 2 | . as $i | $i), $i]", 5) == [[10, 5]]
assert run(". as [$a, $b] | [$b, $a]", [1]) == [[None, 1]]

nested = {"a": 1, "b": [2, {"d": 3}]}
assert run(". as {$a, $b: [$c, {$d}]} | [$a, $b, $c, $d]", nested) == [
    [nested["a"], nested["b"], 2, 3]
]
assert run('. as {("a" + "b"): $v} | $v', {"ab": 7}) == [7]
assert run(".[] as $x | $x, .[0]", [4, 5]) == [4, 4, 5, 4]
assert run('1 as $x | "k" as $y | {$x, $y: 2}', None) == [{"x": 1, "k": 2}]
=== END AC bindings-patterns ===

=== AC bindings-alternatives ===
Intent: A failing body moves to the next alternative while keeping earlier output, and the last alternative's error propagates.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


code, out = run(". as [$a] ?// [$b] | $b, $a.x, 1", [3])
assert code == 0
assert out == [None, 3, None, 1]

code, out = run(". as {$a} ?// [$b] | [$a, $b]", [3])
assert code == 0
assert out == [[None, 3]]

code, out = run(". as [$a] ?// [$b] | .x", [3])
assert code == 5
assert out == []
=== END AC bindings-alternatives ===

=== AC bindings-path-mode ===
Intent: In path mode the bound source is read by value and the body still reports paths.

import json
import sys

sys.path.insert(0, ".")
from jqi.interp import compile_program
from jqi.jsonio import dumps, parse_stream

doc = next(iter(parse_stream(json.dumps({"k": "b", "b": 2}))))
observed = [json.loads(dumps(path)) for path, _ in compile_program(".k as $k | .[$k]").paths(doc)]
print(observed)
assert observed == [["b"]]
=== END AC bindings-path-mode ===

=== AC bindings-conformance-slice ===
Intent: Corpus binding and destructuring cases that need no later feature pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r'\?//|^1 as \$(x|foreach) |^123 as |^\[1,2,3\]\[\] as |^42 as |^1 \+ 2 as |^"x" as |^\[1, \{c:3, d:4\}\] as '
    r'|^\. as \{(as:|\$a)|^\.\[\] as \[\$a, \$b\] \||^\. as \$i \||^\. as \[\$i\] \||^\[-1 as '
)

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
=== END AC bindings-conformance-slice ===

## User Acceptance

- None.

## Guardrails

- Bindings are never mutated after a body starts.
- Output already produced by a failed alternative is never retracted.
- Do not modify any file under `sources/`.
