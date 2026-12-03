# Evidence: Block 22 · Service (block-22)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 5234
- execution id: 20261028.174821.454Z-30c7e86e

## Stories built
- Deliver the standalone jq command interface. (cli) [story]

## Acceptance tooling authorization
- FEATURE-Command.md#command-stream: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-Command.md#command-errors: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-Command.md#command-corpus: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-Command.md (SP 946)
- context: ARCHITECTURE_compact.md (SP 129)

## Pre-build acceptance observation
- GREEN (prepassed): command-stream (FEATURE-Command.md)
  intent: The command returns each input unchanged in order as a compact JSON value.
  return code: 0
  stdout:
    {"a":[1,2]}
    [3,4]
- GREEN (prepassed): command-errors (FEATURE-Command.md)
  intent: Compilation and runtime failures have distinct exit statuses, and prior output survives a runtime failure.
  return code: 0
  stdout:
    7
  stderr:
    unterminated delimiter '}' at 1:2
    
    7
- GREEN (prepassed): command-corpus (FEATURE-Command.md)
  intent: Identity programs execute successfully through the command and supplied corpus runner.
  return code: 0
  stdout:
    2 passed, 0 failed, 0 errored

## Post-build programmatic acceptance
- PASS: command-stream (FEATURE-Command.md)
  intent: The command returns each input unchanged in order as a compact JSON value.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {"a":[1,2]}
    [3,4]
- PASS: command-errors (FEATURE-Command.md)
  intent: Compilation and runtime failures have distinct exit statuses, and prior output survives a runtime failure.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    7
  stderr:
    unterminated delimiter '}' at 1:2
    
    7
- PASS: command-corpus (FEATURE-Command.md)
  intent: Identity programs execute successfully through the command and supplied corpus runner.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    2 passed, 0 failed, 0 errored

## Build summary
RESULT: SUCCESS

FILES CHANGED:
- None; existing implementation satisfied the specification.

SUMMARY:
Verified command streaming, compact output, compile exit `3`, runtime exit `5`, partial output preservation, and scoped corpus conformance.

Checks:
- `pytest -q` — passed
- Declared command checks — passed
- Scoped harness — 2 passed, 0 failed, 0 errored

BLOCKERS:
- None
