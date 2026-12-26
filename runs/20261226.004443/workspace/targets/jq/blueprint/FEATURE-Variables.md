---
drydock_blueprint_id: f7897387-fcac-4eda-be11-65c2ce49869e
drydock_core_id: f7897387-fcac-4eda-be11-65c2ce49869e
---
# FEATURE: Variables

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Bind values to variables and destructure arrays and objects with `as` patterns. |
| Depends On  | FEATURE-Comparisons.md |
| Provides    | — |
| Phase       | 2 |

## Purpose

Evaluate `E as P | body` with lexically scoped variables and destructuring patterns, following `sources/parser.y` and the manual's "Variable / Symbolic Binding Operator" section.

## Behavior

- `body` runs once for each output of `E`, in order. Its input is the original input of the whole expression, not the value of `E`.
- If `E` produces nothing, the expression produces nothing.
- A binding is visible only inside `body`. An inner binding of the same name shadows the outer one without changing it.
- Variables are read with `$name` wherever a term is allowed, including object construction: `{$x}`, `{$x: 4}`, and `{($x): 5}`.
- Keywords are valid variable names, such as `$label`, `$and`, and `$foreach`.

### Patterns

| Pattern | Binds |
|---|---|
| `$name` | the whole value |
| `[P0, P1, ...]` | each `Pi` to the element at index `i` |
| `{$name}` | `$name` to the value at key `name` |
| `{$name: P}` | `$name` to the value at key `name`, and also matches `P` against that value |
| `{ident: P}`, `{keyword: P}` | `P` to the value at that key |
| `{"str": P}` | `P` to the value at that string key, including interpolated strings once available |
| `{(expr): P}` | `P` to the value at the key produced by `expr` |

- Patterns nest to any depth.
- A missing element or key binds `null`. A `null` value matched by an array or object pattern binds `null` to every variable in it.
- Matching uses the ordinary indexing rules. Matching an array pattern against an object, or an object pattern against an array, number, string, or boolean, raises jq's indexing error. The error is catchable, and uncaught it exits `5`.
- A computed key is evaluated against the value being matched. A computed key that produces several values yields one binding pass per value, in order.
- When the same name appears more than once in a pattern, the last match wins.

## Programmatic Acceptance

=== AC variables-binding-slice ===
Intent: The scalar binding corpus cases pass, covering scope, shadowing, object construction and keyword names.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(1 as \$x|42 as \$x|1 \+ 2 as \$x|"x" as \$x|123 as \$label)'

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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC variables-binding-slice ===

=== AC variables-destructuring-slice ===
Intent: The array, object, string-key and computed-key destructuring corpus cases pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(\. as (\{as:|\{\$a|\[\$i\]|\$i \|)|\.\[\] as \[\$a, \$b\]|\[1, \{c:3|\[1,2,3\]\[\] as )'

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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC variables-destructuring-slice ===

=== AC variables-pattern-rules ===
Intent: The body sees the original input, missing elements bind null, and a name-with-pattern entry binds both.
Intent: A pattern that cannot index the value raises at run time.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, payload):
    return subprocess.run(
        ["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True
    )


first, second = 10, 20
result = run("[.[] as $x | .[0] + $x]", [first, second])
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [first + first, first + second]

result = run(". as [$a, $b] | [$a, $b]", [first])
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [first, None]

result = run(". as {$a: [$b]} | [$a, $b]", {"a": [second]})
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [[second], second]

result = run(". as [$a] | $a", {"a": first})
print(result.stdout, result.stderr)
assert result.returncode == 5
=== END AC variables-pattern-rules ===

## User Acceptance

- None.

## Guardrails

- Variable scope is lexical. A binding never escapes its `body` and is never mutated.
- Preserve generator order and multiplicity of the bound expression.
