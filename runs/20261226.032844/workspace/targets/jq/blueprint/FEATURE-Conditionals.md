---
drydock_blueprint_id: 2e4b1f50-075c-48c8-bdad-f4016367b192
drydock_core_id: 2e4b1f50-075c-48c8-bdad-f4016367b192
---
# FEATURE: Conditionals

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Conditionals, select, empty and the alternative operator. |
| Depends On  | FEATURE-Comparison.md |
| Provides    | jqlang.conditionals |
| Phase       | 1 |

## Purpose

Add branching over generators (story FLOW-001).

## Behavior

### `if`

- `if A then B elif C then D else E end` evaluates `A` against the input.
- For each output of `A`, in order, a truthy value yields all outputs of `B` and a falsy value continues with the next `elif` or `else`.
- Each branch and each `elif` condition receives the original input of the `if`.
- A missing `else` is identity.
- A condition with no outputs yields nothing.
- Errors from the condition or a branch propagate.
- The whole `if ... end` is a term: suffixes such as `[]` and unary minus apply to it.

### `empty`

`empty` yields no values.

### `select(f)`

`select(f)` behaves as `if f then . else empty end`: it yields its input once for each truthy output of `f`. It is available from this story on. FEATURE-Functions.md may later define it in the jq-source prelude without changing this behavior.

### `a // b`

- Yield every output of `a` that is neither `false` nor `null`, as `a` produces it.
- If `a` finishes without yielding any such value, yield all outputs of `b`, including falsy ones.
- Errors from `a` or `b` propagate; `//` suppresses nothing.
- `b` is not evaluated when `a` produced a truthy value.
- `//` is right-associative and binds looser than the other binary operators, as `sources/parser.y` declares.

`//=` belongs to FEATURE-Assignment.md, and `try`/`catch` to FEATURE-Errors.md.

## Programmatic Acceptance

=== AC flow-001-corpus ===
Intent: The interpreter evaluates the conditional, empty, alternative and keyword-key programs of this story.
Suite: scoped

import json
import subprocess

cases = [
    ("if true then [.] else 0 end", "1", [[1]]),
    ('[.[] | if . > 1 then "big" else "small" end]', "[1,2]", [["small", "big"]]),
    ("[1,2,empty]", "null", [[1, 2]]),
    ("{x: 1 + 2, y: false or true}", "null", [{"x": 3, "y": True}]),
    ("{if:0}", "null", [{"if": 0}]),
    ("[(false, null) // 7]", "null", [[7]]),
]
for program, data, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=data, capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC flow-001-corpus ===

=== AC flow-001-select-alternative ===
Intent: select repeats its input per truthy condition output, and the alternative operator filters falsy left values or falls back.

import json
import subprocess

cases = [
    ("[.[] | select(. >= 2)]", [1, 5, 3, 0, 7], [5, 3, 7]),
    ("[select(true, false, true)]", 4, [4, 4]),
    ("[(false, null, 1, 2) // 42]", None, [1, 2]),
    ("[(false, null) // (7, false)]", None, [7, False]),
    ("[empty // 42]", None, [42]),
    ("[(false, null, 1) | . // 42]", None, [42, 42, 1]),
    ("[if . then 1 end]", False, [False]),
]
for program, value, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True, timeout=10)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, program
    assert json.loads(result.stdout) == expected, program
=== END AC flow-001-select-alternative ===

=== AC flow-001-alternative-errors ===
Intent: Errors on the left of the alternative operator are not suppressed, and earlier outputs are kept.

import json
import subprocess

cases = [
    ("(1 / 0) // 42", []),
    ("(1, (1 / 0)) // 42", [1]),
]
for program, expected in cases:
    result = subprocess.run(["./jq", "-c", program], input="null", capture_output=True, text=True, timeout=10)
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 5, program
    assert [json.loads(line) for line in result.stdout.splitlines()] == expected, program
=== END AC flow-001-alternative-errors ===

## User Acceptance

- None.

## Guardrails

- Keep branches and the alternative operator lazy: yield each value as it is produced, never collect a whole stream first.
- Truthiness is jq's: only `false` and `null` are falsy.
