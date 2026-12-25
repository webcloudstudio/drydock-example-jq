---
drydock_blueprint_id: 557ed9c5-d8a3-4601-ad70-55e07b47048d
drydock_core_id: 557ed9c5-d8a3-4601-ad70-55e07b47048d
---
# FEATURE: Assignment

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Plain, update, arithmetic and alternative assignment over path expressions, plus map_values. |
| Depends On  | FEATURE-Paths.md |
| Provides    | jq assignment operators |
| Phase       | 1 |

## Purpose

Story PATH-002 adds `=`, `|=`, `+=`, `-=`, `*=`, `/=`, `%=`, `//=` and `map_values`. Every left side is a path expression evaluated in path mode, as defined by FEATURE-Paths.md. Operator arithmetic uses `jqi.ops.binary`.

## Behavior

| Form | Rule |
|------|------|
| `a = b` | Evaluate `b` against the original input. For each output `$v`, set every path of `a` to `$v` and emit one result. If `b` produces nothing, emit nothing. |
| `a \|= f` | Take the paths of `a` against the input. At each path, in order, apply `f` to the current value and use only its first output. Paths where `f` produced nothing are collected and deleted together after all updates. |
| `a op= b` for `+ - * / %` | Evaluate `b` against the original input. For each output `$v`, perform `a \|= . op $v` and emit one result. |
| `a //= b` | Evaluate `b` against the original input. For each output `$v`, perform `a \|= . // $v`. |
| `map_values(f)` | Defined as `.[] \|= f`. |

- `f` is not evaluated past its first output, so a later error in `f` is not raised.
- A left side that is not a valid path expression raises the same catchable path errors as `path`.
- Writing through negative indices, fractional indices, slices and missing containers follows the `setpath` and path rules of FEATURE-Paths.md, including its error messages.
- The update may be native or written in ordinary jq. The private `$$$$` syntax in `sources/builtin.jq` is not part of the language and stays a compile error.

## Programmatic Acceptance

=== AC path002-corpus ===
Intent: The corpus assignment and map_values programs that need only paths, control flow and earlier features produce the upstream outputs.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r"^(?:"
    r'\.message = "goodbye"'
    r"|\.foo = \.bar"
    r"|\.foo \|= \.\+1"
    r"|\.\[\] \+= 2, \.\[\] \*= 2, \.\[\] -= 2, \.\[\] /= 2, \.\[\] %=2"
    r"|\.foo \+= \.foo"
    r'|\.\[0\]\.a \|= \{"old":\., "new":\(\.\+1\)\}'
    r"|def inc\(x\): x \|= \.\+1; inc\(\.\[\]\.a\)"
    r'|\.\[\] \| try \(getpath\(\["a",0,"b"\]\) \|= 5\) catch \.'
    r"|\(\.\[\] \| select\(\. >= 2\)\) \|= empty"
    r"|\.\[\] \|= select\(\. % 2 == 0\)"
    r"|\.foo\[1,4,2,3\] \|= empty"
    r"|\.\[2\]\[3\] = 1"
    r"|\.foo\[2\]\.bar = 1"
    r"|try \(\(map\(select\(\.a == 1\)\)\[\]\.b\) = 10\) catch \."
    r"|try \(\(map\(select\(\.a == 1\)\)\[\]\.a\) \|= \.\+1\) catch \."
    r"|def x: \.\[1,2\]; x=10"
    r"|\.\[\] = 1"
    r"|map_values\(\.\+1\)"
    r"|\.\[-[12]\] = 5"
    r"|try \(\.foo\[-[12]\] = 0\) catch \."
    r"|try \(\.\[999999999\] = 0\) catch \."
    r'|\.\[2:4\] = \(\[\], \["a","b"\], \["a","b","c"\]\)'
    r'|\(\.a as \$x \| \.b\) = "b"'
    r"|\. \|= try \. catch \."
    r"|\. \|= try 2(?: catch 3)?"
    r'|\{foo: "bar"\} \| \.foo \|= \.\?'
    r"|\.\[\] //= \.\[0\]"
    r"|\[range\(5\)\] \| \.\[1\.1\] = 5"
    r'|try \("foobar" \| \.\[1\.5:3\.5\] = "xyz"\) catch \.'
    r'|try \(\[range\(10\)\] \| \.\[1\.5:3\.5\] = \["xyz"\]\) catch \.'
    r"|\(\.\[\{\}\] = 0\)\?"
    r"|\.\[\] \| \.error = \"no, it's OK\""
    r"|\[\{a:1\}\] \| \.\[\] \| \.a=999"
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
=== END AC path002-corpus ===

=== AC path002-semantics ===
Intent: Updates keep only the first output and delete empty paths together; plain and compound forms emit once per right-side output; an invalid left side is a runtime error.

import json
import subprocess

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]

values = [0, 1, 2, 3]
code, out = run(".a[] |= (if . % 2 == 0 then empty else ., 99 end)", {"a": values})
assert code == 0
assert out == [{"a": [v for v in values if v % 2]}]

shared = 7
code, out = run("(.a, .b) = .c", {"c": shared})
assert code == 0
assert out == [{"a": shared, "b": shared, "c": shared}]

base = 10
code, out = run(".a += (1, 2)", {"a": base})
assert code == 0
assert out == [{"a": base + 1}, {"a": base + 2}]

code, out = run(".a //= 5", {"a": False})
assert code == 0
assert out == [{"a": 5}]

code, out = run("(. + 1) = 2", 1)
assert code == 5
assert out == []
=== END AC path002-semantics ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and multiplicity, including outputs written before a runtime error.
- Do not modify any file under `sources/`.
