---
drydock_blueprint_id: fe67051f-3a6e-4718-b9be-f6f82d203c8a
drydock_core_id: fe67051f-3a6e-4718-b9be-f6f82d203c8a
---
# FEATURE: Assignment

| Field       | Value |
|-------------|-------|
| Version     | 20261224 V1 |
| Description | Plain, update, arithmetic and alternative assignment over path expressions. |
| Depends On  | FEATURE-Paths.md |
| Provides    | jq-assignment |
| Phase       | 1 |

## Purpose

Implement the assignment operators `=`, `|=`, `+=`, `-=`, `*=`, `/=`, `%=` and `//=`. Each is defined over the path expressions delivered by `jq-paths`. The reference definitions are `_assign` and `_modify` in `sources/builtin.jq` and `gen_update` and `gen_definedor_assign` in `sources/parser.y`. Values are immutable, so an assignment never changes its original input.

## Behavior

### Plain assignment `a = b`

- `b` is evaluated against the original input of the whole expression.
- For each output of `b`, in order, start from the original input, set every path of `a` to that value and emit one result.
- The paths of `a` are computed against the original input.
- If `b` yields nothing, the expression yields nothing.
- If `a` yields no paths, each output of `b` emits the input unchanged.

### Update assignment `a |= f`

- The paths of `a` are computed against the original input and visited in order.
- At each path, `f` receives the value currently at that path in the accumulated result.
- Only the first output of `f` is used and stored at the path. `f` is not evaluated further.
- A path for which `f` yields nothing is remembered. All such paths are deleted together, with `delpaths` semantics, after every update has been applied.
- The result is exactly one value.
- The behavior follows `_modify`, but is implemented directly. It does not use the `label`, `break` or `$$$$name` internals of the reference definition.
- An error raised by `a` or `f` propagates and is catchable by `try`.

### Arithmetic and alternative update

- `a op= b`, with op one of `+ - * / %`, evaluates `b` against the original input. For each output `$v` of `b`, it performs `a |= . op $v` on the original input and emits one result.
- `a //= b` does the same with `. // $v`.
- Operator type rules and error messages are those of the arithmetic story.

### Writing through paths

- Setting a missing key or index on `null` creates the containing object or array. An array index past the end pads with `null`.
- A negative index counts from the end. One that falls before the start raises `Out of bounds negative array index`.
- An array index above 536870911 raises `Array index too large`.
- A non-integer numeric index is truncated towards zero. Writing at a NaN index raises `Cannot set array element at NaN index`.
- Assigning an array to an array slice replaces that range, and the array may change length. A fractional start is floored and a fractional end is ceiled. Assigning a non-array to an array slice raises a runtime error.
- Assigning to a string slice raises `Cannot update string slices`.
- A left side that is not a path expression raises the `Invalid path expression` errors of `jq-paths`.
- Writing a field or index into a value of the wrong type raises the corpus messages, such as `Cannot index number with string ("b")`.

## Interfaces

Provides `jq-assignment`: the eight assignment operators, available to any program and to the jq-source prelude. It consumes `jq-paths` for path evaluation, `setpath` and `delpaths`.

## Programmatic Acceptance

=== AC path002-semantics ===
Intent: Plain assignment emits one result per right-hand value, while update assignment keeps only the first and deletes empty paths together. The multi-valued and all-deleting inputs tell these rules apart.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.split("\n") if line]


first, second = 7, 8
code, out = run(f"(.a,.b) = ({first},{second})", {"a": 1, "b": 2})
assert code == 0
assert out == [{"a": v, "b": v} for v in (first, second)]

start, steps = 1, (10, 20)
code, out = run(f".a += ({steps[0]},{steps[1]})", {"a": start})
assert code == 0
assert out == [{"a": start + step} for step in steps]

code, out = run(f".a |= (. + {steps[0]}, . + {steps[1]})", {"a": start})
assert code == 0
assert out == [{"a": start + steps[0]}]

code, out = run(".[] |= empty", [1, 2, 3, 4])
assert code == 0
assert out == [[]]

code, out = run(".a = empty", {"a": start})
assert code == 0
assert out == []

keep = 5
code, out = run(f"(.a, .b) //= {keep}", {"a": start, "b": None})
assert code == 0
assert out == [{"a": start, "b": keep}]
=== END AC path002-semantics ===

=== AC path002-corpus ===
Intent: The assignment cases of the corpus that need only earlier capabilities pass, including slices, null autovivification and index errors.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^try\x20\(\.foo\[-[12]\]\x20=\x200\)|^\.\[-[12]\]\x20=\x205$|^try\x20\(\.\[999999999\]\x20=\x200\)|^\.\[2:4\]\x20=\x20|^\.message\x20=\x20|^\.foo\x20=\x20\.bar$|^\.foo\x20\|=\x20\.\+1$|^\.\[\]\x20\+=\x202,|^\.foo\x20\+=\x20\.foo$|^\.\[0\]\.a\x20\|=\x20|^def\x20inc\(x\)|^\.\[\]\x20\|\x20try\x20\(getpath|^\(\.\[\]\x20\|\x20select\(\.\x20>=\x202\)\)\x20\|=\x20empty$|^\.\[\]\x20\|=\x20select\(|^\.foo\[1,4,2,3\]\x20\|=\x20empty$|^\.\[2\]\[3\]\x20=\x201$|^\.foo\[2\]\.bar\x20=\x201$|^try\x20\(\(map\(select|^def\x20x:\x20\.\[1,2\]\x3b\x20x=10$|^\.\[\]\x20=\x201$|^\.\[\]\x20\|\x20\.error\x20=\x20|^\[\{a:1\}\]\x20\|\x20\.\[\]\x20\|\x20\.a=999$|^\(\.a\x20as\x20\$x\x20\|\x20\.b\)\x20=\x20|^\(\.\.\x20\|\x20select\(type\x20==\x20"object"|^\{foo:\x20"bar"\}\x20\|\x20\.foo\x20\|=\x20\.\?$|^\.\x20\|=\x20try\x20|^\.\[\]\x20//=\x20\.\[0\]$|^try\x20\("foobar"\x20\|\x20\.\[1\.5:3\.5\]\x20=\x20|^\(\.\[\{\}\]\x20=\x200\)\?$'

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": os.path.abspath("jq")},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
tally = json.loads(result.stdout)["summary"]
print(tally)
assert sum(tally.values()) > 0, SELECT
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC path002-corpus ===

## User Acceptance

- None.

## Guardrails

- Preserve the number and order of outputs.
- Never mutate a value that another output or binding can still observe.
- Deletions under `|=` are applied together after all updates, never one at a time during the visit.
- Do not modify any file under `sources/`.
