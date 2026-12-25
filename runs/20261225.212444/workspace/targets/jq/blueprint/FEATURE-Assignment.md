# FEATURE: Assignment

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Plain, update, arithmetic and alternative assignment through path expressions. |
| Depends On  | FEATURE-Paths.md |
| Provides    | assignment-operators |
| Phase       | 2 |

## Purpose

Implement `=`, `|=`, `+=`, `-=`, `*=`, `/=`, `%=` and `//=` over path expressions, following `sources/parser.y`, `sources/builtin.jq` and the manual section "Assignment".

## Behavior

### Plain assignment

- `lhs = rhs` evaluates `rhs` against the original input.
- For each `rhs` output it yields one result, with every `lhs` path of the original input set to that value.
- An empty `rhs` yields no result.

### Update assignment

`lhs |= f` follows `_modify` in `sources/builtin.jq`:

1. Visit the `lhs` paths in order.
2. Apply `f` to the current value at each path.
3. Keep only the first output of `f`.
4. Collect the paths where `f` produced nothing, and delete them together after all updates.

A label and break used internally to stop `f` after its first output must not be caught by a `try` inside `f`.

### Arithmetic and alternative assignment

- `a op= b` evaluates `b` against the original input, once per output, and applies `. op value` at each path of `a`.
- `a //= b` sets each path to `. // value`.

### Errors

Invalid path expressions and `setpath` failures raise the messages defined in FEATURE-Paths.md. They are catchable.

## Deferred Coverage

These cases need later builtins and run in a later integration:

- `.[] |= try tonumber`
- `try (def x: reverse; x=10) catch .`
- `.sum = add(.arr[])`
- `with_entries(.key |= "KEY_" + .)`

## Programmatic Acceptance

=== AC assign-corpus ===
Intent: The plain, update, arithmetic and alternative assignment cases of the supplied corpus pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(\.message = |\.foo (=|\|=|\+=) |\.\[\] (\+=|=|//=) |\.\[\] \|= select|def inc|\.\[2\]\[3\] = |try \(\.(foo)?\[(-|999)|\.\[-[12]\] = |\.\[2:4\] = |reduce range\(65540|\.\[0\]\.a \|=|\.\[\] \| try \(getpath|\(\.\[\] \| select|\.foo\[1,4,2,3\] \|=|\.foo\[2\]\.bar = |try \(\(map\(select|def x: \.\[1,2\]; x=10|\.\[\] \| \.error = |\[\{a:1\}\] \| \.\[\] \| \.a=|\. \|= try |\{foo: "bar"\} \| \.foo \|=|\(\.a as \$x \| \.b\) = |\(\.\. \| select|\(\.\[\{\}\] = 0\)\?|try \(\[range\(3\)\] \| \.\[nan\] = |\[range\(5\)\] \| \.\[1\.1\] = |try \("foobar" \| \.\[1\.5:3\.5\] = |try \(\[range\(10\)\] \| \.\[1\.5:3\.5\] = )'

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC assign-corpus ===

=== AC assign-manual ===
Intent: Assignment and update differ in the input of the right side and in multiplicity, and the original value is not mutated.

import json
import subprocess
import sys

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value),
                            capture_output=True, text=True, timeout=30)
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]

value = {"a": {"b": 10}, "b": 20}
assert run(".a = .b", value) == [{"a": 20, "b": 20}]
assert run(".a |= .b", value) == [{"a": 10, "b": 20}]
assert run("(.a, .b) = range(3)", None) == [{"a": n, "b": n} for n in range(3)]
assert run("(.a, .b) |= range(3)", None) == [{"a": 0, "b": 0}]
nested = {"a": {"b": {"c": 1}}}
assert run("(.a.b |= 3), .", nested) == [{"a": {"b": 3}}, nested]
assert run('(..|select(type=="boolean")) |= if . then 1 else 0 end',
           [True, False, [5, True]]) == [[1, 0, [5, 1]]]
=== END AC assign-manual ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering and multiplicity.
- Never mutate an input value shared with another output.
- Do not modify any file under `sources/`.
