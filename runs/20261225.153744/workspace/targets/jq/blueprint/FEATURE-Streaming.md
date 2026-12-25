---
drydock_blueprint_id: 4580d726-6a42-4511-bf50-192633ac7890
drydock_core_id: 4580d726-6a42-4511-bf50-192633ac7890
---
# FEATURE: Streaming Utilities

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | The jq streaming builtins tostream, fromstream and truncate_stream. |
| Depends On  | FEATURE-CollectionBuiltins.md, FEATURE-Paths.md |
| Provides    | jq streaming builtins |
| Phase       | 1 |

## Purpose

Provide `tostream/0`, `fromstream/1` and `truncate_stream/1` to jq programs, with the semantics of their definitions in `sources/builtin.jq`.

## Trigger

A jq program run by `./jq -c` calls one of the three builtins.

## Behavior

Add the three definitions to the package-owned jq prelude, adapted from `sources/builtin.jq` without changing their meaning.

- `tostream` emits the stream form of its input in document order.
  - A scalar, an empty array or an empty object is a leaf event `[path, value]`.
  - After the last child of a non-empty array or object comes a closing event `[path]`, where `path` is the path of that last child.
  - A scalar root produces the single event `[[], value]`.
- `fromstream(i)` rebuilds values from the events of `i`.
  - It emits a value when that value is complete.
  - It then resets, so one event stream can yield several values.
- `truncate_stream(stream)` takes a depth `n` as its input.
  - It evaluates `stream` with `null` as input.
  - It drops every event whose path length is not greater than `n`.
  - It removes the first `n` path elements from each event it keeps.

The definitions use the existing `path`, `getpath`, `setpath`, `reduce` and `foreach` behavior. Do not add a streaming input parser or a `--stream` option.

## Programmatic Acceptance

=== AC streaming-manual-examples ===
Intent: The truncate_stream and fromstream examples of the manual produce their published values.
Requires: executable=python3; scope=test

import json
import subprocess
import sys

events = '[[0],"a"],[[1,0],"b"],[[1,0]],[[1]]'
cases = [
    (f"truncate_stream({events})", 1, [[[0], "b"], [[0]]]),
    (f"fromstream(1|truncate_stream({events}))", None, [["b"]]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    actual = [json.loads(line) for line in result.stdout.splitlines()]
    assert actual == expected, actual
=== END AC streaming-manual-examples ===

=== AC streaming-event-form ===
Intent: tostream emits leaf events and closing events in document order, including a closing event for each non-empty container.
Requires: executable=python3; scope=test

import json
import subprocess
import sys

value = {"a": [1]}
expected = [[["a", 0], 1], [["a", 0]], [["a"]]]
result = subprocess.run(
    ["./jq", "-c", "tostream"], input=json.dumps(value), capture_output=True, text=True
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
actual = [json.loads(line) for line in result.stdout.splitlines()]
assert actual == expected, actual
=== END AC streaming-event-form ===

=== AC streaming-round-trip ===
Intent: Rebuilding the stream form of a value returns that value, for nested, empty and scalar inputs read in one run.
Requires: executable=python3; scope=test

import json
import subprocess
import sys

values = [[0, [1, {"a": 1}, {"b": 2}]], {}, [], 5, None, {"a": {"b": []}, "c": False}]
source = "".join(json.dumps(value) + "\n" for value in values)
result = subprocess.run(
    ["./jq", "-c", ". as $dot | fromstream($dot|tostream)"],
    input=source, capture_output=True, text=True,
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
actual = [json.loads(line) for line in result.stdout.splitlines()]
assert actual == values, actual
=== END AC streaming-round-trip ===

## User Acceptance

- None.

## Guardrails

- Keep generator ordering and multiplicity of the source definitions.
- Do not modify any file under `sources/`.
