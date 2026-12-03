# Evidence: Block 11 · Service (block-11)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 5007
- execution id: 20261028.162653.250Z-cc39002e

## Stories built
- Update and delete values through jq paths. (assignment) [story]

## Acceptance tooling authorization
- FEATURE-Assignment.md#assignment-conformance: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-Assignment.md (SP 722)
- context: ARCHITECTURE_compact.md (SP 129)

## Build directory changes
- jq_interpreter/evaluator.py
- tests/test_assignment.py

## Pre-build acceptance observation
- RED: assignment-conformance (FEATURE-Assignment.md)
  intent: Path mutation and assignment cases execute with the jq output and error behavior specified by the corpus.
  return code: 1
  stdout:
    FAIL jq.test:1153  output mismatch
        program:  map(getpath([2])), map(setpath([2]; 42)), map(delpaths([[2]]))
        input:    [[0], [0,1], [0,1,2]]
        expected: ['[null, null, 2]', '[[0,null,42], [0,1,42], [0,1,42]]', '[[0], [0,1], [0,1]]']
        actual:   (no output)
        stderr:   unknown function map
    FAIL jq.test:1197  output mismatch
        program:  setpath([-1]; 1)
        input:    [0]
        expected: ['[1]']
        actual:   (no output)
        stderr:   unknown function setpath
    FAIL jq.test:1221  output mismatch
        program:  .message = "goodbye"
        input:    {"message": "hello"}
        expected: ['{"message": "goodbye"}']
        actual:   (no output)
        stderr:   unsupported operator =
    FAIL jq.test:1225  output mismatch
        program:  .foo = .bar
        input:    {"bar":42}
        expected: ['{"foo":42, "bar":42}']
        actual:   (no output)
        stderr:   unsupported operator =
    FAIL jq.test:1229  output mismatch
        program:  .foo |= .+1
        input:    {"foo": 42}
        expected: ['{"foo": 43}']
        actual:   (no output)
        stderr:   cannot add values
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=5 error=0 skip=0 total=5 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 5, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "assignment-conformance.py", line 23, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 5, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: assignment-conformance (FEATURE-Assignment.md)
  intent: Path mutation and assignment cases execute with the jq output and error behavior specified by the corpus.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
RESULT: SUCCESS

FILES CHANGED:
- jq_interpreter/evaluator.py
- tests/test_assignment.py

SUMMARY:
Implemented immutable `setpath`, `delpaths`, `del`, assignments, updates, slice replacement, and deletion semantics. Added focused mutation tests.

Checks passed:

- `pytest -q` — 65 passed
- Scoped conformance — 5 passed, 0 failed, 0 errored

BLOCKERS:
- None
