---
drydock_blueprint_id: 23647313-e8ad-4293-a6e8-3f1e8a85f0c0
drydock_core_id: 23647313-e8ad-4293-a6e8-3f1e8a85f0c0
---
# FEATURE: Object and Entry Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide keys, keys_unsorted, has, in, entry conversions, map, and map_values. |

## Purpose

Inspect and rebuild objects and arrays, as `sources/jq-manual.txt` describes and `sources/builtin.jq` defines.

## Behavior

- `keys` returns an object's keys sorted by Unicode codepoint. `keys_unsorted` returns them in insertion order. For an array, both return the indices `0` to `length - 1`.
- `has($k)` reports whether an object has the string key, or whether an array has an element at the index. An array tested with NaN gives `false`.
- `in(xs)` is `. as $x | xs | has($x)`.
- `map(f)` is `[.[] | f]`.
- `map_values(f)` is `.[] |= f`: it keeps only the first output for each value and removes the entry when there is none.
- `to_entries` is `[keys_unsorted[] as $k | {key: $k, value: .[$k]}]`.
- `from_entries` takes the key from `.key`, `.Key`, `.name`, or `.Name`, using `//` in that order. It takes `.value` when the entry has `"value"`, and `.Value` otherwise. An empty array gives `{}`.
- `with_entries(f)` is `to_entries | map(f) | from_entries`.

`from_entries` depends on the `add` reduction from `sources/builtin.jq`. This story includes whatever form of that reduction it needs. The array-builtins story verifies `add` itself.

## Programmatic Acceptance

=== AC object-corpus-slice ===
Intent: The corpus cases for keys, has, entry conversions, and map_values all pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^map\((keys|has)|^(to|from|with)_entries|^keys$|^map_values"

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
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC object-corpus-slice ===

=== AC object-key-order-and-membership ===
Intent: keys sorts by codepoint, keys_unsorted keeps input order, and has and in answer for objects, arrays, and NaN.

import json
import subprocess
import sys

obj = {"abc": 1, "abcd": 2, "Foo": 3}
cases = [
    ("keys", json.dumps(obj), sorted(obj)),
    ("keys_unsorted", json.dumps(obj), list(obj)),
    ('[.[] | in({"foo": 42})]', json.dumps(["foo", "bar"]), [True, False]),
    ("map(in([0,1]))", json.dumps([2, 0]), [False, True]),
    (". as $k | [0,1,2] | has($k)", "NaN", False),
    ("map_values(empty)", json.dumps(obj), {}),
    ("from_entries", json.dumps([]), {}),
]
for program, stdin, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=stdin + "\n",
        capture_output=True, text=True, timeout=30,
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    assert json.loads(result.stdout) == expected, (program, result.stdout)
=== END AC object-key-order-and-membership ===

## User Acceptance

- None.

## Guardrails

- Keep object insertion order everywhere except where `keys` sorts.
- Accept exactly the key and value spellings in `sources/builtin.jq`.
