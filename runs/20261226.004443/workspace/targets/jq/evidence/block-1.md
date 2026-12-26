# Evidence: Block 1 · Foundational (block-1)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 12806
- execution id: 20261226.013456.226Z-257a0203

## Stories built
- Stand up the project tree, the root jq launcher, shared value and error types, and the project test runner. (foundation) [story]

## Reusable compacts
- ARCHITECTURE_compact.md

## Stacked context
- implements: python.md (SP 1735)
- compass: COMPASS.md (SP 5223)
- implements: ARCHITECTURE.md (SP 2665)
- stack: common.md (SP 2776)

## Build directory changes
- .gitignore
- jq
- jqlib/__init__.py
- jqlib/check_environment.py
- jqlib/cli.py
- jqlib/errors.py
- jqlib/values.py
- pyproject.toml
- tests/test_errors.py
- tests/test_launcher.py
- tests/test_values.py
- uv.lock

## Pre-build acceptance observation
- RED: a2174900-6e11-5541-931e-96ea4f93d9dc (ARCHITECTURE.md)
  intent: Compile and run-time errors carry their exit status and payload, and control signals are not catchable as jq errors.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "a2174900-6e11-5541-931e-96ea4f93d9dc.py", line 4, in <module>
        from jqlib.errors import BreakSignal, HaltSignal, JqCompileError, JqRuntimeError
    ModuleNotFoundError: No module named 'jqlib'
- RED: aec2b90a-aca9-5e21-b6b3-f7689e21498f (ARCHITECTURE.md)
  intent: Parsed number literals keep their text until arithmetic produces a new double, and each value has its jq type name.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "aec2b90a-aca9-5e21-b6b3-f7689e21498f.py", line 4, in <module>
        from jqlib.values import JqNumber, is_truthy, type_name
    ModuleNotFoundError: No module named 'jqlib'

## Post-build programmatic acceptance
- PASS: a2174900-6e11-5541-931e-96ea4f93d9dc (ARCHITECTURE.md)
  intent: Compile and run-time errors carry their exit status and payload, and control signals are not catchable as jq errors.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.004443/build/.drydock-candidates/1dbdf678-c814-4f72-9bbd-4f78e9b95b31/4c4446b8-cdf5-4a6e-8d23-f56d668ffb23/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: aec2b90a-aca9-5e21-b6b3-f7689e21498f (ARCHITECTURE.md)
  intent: Parsed number literals keep their text until arithmetic produces a new double, and each value has its jq type name.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.004443/build/.drydock-candidates/1dbdf678-c814-4f72-9bbd-4f78e9b95b31/4c4446b8-cdf5-4a6e-8d23-f56d668ffb23/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
Only `pyproject.toml`, `sources/`, and git metadata exist, so the whole foundation is new work. I'll write the launcher, the `jqlib` package, and the tests, then sync the environment with `uv`.Tests pass (30) and the launcher exits 2 from both the root and another directory. Next I'll run the two acceptance checks as written and confirm `sources/` is untouched.The foundation block is in place. The 30 tests pass and both acceptance checks pass when run as written.

<reusable-compact filename="ARCHITECTURE.md">
# ARCHITECTURE: jq (consumer contract)

- Executable: `./jq -c '<program>'` at application root. Reads JSON on stdin, writes compact JSON per output line.
- Launcher `jq`: uses `<root>/.venv/bin/python` if present (re-exec when `sys.prefix` differs), else `python3`. Calls `jqlib.check_environment.require_environment([])`, delegates to `jqlib.cli.main(argv) -> int`, exits with its return.
- Package `jqlib` (must not be named `jq`). Stdlib only at runtime. Nothing under `jqlib` reads `sources/` at run time.
- Pipeline: parse args -> tokenize (`jqlib.lexer.tokenize`) -> parse (`jqlib.parser.parse`) -> static checks -> decode stdin (`jqlib.jsonin.parse_stream`) -> evaluate generator (`jqlib.interp.run`) -> encode (`jqlib.jsonout.dumps`). Stages 2-4 complete before any input is evaluated.
- Module owners: cli (args, stdio, exit status; only module touching stdin/stdout), errors, values, jsonin, jsonout, lexer, parser, interp, prelude (jq-defined builtins as package text), paths, regex, dates.
- Errors (`jqlib.errors`):
  - `JqCompileError(message)`: `.message`, `exit_code = 3`.
  - `JqRuntimeError(value)`: `.value` (any jq value), `exit_code = 5`.
  - `BreakSignal(label)`: `.label`.
  - `HaltSignal(exit_code=0, message=None)`: `.exit_code`, `.message` (raw stderr text).
  - Break and halt derive from `Exception` only, never from the jq error classes.
- Values (`jqlib.values`): null=`None`, boolean=`bool`, number=`float` or `JqNumber(literal)` (float subclass, `.literal` keeps text; arithmetic yields plain float), string=`str`, array=`list`, object=`dict` with str keys, insertion ordered. Values are immutable by convention.
  - `type_name(v)` -> "null"|"boolean"|"number"|"string"|"array"|"object".
  - `is_truthy(v)`: false only for None and False.
- Verification: `pytest -q` (uv-managed `.venv`, `pyproject.toml`, committed `uv.lock`), Python >= 3.11.
</reusable-compact>

RESULT: SUCCESS

FILES CHANGED:
- pyproject.toml
- uv.lock
- .gitignore
- jq
- jqlib/__init__.py
- jqlib/cli.py
- jqlib/errors.py
- jqlib/values.py
- jqlib/check_environment.py
- tests/test_errors.py
- tests/test_values.py
- tests/test_launcher.py

SUMMARY:
- **Project tree:** `jqlib/` package (not named `jq`), `tests/` run by `pytest -q`, `pyproject.toml` with no runtime dependencies and a dev-only `pytest>=8` group. `uv.lock` is committed. A `.gitignore` excludes `.venv/`, caches and bytecode.
- **Root launcher `jq`:** executable with a `python3` shebang. It resolves its own directory through symlinks and re-executes under `.venv/bin/python` when present. It calls `require_environment([])` and delegates to `jqlib.cli.main`.
- **CLI placeholder:** `jqlib/cli.py` writes a diagnostic to stderr and returns `2`. The command-line story replaces it.
- **Errors and values:** `jqlib/errors.py` and `jqlib/values.py` implement the contracts in ARCHITECTURE.md.
- **Environment check:** `jqlib/check_environment.py` is a verbatim copy of the Rigging file.

Checks run:
- `uv lock` resolved 7 packages. `uv sync` created `.venv` (CPython 3.12.13).
- `.venv/bin/python -m pytest -q`: 30 passed, exit 0.
- `./jq -c .` returns 2 from the root and from `/tmp`. This is the expected placeholder status.
- The two programmatic acceptance checks (`foundation-errors`, `foundation-values`) ran in-process from the application root with `python3 -I`: PASS.
- `git status` shows no changes under `sources/`.

Not run: the conformance harness and `sources/full_test.sh`. This block is foundational and not terminal, so they are out of scope here.

Choices I made:
- `pytest` is the only dev dependency. The spec asks for `pytest -q` but does not name a test package, and `pytest` is the standard one.
- `pyproject.toml` sets `pythonpath = ["."]` so tests import `jqlib` without installing the project.
- `JqNumber` takes the literal text as its only constructor argument and computes the double itself.

<blueprint-decisions>
[{"spec":"ARCHITECTURE.md","severity":"Low","subject":"Dev-only pytest dependency","decision":"The spec requires 'no runtime dependencies' and 'pytest -q' but does not name a test package. I declared pytest>=8 in a dev dependency group, so runtime dependencies stay empty. Is that acceptable?"}]
</blueprint-decisions>
