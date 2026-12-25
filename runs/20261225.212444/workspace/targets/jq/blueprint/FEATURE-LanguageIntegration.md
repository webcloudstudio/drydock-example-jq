# FEATURE: Core Language Integration

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Verify and repair combined behavior of the core language constructs. |
| Provides    | language-integration |

## Purpose

Run the corpus by language construct, including the cases that combine several stories and could not run earlier, and repair the seams between them. The behavior is the one already specified for each construct. This story adds no new language feature. Module grammar rejection and every other earlier guarantee stay in force.

## Seams to verify

- Generator order and multiplicity across `reduce`, `foreach`, `def`, variable bindings and `label`/`break`.
- `break` passes through `try` and `catch` without being caught as a user error.
- `?//` interacts correctly with errors raised by the body and by `try` inside the body.
- Path mode works through functions, `..`, `select`, `getpath` and every assignment operator.
- `//` and `try` preserve outputs produced before an error.
- `nan` and `infinite` behave consistently in indexing, slicing, arithmetic, ordering and output.
- Outputs written before a runtime error remain, and the exit status is `5`.

Repairs are made in the module that owns the construct. The corpus is never run unfiltered in this story.

## Programmatic Acceptance

=== AC lang-reduce ===
Intent: Every corpus case that uses reduce passes with the full core language present.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"reduce"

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
=== END AC lang-reduce ===

=== AC lang-foreach ===
Intent: Every corpus case that uses foreach passes.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"foreach"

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
=== END AC lang-foreach ===

=== AC lang-def ===
Intent: Every runnable corpus case that defines a function passes.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"def "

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
=== END AC lang-def ===

=== AC lang-bindings ===
Intent: Every runnable corpus case that binds with as passes, including destructuring.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r" as (\$|\[|\{)"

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
=== END AC lang-bindings ===

=== AC lang-label ===
Intent: Every corpus case that uses label or break passes.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"label \$|break \$"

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
=== END AC lang-label ===

=== AC lang-try ===
Intent: Every corpus case that uses try passes.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"try "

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
=== END AC lang-try ===

=== AC lang-alternative ===
Intent: Every corpus case that uses the alternative or destructuring alternative operator passes.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"//"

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
=== END AC lang-alternative ===

=== AC lang-path ===
Intent: Every corpus case that calls path passes.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"path\("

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
=== END AC lang-path ===

=== AC lang-update ===
Intent: Every corpus case that uses update assignment passes.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"\|="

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
=== END AC lang-update ===

=== AC lang-nan ===
Intent: Every corpus case that involves nan passes.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"nan"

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
=== END AC lang-nan ===

=== AC lang-seams ===
Intent: Functions, loops, labels, error handling and assignment compose in single programs.
Requires: executable=python3; scope=test

import json
import os
import subprocess

jq = os.path.abspath("jq")


def run(program, value, status=0):
    result = subprocess.run(
        [jq, "-c", program],
        input=json.dumps(value) + "\n",
        capture_output=True,
        text=True,
        timeout=20,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    assert result.returncode == status, result.returncode
    return [json.loads(line) for line in result.stdout.splitlines()]


numbers = [1, 2, 3, 4]
bound = 5
totals = [sum(numbers[: i + 1]) for i in range(len(numbers))]
program = (
    f"def f($n): label $out | foreach .[] as $x (0; . + $x; "
    f"if . > $n then break $out else . end); [try f({bound}) catch 0]"
)
assert run(program, numbers) == [[t for t in totals if t <= bound]]

program = (
    ".[] as [$a] ?// {b: $a} | "
    "try (if $a > 1 then error($a) else $a end) catch {caught: .}"
)
assert run(program, [[1], {"b": 2}]) == [1, {"caught": 2}]

words = ["a", "b", "a"]
counts = {w: words.count(w) for w in words}
assert run("reduce .[] as $k ({}; .[$k] |= (. // 0) + 1)", words) == [counts]

assert run("(.. | numbers) |= . * 2", {"a": [1, {"b": 2}]}) == [{"a": [2, {"b": 4}]}]

assert run("1, error(\"stop\"), 2", None, status=5) == [1]
=== END AC lang-seams ===

## User Acceptance

- None.

## Guardrails

- Never run the corpus unfiltered and never invoke `sources/full_test.sh` in this story.
- Do not edit any file under `sources/`.
- Repairs must preserve generator ordering, multiplicity, backtracking and partial output.
