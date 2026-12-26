---
drydock_blueprint_id: a0100def-f0df-49b4-be56-19cb5480dd88
drydock_core_id: a0100def-f0df-49b4-be56-19cb5480dd88
---
# FEATURE: Errors

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | The jq error model: raising with `error`, handling with `try`/`catch` and `?`, and uncaught runtime errors. |
| Depends On  | FEATURE-Conditionals.md, FEATURE-Strings.md |
| Provides    | jqlang.errors |
| Phase       | 1 |

## Purpose

Give every filter one error channel that carries any jq value, can be handled by the program, and otherwise ends the run with exit `5`.

## Behavior

### Raising

- A jq error carries an arbitrary jq value: string, number, boolean, null, array or object.
- `error` raises its input as the error value.
- `error(msg)` is `msg | error`. When `msg` produces nothing, nothing is raised.
- Built-in type errors (indexing, iteration, arithmetic, negation) are the same kind of error, with a string value.

### Handling

- `try a catch b` yields the outputs of `a`. If producing an output of `a` raises, `a` is abandoned and `b` runs with the error value as its input. Outputs of `b` become outputs of the whole expression.
- Outputs of `a` produced before the raise are kept.
- Only errors raised while producing outputs of `a` are caught. An error raised downstream of a yielded value passes through, including when the consumer later resumes `a` for more values. The handler boundary is therefore re-established on each resumption and is never active while a value is with the consumer.
- An error raised inside `b` propagates outward.
- `try a` and `a?` use `empty` as the handler.
- The optional access forms (`.foo?`, `.[]?`, `.[x]?`) keep the behavior defined by FEATURE-Access.md.
- Operand precedence of `try` and `catch` follows `sources/parser.y`: `1 + try 2 catch 3 + 4` is `7`.

### Signals that are not errors

Label breaks and halts are separate control signals. `try`, `catch` and `?` never intercept them. Only jq errors are caught.

### Uncaught errors

- Outputs written before the error stay on stdout.
- A diagnostic is written to stderr and the run exits `5`. The wording is never compared.
- An uncaught error whose value is `null` produces no output: it ends the evaluation of that input with no diagnostic. A caught `null` error reaches the handler as `null`.

### Error message values

Programs observe error strings through `catch`, so type errors use the forms the corpus states, for example:

- `string ("foo") cannot be negated`
- `<a> and <b> cannot be subtracted`
- `number (1) and number (0) cannot be divided because the divisor is zero`
- `number (1) and number (0) cannot be divided (remainder) because the divisor is zero`
- `Cannot index number with string ("a")`
- `Repeat string result too long`

Each `<a>` is a type name followed by the value's compact JSON in parentheses. When that JSON text is longer than 29 UTF-8 bytes, it is truncated:

1. The closing delimiter is `"`, `]` or `}` when the text starts with `"`, `[` or `{`, and empty otherwise.
2. Keep the first 26 bytes, or 25 when there is a closing delimiter, cutting back to a whole codepoint.
3. Append `...` and the closing delimiter.

## Deferred corpus coverage

The corpus case that combines `map` with `try .a[] catch .` needs the prelude from FEATURE-Functions.md, which this story does not depend on. It belongs to a later story that has both capabilities, and no later than the robustness integration.

## Programmatic Acceptance

=== AC errors-corpus ===
Intent: try, catch and ? handle raised errors, keep outputs produced before a raise, and report the documented message values.

import json
import subprocess
import sys


def run(program, text):
    result = subprocess.run(
        ["./jq", "-c", program], input=text, capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    return result


result = run('try error("x") catch .', "null\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == "x", result.stdout

result = run('[(1, error("x"), 2)?]', "null\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == [1], result.stdout

result = run("1 + try 2 catch 3 + 4", "null\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == 7, result.stdout

result = run("try -. catch .", json.dumps("foo") + "\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == 'string ("foo") cannot be negated', result.stdout

result = run('try (1 | .a) catch .', "null\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == 'Cannot index number with string ("a")', result.stdout

result = run("try (1 / 0) catch .", "null\n")
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == (
    "number (1) and number (0) cannot be divided because the divisor is zero"
), result.stdout
=== END AC errors-corpus ===

=== AC errors-boundary ===
Intent: An inner try does not catch an error raised downstream after it resumes, and an uncaught error keeps earlier outputs and exits 5.
Requires: executable=python3; scope=test

import json
import subprocess

word = "down"
program = (
    'try ((try (1, 2) catch "inner") | if . == 2 then error("'
    + word
    + '") else . end) catch .'
)
result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
assert result.returncode == 0, result.returncode
values = [json.loads(line) for line in result.stdout.splitlines()]
assert values == [1, word], values

uncaught = '1, error("' + word + '"), 2'
result = subprocess.run(["./jq", "-c", uncaught], input="null", capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
assert result.returncode == 5, result.returncode
values = [json.loads(line) for line in result.stdout.splitlines()]
assert values == [1], values
=== END AC errors-boundary ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking and partial-output runtime behavior.
- Keep compile failures (exit `3`) distinct from runtime failures (exit `5`).
- Diagnostics go to stderr only.
- Do not modify any file under `sources/`.
