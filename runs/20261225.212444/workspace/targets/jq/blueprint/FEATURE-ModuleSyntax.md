# FEATURE: Module Syntax

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Parse module directives and reject loading without any filesystem access. |
| Depends On  | FEATURE-CliErrors.md |
| Provides    | module-directives |
| Phase       | 1 |

## Purpose

Handle the `module`, `import` and `include` grammar of `sources/parser.y` far enough to accept or reject each program. Module loading is not part of this product.

## Syntax

- `module <metadata>;` is optional and comes first.
- Any number of imports follow:
  - `import "path" as name [<metadata>];`
  - `import "path" as $name [<metadata>];`
  - `include "path" [<metadata>];`
- The main program follows the directives.

## Behavior

| Program | Outcome |
|---|---|
| `module` metadata that is not constant | Exit `3` |
| `module` metadata that is constant but not an object | Exit `3` |
| Import or include metadata that is not constant, or not an object | Exit `3` |
| Import path that contains interpolation | Exit `3` |
| Import path with an invalid escape | Exit `3` |
| Valid `module` directive with constant object metadata | Accepted. The main program runs normally. |
| Syntactically valid `import` or `include` | Exit `3` with a diagnostic |
| `modulemeta` | Compiles, then raises a runtime error (exit `5`) |

A constant is a literal, a string without interpolation, `[]`, an operation on literals that constant folding reduces, or an object whose keys and values are all constants. Metadata is checked at compile time and never evaluated against input.

`modulemeta` is registered as a zero-argument builtin in the builtin registry, so it is not an undefined name.

No outcome above reads, lists or probes any path named by a directive or by `modulemeta` input. No search path, home directory file or `.jq` file is consulted.

## Programmatic Acceptance

=== AC module-syntax-corpus ===
Intent: The corpus module grammar rejections pass, and the declared loader exclusions are reported as skipped.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r"^(module|include) |^%::wat"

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
=== END AC module-syntax-corpus ===

=== AC module-syntax-outcomes ===
Intent: A constant module directive is accepted, imports are refused even when a matching file exists, and modulemeta raises at run time.

import json
import os
import pathlib
import subprocess
import tempfile

jq = os.path.abspath("jq")


def run(program, document, cwd=None):
    result = subprocess.run(
        [jq, "-c", program],
        input=json.dumps(document),
        capture_output=True,
        text=True,
        timeout=30,
        cwd=cwd,
    )
    print(program, result.returncode, result.stdout, result.stderr)
    values = [json.loads(line) for line in result.stdout.splitlines()]
    return result.returncode, values


document = {"a": 1}
code, values = run('module {"name": "m"}; .', document)
assert code == 0
assert values == [document]

with tempfile.TemporaryDirectory() as root:
    pathlib.Path(root, "a.jq").write_text("def f: 1;\n", encoding="utf-8")
    pathlib.Path(root, "a.json").write_text("{}\n", encoding="utf-8")
    for program in ('include "a"; .', 'import "a" as a; .', 'import "a" as $a; .'):
        code, values = run(program, document, cwd=root)
        assert code == 3, (program, code)
        assert values == []

code, values = run("modulemeta", "c")
assert code == 5
assert values == []
=== END AC module-syntax-outcomes ===

## User Acceptance

- None.

## Guardrails

- Do not access the filesystem for any module directive or for `modulemeta`.
- Do not implement module loading or a `-L` option.
- Do not modify any file under `sources/`, including the exclusion list.
