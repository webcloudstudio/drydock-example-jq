---
drydock_blueprint_id: 125b5fa2-41ab-4ca5-921e-782f141680d4
drydock_core_id: 125b5fa2-41ab-4ca5-921e-782f141680d4
---
# FEATURE: Bindings

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Bind the outputs of an expression to variables, destructuring arrays and objects through patterns. |
| Depends On  | FEATURE-Interpolation.md |
| Provides    | jq-bindings |
| Phase       | 1 |

## Purpose

Evaluate `exp as pattern | body` with lexical scope. The patterns defined here are also the ones that `reduce`, `foreach` and `?//` use in later stories.

## Behavior

### Binding

- `exp` is evaluated against the current input.
- For each output of `exp`, in order, the pattern is matched and `body` runs.
- `body` receives the original input of the whole expression, not the bound value.
- If `exp` produces no output, the expression produces no output.
- A binding is visible in `body` only, including nested scopes. An inner binding of the same name hides the outer one inside its own scope and leaves the outer one unchanged.
- `$name` produces the bound value. It works wherever an expression does, including `{$name}`, `{$name: value}`, indexes and interpolation.
- Words that are keywords, such as `$label`, `$foreach` and `$and`, are valid variable names.

### Patterns

| Pattern | Meaning |
|---|---|
| `$a` | bind the value |
| `[p0, p1, ...]` | match `p0` against `.[0]`, `p1` against `.[1]`, and so on |
| `{key: p}` | match `p` against the value at `key`, where `key` is an identifier or keyword |
| `{"key": p}` | the same with a string key, which may be interpolated |
| `{(exp): p}` | the key is computed by `exp`, evaluated with the value being matched as its input |
| `{$a}` | bind `$a` to the value at key `a` |
| `{$a: p}` | bind `$a` to the value at key `a` and also match `p` against that value |

- Patterns nest to any depth.
- A pattern element indexes the value under the same rules as `.[key]`. A missing element or key, and any element of `null`, binds `null`.
- Indexing a value of the wrong type, such as an array pattern over an object, raises the ordinary index error. The program exits `5` and `try` can catch it.
- A computed key with several outputs matches once per output, in order.

## Interfaces

- Pattern matching is one reusable compiler component. It takes a pattern node and a value and yields one set of bindings per match, so that folds and `?//` can call it.
- `$ENV` is not defined here. The introspection story supplies it.

## Programmatic Acceptance

=== AC bindings-corpus ===
Intent: The corpus cases for variable binding and destructuring pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^1\x20as\x20\$|^\[1,2,3\]\[\]\x20as\x20\$x|^42\x20as\x20\$x|^1\x20\+\x202\x20as|^\[1,\x20\{c:3|^\.\x20as\x20\{as:\x20\$kw|^\.\[\]\x20as\x20\[\$a,\x20\$b\]|^\.\x20as\x20\{\$a,\x20\$?b:|^\.\x20as\x20\[\$i\]|^\.\x20as\x20\$i\x20\||^"x"\x20as\x20\$x|^\[-1\x20as\x20\$x|^123\x20as\x20\$label'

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
=== END AC bindings-corpus ===

=== AC bindings-scope-and-input ===
Intent: The body runs once per bound value against the original input, and an inner binding hides the outer one only inside its own scope.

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


doc = {"a": 1, "b": 2, "c": 3}
code, out = run("(.a, .b) as $x | [$x, .c]", doc)
assert code == 0
assert out == [[doc["a"], doc["c"]], [doc["b"], doc["c"]]]

code, out = run("1 as $x | (2 as $x | $x), $x", None)
assert code == 0
assert out == [2, 1]
=== END AC bindings-scope-and-input ===

=== AC bindings-patterns ===
Intent: Nested, string-keyed, computed-key and `{$a: pattern}` forms bind the matching parts, missing parts bind null, and a type mismatch is a runtime error.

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


doc = {"a": [1, 2], "k k": 3, "de": 4}
code, out = run('. as {$a: [$b], "k k": $c, ("d" + "e"): $d} | [$a, $b, $c, $d]', doc)
assert code == 0
assert out == [[doc["a"], doc["a"][0], doc["k k"], doc["de"]]]

short = [1]
code, out = run(". as [$a, $b, {c: $c}] | [$a, $b, $c]", short)
assert code == 0
assert out == [[short[0], None, None]]

code, out = run(". as [$a] | $a", {"a": 1})
assert code == 5
assert out == []

code, out = run(". as {a: $a} | $a", 5)
assert code == 5
assert out == []
=== END AC bindings-patterns ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and multiplicity across bound values.
- Variables are immutable and lexically scoped.
- Do not modify any file under `sources/`.
