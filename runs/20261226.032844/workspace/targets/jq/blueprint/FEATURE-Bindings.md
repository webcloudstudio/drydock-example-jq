---
drydock_blueprint_id: 7e55d38d-f3d5-4b67-96aa-bc0788c014b2
drydock_core_id: 7e55d38d-f3d5-4b67-96aa-bc0788c014b2
---
# FEATURE: Bindings

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Variable binding with `as`, array and object destructuring patterns, lexical scope and `$__loc__`. |
| Depends On  | FEATURE-Arithmetic.md |
| Provides    | jqlang.bindings |
| Phase       | 1 |

## Purpose

Name values produced by a filter and take arrays and objects apart, without changing the current input.

## Behavior

### Binding

- `expr as pattern | body` runs `body` once for each output of `expr`, in order.
- `body` receives the original input of the whole expression, not the output of `expr`.
- `body` extends as far to the right as `sources/parser.y` allows. Parentheses end the scope.
- When `expr` produces nothing, the expression produces nothing.
- `$name` yields the bound value and ignores its input. It works as an object key, value and shorthand: `{$x}` is `{"x": $x}`, and `{$x: 4}` uses the value of `$x` as the key.
- Keywords are valid variable names, for example `$label`, `$and` and `$foreach`.

### Patterns

| Pattern | Meaning |
|---|---|
| `$a` | Bind the whole value. |
| `[p0, p1, ...]` | Match `pN` against element `N`. |
| `{$a}` | Bind `$a` to the value at key `"a"`. |
| `{$a: p}` | Bind `$a` to the value at key `"a"` and also match `p` against it. |
| `{name: p}` | Match `p` at an identifier key, including keywords. |
| `{"str": p}` | Match `p` at a string key. |
| `{(expr): p}` | Match `p` at a computed key. |

- Patterns nest to any depth.
- A missing element or key binds `null`. Destructuring `null` binds every name to `null`.
- Destructuring a value of the wrong type raises the same runtime error as indexing it.
- A computed key is evaluated against the value being destructured, as `sources/parser.y` lowers it. A multi-output key backtracks over each key, running `body` once per combination.

### Scope

Environments are immutable and lexical. A new binding of the same name shadows the old one only within its own body.

### `$__loc__`

`$__loc__` yields `{"file": "<top-level>", "line": N}`, where `N` is the one-based line of the program on which it occurs. It also works as the object shorthand `{$__loc__}`.

## Programmatic Acceptance

=== AC bindings-corpus ===
Intent: The interpreter evaluates the variable and destructuring programs of the story on their declared inputs, including shadowing, keyword names and computed keys.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import subprocess

SELECT = (
    r'^1 as \$(?:x|foreach) |^\[1,2,3\]\[\] as|^42 as \$x|^1 \+ 2 as|^\. as \{as:'
    r'|^\.\[\] as \[\$a, \$b\] \| \[|^\. as \$i \||^\. as \[\$i\] \||^\[1, \{c:3'
    r'|^\. as \{\$a, |^"x" as \$x|^123 as \$label|^\[-1 as \$x|^\{ a, \$__loc__, c \}$'
)

cases = [
    ("1 as $x | $x", None, [1]),
    ("[1,2,3][] as $x | $x", None, [1, 2, 3]),
    ("42 as $x | $x", None, [42]),
    (". as {as: $v} | $v", {"as": 7}, [7]),
    (". as {$a, b: $b} | [$a, $b]", {"a": 1, "b": 2}, [[1, 2]]),
    ('"x" as $x | $x', None, ["x"]),
    ("123 as $label | $label", None, [123]),
    ("$__loc__", None, [{"file": "<top-level>", "line": 1}]),
    ("{ a, $__loc__, c }", {"a": 1, "c": 3}, [{"a": 1, "__loc__": {"file": "<top-level>", "line": 1}, "c": 3}]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC bindings-corpus ===

=== AC bindings-patterns ===
Intent: A multi-output computed key yields one body run per key, and a missing array element binds null.

import json
import subprocess

data = {"a": 1, "b": 2}
result = subprocess.run(
    ["./jq", "-c", '. as {("a", "b"): $v} | $v'],
    input=json.dumps(data),
    capture_output=True,
    text=True,
)
print(result.stdout, result.stderr)
assert result.returncode == 0, result.returncode
values = [json.loads(line) for line in result.stdout.splitlines()]
assert values == list(data.values()), values

items = [1]
result = subprocess.run(
    ["./jq", "-c", ". as [$a, $b] | [$a, $b]"],
    input=json.dumps(items),
    capture_output=True,
    text=True,
)
print(result.stdout, result.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == items + [None]
=== END AC bindings-patterns ===

## User Acceptance

- None.

## Guardrails

- Bindings are never mutated after creation.
- Preserve generator ordering, multiplicity and backtracking.
- Do not modify any file under `sources/`.
