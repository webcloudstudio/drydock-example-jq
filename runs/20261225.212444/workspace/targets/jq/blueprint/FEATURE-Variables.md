# FEATURE: Variables and Destructuring

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Bind variables lexically and destructure arrays and objects with source as pattern. |

## Purpose

Implement `source as pattern | body`. The story provides `variable-bindings`, using the constructors, indexing and operators already available. Alternative patterns (`?//`) belong to the pattern alternatives story.

## Behavior

### Binding

- `source` is evaluated against the input. For each output, the pattern is matched and `body` runs with the original input.
- Bindings are lexically scoped over `body` only. An inner binding of the same name shadows the outer one without changing it.
- A binding captured by a later closure keeps the value it had when bound; store environments immutably or per activation so backtracking cannot overwrite them.
- Any identifier, including a keyword such as `$if`, `$and` or `$label`, can name a variable.
- `$x` works in expressions, `-$x`, array and object construction, and as an index.
- In object construction, `{$x}` yields key `x` with the variable's value, and `{$x: v}` uses the variable's value as the key.

### Patterns

| Pattern | Meaning |
|---|---|
| `$name` | Bind the whole value. |
| `[p1, p2, ...]` | Match element `i` of the value against pattern `i`. |
| `{name: p}`, `{keyword: p}`, `{"string": p}` | Match the member with that key against `p`. |
| `{$name}` | Bind `$name` to member `name`. |
| `{$name: p}` | Bind `$name` to member `name`, and also match that member against `p`. |
| `{(expr): p}` | Evaluate `expr` with the value being destructured as input; each output is used as a key. |

- A missing element or member binds `null`. A `null` value binds `null` to every name under it.
- A type mismatch raises a runtime error: an array pattern on an object, string, number or boolean, and an object pattern on an array, string, number or boolean. The messages are those of indexing.
- Patterns nest to any depth and are matched left to right.
- A string key with interpolation is evaluated as an expression key.

## Programmatic Acceptance

=== AC variables-corpus ===
Intent: The binding and destructuring corpus cases owned by this story pass, including keyword names and every object key form.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(1 as \$|\. as \{(as|\$a)|\.\[\] as \[\$a, \$b\]|\[1,2,3\]\[\] as|42 as|1 \+ 2 as|"x" as|\[1, \{c:3|\. as (\$i \||\[\$i\])|\[-1 as|123 as)'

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
=== END AC variables-corpus ===

=== AC variables-scope-and-patterns ===
Intent: The body runs once per source output with the original input, shadowing is lexical, and missing elements bind null.

import json
import os
import subprocess


def run(program, value):
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


xs = [1, 2, 3]
k = 10
assert run("[.xs[] as $x | .k + $x]", {"xs": xs, "k": k}) == [[k + x for x in xs]]

assert run("[1 as $x | (2 as $x | $x), $x]", None) == [[2, 1]]

short = [1, 2]
assert run(".p as [$a, $b, $c] | [$a, $b, $c]", {"p": short}) == [short + [None]]

inner = [5]
assert run(". as {$a: [$b]} | [$a, $b]", {"a": inner}) == [[inner, inner[0]]]

value = 7
assert run(". as {(.name): $v} | $v", {"name": "k", "k": value}) == [value]

assert run(". as [$a, {$b}] | [$a, $b]", None) == [[None, None]]
=== END AC variables-scope-and-patterns ===

=== AC variables-errors ===
Intent: A pattern type mismatch is a runtime error, and a reference outside the binding's scope is a compile error.

import json
import os
import subprocess

cases = (
    (". as [$a] | $a", {"a": 1}, 5),
    (". as {$a} | $a", [1], 5),
    ("(1 as $x | $x), $x", None, 3),
)
for program, value, status in cases:
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
    )
    print(program, result.stdout, result.stderr)
    assert result.returncode == status, (program, result.returncode)
    assert result.stdout == ""
=== END AC variables-errors ===

## User Acceptance

- None.

## Guardrails

- Variable bindings are immutable and lexically scoped.
- Preserve generator ordering and multiplicity of the source.
- Do not modify any file under `sources/`.
