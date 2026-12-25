---
drydock_blueprint_id: 76fa38b7-42c2-4ded-a112-7cacc4420e07
drydock_core_id: 76fa38b7-42c2-4ded-a112-7cacc4420e07
---
# FEATURE: SQL Operators and Builtin Discovery

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | The SQL-style operators INDEX, JOIN and IN, and the builtins listing. |
| Depends On  | FEATURE-CollectionBuiltins.md, FEATURE-Conversion.md, FEATURE-EvalCore.md |
| Provides    | jq INDEX JOIN IN builtins |
| Phase       | 1 |

## Purpose

Provide the SQL-style operators and let a program discover which builtins exist.

## Trigger

A jq program run by `./jq -c` calls `INDEX`, `JOIN`, `IN` or `builtins`.

## Behavior

Define these forms in the jq prelude exactly as `sources/builtin.jq` does:

| Builtin | Result |
|---|---|
| `INDEX(stream; idx_expr)` | An object mapping `idx_expr \| tostring` to each row; a later row replaces an earlier one. |
| `INDEX(idx_expr)` | `INDEX(.[]; idx_expr)`. |
| `JOIN($idx; idx_expr)` | One array of `[row, $idx[idx_expr]]` pairs over `.[]`. |
| `JOIN($idx; stream; idx_expr)` | One `[row, match]` pair per row of `stream`. |
| `JOIN($idx; stream; idx_expr; join_expr)` | Each pair piped through `join_expr`. |
| `IN(s)` | Whether `.` equals any output of `s`. |
| `IN(src; s)` | Whether any output of `src` equals any output of `s`. |

`builtins/0` returns one array of `name/arity` strings.

- Derive it at run time from the live builtin registry and the prelude definitions, so builtins added later appear without a hand-kept list.
- List each name and arity pair once.
- Omit every name that begins with an underscore.
- Do not include functions defined by the user program.

## Programmatic Acceptance

=== AC sql-discovery-corpus ===
Intent: The corpus cases that use INDEX, JOIN, IN and builtins pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"INDEX|JOIN|IN\(|builtins"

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
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC sql-discovery-corpus ===

=== AC join-forms ===
Intent: The JOIN arities the corpus does not reach pair each row with its index match and apply the join expression.
Requires: executable=python3; scope=test

import json
import subprocess
import sys

index = {"a": 1}
rows = ["a", "b"]
lookup = json.dumps(index)
pairs = [[row, index.get(row)] for row in rows]
cases = [
    (f"JOIN({lookup}; .)", [pairs]),
    (f"JOIN({lookup}; .[]; .)", pairs),
    (f"JOIN({lookup}; .[]; .; .[1])", [pair[1] for pair in pairs]),
]
for program, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(rows), capture_output=True, text=True
    )
    print(program, result.returncode, result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    actual = [json.loads(line) for line in result.stdout.splitlines()]
    assert actual == expected, actual
=== END AC join-forms ===

=== AC builtins-listing ===
Intent: builtins lists each arity separately, has no duplicates or underscore names, and excludes user functions.
Requires: executable=python3; scope=test

import json
import subprocess
import sys

result = subprocess.run(
    ["./jq", "-c", "def zz_probe: 1; builtins"], input="null", capture_output=True, text=True
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
names = json.loads(result.stdout)
required = {"all/0", "all/1", "all/2", "INDEX/1", "INDEX/2", "JOIN/2", "JOIN/3", "JOIN/4", "IN/1", "IN/2"}
assert required <= set(names), required - set(names)
assert len(names) == len(set(names)), "duplicate entries"
assert not [name for name in names if name.startswith("_")]
assert "zz_probe/0" not in names
=== END AC builtins-listing ===

## User Acceptance

- None.

## Guardrails

- Do not maintain a separate hand-written list of builtin names for `builtins`.
- Do not modify any file under `sources/`.
