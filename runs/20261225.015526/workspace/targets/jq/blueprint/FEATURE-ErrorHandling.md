---
drydock_blueprint_id: 6bd4147e-d5c1-4b92-b84a-7f1f6af2d5c3
drydock_core_id: 6bd4147e-d5c1-4b92-b84a-7f1f6af2d5c3
---
# FEATURE: Error Handling

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Raise errors with error, and catch or suppress them with try, catch and ?. |
| Depends On  | FEATURE-Interpolation.md, FEATURE-Conditionals.md |
| Provides    | jq-try-catch |
| Phase       | 1 |

## Purpose

Implement `error`, `error(msg)`, `try A catch B`, `try A` and the `?` operator.

## Raising

- `error` and `error(msg)` are native builtins. `error` raises `jqi.errors.JqError` carrying its input. `error(msg)` raises with the first output of `msg`; if `msg` yields nothing, so does `error(msg)`.
- An error carries any jq value.
- An uncaught error stops processing and exits 5, as FEATURE-EntryPoint.md defines, except for a `null` error.
- An uncaught `null` error ends evaluation of the current input with no diagnostic and no failure status. Values already written stay written, and later inputs are still processed. The entry point is extended to treat it this way.

## Catching

- `try A catch B` yields the outputs of `A`. When `A` raises, `B` runs with the error value as its input, its outputs are yielded, and `A` is not resumed.
- Values `A` yielded before the error stay delivered.
- Only errors raised by `A` are caught. An error raised downstream, while a consumer processes a value that `A` yielded, passes through. The evaluator therefore protects only the step that pulls the next value from `A`, and yields outside that protection.
- An error raised by `B` propagates to the next enclosing handler.
- `try A` and `A?` yield nothing on an error.
- A caught `null` error is caught like any other: `try error catch .` on `null` yields `null`.
- Only `JqError` is caught. The signals used for `break` and `halt`, and internal interpreter failures, are never caught. Later stories raise those with types outside the `JqError` hierarchy.

## Error Messages

Catch handlers make messages observable, so messages raised by earlier access and arithmetic operations must match the corpus, for example `Cannot index number with string ("a")`. Values embedded in messages are rendered by `jqi.errors.describe` where the corpus shows the truncated form.

## Deferred Coverage

Corpus `try` cases that need variables, functions, assignment, paths or other builtins run in the stories that add them.

## Programmatic Acceptance

=== AC flow-002-corpus ===
Intent: The corpus error, try, catch and optional cases that use only earlier constructs produce the specified streams.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r"^(?:"
    r'try \["OK", \(\.\[\] \| error\)\] catch \["KO", \.\]'
    r'|\[\.\[\]\|try if \. == 0 then error\("foo"\) .*'
    r"|\[\.\[\]\|\(\.a, \.a\)\?\]"
    r"|\[\[\.\[\]\|\[\.a,\.a\]\]\?\]"
    r"|\[if error then 1 else 2 end\?\]"
    r"|try error\(0\) // 1"
    r"|1, try error\(2\), 3"
    r"|1 \+ try 2 catch 3 \+ 4"
    r"|\[-try \.\]"
    r"|try -\.\? catch \."
    r"|try -\. catch \."
    r"|try \(\.-\.\) catch \."
    r"|\{x: try 1, y: try error catch 2, z: if true then 3 end\}"
    r"|\.\[\] \| try error catch \."
    r'|"foo" \| try \(\(try \. catch "caught too much"\) \| error\) catch "caught just right"'
    r"|\.\[\]\|\(try .*"
    r'|try \(\["hi","ho"\]\|\.\[\]\|\(try .*'
    r'|try \(\(?try error catch "inner catch .*'
    r"|try \((?:1/\.|1/0|0/0|1%\.|1%0)\) catch \."
    r'|try \("foobar" \| \.\[1\.5\]\) catch \.'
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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC flow-002-corpus ===

=== AC flow-002-boundaries ===
Intent: try keeps earlier values, carries any error value, ignores downstream errors, and an uncaught null error exits 0.

import json
import subprocess


def run(program, value=None):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


code, out = run('try (1, error("x"), 2) catch .')
assert code == 0
assert out == [1, "x"], out

payload = {"a": [1]}
code, out = run("try error(.) catch .", payload)
assert code == 0
assert out == [payload], out

code, out = run('[(1, error("x"), 2)?]')
assert code == 0
assert out == [[1]], out

code, out = run('(try (1, 2) catch "caught") | if . == 2 then error("boom") else . end')
assert code == 5, code
assert out == [1], out

code, out = run('error("x")')
assert code == 5, code
assert out == [], out

for program in ("error", "error(null)"):
    code, out = run(program)
    assert code == 0, (program, code)
    assert out == [], (program, out)
=== END AC flow-002-boundaries ===

## User Acceptance

- None.

## Guardrails

- Never catch errors raised outside the body of a `try`.
- Keep compile failures at exit 3 and runtime errors at exit 5.
- Preserve generator order and partial output.
- Do not modify any file under `sources/`.
