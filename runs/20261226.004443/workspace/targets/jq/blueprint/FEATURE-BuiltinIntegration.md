---
drydock_blueprint_id: e28cd936-8459-49f7-a35b-e82ac02f39cf
drydock_core_id: e28cd936-8459-49f7-a35b-e82ac02f39cf
---
# FEATURE: Builtin Integration

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Builtin families compose correctly, and the `builtins` registry matches what programs can call. |
| Phase       | 3 |

## Purpose

This integration story makes the corpus cases that combine several builtin families pass. It adds no new language surface. Every defect it finds is fixed in the module under `jqlib` that owns the behavior.

## Trigger

A user runs `./jq -c '<program>'` with a program that composes builtins from more than one family, such as iteration, ordering, containment, object, array, string and introspection builtins.

## Sequence

1. The program compiles against one builtin registry that holds both native builtins and the bundled jq prelude.
2. Each builtin consumes its input and arguments as generators, so composed calls keep jq's output order and multiplicity.
3. Each output is written as one compact JSON value per line.

## Behavior

- A builtin that takes filter arguments evaluates every output of each argument, forming cartesian products where the reference definitions in `sources/builtin.jq` do.
- A user definition shadows a builtin of the same name and arity only within its lexical scope. A builtin's internal references are not captured by user definitions.
- `builtins` returns `name/arity` strings for the complete registry, covering native and prelude definitions alike.
- Each arity of a name is a separate entry, for example `all/0`, `all/1` and `all/2`.
- Every entry returned by `builtins` is callable at that arity, and no entry starts with `_`.
- Early exit through `limit`, `first` and `label`/`break` stops a composed generator without evaluating further values.

## Reads

- Program text from the command line.
- JSON values from standard input.

## Writes

- JSON lines on standard output.
- Diagnostics on standard error.

## Programmatic Acceptance

=== AC builtin-integration-corpus-probe ===
Intent: The builtin integration corpus selector matches at least one staged case, proven in process without running any case.
Intent: The selector names builtin syntax that appears in composed programs and must match at least one case.
Suite: scoped
Requires: executable=python3; scope=test

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"builtins|^map|add|walk|limit|sort|contains|index|keys|range"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} of {len(cases)} cases selected")
assert len(selected) > 0, f"selector matched no case: {SELECT}"
=== END AC builtin-integration-corpus-probe ===

=== AC builtin-integration-registry ===
Intent: The builtins registry lists documented names at each arity and hides internal names.
Intent: Every advertised entry also compiles when called at its arity, so the registry matches what programs can use.

import json
import subprocess
import sys

listing = subprocess.run(
    ["./jq", "-c", "builtins"], input="null\n", capture_output=True, text=True, timeout=30
)
print(listing.stdout)
print(listing.stderr, file=sys.stderr)
assert listing.returncode == 0, listing.returncode
entries = json.loads(listing.stdout)

documented = [
    "all/0", "all/1", "all/2", "any/0", "any/1", "any/2", "map/1", "add/0", "add/1",
    "walk/1", "limit/2", "sort/0", "sort_by/1", "contains/1", "index/1", "keys/0",
    "range/1", "range/2", "range/3", "test/1", "sub/2", "gsub/2", "strftime/1",
    "tostream/0", "input/0", "halt_error/1", "pow/2", "fma/3",
]
missing = [entry for entry in documented if entry not in entries]
assert not missing, missing
hidden = [entry for entry in entries if entry.startswith("_")]
assert not hidden, hidden

calls = []
for entry in entries:
    name, arity = entry.rsplit("/", 1)
    count = int(arity)
    calls.append(name if count == 0 else name + "(" + ";".join(["."] * count) + ")")
program = "def probe: " + ", ".join(calls) + "; ."
compiled = subprocess.run(
    ["./jq", "-c", program], input="null\n", capture_output=True, text=True, timeout=30
)
print(compiled.stderr, file=sys.stderr)
assert compiled.returncode == 0, compiled.returncode
=== END AC builtin-integration-registry ===

=== AC builtin-integration-composed-walk ===
Intent: The walk, with_entries, update assignment and regex substitution builtins work together.
Intent: The nested input with underscore-prefixed keys is the manual's walk example.

import json
import subprocess
import sys

program = 'walk( if type == "object" then with_entries( .key |= sub( "^_+"; "") ) else . end )'
source = [{"_a": {"__b": 2}}]
result = subprocess.run(
    ["./jq", "-c", program],
    input=json.dumps(source) + "\n",
    capture_output=True,
    text=True,
    timeout=30,
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
values = [json.loads(line) for line in result.stdout.splitlines()]
assert values == [[{"a": {"b": 2}}]], values
=== END AC builtin-integration-composed-walk ===

## User Acceptance

- None.

## Guardrails

- Do not modify, rewrite, trim or substitute any file under `sources/`.
- Do not read anything from `sources/` at run time. jq-defined builtins live inside the package.
- Do not shell out to a system `jq`, and do not use a third-party jq implementation or binding.
- Preserve generator ordering, multiplicity, backtracking and partial output produced before a run-time error.
- Do not special-case corpus program text to make a case pass.
