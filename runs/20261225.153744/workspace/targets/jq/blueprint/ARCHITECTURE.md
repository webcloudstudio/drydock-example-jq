---
drydock_blueprint_id: 1d3a9303-cc25-4d6b-bb95-4f68ffa49388
drydock_core_id: 1d3a9303-cc25-4d6b-bb95-4f68ffa49388
---
# ARCHITECTURE: jq Interpreter

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Project foundation, module ownership and stage boundaries of the standalone jq interpreter. |
| Depends On  | — |
| Provides    | jqi package, conformance harness interface |
| Phase       | 1 |

## Purpose

The product is an executable `./jq` at the application root, run as `./jq -c '<program>'` with JSON on stdin. The implementation is the Python package `jqi`. A package directory cannot be named `jq`, because the executable owns that name.

## Project Foundation

- `pyproject.toml` declares `requires-python = ">=3.11"` and an empty `[project] dependencies` list.
- `pytest` is a development dependency only. No acceptance criterion requires it.
- `uv.lock` is committed.
- `.venv` is created with `uv venv`.
- `jqi/__init__.py` makes `jqi` importable from the application root without installation.
- `check_environment.py` at the application root is a copy of the Rigging `check_environment.py`. The root executable calls its `require_environment` before it starts the interpreter.
- The root executable selects `.venv/bin/python` itself and never relies on the caller's `PATH`. When `.venv` is missing it writes instructions to stderr and exits `2`.

## Stages

```text
program text -> jqi.lexer.tokenize -> jqi.parser.parse -> jqi.checks.check -> jqi.interp.compile_program -> filter
stdin text   -> jqi.jsonio.parse_stream -> filter -> jqi.jsonio.dumps -> stdout
```

A stage consumes only the public interface of earlier stages.

## Module Ownership

| Module | Owns |
|---|---|
| `jqi.values` | jq value model, number formatting, type names, value descriptions, `JqError` |
| `jqi.jsonio` | JSON reader and writer |
| `jqi.lexer` | Tokens and `CompileError` |
| `jqi.nodes` | AST node types |
| `jqi.parser` | Grammar |
| `jqi.checks` | Static name resolution and constant checks |
| `jqi.interp` | Generator evaluator and builtin registration |
| `jqi.ops` | Operator semantics and value ordering |
| `jqi.builtins` | Native builtins and the package-owned jq prelude |
| `jqi.command` | Argument handling, input and output loop, exit codes |

## Boundaries

| Resource | Owner |
|---|---|
| stdin, stdout | `jqi.command` |
| stderr | `jqi.command`; `debug`, `stderr` and `halt_error` write through a sink it supplies |
| Process environment | `jqi.builtins` |
| Clock and timezone | `jqi.builtins` |

There is no database, configuration file or network access.

## Technical Decisions

- The evaluator compiles the AST to lazy generator closures, with a separate path mode.
- Evaluation runs in a large-stack thread with a raised recursion limit. Deep data is traversed with explicit stacks or depth counters.
- The JSON codec is jq-specific and iterative.
- Builtins that upstream defines in jq are kept as a jq prelude adapted from `sources/builtin.jq`, compiled on demand. Native code is used where needed.

## Exit Codes

| Exit | Meaning |
|---|---|
| `0` | The program compiled and ran to completion |
| `3` | The program did not compile |
| `5` | The program compiled and raised at run time |
| `2` | Unsupported invocation or missing environment |

## Conformance Harness Interface

The files under `sources/` are staged, read-only assets. The interpreter never reads them at run time. `sources/run_conformance.py` requires the `JQ` environment variable and exposes `CORPUS`, `EXCLUSIONS`, `parse_corpus`, `parse_exclusions` and `apply_exclusions`. Stories run their slice with `--select <regex> --json`. Only the terminal story runs `sh sources/full_test.sh`.

## Programmatic Acceptance

Intent: The jqi package imports from the application root and the project declares no runtime dependency, so a shadow install elsewhere or an added dependency fails the criterion.
Intent: The check reads the live pyproject.toml and the resolved jqi module path, so a bundled dependency or an installed copy changes the result.

=== AC foundation-package ===
"""
Intent: The jqi package imports from the application root and the project declares no runtime dependency, so a shadow install or an added dependency fails.
Intent: The check reads pyproject.toml and the imported module path, so it fails if jqi resolves to an installed copy elsewhere or if a dependency is added.
"""

import sys
import tomllib
from pathlib import Path

sys.path.insert(0, ".")
import jqi

project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]
assert project.get("dependencies", []) == [], project.get("dependencies")
assert Path(jqi.__file__).resolve().parent == Path("jqi").resolve(), jqi.__file__
=== END AC foundation-package ===

Intent: The staged corpus parses to the expected 550 cases and every one of the 13 exclusions still matches a case, so a drifted corpus or exclusion list fails here.
Intent: The counts 550 and 13 are the exact staged values, so a drifted corpus or exclusion list changes the parsed length and fails the criterion.

=== AC foundation-staging ===
"""
Intent: The staged corpus parses to the expected 550 cases and all 13 exclusions still match a case, so a drifted corpus or exclusion list fails here.
Intent: It runs the harness parsers in process and claims nothing about the interpreter; the counts 550 and 13 are the exact staged values a drift would change.
"""

import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

EXPECTED_CASES = 550
EXPECTED_EXCLUSIONS = 13

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
assert len(cases) == EXPECTED_CASES, len(cases)
assert len(excluded) == EXPECTED_EXCLUSIONS, len(excluded)
=== END AC foundation-staging ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library at run time.
- Do not shell out to a system `jq` and do not use any third-party jq implementation or binding.
- Do not modify, rewrite, trim, regenerate or substitute any file under `sources/`.
- No network access and no package installation at run time.
