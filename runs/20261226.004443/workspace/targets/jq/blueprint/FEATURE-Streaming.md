---
drydock_blueprint_id: 2acbd82f-b142-4205-b9fe-08b13ff777dd
drydock_core_id: 2acbd82f-b142-4205-b9fe-08b13ff777dd
---
# FEATURE: Streaming

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | The stream-form builtins tostream, fromstream, and truncate_stream. |
| Depends On  | FEATURE-PathBuiltins.md, FEATURE-Reduction.md |
| Provides    | tostream, fromstream/1, truncate_stream/1 |
| Phase       | 2 |

## Purpose

Provide jq's three builtins for converting between values and their streamed form. Their definitions in `sources/builtin.jq` are the specification. They are delivered through the bundled prelude (`jqlib.prelude`) and observed through `./jq -c`.

## Behavior

### Stream forms

- `[<path>, <leaf-value>]` describes a scalar, an empty array, or an empty object.
- `[<path>]` marks the end of a non-empty array or object. Its path is the path of the last child.

### `tostream`

- Emits the streamed form of the input in document order. Children come before the closing marker of their container.
- A scalar, `[]`, or `{}` at the top level emits one pair with an empty path.

### `fromstream(f)`

- Rebuilds values from the stream items that `f` produces.
- Emits a value each time one is complete. A stream that describes several values yields several outputs, in order.

### `truncate_stream(f)`

- Takes a number `n` as input.
- Evaluates `f` with `null` as its input.
- Drops the first `n` path elements from each item whose path is longer than `n`, and discards all other items.

## Programmatic Acceptance

=== AC streaming-manual-examples ===
Intent: The truncate_stream and fromstream examples from the manual yield the listed values in order.

import json
import subprocess

stream = '[[0],"a"],[[1,0],"b"],[[1,0]],[[1]]'
cases = [
    ("truncate_stream(" + stream + ")", "1", [[[0], "b"], [[0]]]),
    ("fromstream(1|truncate_stream(" + stream + "))", "null", [["b"]]),
]
for program, payload, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=10)
    print(result.stdout)
    print(result.stderr)
    assert result.returncode == 0, (program, result.returncode)
    observed = [json.loads(line) for line in result.stdout.splitlines()]
    assert observed == expected, (program, observed)
=== END AC streaming-manual-examples ===

=== AC streaming-round-trip ===
Intent: tostream emits the streamed form, and fromstream(tostream) restores nested, empty, and scalar values.
Intent: A stream holding two top-level values yields both.

import json
import subprocess


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=10)
    print(result.stdout)
    print(result.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


observed = run("tostream", json.dumps(["a", ["b"]]))
expected = [[[0], "a"], [[1, 0], "b"], [[1, 0]], [[1]]]
assert observed == expected, observed

for value in ([0, [1, {"a": 1}, {"b": 2}]], {"a": [], "b": {}}, [], {}, 7, "x", None):
    observed = run("fromstream(tostream)", json.dumps(value))
    assert observed == [value], (value, observed)

first, second = 1, [2]
program = "fromstream((" + json.dumps(first) + "," + json.dumps(second) + ")|tostream)"
observed = run(program, "null")
assert observed == [first, second], observed
=== END AC streaming-round-trip ===

## User Acceptance

- None.

## Guardrails

- Do not read `sources/builtin.jq` at run time. The definitions live inside the package.
- Preserve generator order and multiplicity.
- Stream builtins must not depend on a `--stream` command-line option.
