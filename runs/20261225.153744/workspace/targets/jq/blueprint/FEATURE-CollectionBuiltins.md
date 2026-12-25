---
drydock_blueprint_id: 7521d4ab-9928-4117-9105-7bee6deba644
drydock_core_id: 7521d4ab-9928-4117-9105-7bee6deba644
---
# FEATURE: Collection Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Type, selector, object and collection builtins. |
| Depends On  | FEATURE-Assignment.md |
| Provides    | jq collection builtins |
| Phase       | 1 |

## Purpose

Story BLT-001 adds the type, object and collection builtins. It follows `sources/builtin.jq` and `sources/jq-manual.txt`. Definitions written in jq go into the `jqi.builtins` prelude; the rest are native builtins registered through `jqi.interp.register_builtin`.

## Behavior

| Builtin | Rule |
|---------|------|
| `type` | One of `null`, `boolean`, `number`, `string`, `array`, `object`. |
| `arrays`, `objects`, `iterables`, `booleans`, `numbers`, `strings`, `nulls`, `values`, `scalars` | Selectors defined as in `builtin.jq`. `normals` and `finites` depend on number predicates and are completed by story BLT-007. |
| `length` | String: code points. Number: absolute value. Array or object: size. Null: 0. Boolean: error. |
| `utf8bytelength` | UTF-8 byte count of a string; otherwise error `<type> (<value>) only strings have UTF-8 byte length`. |
| `abs` | `if . < 0 then - . else . end`, so strings pass through unchanged. |
| `keys`, `keys_unsorted` | Object keys sorted by code point, or in insertion order. Arrays give their indices. Other inputs are errors. |
| `has(k)`, `in(xs)` | Object key or array index membership. A NaN index is never present. Mismatched types are errors. |
| `to_entries`, `from_entries`, `with_entries(f)` | As in `builtin.jq`, including the `Key`, `name`, `Name` and `Value` spellings. |
| `add`, `add(f)` | Reduce with `+` from `null`; empty input gives `null`. |
| `any`, `all` (0, 1 and 2 arguments) | Stop at the first deciding output, so later errors are not raised. |
| `walk(f)` | Bottom-up application as in `builtin.jq`; object members whose result is empty are dropped. |

Error messages match the corpus text and use the shared value description of the runtime error type, including its truncation rule.

## Programmatic Acceptance

=== AC blt001-corpus ===
Intent: The corpus programs for type selectors, sizes, keys, entries, add, any, all and walk produce the upstream outputs.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r"^(?:"
    r"\{x:-1\},\{x:-\.\},\{x:-\.\|abs\}"
    r"|\[\.\[\] \| length\]"
    r"|utf8bytelength"
    r"|\[\.\[\] \| try utf8bytelength catch \.\]"
    r"|map\(keys\)"
    r"|keys"
    r"|map\(add\)"
    r"|\[add\(null\), add\(range\(range\(10\)\)\), add\(empty\), add\(10,range\(10\)\)\]"
    r"|\.sum = add\(\.arr\[\]\)"
    r"|add\(\{\(\.\[\]\):1\}\) \| keys"
    r"|\. as \$dot\|any\(\$dot\[\];not\)"
    r"|\. as \$dot\|all\(\$dot\[\];\.\)"
    r"|any\(true, error; \.\)"
    r"|all\(false, error; \.\)"
    r"|any\(not\)"
    r"|all\(not\)"
    r"|\[any,all\]"
    r"|to_entries"
    r"|from_entries"
    r'|with_entries\(\.key \|= "KEY_" \+ \.\)'
    r'|map\(has\("foo"\)\)'
    r"|map\(has\(2\)\)"
    r"|\[\.\[\]\|(?:arrays|objects|iterables|scalars|values|booleans|nulls)\]"
    r"|map\(abs\)"
    r"|abs"
    r"|walk\(\.\)"
    r"|walk\(1\)"
    r"|\[walk\(\.,1\)\]"
    r'|\(\.\. \| select\(type == "object" and has\("b"\) and \(\.b \| type\) == "array"\)\|\.b\) \|= \.\[0\]'
    r")$"
)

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
assert sum(tally.values()) > 0, "selector matched no case"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC blt001-corpus ===

=== AC blt001-keys-types ===
Intent: Insertion and sorted key order differ for a reversed object, membership follows the manual example, and length of a boolean is a runtime error.

import json
import subprocess

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]

data = {"zed": 1, "abc": 2}
code, out = run("keys_unsorted, keys", data)
assert code == 0
assert out == [list(data), sorted(data)]

code, out = run("map(in([0,1]))", [2, 0])
assert code == 0
assert out == [[False, True]]

code, out = run("length", True)
assert code == 5
assert out == []
=== END AC blt001-keys-types ===

## User Acceptance

- None.

## Guardrails

- `any` and `all` must short-circuit.
- Do not modify any file under `sources/`.
