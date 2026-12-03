# Evidence: Block 4 · Service (block-4)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 4854
- execution id: 20261028.161116.293Z-2654a177

## Stories built
- Parse and statically validate jq programs. (parser) [story]

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-Parser.md (SP 559)
- context: ARCHITECTURE_compact.md (SP 129)

## Build directory changes
- jq_interpreter/parser.py
- tests/test_parser.py

## Pre-build acceptance observation
- GREEN (prepassed): parser-valid (FEATURE-Parser.md)
  intent: The parser accepts a composed expression and returns a syntax tree without evaluating it.
  return code: 0
- RED: parser-invalid (FEATURE-Parser.md)
  intent: Syntax and static scope errors are reported as compilation failures.
  return code: 1
  stderr:
    --- drydock: values at failure ---
      source = '. as $x | $missing'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "parser-invalid.py", line 10, in <module>
        raise AssertionError(f"accepted invalid program: {source!r}")
    AssertionError: accepted invalid program: '. as $x | $missing'

## Post-build programmatic acceptance
- PASS: parser-valid (FEATURE-Parser.md)
  intent: The parser accepts a composed expression and returns a syntax tree without evaluating it.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: parser-invalid (FEATURE-Parser.md)
  intent: Syntax and static scope errors are reported as compilation failures.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
RESULT: SUCCESS

FILES CHANGED:
- jq_interpreter/parser.py
- tests/test_parser.py

SUMMARY:
Implemented recursive-descent jq parsing with AST generation, lexical scope validation, labels, function arity checks, constructors, control forms, interpolation, and module directives.

Checks passed:
- `pytest -q` — 25 passed
- Declared parser acceptance checks passed.

BLOCKERS:
- None
