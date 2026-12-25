---
drydock_blueprint_id: 2172f7da-6af0-449b-a593-508674166942
drydock_core_id: 2172f7da-6af0-449b-a593-508674166942
---
# FEATURE: Entry Point

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Provide the executable jq with its stdin, stdout and exit-status contract. |
| Depends On  | ARCHITECTURE.md, FEATURE-GeneratorCore.md, FEATURE-JsonInput.md, FEATURE-HarnessReadiness.md |
| Provides    | jq -c |
| Phase       | 1 |

## Purpose

Deliver `./jq -c '<program>'` as the product's only command-line interface.

## Interface

- `jq` is an executable Python script at the application root, with a `#!/usr/bin/env python3` line. It only selects the interpreter, locates the `jqi` package relative to its own path, and delegates.
- It re-executes under `.venv/bin/python` when that exists beside the script and is not already running. Otherwise it continues under `python3`. No installation is needed.
- `jqi.cli.main(argv: list[str]) -> int` holds the logic and returns the exit status. `argv` excludes the program name. `jqi.cli` imports `compile_program` by name.

## Behavior

1. Accept exactly `-c <program>`. Any other invocation writes a usage diagnostic to stderr, writes nothing to stdout and returns 2.
2. Compile the program once, before reading input. A compile error returns 3.
3. Read input values with `jqi.decoder.read_values`. Run the program once for each value, in order.
4. Write each output with `jqi.encoder.dumps` as one line of UTF-8, and flush it at once. The output encoding does not depend on the locale.
5. Empty stdin produces no output and returns 0.

| Condition | Exit | Effect |
|---|---|---|
| Completed | 0 | |
| Bad invocation | 2 | usage on stderr |
| Compile error | 3 | diagnostic on stderr |
| Uncaught runtime error | 5 | stops all processing; earlier output stays |
| Malformed input | 5 | stops processing |
| Internal failure, including recursion exhaustion | 5 | one-line diagnostic, never a traceback |

Evaluation runs in a thread with an enlarged stack and a raised recursion limit, using the largest stack size the platform accepts. The thread's result, including any exception, is returned to `main`.

## Programmatic Acceptance

=== AC entry-corpus-slice ===
Intent: The staged corpus cases for identity, literals, comma and collection pass through the real executable.
Suite: scoped
Requires: executable=python3; scope=test
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^\.$|^(true|false|null|1|-1|\[\]|\[\.\]|\[\[2\]\]|1,1|1,\.|null,1,null)$"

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
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC entry-corpus-slice ===

=== AC entry-process-contract ===
Intent: Exit statuses, per-value execution and partial output follow the contract. A failing value in the middle shows that later values are not processed.
Requires: executable=python3; scope=test

import json
import os
import subprocess
import tempfile

jq = os.path.abspath("jq")

def run(args, stdin):
    with tempfile.TemporaryDirectory() as cwd:
        result = subprocess.run([jq, *args], input=stdin, capture_output=True, text=True, cwd=cwd, timeout=30)
    print(args, result.returncode, result.stdout, result.stderr)
    values = [json.loads(line) for line in result.stdout.splitlines()]
    return result.returncode, values, result.stderr

values = ["a", "b"]
stdin = "\n".join(json.dumps(v) for v in values)
code, out, _ = run(["-c", "."], stdin)
assert code == 0 and out == values

code, out, _ = run(["-c", "."], "")
assert code == 0 and out == []

for args in ([], ["."], ["-c"], ["-c", ".", "extra"], ["-r", "."]):
    code, out, err = run(args, "")
    assert code == 2 and out == [] and err.strip(), args

code, out, err = run(["-c", "("], "{")
assert code == 3 and out == [] and err.strip()

text = "x"
code, out, err = run(["-c", "., -."], json.dumps(text))
assert code == 5 and out == [text] and err.strip()

number = 1
code, out, _ = run(["-c", "-."], f"{number} {json.dumps(text)} 2")
assert code == 5 and out == [-number]

code, out, err = run(["-c", "."], "{")
assert code == 5 and out == [] and len(err.strip().splitlines()) == 1
=== END AC entry-process-contract ===

=== AC entry-internal-failure ===
Intent: An unexpected internal exception becomes exit 5 with a single diagnostic line.
Requires: executable=python3; scope=test

import contextlib
import io
from unittest import mock

from jqi import cli

for failure in (RecursionError("depth"), RuntimeError("boom")):
    err = io.StringIO()
    with mock.patch("jqi.cli.compile_program", side_effect=failure):
        with contextlib.redirect_stderr(err):
            code = cli.main(["-c", "."])
    print(err.getvalue())
    assert code == 5
    assert len(err.getvalue().strip().splitlines()) == 1
=== END AC entry-internal-failure ===

## User Acceptance

- None.

## Guardrails

- Do not shell out to a system `jq` and do not use a third-party jq implementation.
- Run without network access or package installation.
- Diagnostics go to stderr only.
- Do not modify any file under `sources/`.
