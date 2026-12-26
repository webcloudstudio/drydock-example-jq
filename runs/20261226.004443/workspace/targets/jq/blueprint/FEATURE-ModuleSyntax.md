---
drydock_blueprint_id: d00ccca0-1336-40cc-bf8d-80da91a9c3df
drydock_core_id: d00ccca0-1336-40cc-bf8d-80da91a9c3df
---
# FEATURE: Module Syntax

| Field | Value |
|---|---|
| Version | 20261226 V1 |
| Description | Parsing and validation of module, import and include directives without filesystem access. |

## Purpose

Parse the module grammar of `sources/parser.y` far enough to accept or reject it. Module loading is outside this kit, so no file is ever searched for or opened.

## Behavior

### Grammar

- A program is an optional `module Query;`, then any number of imports, then the main query.
- The import forms are:
  - `import String as $NAME [Query];`
  - `import String as NAME [Query];`
  - `include String [Query];`

### Validation

Each of these is a compile failure:

- Metadata that is not a constant: `Module metadata must be constant`.
- Constant metadata that is not an object: `Module metadata must be an object`.
- An import path that is not a constant string, such as one with interpolation: `Import path must be constant`.
- An invalid escape in an import path.
- A syntax error such as `%::wat`.

Constness follows the rules of the static checks.

### Outcome

- A valid `module` directive is accepted and has no effect on evaluation.
- A syntactically valid `import` or `include` raises `JqCompileError` without opening any file.
- `modulemeta` is registered as a `/0` builtin, so it compiles. Calling it raises a run-time error.

## Programmatic Acceptance

=== AC module-syntax-corpus ===
Intent: The corpus module grammar cases are rejected, and loader cases stay declared skips.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^(module|include) |^%::wat$'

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
print(tally)
assert sum(tally.values()) > 0, f"selector matched no case: {SELECT}"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC module-syntax-corpus ===

=== AC module-syntax-no-loading ===
Intent: A valid module directive runs, imports fail to compile even when files exist, and modulemeta raises.
Suite: scoped

import json
import os
import pathlib
import subprocess
import tempfile

jq = os.path.abspath("jq")


def run(program, stdin, cwd):
    proc = subprocess.run(
        [jq, "-c", program],
        input=stdin,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(program, proc.returncode, proc.stdout, proc.stderr)
    return proc


with tempfile.TemporaryDirectory() as root:
    pathlib.Path(root, "m.jq").write_text("def f: 1;\n", encoding="ascii")
    pathlib.Path(root, "d.json").write_text("{}\n", encoding="ascii")
    value = [1, 2]
    for program in ["module {}; .", 'module {name: "m", version: 1}; .']:
        proc = run(program, json.dumps(value), root)
        assert proc.returncode == 0, (program, proc.returncode)
        assert json.loads(proc.stdout) == value
    for program in [
        'include "m"; f',
        'include "m" {search: "./"}; .',
        'import "m" as m; .',
        'import "d" as $d; .',
    ]:
        proc = run(program, "null", root)
        assert proc.returncode == 3, (program, proc.returncode)
        assert proc.stdout == "", program
    proc = run("modulemeta", json.dumps("m"), root)
    assert proc.returncode == 5, proc.returncode
    assert proc.stdout == ""
=== END AC module-syntax-no-loading ===

## User Acceptance

- None.

## Guardrails

- Never read, search for or stat a module or data file.
- Do not modify any file under `sources/`, including `sources/exclusions.txt`.
