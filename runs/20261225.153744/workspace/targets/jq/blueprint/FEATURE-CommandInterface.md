---
drydock_blueprint_id: b1fe209f-f22f-4628-a5b1-41f5a5fabfc0
drydock_core_id: b1fe209f-f22f-4628-a5b1-41f5a5fabfc0
---
# FEATURE: Command Interface

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | The executable ./jq with JSON stdin, compact output lines and jq exit codes. |
| Depends On  | ARCHITECTURE.md, FEATURE-JsonValues.md, FEATURE-StaticChecks.md, FEATURE-EvalCore.md |
| Provides    | ./jq -c |
| Phase       | 1 |

## Purpose

Deliver the program the conformance harness drives: `./jq -c '<program>'`.

## Invocation

| Condition | stdout | stderr | Exit |
|---|---|---|---|
| Program compiles and runs to completion | one compact JSON line per output | | `0` |
| Empty or whitespace-only stdin | nothing | | `0` |
| Compile error | nothing | diagnostic | `3` |
| Uncaught runtime error | outputs already written | diagnostic | `5` |
| Malformed input JSON | outputs of earlier values | diagnostic | `5` |
| Unexpected internal failure | outputs already written | one-line diagnostic | `5` |
| `halt` or `halt_error` | outputs already written | the `Halt` message, raw | the `Halt` code |
| Arguments other than `-c` followed by one program | nothing | one-line usage | `2` |
| `.venv` missing | nothing | how to create it | `2` |

## Executable

- `jq` is a file at the application root with the executable bit set. It is a single file that is valid both as POSIX `sh` and as Python: a `#!/bin/sh` header selects the interpreter, then re-executes the same file with it.
- The interpreter is `.venv/bin/python`, resolved relative to the directory of `jq`, never through the caller's `PATH` (`.venv\Scripts\python.exe` on Windows layouts).
- When that interpreter is missing, the shell part writes the setup instructions to stderr (`uv venv` in the application root) and exits `2`. Nothing is installed automatically.
- The Python part calls `require_environment` as the foundation publishes it, with no third-party import names, then delegates to `jqi.cli.main`.

## Runner (`jqi.cli`)

`main(argv=None, stdin=None, stdout=None, stderr=None) -> int`, with text streams; `None` selects the process streams. `argv` excludes the program name.

1. Check the arguments.
2. Compile once, before reading any input.
3. Create one input iterator over `parse_stream`. Run the program for each value taken from it, and share the same iterator as `Context.inputs`, so a filter that consumes an input removes it from the main loop.
4. Write each output with `dumps` and a newline, and flush, so partial output survives a later failure.
5. Stop at the first failure.

A leading byte order mark is ignored. Input and output are UTF-8 whatever the locale.

No Python traceback is ever shown, including for `RecursionError` and `MemoryError`.

## Deep Recursion

Evaluation runs in a thread with a large stack (`threading.stack_size`, falling back to a smaller size if the platform refuses) and a raised `sys.setrecursionlimit`. The thread returns the exit status to `main`.

## Startup Cost

The harness starts one process per case. Import only what a run needs, and load rarely used modules on first use.

## Programmatic Acceptance

=== AC cli-stream-and-output ===
Intent: Each input value is processed in order and written as one JSON line; empty input and a byte order mark are accepted.
Encoding: utf-8

import json
import subprocess


def run(program, text):
    result = subprocess.run(
        ["./jq", "-c", program], input=text, capture_output=True, text=True, encoding="utf-8"
    )
    print(result.returncode, result.stdout, result.stderr)
    return result


values = [{"a": 1, "b": [2, 3]}, [4, 5], "x", None]
result = run(".", "\n".join(json.dumps(v, indent=2) for v in values))
assert result.returncode == 0
assert [json.loads(line) for line in result.stdout.splitlines()] == values

for blank in ("", "  \n\t\n"):
    result = run(".", blank)
    assert result.returncode == 0
    assert result.stdout == ""

mark = chr(0xFEFF)
result = run(".", mark + json.dumps(values[0]))
assert result.returncode == 0
assert json.loads(result.stdout) == values[0]
=== END AC cli-stream-and-output ===

=== AC cli-exit-codes ===
Intent: Compile errors exit 3 before input is read, and runtime or input failures exit 5 after keeping earlier output.

import json
import subprocess


def run(args, text):
    result = subprocess.run(["./jq", *args], input=text, capture_output=True, text=True)
    print(args, result.returncode, result.stdout, result.stderr)
    return result


result = run(["-c", "%::wat"], "{")
assert result.returncode == 3
assert result.stdout == ""
assert result.stderr != ""

result = run(["-c", ".a"], '{"a":1} 5 {"a":2}')
assert result.returncode == 5
assert [json.loads(line) for line in result.stdout.splitlines()] == [1]
assert "Traceback" not in result.stderr

result = run(["-c", "."], "1 {")
assert result.returncode == 5
assert [json.loads(line) for line in result.stdout.splitlines()] == [1]
assert result.stderr != ""

for args in ([], ["."], ["-c"], ["-c", ".", "extra"]):
    result = run(args, "1")
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""
=== END AC cli-exit-codes ===

=== AC cli-interpreter-selection ===
Intent: The executable uses the project environment despite an unrelated Python on PATH, and explains a missing environment.

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    fake = Path(tmp) / "fake"
    fake.mkdir()
    for name in ("python", "python3"):
        script = fake / name
        script.write_text("#!/bin/sh\nexit 99\n")
        script.chmod(0o755)
    env = {**os.environ, "PATH": str(fake) + os.pathsep + os.environ["PATH"]}
    result = subprocess.run(
        [os.path.abspath("jq"), "-c", "."], input="1", capture_output=True, text=True, env=env
    )
    print(result.returncode, result.stdout, result.stderr)
    assert result.returncode == 0
    assert json.loads(result.stdout) == 1

    bare = Path(tmp) / "bare"
    bare.mkdir()
    shutil.copy2("jq", bare / "jq")
    shutil.copytree("jqi", bare / "jqi")
    result = subprocess.run(
        [str(bare / "jq"), "-c", "."], input="1", capture_output=True, text=True, env=env
    )
    print(result.returncode, result.stdout, result.stderr)
    assert result.returncode == 2
    assert result.stdout == ""
    assert ".venv" in result.stderr
=== END AC cli-interpreter-selection ===

=== AC cli-halt-and-shared-input ===
Intent: A halt signal sets the exit status, and filters consume from the same input iterator as the main loop.

import io
import json
import sys

sys.path.insert(0, ".")
from jqi.cli import main
from jqi.interp import Halt, register_builtin


def stop(value, args, context):
    raise Halt(7)
    yield


def take(value, args, context):
    yield next(context.inputs)


register_builtin("probe_halt", 0, stop)
register_builtin("probe_take", 0, take)

out, err = io.StringIO(), io.StringIO()
code = main(["-c", "probe_halt"], stdin=io.StringIO("1 2"), stdout=out, stderr=err)
print(code, out.getvalue(), err.getvalue())
assert code == 7
assert out.getvalue() == ""

out, err = io.StringIO(), io.StringIO()
code = main(["-c", "probe_take"], stdin=io.StringIO("1 2 3 4"), stdout=out, stderr=err)
print(code, out.getvalue(), err.getvalue())
assert code == 0
assert [json.loads(line) for line in out.getvalue().splitlines()] == [2, 4]
=== END AC cli-halt-and-shared-input ===

=== AC cli-deep-recursion ===
Intent: Recursive descent over a deeply nested input completes without a crash.

import subprocess

depth = 5000
result = subprocess.run(
    ["./jq", "-c", ".. | empty"],
    input="[" * depth + "]" * depth,
    capture_output=True,
    text=True,
)
print(result.returncode, result.stderr)
assert result.returncode == 0
assert result.stdout == ""
=== END AC cli-deep-recursion ===

=== AC cli-conformance-slice ===
Intent: Corpus cases for literals, access, iteration and compile rejection pass through the delivered executable.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(true|false|null|1|\.|\.foo|\.foo \| \.bar|\.foo\.bar|\.foo_bar|\.\["foo"\]\.bar|\."foo"\."bar"|\.\[\]|1,1|1,\.|null,1,null|\.foo\[\.baz\])$|^"Aa|^"u\\vw"$|^(module |include |%::wat$)|^\{$|^\}$|^\. as (\[\]|\{\}|\{\(true\)|\$foo \|)|^\{\(0\):1\}$|^\{non_const|^\{1\+2:3\}$'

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
=== END AC cli-conformance-slice ===

## User Acceptance

- None.

## Guardrails

- `-c` is the only supported option.
- Diagnostics go to stderr only.
- Do not shell out to a system `jq`, use a third-party jq implementation, access the network or install packages.
- Do not modify any file under `sources/`.
