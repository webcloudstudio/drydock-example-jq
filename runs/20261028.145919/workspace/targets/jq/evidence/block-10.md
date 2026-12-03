# Evidence: Block 10 · Service (block-10)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 4814
- execution id: 20261028.162504.146Z-859daf3c

## Stories built
- Generate and retrieve jq paths. (paths) [story]

## Acceptance tooling authorization
- FEATURE-Paths.md#paths-corpus: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-Paths.md (SP 557)
- context: ARCHITECTURE_compact.md (SP 129)

## Build directory changes
- jq_interpreter/evaluator.py
- tests/test_paths.py

## Pre-build acceptance observation
- RED: paths-corpus (FEATURE-Paths.md)
  intent: Path generation and lookup execute the selected corpus cases with the required path values.
  return code: 1
  stdout:
    {
      "candidate": [
        "/mnt/c/Users/barlo/projects/drydock/uat/jq/runs/20261028.145919/build/jq/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 3,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 1110,
          "program": "path(.foo[0,1])",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[\"foo\", 0]",
            "[\"foo\", 1]"
          ],
          "actual": []
        },
        {
          "line": 1119,
          "program": "path(.)",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 1201,
          "program": "pick(.a.b.c)",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "{\"a\":{\"b\":{\"c\":null}}}"
          ],
          "actual": []
        }
      ]
    }
    
    0 passed, 3 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=3 error=0 skip=0 total=3 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 3, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "paths-corpus.py", line 18, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 3, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: paths-corpus (FEATURE-Paths.md)
  intent: Path generation and lookup execute the selected corpus cases with the required path values.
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
        "pass": 3,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    3 passed, 0 failed, 0 errored

## Build summary
RESULT: SUCCESS

FILES CHANGED:
- jq_interpreter/evaluator.py
- tests/test_paths.py

SUMMARY:
Implemented ordered `path`, `paths`, `getpath`, and `pick` behavior with path-aware traversal, missing-value handling, and runtime validation.

Checks passed:
- `pytest -q` — 57 passed
- Scoped paths acceptance — 3 passed, 0 failed, 0 errored

BLOCKERS:
- None
