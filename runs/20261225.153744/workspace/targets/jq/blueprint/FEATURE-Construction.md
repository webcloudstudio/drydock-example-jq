---
drydock_blueprint_id: c125c0cb-9e84-4b2e-8fae-250e911750c7
drydock_core_id: c125c0cb-9e84-4b2e-8fae-250e911750c7
---
# FEATURE: Construction

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Array construction, object construction and plain string interpolation with jq cartesian order. |
| Depends On  | FEATURE-EvalCore.md, FEATURE-CommandInterface.md |
| Provides    | jq construction filters |
| Phase       | 1 |

## Purpose

Build arrays, objects and strings from filter streams.

## Behavior

### Arrays

- `[Q]` yields one array holding every output of `Q`, in order. `[]` yields the empty array.
- An error inside `Q` propagates and no array is produced.

### Objects

- `{...}` yields one object per combination of key and value outputs. Earlier pairs are the outer loops. Within a pair, the key is the outer loop and the value the inner.
- `{}` yields the empty object.
- A later duplicate key replaces the earlier value.

| Pair form | Key | Value |
|---|---|---|
| `name: V`, `keyword: V`, `"s": V` | the text | `V` |
| `(Q): V` | each output of `Q` | `V` |
| `name`, `keyword` | the text | `.[<text>]` |
| `"s"`, including interpolated | the string | `.[<string>]` |
| `$v: V` | the value of `$v` | `V` |
| `$v` | `v` | the value of `$v` |
| `$__loc__` | `__loc__` | `{"file":"<top-level>","line":N}` |

- A computed key that is not a string raises `JqError` `Cannot use <type> (<value>) as object key`.
- The two `$v` forms need variable lookup, which FEATURE-Bindings.md supplies and verifies.

### String interpolation

- `"a\(Q)b"` concatenates the text parts with each output of `Q`.
- A string output is inserted unchanged. Any other value is written with `dumps`.
- With several multi-output interpolations, the rightmost is the outer loop, because the grammar lowers the string to left-associated addition. A prefix formatter such as `@html` is a separate story; keep the part converter replaceable.

### Modes

Both modes are defined. In path mode a constructed array, object or string yields `path = None`.

## Programmatic Acceptance

=== AC construction-collections ===
Intent: Arrays collect every output, and objects multiply out with earlier pairs as the outer loops.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.splitlines()]


doc = {"user": "u1", "projects": ["p1", "p2"]}
assert run("[.user, .projects[]]", doc) == [[doc["user"], *doc["projects"]]]

pairs = {"a": [1, 2], "b": [3, 4]}
expected = [{"a": x, "b": y} for x in pairs["a"] for y in pairs["b"]]
assert run("{a: .a[], b: .b[]}", pairs) == expected

assert run("{user, (.user): .projects}", doc) == [
    {"user": doc["user"], doc["user"]: doc["projects"]}
]
assert run("{if: .user, and: 2}", doc) == [{"if": doc["user"], "and": 2}]
assert run("[], {}", None) == [[], {}]
assert run("{$__loc__}", None) == [{"__loc__": {"file": "<top-level>", "line": 1}}]
=== END AC construction-collections ===

=== AC construction-interpolation ===
Intent: Interpolation converts non-strings to JSON text and makes the rightmost stream the outer loop.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    return [json.loads(line) for line in result.stdout.splitlines()]


doc = {"xs": [1, 2], "ys": [3, 4]}
out = run(r'"\(.xs[]),\(.ys[])"', doc)
observed = [[int(part) for part in text.split(",")] for text in out]
assert observed == [[x, y] for y in doc["ys"] for x in doc["xs"]]

value = {"a": [1, True, None]}
out = run(r'"\(.)"', value)
assert len(out) == 1
assert json.loads(out[0]) == value

plain = "plain text"
assert run(r'"\(.)"', plain) == [plain]
=== END AC construction-interpolation ===

=== AC construction-bad-key ===
Intent: A computed key that is not a string is a runtime error.

import subprocess

result = subprocess.run(
    ["./jq", "-c", "{(.a): 1}"], input='{"a":5}', capture_output=True, text=True
)
print(result.returncode, result.stdout, result.stderr)
assert result.returncode == 5
assert result.stdout == ""
=== END AC construction-bad-key ===

=== AC construction-conformance-slice ===
Intent: Corpus construction cases that need no later feature pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(\{\}|\[\]|\{a: 1\}|\[\.\]|\[\[2\]\]|\[\{\}\]|\[\.\[\]\]|\[1,2,3\]|\[\.\.\]|\[\.\[\]\|\.\[\]\?\]|\[\.\[\]\|\.foo\?\]|\[\.\[\]\|\.foo\?\.bar\?\]|\[\.\[\]\|\.\[1:3\]\?\]|\{ a, \$__loc__, c \})$|^\{a,b,\(\.d\)|^\[\(\.,1\)|^\[\(\[5,5\]|^\{x: \(1,2\)\}|^\[1,2,empty|^\{if:0,'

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
=== END AC construction-conformance-slice ===

## User Acceptance

- None.

## Guardrails

- Preserve output order and multiplicity; never deduplicate or reorder combinations.
- Do not modify any file under `sources/`.
