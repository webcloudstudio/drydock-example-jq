---
drydock_blueprint_id: e9f08023-27ed-448b-b6dd-a6ce7b5052d0
drydock_core_id: e9f08023-27ed-448b-b6dd-a6ce7b5052d0
---
# FEATURE: Introspection

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide `env`, `$ENV`, `$__loc__`, `builtins`, and the build-configuration builtins. |
| Depends On  | FEATURE-Functions.md, FEATURE-Interpolation.md, FEATURE-Variables.md |
| Provides    | — |
| Phase       | 2 |

## Purpose

Expose the process environment, source location, builtin list, and build facts to a running filter.

## Behavior

| Name | Result |
|---|---|
| `env` | object of the current process environment, names to string values |
| `$ENV` | object of the environment as it was when the program started |
| `$__loc__` | `{"file":"<top-level>","line":N}`, where `N` is the 1-based program line on which `$__loc__` appears |
| `builtins` | array of `name/arity` strings |
| `have_decnum` | `false` |
| `have_literal_numbers` | `true` |
| `$JQ_BUILD_CONFIGURATION` | a string |

- `$ENV`, `$__loc__`, and `$JQ_BUILD_CONFIGURATION` are predefined. They compile without any `as` binding and are never reported as undefined.
- `$__loc__` is valid as a term and as an object construction entry: `{$__loc__}` gives the key `__loc__`.
- A `$__loc__` inside an interpolated string reports the line of that occurrence.
- `builtins` is built at run time from the native registry and the prelude, so builtins added by later stories appear without further change.
  - It lists each name and arity once.
  - It omits names that start with `_`.
  - It never lists functions the user's program defines.

## Programmatic Acceptance

=== AC introspection-loc-slice ===
Intent: The source location corpus cases pass, as an interpolated value and as an object entry.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"__loc__"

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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC introspection-loc-slice ===

=== AC introspection-environment ===
Intent: Both env forms read a variable set for the process, and the location line follows the program text.
Requires: executable=python3; scope=test

import json
import os
import subprocess

name = "DRYDOCK_PROBE"
value = "probe-value"
result = subprocess.run(
    ["./jq", "-c", "[env." + name + ", $ENV." + name + "]"],
    input="null",
    capture_output=True,
    text=True,
    env={**os.environ, name: value},
)
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [value, value]

source_file = "<top-level>"
result = subprocess.run(
    ["./jq", "-c", "\n$__loc__"], input="null", capture_output=True, text=True
)
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == {"file": source_file, "line": 2}
=== END AC introspection-environment ===

=== AC introspection-build-facts ===
Intent: The number-support flags report no decnum with literal preservation, and the configuration is a string.
Intent: The builtin list holds registered names only, never private or user-defined ones.
Requires: executable=python3; scope=test

import json
import subprocess

result = subprocess.run(
    ["./jq", "-c", "[have_decnum, have_literal_numbers]"],
    input="null",
    capture_output=True,
    text=True,
)
print(result.stdout, result.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [False, True]

result = subprocess.run(
    ["./jq", "-c", "$JQ_BUILD_CONFIGURATION"], input="null", capture_output=True, text=True
)
print(result.stdout, result.stderr)
assert result.returncode == 0
assert isinstance(json.loads(result.stdout), str)

result = subprocess.run(
    ["./jq", "-c", "def zzuser: 1; builtins"], input="null", capture_output=True, text=True
)
print(result.stdout, result.stderr)
assert result.returncode == 0
names = json.loads(result.stdout)
for expected in ("builtins/0", "env/0", "have_decnum/0", "have_literal_numbers/0"):
    assert expected in names, expected
assert len(names) == len(set(names))
assert not [name for name in names if name.startswith("_")]
assert not [name for name in names if name.startswith("zzuser")]
assert all(name.rsplit("/", 1)[1].isdigit() for name in names)
=== END AC introspection-build-facts ===

## User Acceptance

- None.

## Guardrails

- `have_decnum` returns `false`.
- Read the environment only from the running process. Do not read builtin definitions from `sources/` at run time.
