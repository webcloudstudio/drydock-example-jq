---
drydock_blueprint_id: ae550fcc-663f-4de6-b060-0921908f9cab
drydock_core_id: ae550fcc-663f-4de6-b060-0921908f9cab
---
# FEATURE: SQL-Style Operators

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Provide every arity of INDEX, JOIN and IN. |
| Depends On  | FEATURE-EarlyExit.md, FEATURE-Conversions.md |
| Provides    | jq-sql-operators |
| Phase       | 1 |

## Purpose

Provide the SQL-style operators of `sources/jq-manual.txt` exactly as `sources/builtin.jq` defines them.

## Trigger

A program calls `INDEX`, `JOIN` or `IN`.

## Behavior

Add these definitions to the prelude (`jqi.prelude`):

```
def INDEX(stream; idx_expr):
  reduce stream as $row ({}; .[$row|idx_expr|tostring] = $row);
def INDEX(idx_expr): INDEX(.[]; idx_expr);
def JOIN($idx; idx_expr):
  [.[] | [., $idx[idx_expr]]];
def JOIN($idx; stream; idx_expr):
  stream | [., $idx[idx_expr]];
def JOIN($idx; stream; idx_expr; join_expr):
  stream | [., $idx[idx_expr]] | join_expr;
def IN(s): any(s == .; .);
def IN(src; s): any(src == s; .);
```

- `INDEX` keys each row by the `tostring` of its index expression. A later row with the same key replaces an earlier one.
- `JOIN/2` collects its pairs into one array. `JOIN/3` and `JOIN/4` emit a stream.
- `IN` returns one boolean and stops at the first match.

## Reads

`reduce`, `any/2`, assignment through `_assign` or its existing equivalent, and `tostring`.

The `.[...] = $row` form in `INDEX` needs plain assignment, which `FEATURE-Assignment.md` owns and which is not a declared dependency of this story. If it is not available when this story is built, define `INDEX/2` with `setpath([$row|idx_expr|tostring]; $row)`, which gives the same result for string keys.

## Writes

Values on the output stream only.

## Programmatic Acceptance

=== AC sql-corpus ===
Intent: The corpus INDEX, JOIN and IN(range) cases pass through the supplied harness.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^INDEX\(|^JOIN\(|IN\(range"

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
=== END AC sql-corpus ===

=== AC sql-arities ===
Intent: The arities the corpus does not reach, INDEX/1, JOIN/3, JOIN/4, IN/1 and IN/2, follow the reference definitions.

import json
import subprocess
import sys

ref = [{"id": "a", "n": 1}, {"id": "b", "n": 2}]
rows = [{"id": "b"}, {"id": "z"}]
data = {"ref": ref, "rows": rows}
by_id = {row["id"]: row for row in ref}


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program],
        input=json.dumps(value),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run("INDEX(.id)", ref) == [by_id]
pairs = [[row, by_id.get(row["id"])] for row in rows]
assert run("JOIN(INDEX(.ref[]; .id); .rows[]; .id)", data) == pairs
joined = [(by_id.get(row["id"]) or {}).get("n") for row in rows]
assert run("JOIN(INDEX(.ref[]; .id); .rows[]; .id; .[1].n)", data) == joined
values = [1, 2, 3, 4]
assert run("[.[] | IN(2,3)]", values) == [[v in (2, 3) for v in values]]
assert run("IN(.a[]; .b[])", {"a": [1, 2], "b": [2]}) == [True]
=== END AC sql-arities ===

## User Acceptance

- None.

## Guardrails

- Keep the definitions equivalent to `sources/builtin.jq`.
