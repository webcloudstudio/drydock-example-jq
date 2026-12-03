# Evidence: Block 1 · Foundational (block-1)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 5192
- execution id: 20261028.160829.836Z-6709d7da

## Stories built
- Establish the Python application structure and interpreter boundaries. (foundation) [story]

## Reusable compacts
- ARCHITECTURE_compact.md

## Stacked context
- implements: python.md (SP 814)
- compass: COMPASS.md (SP 3420)
- implements: ARCHITECTURE.md (SP 869)

## Build directory changes
- jq
- jq_interpreter/__init__.py
- jq_interpreter/__main__.py
- jq_interpreter/builtins.py
- jq_interpreter/command.py
- jq_interpreter/errors.py
- jq_interpreter/evaluator.py
- jq_interpreter/lexer.py
- jq_interpreter/parser.py
- pyproject.toml
- tests/conftest.py
- tests/test_foundation.py
- uv.lock

## Pre-build acceptance observation
- RED: foundation-errors (ARCHITECTURE.md)
  intent: The foundation exposes separate compile and runtime exception contracts for later interpreter stages.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "foundation-errors.py", line 1, in <module>
        from jq_interpreter.errors import CompileError, RuntimeError as JqRuntimeError
    ModuleNotFoundError: No module named 'jq_interpreter'

## Post-build programmatic acceptance
- PASS: foundation-errors (ARCHITECTURE.md)
  intent: The foundation exposes separate compile and runtime exception contracts for later interpreter stages.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
<reusable-compact filename="ARCHITECTURE.md">
Package `jq_interpreter` exposes distinct `CompileError` and interpreter `RuntimeError` contracts; `lexer.tokenize`, `parser.parse`, and lazy `evaluator.evaluate` boundaries; immutable lexical environments; builtin registration; and a command entry point mapping compile/runtime failures to exit codes 3/5. Root executable `jq` is required. Standard library only.
</reusable-compact>

RESULT: SUCCESS

FILES CHANGED:
- pyproject.toml
- uv.lock
- jq
- jq_interpreter/__init__.py
- jq_interpreter/__main__.py
- jq_interpreter/errors.py
- jq_interpreter/lexer.py
- jq_interpreter/parser.py
- jq_interpreter/evaluator.py
- jq_interpreter/builtins.py
- jq_interpreter/command.py
- tests/conftest.py
- tests/test_foundation.py

SUMMARY:
Established the Python interpreter package, lazy evaluation and lexical environment contracts, builtin boundary, root executable, distinct error types, and deterministic tests. `pytest -q` passes; launcher checks confirm exit codes 3 and 5.

BLOCKERS:
- None
