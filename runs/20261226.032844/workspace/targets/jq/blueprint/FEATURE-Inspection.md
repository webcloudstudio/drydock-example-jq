---
drydock_blueprint_id: 272afc4e-4420-4361-879c-9da3d0b8b9c9
drydock_core_id: 272afc4e-4420-4361-879c-9da3d0b8b9c9
---
# FEATURE: Inspection

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Implement type, length, keys, membership and containment builtins. |

## Purpose

Provide `jqlang.inspection`: `type`, `length`, `utf8bytelength`, `keys`, `keys_unsorted`, `has`, `in`, `contains` and `inside`.

## Trigger

A call to one of these builtins.

## Behavior

| Builtin | Behavior | Runtime error |
|---|---|---|
| `type` | `null`, `boolean`, `number`, `string`, `array` or `object` | none |
| `length` | String codepoints, number absolute value, array or object size, `null` is `0` | Boolean: `boolean (true) has no length` |
| `utf8bytelength` | UTF-8 byte count of a string | `<type> (<value>) only strings have UTF-8 byte length` |
| `keys` | Object keys in codepoint order, or array indices | `<type> (<value>) has no keys` |
| `keys_unsorted` | As `keys`, with object keys in insertion order | same as `keys` |
| `has($k)` | Object has string key, or array has index. NaN, negative and out-of-range indices are `false`. `null` input is `false` | `Cannot check whether <type> has a <type> key` |
| `in(xs)` | `. as $x \| xs \| has($x)` | as `has` |
| `contains($b)` | See below | `<type> (<value>) and <type> (<value>) cannot have their containment checked` |
| `inside(xs)` | `. as $x \| xs \| contains($x)` | as `contains` |

`<value>` is rendered with the truncation rule the error story already uses.

## Containment

- A string contains another when it is a substring, compared over the whole string including NUL characters.
- An array contains another when every element of the argument is contained in some element of the input.
- An object contains another when every argument key exists and its value is contained.
- Other values contain each other when equal.
- Operands of different types raise at the top level and are not contained when nested.
- The root comparison is depth `0` and each descent adds one. A depth above `10000` raises `Containment check too deep`. The traversal must not overflow the Python stack.

## Reads

- The input value and argument values.

## Writes

- None.

## Programmatic Acceptance

=== AC inspection-corpus ===
Intent: The inspection builtins return the outputs stated in the Behavior table and containment follows the Containment rules.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import subprocess
import sys

# Names the programs for the plan-time listing probe; the assertions below exercise them directly.
SELECT = r'^\[\.\[\] \| length\]$|^\[\.\[\] \| try utf8bytelength|^utf8bytelength$|^keys$|^\[\("foo" \| contains|^\[contains\(|^\{foo: \{baz|^\[\(\{foo: 12'


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


cases = [
    ("utf8bytelength", "a\u00e9\u20ac", [6]),
    ("[.[] | length]", ["a\u00e9", {"a": 1}], [[2, 1]]),
    ("keys_unsorted", {"b": 1, "a": 2}, [["b", "a"]]),
    ('contains("bar")', "foobar", [True]),
    ('contains(["bar"])', ["baz", "bar", "foo"], [True]),
    ('contains({"foo": {"baz": 1}})', {"foo": {"baz": 1, "bar": 2}}, [True]),
    ('contains("\\u0000")', "a\u0000b", [True]),
    ('contains(["a"])', [1, 2], [False]),
    ('contains([["a"]])', [[1]], [False]),
    ('"foo" | in({"foo": 1})', None, [True]),
    ('"bar" | inside("foobar")', None, [True]),
]
errors = [
    ("utf8bytelength", 1),
    ("contains(1)", "a"),
    ("keys", 1),
    ("length", True),
]
for program, value, expected in cases:
    code, values = run(program, value)
    assert code == 0, (program, code)
    assert values == expected, (program, values)
for program, value in errors:
    code, values = run(program, value)
    assert code == 5, (program, code)
    assert values == [], (program, values)
=== END AC inspection-corpus ===

=== AC inspection-builtins ===
Intent: Type, length, key, membership and inside builtins follow the manual, and invalid operands raise.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


unordered = {"b": 1, "a": 2}
cases = [
    ("[.[] | type]", [0, False, [], {}, None, "hello"], [["number", "boolean", "array", "object", "null", "string"]]),
    ("[.[] | length]", [[1, 2], "string", {"a": 2}, None, -5], [[2, 6, 1, 0, 5]]),
    ("keys", unordered, [sorted(unordered)]),
    ("keys_unsorted", unordered, [list(unordered)]),
    ("[has(0), has(2), has(-1)]", [0, 1], [[True, False, False]]),
    ('[.[] | in({"foo": 42})]', ["foo", "bar"], [[True, False]]),
    ('inside("foobar")', "bar", [True]),
]
for program, value, expected in cases:
    code, values = run(program, value)
    assert code == 0, (program, code)
    assert values == expected, (program, values)

for program, value in [("length", True), ("keys", 1), ("contains(1)", "a"), ('has("a")', 1)]:
    code, values = run(program, value)
    assert code == 5, (program, code)
    assert values == [], (program, values)
=== END AC inspection-builtins ===

=== AC inspection-depth ===
Intent: Shallow containment of a deep value succeeds, while comparing beyond depth 10000 raises a runtime error.

import json
import subprocess
import sys

deep = "[" * 10000 + "]" * 10000


def run(program):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=deep,
        capture_output=True,
        text=True,
        timeout=60,
    )
    print(program, result.returncode, result.stdout[:2000])
    print(result.stderr[:2000], file=sys.stderr)
    return result.returncode, result.stdout


code, out = run("[.] | contains([[]])")
assert code == 0, code
assert json.loads(out) is True

code, out = run("[[.]] as $x | $x | contains($x)")
assert code == 5, code
assert out == ""
=== END AC inspection-depth ===

## User Acceptance

- None.

## Guardrails

- No input causes a Python traceback or exit `1`.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
