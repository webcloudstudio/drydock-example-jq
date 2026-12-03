# Evidence: Block 12 · Service (block-12)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 4899
- execution id: 20261028.163006.289Z-1b92be5d

## Stories built
- Implement reductions and generator control. (loops) [story]

## Acceptance tooling authorization
- FEATURE-GeneratorControl.md#generator-control-conformance: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-GeneratorControl.md (SP 637)
- context: ARCHITECTURE_compact.md (SP 129)

## Build directory changes
- jq_interpreter/evaluator.py
- jq_interpreter/parser.py
- tests/test_generator_control.py

## Pre-build acceptance observation
- RED: generator-control-conformance (FEATURE-GeneratorControl.md)
  intent: Reduction, intermediate extraction, and bounded generator consumption pass their applicable corpus cases.
  return code: 1
  stdout:
    {
      "candidate": [
        "/mnt/c/Users/barlo/projects/drydock/uat/jq/runs/20261028.145919/build/jq/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 7,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 341,
          "program": "[foreach .[] as [$i, $j] (0; . + $i - $j)]",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[1,3,5]"
          ],
          "actual": []
        },
        {
          "line": 361,
          "program": "[limit(3; .[])]",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[11,22,33]"
          ],
          "actual": []
        },
        {
          "line": 377,
          "program": "[skip(3; .[])]",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[4,5,6,7,8,9]"
          ],
          "actual": []
        },
        {
          "line": 385,
          "program": "[skip(3; .[])]",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 393,
          "program": "nth(1; 0,1,error(\"foo\"))",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "1"
          ],
          "actual": []
        },
        {
          "line": 410,
          "program": "first(1,error(\"foo\"))",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "1"
          ],
          "actual": []
        },
        {
          "line": 899,
          "program": "reduce .[] as $x (0; . + $x)",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "7"
          ],
          "actual": []
        }
      ]
    }
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=7 error=0 skip=0 total=7 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 7, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "generator-control-conformance.py", line 17, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 7, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: generator-control-conformance (FEATURE-GeneratorControl.md)
  intent: Reduction, intermediate extraction, and bounded generator consumption pass their applicable corpus cases.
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
        "pass": 7,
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
- jq_interpreter/parser.py
- tests/test_generator_control.py

SUMMARY:
Implemented reductions, foreach, labels/break, and lazy generator controls. `pytest -q`: 79 passed. Scoped conformance: 7 passed, 0 failed, 0 errored.

BLOCKERS:
- None
