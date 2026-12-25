# ARCHITECTURE: jq Interpreter

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Project layout, stage pipeline, module boundaries and evaluation invariants of the jq interpreter. |

## Purpose

The product is an executable file named `jq` at the application root, run as
`./jq -c '<program>'` with JSON on standard input. It is a jq interpreter written in Python
3.11 or newer using only the standard library. `sources/jq-manual.txt` is the normative
specification. `sources/parser.y`, `sources/lexer.l` and `sources/builtin.jq` settle syntax and
builtin semantics, and `sources/jq.test` is the conformance corpus.

## Project Layout

| Path | Content |
|------|---------|
| `jq` | Executable Python script. Selects the interpreter and delegates to `jqi.cli`. |
| `jqi/` | The interpreter package. Holds all implementation and builtin definitions. |
| `tests/` | The project test suite, run by `pytest -q`. |
| `bin/` | Launchers required by the language foundation. `bin/test` runs the project tests. |
| `pyproject.toml` | Project metadata with an empty runtime dependency list. |
| `uv.lock` | Committed lockfile. |
| `README.md` | Completed by the terminal story. |
| `sources/` | Staged, read-only scoring assets and reference files. |

### Launcher

`jq` is a `#!/usr/bin/env python3` script with the executable bit set. When
`.venv/bin/python` exists beside the script and is not the running interpreter, the script
re-executes under it. Otherwise it continues under the system `python3`. It resolves `jqi/`
relative to its own location, so it works from any working directory. It installs nothing,
needs no network and reads no file under `sources/`.

## Stage Pipeline

| Order | Stage | Module |
|-------|-------|--------|
| 1 | Program argument | `jqi/cli.py` |
| 2 | Lexer | `jqi/lexer.py` |
| 3 | Parser, producing a syntax tree | `jqi/parser.py`, `jqi/ast.py` |
| 4 | Static checks and name resolution | `jqi/compiler.py` |
| 5 | Compiled generator program | `jqi/compiler.py` |
| 6 | Evaluator over each stdin value | `jqi/eval/` or modules imported by the compiler |
| 7 | Compact JSON writer | `jqi/jsonio.py` |

The program is compiled completely before any input is read or any output is written.

## Module Ownership

| Boundary | Owning module | Permitted low-level access |
|----------|---------------|----------------------------|
| Process arguments, standard streams, exit status | `jqi/cli.py` | `sys.argv`, `sys.stdin`, `sys.stdout`, `sys.stderr`, `threading` |
| JSON text input and output | `jqi/jsonio.py` | none |
| Value model and number carrier | `jqi/values.py` | none |
| Error and control signals | `jqi/errors.py` | none |
| Builtin registry and definitions | `jqi/builtins/` | Environment variables and clock, only in the builtins that specify them |
| Persistence, configuration, file store, external services | none | The product has none of these. |

## Value Model

| jq type | Python representation |
|---------|-----------------------|
| null | `None` |
| boolean | `bool` |
| number | `float`, or `jqi.values.JNumber`, a `float` subclass with a `literal` attribute |
| string | `str` |
| array | `list` |
| object | `dict` with string keys, preserving insertion order |

A `JNumber` comes only from a number literal in the input or the program. Arithmetic returns a
plain `float`, so a computed value carries no literal. Numbers are never stored as Python `int`.
Equality and ordering never treat a boolean as a number.

## Evaluation Model

Every compiled node is one object with two methods:

- `run(value, env)` returns a lazy Python generator of output values.
- `paths(value, path, env)` is path mode. It returns a lazy generator of `(value, path)` pairs.
  `path` is a tuple of keys, or `None` for a value that no path reaches. Using a `None` path
  where a path is required raises the runtime error for an invalid path expression.

`env` is an immutable lexical environment holding variables, functions and labels. A filter
argument is a closure of a node and its defining environment, so it works in both modes.

### Invariants kept by every story

1. Outputs keep jq order and multiplicity. A node never collects a stream that jq produces lazily.
2. Values produced before an error are already written.
3. Errors raised downstream of a `try` are never caught by it. A `try` guards only the pull of the
   next value from its body, never the `yield` to its consumer.
4. `break` is not catchable by `try`, `?` or `//`.
5. jq values are immutable. An update builds new containers and never mutates a shared one.
6. Path mode uses the same node interface as value mode, so functions and filter arguments work
   inside path expressions.
7. Compilation and execution run in a dedicated thread with an enlarged stack (at least 256 MiB
   where the platform allows) and a raised recursion limit.

## Errors and Signals

| Class in `jqi/errors.py` | Meaning |
|--------------------------|---------|
| `CompileError` | The program does not compile. Exit `3`. |
| `JqError` | Runtime error carrying any jq value. Catchable by `try`. Uncaught, exit `5`. |
| `Break` | Non-local exit to one lexical label. Not an error. |
| `Halt` | Stops the program with a given status and message. |

## Interfaces Between Stages

| Interface | Contract |
|-----------|----------|
| `jqi.cli.main(argv) -> int` | Parses arguments, runs the program and returns the exit status. |
| `jqi.jsonio` | Reads JSON values from text and writes compact JSON. |
| `jqi.lexer.tokenize(source)` | Returns the token list. |
| `jqi.parser.parse(source)` | Returns the syntax tree or raises `CompileError`. |
| `jqi.compiler.compile_program(source)` | Returns a compiled program with `run(value)`, or raises `CompileError`. |
| `jqi.builtins.registry` | Builtins keyed by name and arity. |

## Acceptance Rules For All Stories

- The harness is run only as `--select <regex> --json`, with `JQ` added to the inherited
  environment, using the three assertions of the COMPASS.md template. Only the terminal story
  runs `sh sources/full_test.sh`.
- The selector is a module-level literal. No criterion declares `Probe` or `Probe Count`, because
  COMPASS.md forbids the enumeration flag they need.
- Every selector matches at least one case.
- A case that needs a later construct is left out of the slice and tested by a later integration
  story.
- Nothing under `sources/` is edited.

## Programmatic Acceptance

=== AC foundation-staging ===
Intent: The staged harness imports, the corpus parses into the case count COMPASS.md states, and every declared exclusion still matches a case.

import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

EXPECTED_CASES = 550
EXPECTED_EXCLUSIONS = 13

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
print(f"{len(cases)} cases, {len(excluded)} excluded")
assert len(cases) == EXPECTED_CASES, len(cases)
assert len(excluded) == EXPECTED_EXCLUSIONS, len(excluded)
=== END AC foundation-staging ===

## User Acceptance

- None.

## Guardrails

- Use only the Python standard library.
- Do not shell out to a system `jq`, and do not use a third-party jq implementation or binding.
- Do not modify, rewrite, trim, regenerate or substitute any file under `sources/`.
- Read no file under `sources/` at run time.
- Install nothing and use no network.
