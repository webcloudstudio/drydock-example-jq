# Evidence: Block 19 · Service (block-19)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 4807
- execution id: 20261028.173858.070Z-08d9213e

## Stories built
- Implement recursive traversal and streaming utilities. (traversal) [story]

## Acceptance tooling authorization
- FEATURE-Traversal.md#traversal-corpus: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-Traversal.md (SP 547)
- context: ARCHITECTURE_compact.md (SP 129)

## Build directory changes
- jq_interpreter/evaluator.py
- tests/test_traversal.py

## Pre-build acceptance observation
- RED: traversal-corpus (FEATURE-Traversal.md)
  intent: Recursive walking and stream conversion execute their corpus cases with their required ordering.
  return code: 1
  stdout:
    {
      "candidate": [
        "/mnt/c/Users/barlo/projects/drydock/uat/jq/runs/20261028.145919/build/jq/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 4,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 2416,
          "program": "walk(.)",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "{\"x\":0}"
          ],
          "actual": []
        },
        {
          "line": 2420,
          "program": "walk(1)",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "1"
          ],
          "actual": []
        },
        {
          "line": 2425,
          "program": "[walk(.,1)]",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[{\"x\":0},1]"
          ],
          "actual": []
        },
        {
          "line": 2430,
          "program": "walk(select(IN({}, []) | not))",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "{\"a\":1}"
          ],
          "actual": []
        }
      ]
    }
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=4 error=0 skip=0 total=4 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 4, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "traversal-corpus.py", line 17, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 4, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: traversal-corpus (FEATURE-Traversal.md)
  intent: Recursive walking and stream conversion execute their corpus cases with their required ordering.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/mnt/c/Users/barlo/projects/drydock/uat/jq/runs/20261028.145919/build/jq/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 4,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }

## Build summary
RESULT: SUCCESS

FILES CHANGED:
- jq_interpreter/evaluator.py
- tests/test_traversal.py

SUMMARY:
Implemented recursive traversal, post-order `walk`, stream conversion, truncation, reconstruction, and `IN` membership support.

Checks passed:
- `pytest -q`
- Scoped traversal conformance: 4 passed, 0 failed, 0 errored

BLOCKERS:
- None
