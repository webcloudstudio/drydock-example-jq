---
drydock_blueprint_id: 385ba3c2-37fd-4f7c-90b7-9b003b360569
drydock_core_id: 385ba3c2-37fd-4f7c-90b7-9b003b360569
---
# FEATURE: Conditionals

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | if/elif/else, error, try/catch and the optional operator with jq generator semantics. |
| Depends On  | FEATURE-Functions.md |
| Provides    | jq conditionals and error handling |
| Phase       | 1 |

## Purpose

Add branching and run-time error handling to the generator evaluator.

## Conditionals

- `if c then a elif d then b else e end` evaluates `c` against the input. It runs the branch once for each output of `c`, in order.
- Only `false` and `null` are falsy.
- Each branch receives the original input of the `if`.
- A missing `else` is identity.
- A condition with no output produces no output.

## Errors

- `error` raises its input value. `error(msg)` is `msg | error`.
- Any jq value can be raised: string, number, boolean, null, array or object.
- A caught null error reaches the handler as `null`.
- An uncaught error writes a diagnostic to stderr and exits `5`. Outputs already written are kept.

## try, catch and `?`

- `try E catch H` yields the outputs of `E` until `E` raises. It then stops `E`, keeps the earlier outputs, and runs `H` with the error value as input. `E` is not resumed.
- `try E` without `catch` behaves as `catch empty`. `E?` is `try E`.
- Only errors raised while producing the outputs of `E` are caught. An error raised by a filter downstream of the `try` passes through it, even though `E` is still suspended.
- Errors raised inside `H` are not caught by the same `try`.
- Run-time errors raised by operators and indexing are catchable, and the handler receives the message string.
- `try` never catches a label break or a halt. Later stories that add these signals must keep them distinct from errors.

## Evaluation modes

`if`, `try` and `?` work in both value mode and path mode. In path mode the condition and the handler input are ordinary values, and the chosen branch keeps the path. FEATURE-Paths.md exercises this through `path`.

## Prelude

`sources/builtin.jq` definitions that use `if` may now be written in jq. `select` may stay as delivered.

## Corpus coverage

The scoped criterion covers conditional, try/catch and error cases that need no later capability, including `def fac` and the operator error messages caught with `try`. Cases using assignment, conversion builtins, `$__loc__` or generator-control builtins belong to the stories that deliver those.

## Programmatic Acceptance

Intent: try keeps earlier outputs, stops its body at the first error and hands the error value to the handler, and an error downstream of the try is uncaught and exits 5.
Intent: The payload with a null inside and the downstream error checked by exit 5 show that the handler receives the whole error value and the downstream error is not caught.

=== AC ctl001-try-boundaries ===
"""
Intent: try keeps earlier outputs, stops its body at the first error and hands the error value to the handler; an error downstream of the try is uncaught and exits 5.
Intent: The payload with a null inside shows that the handler receives the whole error value unchanged, and the downstream error checked by exit 5 shows that it is not caught.
"""

import json
import subprocess
import sys

payload = {"a": [1, None]}
cases = [
    ("[try (1, error(2), 3) catch (. + 10)]", None, [[1, 12]]),
    ("[(1, error(2), 3)?]", None, [[1]]),
    ("try error(.) catch .", payload, [payload]),
    ("[if 1, false then 2 end]", 9, [[2, 9]]),
]
for program, value, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    observed = [json.loads(line) for line in result.stdout.split("\n") if line]
    assert observed == expected, (program, observed)

outside = "try (1, 2) catch 7 | if . == 2 then error(.) else . end"
result = subprocess.run(["./jq", "-c", outside], input="null\n", capture_output=True, text=True, timeout=30)
print(result.returncode, result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 5, result.returncode
assert [json.loads(line) for line in result.stdout.split("\n") if line] == [1]
=== END AC ctl001-try-boundaries ===

Intent: Empty conditions, missing else, null errors and compile errors each follow the story's rules, and the fixtures sit on those boundaries so a wrong rule changes the output or the exit code.
Intent: The empty condition, missing else, null error and unclosed if each hit one boundary rule, so a wrong rule changes the output or the exit code.

=== AC ctl001-corpus-conditionals ===
"""
Intent: Empty conditions, missing else, null errors and compile errors each follow the story's rules; the fixtures sit on those boundaries so a wrong rule changes the output or the exit code.
Intent: An empty condition yields no output, a missing else is identity, a null error reaches the handler as null, and an unclosed if must exit 3 rather than 5.
Probe: the corpus selector matches at least one case in sources/jq.test. It is read in process through the harness parser before any build runs, and the harness is not launched.
"""

import json
import re
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r'^\[\.\[\] \| if \.(foo|baz) then|^\[if (1|empty|null|true|false|error)|^\[-if true|^\{x: if true|^if true then \[\.\] else|^\[\.\[\]\|try if|^\[\.\[\]\|\(\.a, \.a\)\?\]$|^\[\[\.\[\]\|\[\.a,\.a\]\]\?\]$|^try error\(0\) // 1$|^1, try error\(2\), 3$|^1 \+ try 2 catch 3|^\[-try \.\]$|^try -\.\? catch|^\{x: try 1,|^\.\[\] \| try error catch \.$|^map\(try \.a\[\]|^try \["OK", \(\.\[\] \| error\)\]|^"foo" \| try |^\.\[\]\|\(try |^try \(\["hi","ho"\]|^try \(try error catch|^try \(\(try error catch|^def fac:|^try \(1/|^try \(0/0\)|^try \(1%|^try -\. catch|^try \(\.-\.\)|^try \(\. \* 1000000000\)|^try \("foobar" \| \.\[1\.5\]\)'

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
matched = [case for case in cases if re.search(SELECT, case.program)]
print(f"selector matched {len(matched)} corpus cases")
assert len(matched) > 0, SELECT


def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=30)
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


def outputs(result):
    return [json.loads(line) for line in result.stdout.split("\n") if line]


checks = [
    ("[if empty then 1 else 2 end]", None, [[]]),
    ("[if null then 1 end]", 5, [[5]]),
    ("{x: (if true then 1 else 2 end)}", None, [{"x": 1}]),
    ("[try error(null) catch .]", None, [[None]]),
    ('[try error("x") catch . + "!"]', None, [["x!"]]),
]
for program, value, expected in checks:
    result = run(program, value)
    assert result.returncode == 0, (program, result.returncode)
    assert outputs(result) == expected, (program, outputs(result))

result = run("if 1 then 2", None)
assert result.returncode == 3, result.returncode
=== END AC ctl001-corpus-conditionals ===

## User Acceptance

- None.

## Guardrails

- Never catch an error raised downstream of a `try`.
- Never let `try` or `?` catch a label break or a halt.
- Preserve outputs produced before an error.
- Keep run-time errors (exit `5`) distinct from compile errors (exit `3`).
