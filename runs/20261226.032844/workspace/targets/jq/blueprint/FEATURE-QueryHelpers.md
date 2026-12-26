---
drydock_blueprint_id: a468ad5a-ad69-41c7-94bc-b94c5f076ab4
drydock_core_id: a468ad5a-ad69-41c7-94bc-b94c5f076ab4
---
# FEATURE: Query Helpers, walk and builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | SQL-style operators, recursive walk and builtin introspection. |

## Purpose

Provide `INDEX`, `JOIN`, `IN`, `walk` and `builtins`.

## Definitions

Define these in the jq prelude exactly as `sources/builtin.jq` does:

- `INDEX(stream; idx_expr)` and `INDEX(idx_expr)`.
- `JOIN($idx; idx_expr)`, `JOIN($idx; stream; idx_expr)` and `JOIN($idx; stream; idx_expr; join_expr)`.
- `IN(s)` and `IN(src; s)`.
- `walk(f)`, which applies `f` to array elements and object values before the container itself. A multi-output `f` keeps the multiplicity that `map` and `map_values` give.

## builtins

`builtins` yields one array of strings in the form `name/arity`.

- Derive it from the native builtin registry and the prelude definitions, not from a separate handwritten list.
- Include every public builtin at each arity it supports.
- Omit every name that starts with `_` and every `@` format.
- List each entry once.
- Every listed entry resolves at compile time.

## Programmatic Acceptance

=== AC query-helpers-join-in ===
Intent: JOIN with a stream, JOIN with an index expression and IN over one and two arguments return the declared results.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value) + "\n", capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.splitlines()]


assert run('JOIN({"1": "one", "3": "three"}; .[]; tostring)', [1, 2, 3]) == [[1, "one"], [2, None], [3, "three"]]
assert run("IN(1, 2)", 2) == [True]
assert run("IN(1, 2)", 5) == [False]
assert run("IN(.; 1, 2)", 2) == [True]
assert run("IN(.; 1, 2)", 5) == [False]
=== END AC query-helpers-join-in ===

=== AC query-helpers-walk-index ===
Intent: walk sorts inner arrays before outer ones, and INDEX keys rows by the string form of the index expression.
Suite: scoped

import json
import subprocess
import sys

matrix = [[4, 1, 7], [8, 5, 2], [3, 6, 9]]
walked = subprocess.run(
    ["./jq", "-c", 'walk(if type == "array" then sort else . end)'],
    input=json.dumps(matrix) + "\n", capture_output=True, text=True,
)
print(walked.stdout)
print(walked.stderr, file=sys.stderr)
assert walked.returncode == 0, walked.returncode
expected = sorted(sorted(row) for row in matrix)
assert json.loads(walked.stdout) == expected, walked.stdout

rows = [{"id": 1, "v": "a"}, {"id": 2, "v": "b"}]
indexed = subprocess.run(
    ["./jq", "-c", "INDEX(.id)"], input=json.dumps(rows) + "\n", capture_output=True, text=True
)
print(indexed.stdout)
print(indexed.stderr, file=sys.stderr)
assert indexed.returncode == 0, indexed.returncode
assert json.loads(indexed.stdout) == {str(row["id"]): row for row in rows}, indexed.stdout
=== END AC query-helpers-walk-index ===

=== AC builtins-listing ===
Intent: builtins lists unique public name/arity entries across the library, and every listed entry compiles.
Suite: scoped

import json
import subprocess
import sys

listing = subprocess.run(["./jq", "-c", "builtins"], input="null\n", capture_output=True, text=True)
print(listing.stderr, file=sys.stderr)
assert listing.returncode == 0, listing.returncode
names = json.loads(listing.stdout)
print(len(names), "builtins")
assert len(names) == len(set(names)), sorted(n for n in set(names) if names.count(n) > 1)
assert not [n for n in names if n.startswith(("_", "@"))], names

required = {
    "length/0", "map/1", "select/1", "not/0", "empty/0", "walk/1", "builtins/0",
    "INDEX/1", "INDEX/2", "JOIN/2", "JOIN/3", "JOIN/4", "IN/1", "IN/2",
    "splits/2", "strptime/1", "halt_error/1", "modulemeta/0", "pow/2", "fma/3",
}
missing = required - set(names)
assert not missing, sorted(missing)

calls = []
for entry in names:
    name, arity = entry.rsplit("/", 1)
    count = int(arity)
    calls.append(name if count == 0 else f"{name}({';'.join(['.'] * count)})")
program = "if false then [" + ", ".join(calls) + "] else true end"
compiled = subprocess.run(["./jq", "-c", program], input="null\n", capture_output=True, text=True)
print(compiled.stderr, file=sys.stderr)
assert compiled.returncode == 0, compiled.returncode
assert json.loads(compiled.stdout) is True, compiled.stdout
=== END AC builtins-listing ===

## User Acceptance

- None.

## Guardrails

- A user definition with the same name and arity shadows these builtins lexically.
- Never list a name that does not resolve.
