# Evidence: Block 6 · Service (block-6)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 4922
- execution id: 20261028.161435.380Z-bed99471

## Stories built
- Construct and access jq arrays and objects. (constructors) [story]

## Acceptance tooling authorization
- FEATURE-Collections.md#collections-corpus: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-Collections.md (SP 663)
- context: ARCHITECTURE_compact.md (SP 129)

## Build directory changes
- jq_interpreter/evaluator.py
- jq_interpreter/parser.py
- tests/test_evaluator.py
- tests/test_parser.py

## Pre-build acceptance observation
- RED: collections-corpus (FEATURE-Collections.md)
  intent: Collection construction and access execute the selected corpus programs with the required output streams.
  return code: 1
  stdout:
    FAIL jq.test:114  output mismatch
        program:  {a: 1}
        input:    null
        expected: ['{"a":1}']
        actual:   (no output)
        stderr:   unsupported filter object
    FAIL jq.test:148  output mismatch
        program:  .foo
        input:    {"foo": 42, "bar": 43}
        expected: ['42']
        actual:   (no output)
        stderr:   unsupported filter index
    FAIL jq.test:237  output mismatch
        program:  .[]
        input:    [1,2,3]
        expected: ['1', '2', '3']
        actual:   (no output)
        stderr:   unsupported filter each
    FAIL jq.test:253  output mismatch
        program:  [.]
        input:    [2]
        expected: ['[[2]]']
        actual:   (no output)
        stderr:   unsupported filter array
    FAIL jq.test:261  output mismatch
        program:  [{}]
        input:    [2]
        expected: ['[{}]']
        actual:   (no output)
        stderr:   unsupported filter array
    0 passed, 5 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=5 error=0 skip=0 total=5 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 5, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "collections-corpus.py", line 24, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 5, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: collections-corpus (FEATURE-Collections.md)
  intent: Collection construction and access execute the selected corpus programs with the required output streams.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    5 passed, 0 failed, 0 errored

## Build summary
RESULT: SUCCESS

FILES CHANGED:
- jq_interpreter/evaluator.py
- jq_interpreter/parser.py
- tests/test_evaluator.py
- tests/test_parser.py

SUMMARY:
Implemented jq arrays, objects, field/index access, iteration, slices, missing-value behavior, string interpolation, and variable object keys.

Checks passed:
- `pytest -q`: 36 passed
- Scoped conformance: 5 passed, 0 failed, 0 errored
- Executable-level jq checks passed

BLOCKERS:
- None
