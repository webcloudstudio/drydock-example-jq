---
drydock_blueprint_id: 94d94360-4444-43fc-a859-8e2494018efa
drydock_core_id: 94d94360-4444-43fc-a859-8e2494018efa
---
# FEATURE: Pattern Alternatives

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | The destructuring alternative operator `?//`. |
| Depends On  | FEATURE-Bindings.md, FEATURE-Errors.md |
| Provides    | jqlang.pattern-alternatives |
| Phase       | 1 |

## Purpose

Let one binding accept inputs of several shapes by trying patterns in order.

## Behavior

`expr as p1 ?// p2 ?// ... ?// pN | body`, handled separately for each output of `expr`:

1. Try `p1`, then run `body`.
2. If matching the pattern raises, or `body` raises, abandon that alternative and try the next one with the same value.
3. Errors from the final alternative propagate as ordinary errors.
4. Outputs already produced by an abandoned alternative stay produced.
5. When an alternative completes without error, no later alternative is tried.

Further rules:

- Every variable named by any alternative is in scope in `body`. Names the current alternative does not set are `null`, including names a failed earlier alternative had set.
- Errors raised while evaluating `expr` are not intercepted.
- Label breaks and halts are not errors and never advance to the next alternative.
- `?//` is valid wherever `sources/parser.y` accepts `Patterns`.

## Programmatic Acceptance

=== AC pattern-alternatives-body-error ===
Intent: A body error in the first alternative advances to the second and resets the first alternative's variable to null.

import json
import subprocess

number = 3
program = '.[] as [$a] ?// [$b] | if $a != null then error("x") else {$a, $b} end'
result = subprocess.run(
    ["./jq", "-c", program],
    input=json.dumps([[number]]),
    capture_output=True,
    text=True,
)
print(result.stdout, result.stderr)
assert result.returncode == 0, result.returncode
values = [json.loads(line) for line in result.stdout.splitlines()]
assert values == [{"a": None, "b": number}], values
=== END AC pattern-alternatives-body-error ===

## User Acceptance

- None.

## Guardrails

- Preserve generator ordering, multiplicity, backtracking and partial-output runtime behavior.
- Do not modify any file under `sources/`.
