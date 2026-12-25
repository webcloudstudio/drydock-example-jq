# FEATURE: Inspection Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Inspect types, lengths, keys, membership and containment, and select values by type. |
| Depends On  | FEATURE-Math.md |
| Provides    | inspection-builtins |
| Phase       | 2 |

## Purpose

Provide the builtins that examine a value without transforming it. Semantics follow `sources/jq-manual.txt` ("Builtin operators and functions") and `sources/builtin.jq`.

## Behavior

### Type, length and keys

- `type` outputs `null`, `boolean`, `number`, `string`, `array` or `object` as a string.
- `length` gives:
  - `0` for null.
  - The absolute value for a number, as a double.
  - The number of Unicode codepoints for a string.
  - The number of elements or keys for an array or object.
  - A runtime error for a boolean.
- `utf8bytelength` gives the UTF-8 byte count of a string. Any other input raises `<type> (<value>) only strings have UTF-8 byte length`.
- `keys` outputs object keys sorted by codepoint. `keys_unsorted` keeps insertion order. Both output `0` to `length-1` for an array and raise for other types.

### Membership

- `has(k)`:
  - For an object with a string key, it reports whether the key exists.
  - For an array with a numeric index, it reports whether the index is inside the array. A NaN or negative index is `false`.
  - For a null input it is `false`.
  - Any other combination raises a runtime error.
- `in(xs)` is `. as $x | xs | has($x)`.

### Containment

- `contains(b)`:
  - A string contains `b` when `b` is a substring. Embedded NUL characters are ordinary characters.
  - An array contains `b` when every element of `b` is contained in some element of the input.
  - An object contains `b` when every key of `b` exists in the input and its value contains the value in `b`.
  - Other values of the same kind are contained when equal.
  - Inputs of different kinds raise `... cannot have their containment checked`.
- `inside(xs)` is `. as $x | xs | contains($x)`.

### Type selectors

`arrays`, `objects`, `iterables`, `booleans`, `numbers`, `normals`, `finites`, `strings`, `nulls`, `values` and `scalars` follow their definitions in `sources/builtin.jq`.

### Quantifiers

- `any(generator; condition)` and `all(generator; condition)` follow `sources/builtin.jq`.
- They stop consuming the generator as soon as the answer is known, so a later `error` in the generator is never evaluated.
- `any`, `all`, `any(c)` and `all(c)` apply to `.[]`.

### Prelude dependency

`map` and `select` are used by these cases. If the prelude does not already define them, define them here exactly as in `sources/builtin.jq`.

## Deferred Coverage

- `all(builtins[] / "/"; ...)` needs builtin discovery and belongs to a later integration.
- `any(keys[]|tostring?;true)` runs with the conversion story.
- Depth-limit containment cases belong to the depth-limit story.

## Programmatic Acceptance

=== AC inspect-corpus ===
Intent: The inspection, containment, type selector and quantifier cases of the supplied corpus pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(map\(keys\)|map\(has|\[\.\[\] \| length\]|\[\.\[\]\|(arrays|objects|iterables|scalars|values|booleans|nulls)\]|\[contains|\[any,all\]|any\((true|not)|all\((false|not)|\. as \$dot\|(any|all)\(|utf8bytelength$|\[\.\[\] \| try utf8bytelength|keys$|has\(nan\)$|\[\("foo" \| contains|\[\(\{foo: 12|\{foo: \{baz: 12|map\(\.\[1\] as \$needle)'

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
=== END AC inspect-corpus ===

=== AC inspect-manual ===
Intent: type, keys, keys_unsorted, in, inside and the number and string selectors follow the manual examples, which the corpus slice does not cover.

import json
import subprocess
import sys

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value),
                            capture_output=True, text=True, timeout=30)
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]

assert run("map(type)", [0, False, [], {}, None, "hello"]) == [
    ["number", "boolean", "array", "object", "null", "string"]]
obj = {"abc": 1, "abcd": 2, "Foo": 3}
assert run("keys", obj) == [sorted(obj)]
assert run("keys_unsorted", obj) == [list(obj)]
assert run('[.[] | in({"foo": 42})]', ["foo", "bar"]) == [[True, False]]
assert run("map(in([0,1]))", [2, 0]) == [[False, True]]
assert run('inside("foobar")', "bar") == [True]
assert run('inside({"foo": 12, "bar":[1,2,{"barp":12}]})', {"bar": [{"barp": 15}]}) == [False]
mixed = [[], {}, 1, "foo", None, True, False]
assert run("[.[]|numbers]", mixed) == [[mixed[2]]]
assert run("[.[]|strings]", mixed) == [[mixed[3]]]
assert run("[.[]|normals]", [0, 1]) == [[1]]
assert run("[.[]|finites]", [0, 1]) == [[0, 1]]
=== END AC inspect-manual ===

=== AC inspect-errors ===
Intent: Inspecting a value of an unsupported type is a runtime failure with exit 5.

import subprocess

for program, text in [("length", "true"), ("keys", "1"), ("has(1)", "{}"), ('contains("a")', "1")]:
    result = subprocess.run(["./jq", "-c", program], input=text,
                            capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stderr)
    assert result.returncode == 5, (program, result.returncode)
=== END AC inspect-errors ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity and short-circuiting.
- Do not modify any file under `sources/`.
- Use the Python standard library only.
