---
drydock_blueprint_id: 576b2a01-3c0b-4057-8480-0b59861e4f02
drydock_core_id: 576b2a01-3c0b-4057-8480-0b59861e4f02
---
# FEATURE: Command Line Entry

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Run a jq filter from the command line over JSON read from stdin. |

## Purpose

Provide the delivered interface `./jq -c PROGRAM`, connecting `jqlib.jsonin.parse_stream`, `jqlib.interp`, and `jqlib.jsonout.dumps`.

## Sequence

1. Read the arguments. `-c` is the only option. The argument after it is the program, taken verbatim even when it begins with `-`.
2. Compile the program once.
3. Read stdin as one shared stream of JSON values.
4. Run the program once for each value, in order. Later input builtins consume from this same stream, so a value they take is not run again.
5. Write each output as one compact JSON line on stdout and flush it as it is produced.
6. Exit `0`.

Empty stdin produces no output and exits `0`. The whole session runs on the enlarged-stack thread from FEATURE-GeneratorCore.md.

## Launcher

The root `jq` file is executable and works from any current directory. It uses `.venv/bin/python` when that exists and `python3` otherwise, and makes this choice before starting Python. A `/bin/sh` launcher satisfies this.

## Programmatic Acceptance

=== AC cli-entry-streams ===
Intent: The program runs for every stdin value and writes each output as one compact line.

import json
import subprocess


def jq(program, payload):
    result = subprocess.run(
        ["./jq", "-c", program], input=payload, capture_output=True, text=True, timeout=30
    )
    print(result.stdout)
    print(result.stderr)
    return result


document = json.dumps({"a": [1, 2], "b": None}, separators=(",", ":"))
result = jq(".", document + "\n")
assert result.returncode == 0
assert result.stdout.split("\n") == [document, ""]

result = jq("1, .", "2 3\n4\n")
assert result.returncode == 0
assert [json.loads(line) for line in result.stdout.splitlines()] == [1, 2, 1, 3, 1, 4]

result = jq("-1", "null\n")
assert result.returncode == 0
assert [json.loads(line) for line in result.stdout.splitlines()] == [-1]

for program, payload in (("empty", "1\n"), (".", "")):
    result = jq(program, payload)
    assert result.returncode == 0
    assert result.stdout == ""
=== END AC cli-entry-streams ===

=== AC cli-entry-usage ===
Intent: Invocation without a program is a usage error with no stdout output.

import subprocess

result = subprocess.run(["./jq", "-c"], input="", capture_output=True, text=True, timeout=30)
print(result.stdout)
print(result.stderr)
assert result.returncode == 2
assert result.stdout == ""
=== END AC cli-entry-usage ===

=== AC cli-entry-launcher ===
Intent: The launcher works from another directory and ignores an unrelated Python on PATH when .venv exists.

import json
import os
import subprocess
import tempfile
from pathlib import Path

launcher = str(Path("jq").resolve())
has_venv = Path(".venv/bin/python").exists()

with tempfile.TemporaryDirectory() as scratch:
    env = dict(os.environ)
    if has_venv:
        for name in ("python", "python3"):
            fake = Path(scratch) / name
            fake.write_text("#!/bin/sh\nexit 99\n")
            fake.chmod(0o755)
        env["PATH"] = scratch + os.pathsep + env["PATH"]
    result = subprocess.run(
        [launcher, "-c", "."],
        input="5\n",
        capture_output=True,
        text=True,
        cwd=scratch,
        env=env,
        timeout=30,
    )

print(result.stdout)
print(result.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == 5
=== END AC cli-entry-launcher ===

=== AC cli-entry-corpus-probe ===
Intent: The bare literal and identity selector matches at least one staged case, proven in process without running any case.
Suite: scoped

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"^(true|false|null|1|\.)$|^1,(1|\.)$"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} of {len(cases)} cases selected")
assert len(selected) > 0, f"selector matched no case: {SELECT}"
=== END AC cli-entry-corpus-probe ===

## User Acceptance

- None.

## Guardrails

- Implement only the `-c` option.
- Diagnostics go to stderr; stdout carries only program output.
- Never shell out to a system `jq`.
- The delivered package does not read anything under `sources/` at run time.
