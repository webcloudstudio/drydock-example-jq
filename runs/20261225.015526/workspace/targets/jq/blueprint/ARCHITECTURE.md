---
drydock_blueprint_id: a5449818-4979-4be5-92d2-9254ce939ac7
drydock_core_id: a5449818-4979-4be5-92d2-9254ce939ac7
---
# ARCHITECTURE: jq Interpreter

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Project layout, processing pipeline, module ownership and evaluation model of the standalone jq interpreter. |
| Depends On  | — |
| Provides    | jqi-package |
| Phase       | 1 |

## Purpose

The product is an executable named `jq` at the application root, invoked as `./jq -c '<program>'`. It is written in Python 3.11 or newer with the standard library only. It reads JSON from standard input and writes one compact JSON value per line for each value the program produces.

The foundation story creates the project root:

- the package `jqi/` with `jqi/__init__.py`;
- `pyproject.toml` with project name `jqi`, an empty runtime `dependencies` list, and pytest declared only in a development dependency group;
- the committed `uv.lock`;
- a `tests/` directory holding at least one test, run by `pytest -q`.

The `.venv` environment is created by `uv venv`. The application has no third-party import, so no startup environment check is needed to run it. The foundation story does not create the root `jq` executable.

## Pipeline

1. The program argument is tokenized by the lexer.
2. The parser builds an abstract syntax tree.
3. Static resolution rejects unresolved names and other static errors.
4. The tree is compiled into generator closures.
5. Each JSON value read from standard input is evaluated in turn.
6. The compact encoder writes each output value to standard output.

A failure in steps 1 to 4 is a compile failure with exit status `3`. An uncaught error in step 5 has exit status `5`. A completed run has exit status `0`. Diagnostics go to standard error.

## Value Model

| jq type | Python representation |
|---|---|
| null | `None` |
| boolean | `bool` |
| number | `float`, or `jqi.values.JNum` (a `float` subclass that carries a source literal) |
| string | `str` |
| array | `list` |
| object | `dict` with `str` keys, in insertion order |

A boolean is never a number. Values are immutable by convention: an operation that changes an array or object builds a new one.

## Evaluation Model

A filter is never a function that returns one value. A compiled filter evaluates an input value in a lexical environment and offers two generator closures:

- `values(value, env)` yields each output in order. Backtracking is resuming the generator.
- `paths(value, path, env)` is path mode. It yields `(output, path)` pairs, where `path` is the sequence of keys and indices that led to the output, or `None` when the output was not reached by a path.

Consequences that every later story keeps:

- Outputs are produced lazily, so a consumer can stop early without evaluating the rest.
- Outputs already yielded stay valid when a later step raises.
- Combining two filters follows jq's generator order and multiplicity.
- The environment is immutable. A new binding creates a new environment and leaves the outer one unchanged.

## Module Ownership

| Module | Owns |
|---|---|
| `jqi/values.py` | Number representation `JNum` |
| `jqi/encoder.py` | Compact JSON encoding `dumps` |
| `jqi/decoder.py` | JSON text decoding `read_values` and `JsonError` |
| `jqi/errors.py` | `CompileError`, the runtime error `JqError` and error value descriptions |
| `jqi/lexer.py` | Tokenizing |
| `jqi/parser.py` | Syntax tree construction |
| `jqi/compiler.py` | Static resolution and compilation into generator closures |
| `jqi/ops/` | Operator evaluation: access, objects, arithmetic, comparison, interpolation |
| `jqi/builtins` | Builtin registry `register` and native builtins |
| `jqi/prelude.py` | Builtins written in jq source |
| `jqi/main.py` | Argument handling, input loop, output and exit statuses |
| `jq` | Root executable that delegates to `jqi/main.py` |

Each module is created by the story that first needs it. The interpreter has no persistence, configuration, file-store or external-service boundary. Only `jqi/main.py` reads standard input and writes program output; diagnostic and halting builtins reach the process streams through an interface it supplies.

## Programmatic Acceptance

=== AC foundation-package ===
Intent: The jqi package imports from the application root, not from anywhere else on the path.

import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
import jqi

assert Path(jqi.__file__).resolve().parent == Path("jqi").resolve()
=== END AC foundation-package ===

=== AC foundation-no-runtime-dependency ===
Intent: The project manifest and lockfile declare no runtime dependency.

import tomllib
from pathlib import Path

project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]
assert project.get("dependencies", []) == []

lock = tomllib.loads(Path("uv.lock").read_text(encoding="utf-8"))
roots = [package for package in lock["package"] if package["name"] == project["name"]]
assert len(roots) == 1, len(roots)
assert roots[0].get("dependencies", []) == []
=== END AC foundation-no-runtime-dependency ===

=== AC foundation-test-runner ===
Intent: The project test runner collects and passes the project's own tests.
Requires: python-package=pytest; scope=test

import subprocess
import sys

result = subprocess.run([sys.executable, "-m", "pytest", "-q"], capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
=== END AC foundation-test-runner ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library at run time.
- Do not use a third-party jq implementation or binding, and do not run a system `jq` executable.
- Do not write, modify, regenerate or substitute any file under `sources/`.
- No network access or package installation is needed to run the interpreter.
- Preserve generator ordering, multiplicity, backtracking and partial output before a runtime error.
- Keep compile failures (`3`) distinct from runtime failures (`5`).
