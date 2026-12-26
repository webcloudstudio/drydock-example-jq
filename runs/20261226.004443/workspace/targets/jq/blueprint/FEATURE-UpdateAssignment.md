---
drydock_blueprint_id: f3d4353f-695d-4378-b2a9-33b247b39d8f
drydock_core_id: f3d4353f-695d-4378-b2a9-33b247b39d8f
---
# FEATURE: Update Assignment

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Implement \|= and the arithmetic update operators over path expressions. |
| Depends On  | FEATURE-PathBuiltins.md, FEATURE-Conditionals.md, FEATURE-Conversion.md |
| Provides    | \|=, +=, -=, *=, /=, %=, //= |
| Phase       | 2 |

## Purpose

Implement modification assignment on the path operations in `jqlib.paths`, following `_modify` in `sources/builtin.jq`.

## Behavior

### a |= f

1. Take the paths of `a` over the input, in order.
2. For each path, apply `f` to the current value at that path, which includes earlier updates.
3. Use only the first output of `f` and store it at the path. Stop `f` after that output.
4. If `f` produces no output, record the path.
5. After all paths, delete the recorded paths together with `delpaths`.
6. Emit exactly one result.

The right side sees the value at the path, not the whole input. Errors from the left side, including invalid path expressions, and from the right side are catchable run-time errors.

### a op= b

The operators are `+=`, `-=`, `*=`, `/=`, `%=`, and `//=`.

- `b` is evaluated against the original input of the whole expression.
- For each output `$v` of `b`, in order, emit the result of `a |= . op $v`.
- `//=` uses `. // $v`.
- If `b` produces no output, the expression produces no output.
- Operand errors use the existing arithmetic messages.

## Programmatic Acceptance

=== AC update-assignment-corpus ===
Intent: The core corpus cases for |= and the arithmetic update operators pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\.foo \|= \.\+1$|^\.\[\] \+= 2|^\.foo \+= \.foo$|^def inc|^\.\[0\]\.a \|="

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
=== END AC update-assignment-corpus ===

=== AC update-assignment-edge-corpus ===
Intent: The corpus update cases with deletion, try, alternative update, and path errors pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^\(\.\[\] \| select\(\. >= 2\)\)|^\.\[\] \|=|^\.foo\[1,4,2,3\]|^\.\[\] //=|getpath\(\["a",0,"b"\]\) \|=|^\. \|= try|\.foo \|= \.\?$|^try \(\(map\(select\(\.a == 1\)\)\[\]\.a\)'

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
=== END AC update-assignment-edge-corpus ===

=== AC update-assignment-semantics ===
Intent: Updates use the first output, delete on empty, and evaluate op= operands against the original input.

import json
import subprocess


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


items = [1, 2]
assert run(".a[] |= (. * 10, . * 100)", {"a": items}) == [{"a": [x * 10 for x in items]}]

mixed = [1, 2, 1, 3]
assert run(".a[] |= select(. > 1)", {"a": mixed}) == [{"a": [x for x in mixed if x > 1]}]

start = 5
assert run(".a += (1, 2)", {"a": start}) == [{"a": start + 1}, {"a": start + 2}]
assert run(".a += .b", {"a": 1, "b": 2}) == [{"a": 3, "b": 2}]
assert run(".c[] *= .m", {"c": [1, 2], "m": 3}) == [{"c": [3, 6], "m": 3}]
assert run(".a -= 1 | .b /= 2 | .c %= 3", {"a": 5, "b": 8, "c": 7}) == [{"a": 4, "b": 4, "c": 1}]
assert run(".x //= 4", {}) == [{"x": 4}]
assert run(".x //= 4", {"x": False}) == [{"x": 4}]
assert run(".x //= 4", {"x": 9}) == [{"x": 9}]
assert run(".b.c |= 1", {}) == [{"b": {"c": 1}}]
assert run(".a += empty", {"a": 1}) == []

original = {"a": 1}
assert run("(.a |= . + 1), .", original) == [{"a": original["a"] + 1}, original]
=== END AC update-assignment-semantics ===

=== AC update-assignment-errors ===
Intent: Updating a non-path expression or an unindexable value exits 5.

import json
import subprocess

cases = [
    (".a |= . + 1", 5),
    ("(1 + 1) |= 2", None),
]
for program, value in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 5, result.returncode
    assert result.stdout == ""
=== END AC update-assignment-errors ===

## User Acceptance

- None.

## Guardrails

- Use only the first output of the right side of `|=`.
- Delete empty-result paths together after all updates.
- Never mutate the original input value.
