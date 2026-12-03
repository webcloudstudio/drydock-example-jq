# Evidence: Block 23 · Service (block-23)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 5399
- execution id: 20261028.201455.202Z-f3d5064f

## Stories built
- Document the command and verification interface. (documentation) [story]
- Execute the remaining cross-feature conformance slices. (scoped-integration) [story]

## Acceptance tooling authorization
- FEATURE-Documentation.md#documented-command: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-Documentation.md#documented-corpus: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-ScopedConformance.md#integration-programs: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-Documentation.md (SP 533)
- context: ARCHITECTURE_compact.md (SP 129)
- implements: FEATURE-ScopedConformance.md (SP 495)

## Build directory changes
- jq_interpreter/builtins.py
- jq_interpreter/command.py
- jq_interpreter/evaluator.py
- jq_interpreter/parser.py
- tests/test_assignment.py
- tests/test_numeric.py
- tests/test_strings.py

## Pre-build acceptance observation
- GREEN (prepassed): documented-command (FEATURE-Documentation.md)
  intent: The documented command accepts JSON input and returns the input value as JSON.
  return code: 0
  stdout:
    {"items":[1,2]}
- GREEN (prepassed): documented-corpus (FEATURE-Documentation.md)
  intent: The documented command passes an executing slice of identity filters.
  return code: 0
  stdout:
    {
      "candidate": [
        "/mnt/c/Users/barlo/projects/drydock/uat/jq/runs/20261028.145919/build/jq/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 2,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    2 passed, 0 failed, 0 errored
- RED: integration-programs (FEATURE-ScopedConformance.md)
  intent: All nonempty program texts, including cross-feature and front-end cases, pass an executing selected corpus run.
  return code: 1
  stdout:
    {
      "candidate": [
        "/mnt/c/Users/barlo/projects/drydock/uat/jq/runs/20261028.145919/build/jq/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 515,
        "fail": 22,
        "error": 0,
        "skip": 13
      },
      "cases": [
        {
          "line": 725,
          "program": "[{\"a\":42},.object,10,.num,false,true,null,\"b\",[1,4]] | .[] as $x | [$x == .[]]",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[true,  true,  false, false, false, false, false, false, false]",
            "[true,  true,  false, false, false, false, false, false, false]",
            "[false, false, true,  true,  false, false, false, false, false]",
            "[false, false, true,  true,  false, false, false, false, false]",
            "[false, false, false, false, true,  false, false, false, false]",
            "[false, false, false, false, false, true,  false, false, false]",
            "[false, false, false, false, false, false, true,  false, false]",
            "[false, false, false, false, false, false, false, true,  false]",
            "[false, false, false, false, false, false, false, false, true ]"
          ],
          "actual": [
            "[true,false]",
            "[true,false]",
            "[false,true]",
            "[false,true]",
            "[false,false]",
            "[false,false]",
            "[false,false]",
            "[false,false]",
            "[false,false]"
          ]
        },
        {
          "line": 1290,
          "program": "try ((map(select(.a == 1))[].b) = 10) catch .",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "\"Invalid path expression near attempt to iterate through [{\\\"a\\\":1}]\""
          ],
          "actual": [
            "\"Invalid path expression\""
          ]
        },
        {
          "line": 1294,
          "program": "try ((map(select(.a == 1))[].a) |= .+1) catch .",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "\"Invalid path expression near attempt to iterate through [{\\\"a\\\":1}]\""
          ],
          "actual": [
            "\"Invalid path expression\""
          ]
        },
        {
          "line": 1302,
          "program": "try (def x: reverse; x=10) catch .",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "\"Invalid path expression with result [2,1,0]\""
          ],
          "actual": [
            "\"Invalid path expression\""
          ]
        },
        {
          "line": 1641,
          "program": "try (. * 1000000000) catch .",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "\"Repeat string result too long\""
          ],
          "actual": []
        },
        {
          "line": 1900,
          "program": "import \"a\" as foo; import \"b\" as bar; def fooa: foo::a; [fooa, bar::a, bar::b, foo::a]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[\"a\",\"b\",\"c\",\"a\"]"
          ],
          "actual": []
        },
        {
          "line": 1904,
          "program": "import \"c\" as foo; [foo::a, foo::c]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[0,\"acmehbah\"]"
          ],
          "actual": []
        },
        {
          "line": 1908,
          "program": "include \"c\"; [a, c]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[0,\"acmehbah\"]"
          ],
          "actual": []
        },
        {
          "line": 1912,
          "program": "import \"data\" as $e; import \"data\" as $d; [$d[].this,$e[].that,$d::d[].this,$e::e[].that]|join(\";\")",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "\"is a test;is too;is a test;is too\""
          ],
          "actual": []
        },
        {
          "line": 1917,
          "program": "import \"data\" as $a; import \"data\" as $b; def f: {$a, $b}; f",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "{\"a\":[{\"this\":\"is a test\",\"that\":\"is too\"}],\"b\":[{\"this\":\"is a test\",\"that\":\"is too\"}]}"
          ],
          "actual": []
        },
        {
          "line": 1921,
          "program": "include \"shadow1\"; e",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "2"
          ],
          "actual": []
        },
        {
          "line": 1925,
          "program": "include \"shadow1\"; include \"shadow2\"; e",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "3"
          ],
          "actual": []
        },
        {
          "line": 1929,
          "program": "import \"shadow1\" as f; import \"shadow2\" as f; import \"shadow1\" as e; [e::e, f::e]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[2,3]"
          ],
          "actual": []
        },
        {
          "line": 1969,
          "program": "modulemeta",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "{\"whatever\":null,\"deps\":[{\"as\":\"foo\",\"is_data\":false,\"relpath\":\"a\"},{\"search\":\"./\",\"as\":\"d\",\"is_data\":false,\"relpath\":\"d\"},{\"search\":\"./\",\"as\":\"d2\",\"is_data\":false,\"relpath\":\"d\"},{\"search\":\"./../lib/jq\",\"as\":\"e\",\"is_data\":false,\"relpath\":\"e\"},{\"search\":\"./../lib/jq\",\"as\":\"f\",\"is_data\":false,\"relpath\":\"f\"},{\"as\":\"d\",\"is_data\":true,\"relpath\":\"data\"}],\"defs\":[\"a/0\",\"c/0\"]}"
          ],
          "actual": []
        },
        {
          "line": 1973,
          "program": "modulemeta | .deps | length",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "6"
          ],
          "actual": []
        },
        {
          "line": 1977,
          "program": "modulemeta | .defs | length",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "2"
          ],
          "actual": []
        },
        {
          "line": 1982,
          "program": "import \"syntaxerror\" as e; .",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 1993,
          "program": "import \"test_bind_order\" as check; check::check",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2005,
          "program": "\"x\" * range(0; 12; 2) + \"\u2606\" * 8 | try -. catch .",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "\"string (\\\"\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\"",
            "\"string (\\\"xx\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\"",
            "\"string (\\\"xxxx\u2606\u2606\u2606\u2606\u2606\u2606...\\\") cannot be negated\"",
            "\"string (\\\"xxxxxx\u2606\u2606\u2606\u2606\u2606\u2606...\\\") cannot be negated\"",
            "\"string (\\\"xxxxxxxx\u2606\u2606\u2606\u2606\u2606...\\\") cannot be negated\"",
            "\"string (\\\"xxxxxxxxxx\u2606\u2606\u2606\u2606...\\\") cannot be negated\""
          ],
          "actual": [
            "\"string (\\\"\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\"",
            "\"string (\\\"xx\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\"",
            "\"string (\\\"xxxx\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\"",
            "\"string (\\\"xxxxxx\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\"",
            "\"string (\\\"xxxxxxxx\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\"",
            "\"string (\\\"xxxxxxxxxx\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\""
          ]
        },
        {
          "line": 2135,
          "program": "(.. | select(type == \"object\" and has(\"b\") and (.b | type) == \"array\")|.b) |= .[0]",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "{\"a\": {\"b\": 1}}"
          ],
          "actual": []
        },
        {
          "line": 2211,
          "program": ". - 10",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "13911860366432382"
          ],
          "actual": [
            "13911860366432384"
          ]
        },
        {
          "line": 2215,
          "program": ".[0] - 10",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "13911860366432382"
          ],
          "actual": [
            "13911860366432384"
          ]
        },
        {
          "line": 2219,
          "program": ".x - 10",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "13911860366432382"
          ],
          "actual": [
            "13911860366432384"
          ]
        },
        {
          "line": 2267,
          "program": "map(abs)",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "[1e-1, 1000000000000000002]"
          ],
          "actual": [
            "[0.1,1000000000000000000]"
          ]
        },
        {
          "line": 2487,
          "program": "try (\"foobar\" | .[1.5]) catch .",
          "status": "fail",
          "detail": "output mismatch",
          "expect_failure": false,
          "expected": [
            "\"Cannot index string with number (1.5)\""
          ],
          "actual": [
            "\"o\""
          ]
        },
        {
          "line": 2558,
          "program": "reduce range(9999) as $_ ([];[.]) | tojson | fromjson | flatten",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 2563,
          "program": "reduce range(10000) as $_ ([];[.]) | tojson | try (fromjson) catch . | (contains(\"<skipped: too deep>\") | not) and contains(\"Exceeds depth limit for parsing\")",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2568,
          "program": "reduce range(10001) as $_ ([];[.]) | tojson | contains(\"<skipped: too deep>\")",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2602,
          "program": "try (reduce range(10001) as $_ ([]; [.]) as $x | $x | contains($x)) catch .",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "\"Containment check too deep\""
          ],
          "actual": []
        },
        {
          "line": 2611,
          "program": "try (reduce range(10001) as $_ ({}; {a: .}) as $x | $x * $x) catch .",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "\"Object merge too deep\""
          ],
          "actual": []
        },
        {
          "line": 2616,
          "program": "try ((reduce range(10001) as $_ ([]; [.])) as $x | (reduce range(10001) as $_ ([]; [.])) as $y | $x == $y) catch .",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "\"Equality check too deep\""
          ],
          "actual": []
        },
        {
          "line": 2621,
          "program": "try ((reduce range(10001) as $_ ([]; [.])) as $x | [$x, $x] | sort) catch .",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "\"Comparison too deep\""
          ],
          "actual": []
        },
        {
          "line": 2625,
          "program": "try ((reduce range(10001) as $_ ([]; [.])) as $x | [$x, $x] | unique) catch .",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "\"Comparison too deep\""
          ],
          "actual": []
        },
        {
          "line": 2629,
          "program": "try ((reduce range(10001) as $_ ({}; {a: .})) as $x | [$x, $x] | sort) catch .",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "\"Comparison too deep\""
          ],
          "actual": []
        },
        {
          "line": 2633,
          "program": "try ((reduce range(10001) as $_ ({}; {a: .})) as $x | [$x, $x] | unique) catch .",
          "status": "fail",
          "detail": "exited 1: Traceback (most recent call last):",
          "expect_failure": false,
          "expected": [
            "\"Comparison too deep\""
          ],
          "actual": []
        }
      ]
    }
    
    515 passed, 22 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=515 fail=22 error=0 skip=13 total=550 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 515, 'fail': 22, 'error': 0, 'skip': 13}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "integration-programs.py", line 19, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 515, 'fail': 22, 'error': 0, 'skip': 13}

## Post-build programmatic acceptance
- PASS: documented-command (FEATURE-Documentation.md)
  intent: The documented command accepts JSON input and returns the input value as JSON.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {"items":[1,2]}
- PASS: documented-corpus (FEATURE-Documentation.md)
  intent: The documented command passes an executing slice of identity filters.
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
        "pass": 2,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    2 passed, 0 failed, 0 errored
- PASS: integration-programs (FEATURE-ScopedConformance.md)
  intent: All nonempty program texts, including cross-feature and front-end cases, pass an executing selected corpus run.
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
        "pass": 537,
        "fail": 0,
        "error": 0,
        "skip": 13
      },
      "cases": [
        {
          "line": 1900,
          "program": "import \"a\" as foo; import \"b\" as bar; def fooa: foo::a; [fooa, bar::a, bar::b, foo::a]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[\"a\",\"b\",\"c\",\"a\"]"
          ],
          "actual": []
        },
        {
          "line": 1904,
          "program": "import \"c\" as foo; [foo::a, foo::c]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[0,\"acmehbah\"]"
          ],
          "actual": []
        },
        {
          "line": 1908,
          "program": "include \"c\"; [a, c]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[0,\"acmehbah\"]"
          ],
          "actual": []
        },
        {
          "line": 1912,
          "program": "import \"data\" as $e; import \"data\" as $d; [$d[].this,$e[].that,$d::d[].this,$e::e[].that]|join(\";\")",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "\"is a test;is too;is a test;is too\""
          ],
          "actual": []
        },
        {
          "line": 1917,
          "program": "import \"data\" as $a; import \"data\" as $b; def f: {$a, $b}; f",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "{\"a\":[{\"this\":\"is a test\",\"that\":\"is too\"}],\"b\":[{\"this\":\"is a test\",\"that\":\"is too\"}]}"
          ],
          "actual": []
        },
        {
          "line": 1921,
          "program": "include \"shadow1\"; e",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "2"
          ],
          "actual": []
        },
        {
          "line": 1925,
          "program": "include \"shadow1\"; include \"shadow2\"; e",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "3"
          ],
          "actual": []
        },
        {
          "line": 1929,
          "program": "import \"shadow1\" as f; import \"shadow2\" as f; import \"shadow1\" as e; [e::e, f::e]",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "[2,3]"
          ],
          "actual": []
        },
        {
          "line": 1969,
          "program": "modulemeta",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "{\"whatever\":null,\"deps\":[{\"as\":\"foo\",\"is_data\":false,\"relpath\":\"a\"},{\"search\":\"./\",\"as\":\"d\",\"is_data\":false,\"relpath\":\"d\"},{\"search\":\"./\",\"as\":\"d2\",\"is_data\":false,\"relpath\":\"d\"},{\"search\":\"./../lib/jq\",\"as\":\"e\",\"is_data\":false,\"relpath\":\"e\"},{\"search\":\"./../lib/jq\",\"as\":\"f\",\"is_data\":false,\"relpath\":\"f\"},{\"as\":\"d\",\"is_data\":true,\"relpath\":\"data\"}],\"defs\":[\"a/0\",\"c/0\"]}"
          ],
          "actual": []
        },
        {
          "line": 1973,
          "program": "modulemeta | .deps | length",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "6"
          ],
          "actual": []
        },
        {
          "line": 1977,
          "program": "modulemeta | .defs | length",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "2"
          ],
          "actual": []
        },
        {
          "line": 1982,
          "program": "import \"syntaxerror\" as e; .",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": true,
          "expected": [],
          "actual": []
        },
        {
          "line": 1993,
          "program": "import \"test_bind_order\" as check; check::check",
          "status": "skip",
          "detail": "declared in exclusions.txt",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        }
      ]
    }
    
    537 passed, 0 failed, 0 errored

## Repair attempts
- attempt 0 (initial build): failed; 2/3 checks; 521/539 cases model=gpt-5.6-luna; execution 20261028.194036.738Z-c87b5c6b; reason: programmatic acceptance failed: integration-programs
- attempt 1 (repair 1): failed; 2/3 checks; 535/539 cases model=gpt-5.6-luna; execution 20261028.195248.302Z-5c05c8b6; reason: programmatic acceptance failed: integration-programs
- attempt 2 (repair 2): failed; 2/3 checks; 538/539 cases model=gpt-5.6-luna; execution 20261028.200935.264Z-a66985a2; reason: programmatic acceptance failed: integration-programs
- attempt 3 (repair 3): built; 3/3 checks; 539/539 cases model=gpt-5.6-luna; execution 20261028.201455.202Z-f3d5064f

## Build summary
RESULT: SUCCESS

FILES CHANGED:
- jq_interpreter/builtins.py
- jq_interpreter/command.py
- jq_interpreter/evaluator.py
- tests/test_numeric.py

SUMMARY:
- Fixed large input integer preservation through `abs`.
- Added numeric comparison/sorting regression coverage.
- Full scoped conformance: 537 passed, 0 failed, 0 errored, 13 skipped.
- Numeric tests: 7 passed.

BLOCKERS:
- None
