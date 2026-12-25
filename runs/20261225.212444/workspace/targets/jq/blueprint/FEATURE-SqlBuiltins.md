# FEATURE: SQL-Style Operators and Builtin Discovery

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | INDEX, JOIN and IN operators and the builtins listing. |
| Provides    | sql-builtins |

## Purpose

Provide the SQL-style operators and let a program list the available builtins. Evidence: `sources/jq-manual.txt` entries "SQL-Style Operators" and `builtins`; `sources/builtin.jq` (SQL-ish operators).

## Behavior

The operators have the definitions in `sources/builtin.jq`:

- `INDEX(stream; idx_expr)` builds an object keyed by `idx_expr | tostring`. A later row replaces an earlier row with the same key.
- `INDEX(idx_expr)` is `INDEX(.[]; idx_expr)`.
- `JOIN($idx; idx_expr)` collects `[., $idx[idx_expr]]` for each element of the input into one array.
- `JOIN($idx; stream; idx_expr)` streams `[., $idx[idx_expr]]` for each stream value.
- `JOIN($idx; stream; idx_expr; join_expr)` pipes each such pair through `join_expr`.
- `IN(s)` is `any(s == .; .)`.
- `IN(src; s)` is `any(src == s; .)`.

`builtins` produces one array of `name/arity` strings, one for every public function in the builtin registry. This covers native builtins and builtins defined in jq. Names that start with `_` are omitted. Every listed entry resolves at compile time with that arity, and each entry appears once.

## Programmatic Acceptance

=== AC sql-corpus ===
Intent: The corpus cases for INDEX, JOIN, IN and builtin discovery pass.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(INDEX|JOIN|IN\(|builtins)|\|IN\(range|builtins\[\]"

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
print(tally)
assert sum(tally.values()) > 0, SELECT
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC sql-corpus ===

=== AC sql-arities ===
Intent: Every INDEX, JOIN and IN arity yields the pairs and truth values derived from the inputs.
Requires: executable=python3; scope=test

import json
import os
import subprocess

jq = os.path.abspath("jq")


def run(program, value):
    result = subprocess.run(
        [jq, "-c", program],
        input=json.dumps(value) + "\n",
        capture_output=True,
        text=True,
        timeout=20,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


rows = [{"id": 1, "n": "a"}, {"id": 2, "n": "b"}, {"id": 1, "n": "c"}]
assert run("INDEX(.id)", rows) == [{str(r["id"]): r for r in rows}]

table = {"1": "one", "2": "two"}
keys = [1, 2, 3]
pairs = [[k, table.get(str(k))] for k in keys]
idx = json.dumps(table)
assert run(f"JOIN({idx}; tostring)", keys) == [pairs]
assert run(f"JOIN({idx}; .[]; tostring)", keys) == pairs
assert run(f"JOIN({idx}; .[]; tostring; {{k: .[0], v: .[1]}})", keys) == [
    {"k": k, "v": v} for k, v in pairs
]

members = (2, 3)
assert run("[.[] | IN(2, 3)]", keys) == [[k in members for k in keys]]
assert run("[IN(.[]; 3, 4), IN(.[]; 7)]", keys) == [[True, False]]
=== END AC sql-arities ===

=== AC sql-builtins-resolve ===
Intent: builtins lists unique public name/arity entries, and every listed entry compiles.
Requires: executable=python3; scope=test

import json
import os
import subprocess

jq = os.path.abspath("jq")


def run(program):
    result = subprocess.run(
        [jq, "-c", program], input="null\n", capture_output=True, text=True, timeout=20
    )
    print(result.returncode, result.stderr)
    assert result.returncode == 0, result.returncode
    return json.loads(result.stdout)


names = run("builtins")
assert len(names) == len(set(names))
assert not [n for n in names if n.startswith("_")]
required = {
    "INDEX/1", "INDEX/2", "JOIN/2", "JOIN/3", "JOIN/4", "IN/1", "IN/2",
    "length/0", "map/1", "path/1", "empty/0", "halt_error/0", "halt_error/1",
}
assert required <= set(names), required - set(names)

calls = []
for entry in names:
    name, arity = entry.rsplit("/", 1)
    count = int(arity)
    calls.append(name if count == 0 else name + "(" + ";".join(["."] * count) + ")")
assert run("if false then (" + ", ".join(calls) + ") else true end") is True
=== END AC sql-builtins-resolve ===

## User Acceptance

- None.

## Guardrails

- `builtins` must be derived from the registry, not from a separately maintained list.
- Names beginning with `_` must not be listed.
