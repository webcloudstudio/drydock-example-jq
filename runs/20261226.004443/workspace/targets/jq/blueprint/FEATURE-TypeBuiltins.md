---
drydock_blueprint_id: d600503b-4174-42f1-8482-86f95a3391b7
drydock_core_id: d600503b-4174-42f1-8482-86f95a3391b7
---
# FEATURE: Type Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide `type`, `length`, `utf8bytelength`, and the type selector filters. |
| Depends On  | FEATURE-Functions.md |
| Provides    | — |
| Phase       | 2 |

## Purpose

Inspect value types and sizes, and select inputs by type, as the manual and `sources/builtin.jq` describe.

## Behavior

`type` returns `null`, `boolean`, `number`, `string`, `array`, or `object` as a string.

| Input | `length` |
|---|---|
| string | number of Unicode codepoints |
| array | number of elements |
| object | number of keys |
| number | absolute value, as a double |
| null | `0` |
| boolean | raises; catchable, uncaught exits `5` |

`utf8bytelength` returns the UTF-8 byte count of a string. Any other input raises `<type> (<value>) only strings have UTF-8 byte length`, using the shared error value dump and its truncation.

### Selectors

The prelude gains these definitions, taken from `sources/builtin.jq`: `arrays`, `objects`, `iterables`, `booleans`, `numbers`, `strings`, `nulls`, `values`, `scalars`. Each passes its input through unchanged or produces nothing. `select` comes from the same source.

`finites` and `normals` depend on number classification. The special numbers story completes them.

## Programmatic Acceptance

=== AC type-builtins-slice ===
Intent: The length, byte length and type selector corpus cases pass, including their error messages.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\[\.\[\] \| length\]$|utf8bytelength|^\[\.\[\]\|(arrays|objects|iterables|scalars|values|booleans|nulls)\]$"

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
=== END AC type-builtins-slice ===

=== AC type-builtins-direct ===
Intent: Each JSON type is named, the number and string selectors filter a mixed array, and booleans have no length.
Requires: executable=python3; scope=test

import json
import subprocess


def run(program, payload):
    return subprocess.run(
        ["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True
    )


result = run("[.[]|type]", [0, False, [], {}, None, "hello"])
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == ["number", "boolean", "array", "object", "null", "string"]

number, text = 1, "foo"
mixed = [[], {}, number, text, None, True, False]
result = run("[[.[]|numbers], [.[]|strings]]", mixed)
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [[number], [text]]

result = run("length", True)
print(result.stdout, result.stderr)
assert result.returncode == 5
=== END AC type-builtins-direct ===

## User Acceptance

- None.

## Guardrails

- Do not read `sources/builtin.jq` at run time. Definitions live inside the package.
- A Python boolean must never be treated as a number.
