---
drydock_blueprint_id: 32437a13-d58d-48f0-8a9d-4076a78bd8bc
drydock_core_id: 32437a13-d58d-48f0-8a9d-4076a78bd8bc
---
# FEATURE: Assignment Operators

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Plain, update, arithmetic and alternative assignment over path expressions. |
| Depends On  | FEATURE-Deletion.md |
| Provides    | jqlang.assignment |
| Phase       | 1 |

## Purpose

Add `=`, `|=`, `+=`, `-=`, `*=`, `/=`, `%=` and `//=`. The left side is a path expression evaluated in path-tracking mode.

## Semantics

- `lhs = rhs`: `rhs` is evaluated against the original input. For each output, one result is produced with every `lhs` path set to that value. No `rhs` output means no result.
- `lhs |= f`: paths are visited in order. Each takes the first output of `f` applied to the current value at that path, and `f` is not pulled further. Paths for which `f` yields nothing are collected and deleted together at the end, as `_modify` in `sources/builtin.jq` does.
- `lhs op= rhs`: `rhs` is evaluated against the original input. Once per output `$v`, the update `lhs |= . op $v` is applied to the original input.
- `lhs //= rhs`: the same, with `lhs |= . // $v`.
- Precedence and non-associativity follow `sources/parser.y`.
- Errors raised by path tracking and `setpath` propagate unchanged and can be caught.
- Values are never mutated in a way visible to another reference. `.` outside the assignment keeps its original value.
- The input reader accepts `Infinity`, `-Infinity`, `NaN` and `-NaN` tokens, as the corpus `.[] = 1` case requires. Add this here if the reader does not already accept them.

## Programmatic Acceptance

=== AC assignment-corpus ===
Intent: The interpreter applies plain, update, arithmetic and alternative assignment, including multiple outputs and deletion by empty, on declared inputs.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import subprocess

SELECT = r'^\.message = |^\.foo \|?= |^\.foo \+= |^\.\[\] \+= 2|^\.\[0\]\.a \|=|^\(\.\[\] \| select\(\. >= 2\)\) \|= empty|^\.\[\] \|= select|^\.foo\[1,4,2,3\]|^\.\[2\]\[3\] = 1|^\.foo\[2\]\.bar = 1|^\.\[\] = 1$|^\.\[-[12]\] = 5|^\.\[2:4\] = |^def x: \.\[1,2\]; x=10|^def inc\(x\)|^try \(\.(?:foo\[-[12]\]|\[999999999\]) = 0\)|^try \(\(map\(select|^try \("foobar" \| \.\[1\.5:3\.5\] =|^try \(\[range\(10\)\] \| \.\[1\.5:3\.5\] =|^\(\.\[\{\}\] = 0\)\?|^\(\.a as \$x \| \.b\) = |^\(\.\. \| select|^\.\[\] //= |^\.\[\] \| \.error = |^\[\{a:1\}\] \| \.\[\] \| \.a=999|^\.\[\] \| try \(getpath|^\. \|= try |^\{foo: "bar"\} \| \.foo \|= |^\[range\(5\)\] \| \.\[1\.1\] = 5|^reduce range\(65540'

cases = [
    (".a = 1", {}, [{"a": 1}]),
    (".a = (1, 2)", {}, [{"a": 1}, {"a": 2}]),
    (".a |= . + 1", {"a": 1}, [{"a": 2}]),
    (".a += 2", {"a": 1}, [{"a": 3}]),
    (".a //= 5", {"a": None}, [{"a": 5}]),
    (".[] = 1", [1, 2], [[1, 1]]),
    ("(.[] | select(. >= 2)) |= empty", [1, 2, 3], [[1]]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC assignment-corpus ===

=== AC assignment-semantics ===
Intent: Assignment leaves the original value intact, and plain assignment uses every right-hand output while update uses only the first.
Suite: scoped

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


original = {"a": {"b": 1}}
assert run("(.a.b |= 3), .", original) == [{"a": {"b": 3}}, original]
assert run("(.a, .b) = range(3)", None) == [{"a": n, "b": n} for n in range(3)]
assert run("(.a, .b) |= range(3)", None) == [{"a": 0, "b": 0}]
=== END AC assignment-semantics ===

## User Acceptance

- None.

## Guardrails

- Preserve output order and multiplicity of the right-hand side.
- Do not mutate values visible to other references.
- Do not modify any file under `sources/`.
