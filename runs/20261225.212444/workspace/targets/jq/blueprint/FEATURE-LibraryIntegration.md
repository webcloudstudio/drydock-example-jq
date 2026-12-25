# FEATURE: Library Integration

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Verify and repair combined behavior across builtin families through bounded corpus slices. |
| Depends On  | FEATURE-LanguageIntegration.md |
| Provides    | library-integration |
| Phase       | 3 |

## Purpose

The single-family stories each run a narrow slice of the corpus. Many cases combine several builtin families with core-language constructs. This story runs those combinations together and repairs the interactions between them, before the terminal full-suite run.

It adds no new language surface. It consumes `sql-builtins`, `numeric-fidelity`, `depth-limits` and `language-integration` through `./jq -c`.

## Trigger

All builtin families, numeric fidelity, depth limits and the language integration story are complete.

## Sequence

1. Run each builtin slice below through `sources/run_conformance.py` with `--select` and `--json`, with `JQ` set to the built executable.
2. For each failing or errored case, find the responsible module in the interpreter package and repair it there.
3. Add a regression test to the project test suite for each repaired interaction.
4. Run every slice again after the repairs, because a fix in shared value, ordering or generator code can affect several slices.

The slices, selected by builtin syntax that appears in corpus programs:

| Slice | Selector | Interactions covered |
|---|---|---|
| map | `map` | `map` and `map_values` with paths, deletion, `has`, `getpath`, `toboolean`, `trim`, `add` |
| select | `select` | filtering inside path expressions and update assignment |
| length | `length` | lengths across types, numeric literals, deep merge, recursion |
| contains | `contains` | containment of strings, arrays and objects, including deep structures |
| conversion | `tostring\|tojson` | literal preservation, NaN and infinity, depth limits, error messages |
| keys | `keys` | key order with `add`, `any` and object construction |
| add | `add` | `add/0` and `add/1` with generators and construction |
| range | `range` | ranges with limits, dates, SQL operators, deep structures |
| index | `\.\[` | indexing, slicing and iteration under assignment and bindings |
| object | `\{` | object construction, patterns, merge and error values |
| builtins | `builtins` | builtin discovery over the complete registry |

## Reads

- JSON values on stdin, through `./jq -c`.
- `sources/run_conformance.py`, `sources/jq.test` and `sources/exclusions.txt`, read only.

## Writes

- Repairs in the interpreter package and regression tests in the project test suite.
- Nothing under `sources/`.

## Acceptance

Each slice matches at least one case, reports zero failed and zero errored cases, and the harness exits `0`. Cases declared in `sources/exclusions.txt` are reported as skipped.

## Programmatic Acceptance

=== AC library-slice-map ===
Intent: Corpus programs that use map combine correctly with paths, conversion, containment and string builtins.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"map"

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
=== END AC library-slice-map ===

=== AC library-slice-select ===
Intent: Selection composes with path expressions, recursion and update assignment.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"select"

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
=== END AC library-slice-select ===

=== AC library-slice-length ===
Intent: Length works together with numeric literals, deep structures and recursive builtins.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"length"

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
=== END AC library-slice-length ===

=== AC library-slice-contains ===
Intent: Containment handles strings, arrays, objects and deep structures alongside other builtins.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"contains"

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
=== END AC library-slice-contains ===

=== AC library-slice-conversion ===
Intent: String and JSON conversion preserve number literals, special numbers and catchable errors.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"tostring|tojson"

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
=== END AC library-slice-conversion ===

=== AC library-slice-keys ===
Intent: Key listing order agrees with aggregation, short-circuit tests and object construction.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"keys"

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
=== END AC library-slice-keys ===

=== AC library-slice-add ===
Intent: Addition over arrays and generators composes with construction and assignment.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"add"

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
=== END AC library-slice-add ===

=== AC library-slice-range ===
Intent: Ranges drive limits, date round trips, SQL operators and deep structures correctly.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"range"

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
=== END AC library-slice-range ===

=== AC library-slice-index ===
Intent: Indexing, slicing and iteration stay correct under bindings, assignment and builtins.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"\.\["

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
=== END AC library-slice-index ===

=== AC library-slice-object ===
Intent: Object construction, patterns and merging interact correctly with builtin families.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"\{"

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
=== END AC library-slice-object ===

=== AC library-slice-builtins ===
Intent: Builtin discovery reports the complete public registry without internal names.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"builtins"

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
=== END AC library-slice-builtins ===

## User Acceptance

- None.

## Guardrails

- Every harness run in this story is scoped by `--select`. This story never runs the whole corpus and never invokes `sources/full_test.sh`.
- Do not modify, trim, regenerate or substitute any file under `sources/`. Report a harness defect instead of repairing it in place.
- Do not special-case corpus program text or inputs in the interpreter. Repair the general behavior.
- Preserve generator ordering, multiplicity, backtracking and partial output before a runtime error.
- Keep compile failures (exit `3`) distinct from runtime failures (exit `5`).
- Use only the Python standard library. Do not use or shell out to another jq implementation.
