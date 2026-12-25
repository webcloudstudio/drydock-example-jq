---
drydock_blueprint_id: 04458228-5e4a-48ae-9f1a-220972f02a36
drydock_core_id: 04458228-5e4a-48ae-9f1a-220972f02a36
---
# FEATURE: Inspection

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Inspect value types, lengths, keys, membership and containment, and select values by type. |
| Depends On  | FEATURE-Functions.md |
| Provides    | jq-inspection-builtins |
| Phase       | 1 |

## Purpose

Provide the builtins that describe a value without transforming it.

## Behavior

| Builtin | Result |
|---|---|
| `type` | `null`, `boolean`, `number`, `string`, `array` or `object` |
| `length` | absolute value of a number; codepoint count of a string; element or key count of an array or object; `0` for `null`; error for a boolean |
| `utf8bytelength` | UTF-8 byte count of a string; error for any other type |
| `keys` | object keys sorted by codepoint, or array indices `0` to `length-1`; error otherwise |
| `keys_unsorted` | as `keys`, with object keys in insertion order |
| `has(k)` | whether an object has string key `k`, or an array has index `k` |
| `in(xs)` | `. as $x \| xs \| has($x)` |
| `contains(b)` | recursive containment, below |
| `inside(xs)` | `. as $x \| xs \| contains($x)` |

- `has` on an array is false for a negative, out-of-range or NaN index. `has` on `null` is false. A key type that does not suit the container is an error.
- An argument with several outputs gives one result per output, in order.

### Containment

- A string contains another when the second is a substring of it. The empty string is contained in every string, and embedded NUL characters are ordinary characters.
- An array contains another when every element of the second is contained in some element of the first.
- An object contains another when every key of the second exists in the first and its value is contained in the first's value at that key.
- Other values are contained when equal.
- At the top level, operands of different types are an error. Inside arrays and objects, a type difference means not contained.
- Nesting beyond depth 10000 raises `Containment check too deep`, without a Python traceback or `RecursionError`.

### Type selectors

`arrays`, `objects`, `iterables`, `booleans`, `numbers`, `strings`, `nulls`, `values`, `scalars`, `normals` and `finites` each emit the input unchanged or emit nothing, as the manual describes. `normals` keeps normal numbers only, so it drops zero. `finites` keeps numbers that are not infinite.

### Errors

Errors are catchable and exit `5` when uncaught. Messages that name a value use `jqi.errors.describe`, for example `number (55) only strings have UTF-8 byte length`.

## Interfaces

- Native builtins register through `jqi.builtins.register`. Definitions that are natural in jq go in the prelude.

## Programmatic Acceptance

=== AC inspection-corpus ===
Intent: The corpus cases for length, keys, membership, containment and type selectors pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^\[\.\[\] \| length\]$|^utf8bytelength$|^\[\.\[\] \| try utf8bytelength|^keys$|^map\(keys\)$|^has\(nan\)$|^map\(has\(|^\[\.\[\]\|(arrays|objects|iterables|scalars|values|booleans|nulls)\]$|^\[contains\(|^\[\("foo" \| contains|^\{foo: \{baz: 12|^\[\(\{foo: 12, bar:13\}|^map\(\.\[1\] as \$needle'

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
=== END AC inspection-corpus ===

=== AC inspection-types-and-membership ===
Intent: `type`, `keys_unsorted`, `keys`, `in`, `inside` and the number and string selectors report what the fixtures contain.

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


code, out = run("map(type)", [0, False, [], {}, None, "hello"])
assert code == 0
assert out == [["number", "boolean", "array", "object", "null", "string"]]

doc = {"b": 1, "a": 2}
code, out = run("keys_unsorted, keys", doc)
assert code == 0
assert out == [list(doc), sorted(doc)]

code, out = run('[.[] | in({"foo": 42})]', ["foo", "bar"])
assert code == 0
assert out == [[True, False]]

code, out = run('inside("foobar")', "bar")
assert code == 0
assert out == [True]

word = "s"
items = [0, 1.5, word, None]
code, out = run("[.[] | numbers], [.[] | normals], [.[] | finites], [.[] | strings]", items)
assert code == 0
assert out == [[0, 1.5], [1.5], [0, 1.5], [word]]
=== END AC inspection-types-and-membership ===

=== AC inspection-errors ===
Intent: Applying an inspection builtin to an unsupported type is a runtime error with no output.

import json
import subprocess
import sys

cases = [("length", True), ("keys", 1), ("contains(1)", "a"), ('has("a")', 5), ("utf8bytelength", [])]
for program, value in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(program)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 5, (program, result.returncode)
    assert result.stdout == "", program
=== END AC inspection-errors ===

## User Acceptance

- None.

## Guardrails

- Keep booleans distinct from numbers in equality and containment.
- Never let a Python traceback reach standard error as the diagnostic.
