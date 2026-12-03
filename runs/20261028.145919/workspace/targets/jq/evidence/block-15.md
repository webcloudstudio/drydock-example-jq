# Evidence: Block 15 · Service (block-15)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 4860
- execution id: 20261028.172328.650Z-a61dbcea

## Stories built
- Implement string and regular-expression builtins. (strings) [story]

## Acceptance tooling authorization
- FEATURE-Strings.md#string-conformance: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-Strings.md (SP 600)
- context: ARCHITECTURE_compact.md (SP 129)

## Build directory changes
- jq_interpreter/builtins.py
- jq_interpreter/evaluator.py
- tests/test_strings.py

## Pre-build acceptance observation
- RED: string-conformance (FEATURE-Strings.md)
  intent: String searches, trimming, splitting, and joining execute their applicable corpus cases.
  return code: 1
  stdout:
    {
      "candidate": [
        "/mnt/c/Users/barlo/projects/drydock/uat/jq/runs/20261028.145919/build/jq/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 9,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 1516,
          "program": "split(\"\")",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[\"a\",\"b\",\"c\"]"
          ],
          "actual": []
        },
        {
          "line": 1569,
          "program": "trim, ltrim, rtrim",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "\"abc\"",
            "\"abc\\u0009\\u000A\\u000B\\u000C\\u000D\\u0020\\u0085\\u00A0\\u1680\\u2000\\u2001\\u2002\\u2003\\u2004\\u2005\\u2006\\u2007\\u2008\\u2009\\u200A\\u2028\\u2029\\u202F\\u205F\\u3000\"",
            "\"\\u0009\\u000A\\u000B\\u000C\\u000D\\u0020\\u0085\\u00A0\\u1680\\u2000\\u2001\\u2002\\u2003\\u2004\\u2005\\u2006\\u2007\\u2008\\u2009\\u200A\\u2028\\u2029\\u202F\\u205F\\u3000abc\""
          ],
          "actual": []
        },
        {
          "line": 1581,
          "program": "indices(1)",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[1,2,6]"
          ],
          "actual": []
        },
        {
          "line": 1585,
          "program": "indices([1,2])",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[1,8]"
          ],
          "actual": []
        },
        {
          "line": 1589,
          "program": "indices([1,2])",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 1593,
          "program": "indices(\", \")",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[3,9,14]"
          ],
          "actual": []
        },
        {
          "line": 1597,
          "program": "index(\"!\")",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "14"
          ],
          "actual": []
        },
        {
          "line": 1823,
          "program": "ascii_upcase",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "\"USEFUL BUT NOT FOR \u00e9\""
          ],
          "actual": []
        },
        {
          "line": 2018,
          "program": "join(\",\")",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "\"1,2,true,false,3.4\""
          ],
          "actual": []
        }
      ]
    }
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=9 error=0 skip=0 total=9 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 9, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "string-conformance.py", line 17, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 9, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: string-conformance (FEATURE-Strings.md)
  intent: String searches, trimming, splitting, and joining execute their applicable corpus cases.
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
        "pass": 9,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }

## Build summary
RESULT: SUCCESS

FILES CHANGED:
- jq_interpreter/builtins.py
- jq_interpreter/evaluator.py
- tests/test_strings.py

SUMMARY:
Implemented string, Unicode, regex, capture, scan, split, substitution, and case-conversion builtins. Scoped conformance: 9 passed, 0 failed. Project tests: 139 passed.

BLOCKERS:
- None
