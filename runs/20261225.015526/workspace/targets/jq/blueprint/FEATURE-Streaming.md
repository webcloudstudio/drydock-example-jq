---
drydock_blueprint_id: db40e4b9-b9d2-4eeb-8b40-69a77838189b
drydock_core_id: db40e4b9-b9d2-4eeb-8b40-69a77838189b
---
# FEATURE: Streaming

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Convert values to and from their streamed form with tostream, fromstream and truncate_stream. |
| Depends On  | FEATURE-Paths.md, FEATURE-Folds.md |
| Provides    | jq-streaming |
| Phase       | 1 |

## Purpose

Provide the three streaming builtins of `sources/jq-manual.txt`, section "Streaming". The `--stream` command-line option is not implemented.

## Trigger

A program calls `tostream`, `fromstream(f)` or `truncate_stream(f)`.

## Behavior

Add the three definitions from `sources/builtin.jq` to the prelude (`jqi.prelude`), unchanged in meaning:

```
def truncate_stream(stream):
  . as $n | null | stream | . as $input | if (.[0]|length) > $n then setpath([0];$input[0][$n:]) else empty end;
def fromstream(i): {x: null, e: false} as $init |
  foreach i as $i ($init
  ; if .e then $init else . end
  | if $i|length == 2
    then setpath(["e"]; $i[0]|length==0) | setpath(["x"]+$i[0]; $i[1])
    else setpath(["e"]; $i[0]|length==1) end
  ; if .e then .x else empty end);
def tostream:
  path(def r: (.[]?|r), .; r) as $p |
  getpath($p) |
  reduce path(.[]?) as $q ([$p, .]; [$p+$q]);
```

- `tostream` emits `[path, leaf]` for every scalar, empty array and empty object, and `[path]` to close each non-empty array or object. The closing path is the path of the last child.
- `fromstream(f)` emits one value each time a complete value has been rebuilt, so one stream can yield several values.
- `truncate_stream(f)` takes the number of leading path elements to drop from its input, and omits events whose path is not longer than that number.
- `path` with a local `def` inside its argument, as used by `tostream`, must work. Any defect found there is fixed in the path evaluator, not by changing the definition's meaning.

## Reads

Prelude functions, path builtins and folds.

## Writes

Values on the output stream only.

## Programmatic Acceptance

=== AC streaming-tostream ===
Intent: tostream emits leaf events and closing events in document order for the manual's nested array.

import json
import subprocess
import sys

value = ["a", ["b"]]
result = subprocess.run(
    ["./jq", "-c", "[tostream]"],
    input=json.dumps(value),
    capture_output=True,
    text=True,
    timeout=30,
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
expected = [[[0], value[0]], [[1, 0], value[1][0]], [[1, 0]], [[1]]]
assert json.loads(result.stdout) == expected, result.stdout
=== END AC streaming-tostream ===

=== AC streaming-truncate-and-rebuild ===
Intent: truncate_stream drops one path level and fromstream rebuilds the truncated value, using the manual's events.

import json
import subprocess
import sys

events = '[[0],"a"],[[1,0],"b"],[[1,0]],[[1]]'


def run(program, stdin):
    result = subprocess.run(
        ["./jq", "-c", program], input=stdin, capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run(f"truncate_stream({events})", "1") == [[[0], "b"], [[0]]]
assert run(f"fromstream(1|truncate_stream({events}))", "null") == [["b"]]
=== END AC streaming-truncate-and-rebuild ===

=== AC streaming-round-trip ===
Intent: fromstream of tostream returns each original value, including scalars and empty containers.

import json
import subprocess
import sys

values = [1, "a", None, False, [], {}, [0, [1, {"a": 1}, {"b": 2}]], {"a": [{}, []], "b": {"c": 3}}]
result = subprocess.run(
    ["./jq", "-c", ". as $dot | fromstream($dot|tostream)"],
    input="\n".join(json.dumps(v) for v in values),
    capture_output=True,
    text=True,
    timeout=30,
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
actual = [json.loads(line) for line in result.stdout.split("\n") if line]
assert actual == values, actual
=== END AC streaming-round-trip ===

## User Acceptance

- None.

## Guardrails

- Do not implement the `--stream` command-line option.
- Preserve event order and multiplicity.
