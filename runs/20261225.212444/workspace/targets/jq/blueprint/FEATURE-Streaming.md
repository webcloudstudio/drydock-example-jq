# FEATURE: Streaming Forms

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Convert between values and their streamed forms. |
| Depends On  | FEATURE-Paths.md |
| Provides    | stream-builtins |
| Phase       | 2 |

## Purpose

Provide `tostream`, `fromstream/1` and `truncate_stream/1`.

## Behavior

Define all three in the jq prelude with the definitions in `sources/builtin.jq`.

- A streamed form is `[path, leaf]` for each scalar, empty array or empty object, and `[path]` to close a non-empty array or object. The closing path is that of its last element.
- `tostream` emits these in document order.
- `fromstream(i)` rebuilds each complete top-level value from the stream `i` and emits it as soon as it closes.
- `truncate_stream(stream)` takes a depth from its input, runs `stream` with `null` as input, drops that many leading path elements, and discards items whose path is not longer than the depth.

The command-line `--stream` option is not implemented.

## Programmatic Acceptance

=== AC stream-manual ===
Intent: The manual's streaming examples and streamed form of a nested array are reproduced.
Suite: scoped

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


form = [[[0], "a"], [[1, 0], "b"], [[1, 0]], [[1]]]
assert run("[tostream]", ["a", ["b"]]) == [form]

items = '[[0],"a"],[[1,0],"b"],[[1,0]],[[1]]'
assert run("truncate_stream(" + items + ")", 1) == [[[0], "b"], [[0]]]
assert run("fromstream(1|truncate_stream(" + items + "))", None) == [["b"]]

value = [0, [1, {"a": 1}, {"b": 2}]]
assert run(". as $dot|fromstream($dot|tostream)|.==$dot", value) == [True]
=== END AC stream-manual ===

=== AC stream-round-trip ===
Intent: Scalars, empty containers and nested objects survive a stream round trip, and consecutive values are emitted separately.
Suite: scoped

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


for value in (1, "x", None, False, [], {}, {"a": {"b": []}, "c": [{}, 2]}):
    assert run("fromstream(tostream)", value) == [value], value

pair = [[1], {"k": 2}]
assert run("fromstream(.[] | tostream)", pair) == pair
=== END AC stream-round-trip ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and emit each rebuilt value as soon as it is complete.
- Use only the Python standard library.
- Do not modify any file under `sources/`.
