---
drydock_blueprint_id: fe3c8c29-d25a-4150-bd13-d45a9d21e216
drydock_core_id: fe3c8c29-d25a-4150-bd13-d45a9d21e216
---
# FEATURE: Stream Predicates and SQL-style Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide any, all, IN, INDEX, and JOIN as defined in jq's builtin source. |

## Purpose

Test streams and build or join indexes, using the definitions in `sources/builtin.jq`.

## Behavior

- `all(generator; condition)` is `isempty(generator|condition and empty)`.
- `any(generator; condition)` is `isempty(generator|condition or empty)|not`.
- `all(condition)` and `any(condition)` apply to `.[]`. `all` and `any` use `.` as the condition.
- An empty input gives `true` for `all` and `false` for `any`.
- Both stop at the first deciding value. Later errors and endless generators are never reached.
- `IN(s)` is `any(s == .; .)`. `IN(src; s)` is `any(src == s; .)`.
- `INDEX(stream; idx_expr)` builds an object with `reduce stream as $row ({}; .[$row|idx_expr|tostring] = $row)`. `INDEX(idx_expr)` uses `.[]` as the stream.
- `JOIN($idx; idx_expr)` is `[.[] | [., $idx[idx_expr]]]`.
- `JOIN($idx; stream; idx_expr)` is `stream | [., $idx[idx_expr]]`.
- `JOIN($idx; stream; idx_expr; join_expr)` is `stream | [., $idx[idx_expr]] | join_expr`.

## Programmatic Acceptance

=== AC predicates-corpus-slice ===
Intent: The corpus cases for any, all, IN, INDEX, and JOIN all pass.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\. as \$dot\|(any|all)\(|^(any|all)\(|^\[any,all\]|INDEX\(|JOIN\(|IN\(range|^walk\(select\(IN"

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
=== END AC predicates-corpus-slice ===

=== AC predicates-join-and-short-circuit ===
Intent: any and all stop on endless streams, and each JOIN arity and one-argument INDEX follow their definitions.

import json
import subprocess
import sys

index = {"a": 1, "b": 2}
rows = [{"k": "a"}, {"k": "b"}]
keys = list(index)
pairs = [[key, index[key]] for key in keys]
literal = json.dumps(index)
cases = [
    ("any(1 | repeat(.); . == 1)", None, True),
    ("all(1 | repeat(.); . != 1)", None, False),
    ("INDEX(.k)", rows, {row["k"]: row for row in rows}),
    (literal + " as $idx | JOIN($idx; .)", keys, pairs),
    (literal + " as $idx | [JOIN($idx; .[]; .)]", keys, pairs),
    (literal + " as $idx | [JOIN($idx; .[]; .; .[1])]", keys, list(index.values())),
    ("[IN(.[]; 2, 3)]", [1, 2], [True]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value) + "\n",
        capture_output=True, text=True, timeout=30,
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    assert json.loads(result.stdout) == expected, (program, result.stdout)
=== END AC predicates-join-and-short-circuit ===

## User Acceptance

- None.

## Guardrails

- `any` and `all` must short-circuit.
- Use the definitions in `sources/builtin.jq`; do not read that file at run time.
