# Evidence: Block 15 · Service (block-15)

- block type: block
- date: 2026-12-25
- resulting state: closed/failed
- story points (combined assembled cost): 16693
- execution id: 20261225.180039.255Z-1a271025

## Stories built
- Implement path expressions and the path builtins. (PATH-001) [story]
- Provide date and time builtins in UTC and local time. (BLT-008) [story]
- Provide input, diagnostics, halting, environment and build predicate builtins. (BLT-012) [story]

## Acceptance tooling authorization
- FEATURE-RuntimeIO.md#686d6ed9-18be-52ec-ace4-ecffc432bc94: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-RuntimeIO.md#4c2d8a37-df24-5bdc-aae1-d8bc0d324ccf: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-RuntimeIO.md#a0fc3947-ca44-5cb7-83b5-10d5515751eb: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-RuntimeIO.md#40e1a88b-cef1-53f0-89e1-7931d80a6e43: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Paths.md (SP 3598)
- context: ARCHITECTURE_compact.md (SP 663)
- implements: FEATURE-Dates.md (SP 2318)
- implements: FEATURE-RuntimeIO.md (SP 2803)

## Build directory changes
- jqi/cli.py
- jqi/dates.py
- jqi/interp.py
- jqi/jsonio.py
- jqi/ops.py
- jqi/prelude.py
- tests/test_dates.py
- tests/test_paths.py
- tests/test_runtime_io.py

## Pre-build acceptance observation
- RED: ed9e90e5-bfa6-522a-8941-c96e2857e33c (FEATURE-Dates.md)
  intent: The corpus date cases pass, including invalid inputs, short arrays and weekday and day-of-year computation.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 13,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 1843,
          "program": "strftime(\"%Y-%m-%dT%H:%M:%SZ\")",
          "status": "fail",
          "detail": "program did not compile: jq: error: function strftime/1 is not defined",
          "expect_failure": false,
          "expected": [
            "\"2015-03-05T23:51:47Z\""
          ],
          "actual": []
        },
        {
          "line": 1847,
          "program": "strftime(\"%A, %B %d, %Y\")",
          "status": "fail",
          "detail": "program did not compile: jq: error: function strftime/1 is not defined",
          "expect_failure": false,
          "expected": [
            "\"Tuesday, June 30, 2015\""
          ],
          "actual": []
        },
        {
          "line": 1851,
          "program": "strftime(\"%Y-%m-%dT%H:%M:%SZ\")",
          "status": "fail",
          "detail": "program did not compile: jq: error: function strftime/1 is not defined",
          "expect_failure": false,
          "expected": [
            "\"2024-03-15T00:00:00Z\""
          ],
          "actual": []
        },
        {
          "line": 1855,
          "program": "mktime",
          "status": "fail",
          "detail": "program did not compile: jq: error: function mktime/0 is not defined",
          "expect_failure": false,
          "expected": [
            "1726876800"
          ],
          "actual": []
        },
        {
          "line": 1859,
          "program": "gmtime",
          "status": "fail",
          "detail": "program did not compile: jq: error: function gmtime/0 is not defined",
          "expect_failure": false,
          "expected": [
            "[2015,2,5,23,51,47,4,63]"
          ],
          "actual": []
        },
        {
          "line": 1863,
          "program": "gmtime[5]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function gmtime/0 is not defined",
          "expect_failure": false,
          "expected": [
            "47.25"
          ],
          "actual": []
        },
        {
          "line": 1868,
          "program": "try strftime(\"%Y-%m-%dT%H:%M:%SZ\") catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function strftime/1 is not defined",
          "expect_failure": false,
          "expected": [
            "\"strftime/1 requires parsed datetime inputs\""
          ],
          "actual": []
        },
        {
          "line": 1872,
          "program": "try strflocaltime(\"%Y-%m-%dT%H:%M:%SZ\") catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function strflocaltime/1 is not defined",
          "expect_failure": false,
          "expected": [
            "\"strflocaltime/1 requires parsed datetime inputs\""
          ],
          "actual": []
        },
        {
          "line": 1876,
          "program": "try mktime catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function mktime/0 is not defined",
          "expect_failure": false,
          "expected": [
            "\"mktime requires parsed datetime inputs\""
          ],
          "actual": []
        },
        {
          "line": 1881,
          "program": "try [\"OK\", strftime([])] catch [\"KO\", .]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function strftime/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[\"KO\",\"strftime/1 requires a string format\"]"
          ],
          "actual": []
        },
        {
          "line": 1885,
          "program": "try [\"OK\", strflocaltime({})] catch [\"KO\", .]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function strflocaltime/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[\"KO\",\"strflocaltime/1 requires a string format\"]"
          ],
          "actual": []
        },
        {
          "line": 1889,
          "program": "[strptime(\"%Y-%m-%dT%H:%M:%SZ\")|(.,mktime)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function strptime/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[[2015,2,5,23,51,47,4,63],1425599507]"
          ],
          "actual": []
        },
        {
          "line": 1895,
          "program": "last(range(365 * 67)|(\"1970-03-01T01:02:03Z\"|strptime(\"%Y-%m-%dT%H:%M:%SZ\")|mktime) + (86400 * .)|strftime(\"%Y-%m-%dT%H:%M:%SZ\")|strptime(\"%Y-%m-%dT%H:%M:%SZ\"))",
          "status": "fail",
          "detail": "program did not compile: jq: error: function strptime/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[2037,1,11,1,2,3,3,41]"
          ],
          "actual": []
        }
      ]
    }
    
    0 passed, 13 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=13 error=0 skip=0 total=13 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 13, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "ed9e90e5-bfa6-522a-8941-c96e2857e33c.py", line 20, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 13, 'error': 0, 'skip': 0}
- RED: 3a4beb9c-ea5b-58c5-8ca2-b6ac9bdf46c0 (FEATURE-Dates.md)
  intent: UTC results ignore TZ, local results follow it, and the ISO 8601 builtins round-trip. A fixed five hour offset needs no zone database.
  return code: 1
  stderr:
    jq: error: function gmtime/0 is not defined
    
    --- drydock: values at failure ---
      program = 'gmtime'
      result = CompletedProcess(args=['./jq', '-c', 'gmtime'], returncode=3, stdout='', stderr='jq: error: function gmtime/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "3a4beb9c-ea5b-58c5-8ca2-b6ac9bdf46c0.py", line 30, in <module>
        assert run("gmtime", stamp) == broken(utc)
               ^^^^^^^^^^^^^^^^^^^^
      File "3a4beb9c-ea5b-58c5-8ca2-b6ac9bdf46c0.py", line 18, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('gmtime', 3)
- RED: 28ec9f45-a8ea-52cc-9aff-e0ebf89a009e (FEATURE-Dates.md)
  intent: now returns the current epoch time, and unparseable date text is a runtime error.
  return code: 1
  stderr:
    jq: error: function now/0 is not defined
    
    --- drydock: values at failure ---
      current = CompletedProcess(args=['./jq', '-c', 'now'], returncode=3, stdout='', stderr='jq: error: function now/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "28ec9f45-a8ea-52cc-9aff-e0ebf89a009e.py", line 11, in <module>
        assert current.returncode == 0, current.returncode
               ^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 686d6ed9-18be-52ec-ace4-ecffc432bc94 (FEATURE-RuntimeIO.md)
  intent: The corpus cases for input, debug, $__loc__ and the number build predicate pass; cases needing later ordering builtins are left to their own stories.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 2,
        "fail": 9,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 2014,
          "program": "try (. + \"x\") catch . == if have_decnum then \"number (12345678901234567890123456...) and string (\\\"x\\\") cannot be added\" else \"number (12345678901234568000000000...) and string (\\\"x\\\") cannot be added\" end",
          "status": "fail",
          "detail": "program did not compile: jq: error: function have_decnum/0 is not defined",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2196,
          "program": ".[0] | tostring | . == if have_decnum then \"13911860366432393\" else \"13911860366432392\" end",
          "status": "fail",
          "detail": "program did not compile: jq: error: function have_decnum/0 is not defined",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2200,
          "program": ".x | tojson | . == if have_decnum then \"13911860366432393\" else \"13911860366432392\" end",
          "status": "fail",
          "detail": "program did not compile: jq: error: function have_decnum/0 is not defined",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2204,
          "program": "(13911860366432393 == 13911860366432392) | . == if have_decnum then false else true end",
          "status": "fail",
          "detail": "program did not compile: jq: error: function have_decnum/0 is not defined",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2224,
          "program": "-. | tojson == if have_decnum then \"-13911860366432393\" else \"-13911860366432392\" end",
          "status": "fail",
          "detail": "program did not compile: jq: error: function have_decnum/0 is not defined",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2228,
          "program": "-. | tojson == if have_decnum then \"0.12345678901234567890123456789\" else \"0.12345678901234568\" end",
          "status": "fail",
          "detail": "program did not compile: jq: error: function have_decnum/0 is not defined",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2232,
          "program": "[1E+1000,-1E+1000 | tojson] == if have_decnum then [\"1E+1000\",\"-1E+1000\"] else [\"1.7976931348623157e+308\",\"-1.7976931348623157e+308\"] end",
          "status": "fail",
          "detail": "program did not compile: jq: error: function have_decnum/0 is not defined",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2337,
          "program": "try input catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function input/0 is not defined",
          "expect_failure": false,
          "expected": [
            "\"break\""
          ],
          "actual": []
        },
        {
          "line": 2341,
          "program": "debug",
          "status": "fail",
          "detail": "program did not compile: jq: error: function debug/0 is not defined",
          "expect_failure": false,
          "expected": [
            "1"
          ],
          "actual": []
        }
      ]
    }
    
    2 passed, 9 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=2 fail=9 error=0 skip=0 total=11 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 2, 'fail': 9, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "686d6ed9-18be-52ec-ace4-ecffc432bc94.py", line 20, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 2, 'fail': 9, 'error': 0, 'skip': 0}
- RED: 4c2d8a37-df24-5bdc-aae1-d8bc0d324ccf (FEATURE-RuntimeIO.md)
  intent: input and inputs share the runner's stdin stream, so consumed values are not processed twice, and the end of the stream is the error break.
  return code: 1
  stdout:
    [., input] 3
  stderr:
    jq: error: function input/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[., input]'], returncode=3, stdout='', stderr='jq: error: function input/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "4c2d8a37-df24-5bdc-aae1-d8bc0d324ccf.py", line 17, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: a0fc3947-ca44-5cb7-83b5-10d5515751eb (FEATURE-RuntimeIO.md)
  intent: halt and halt_error stop all output and later inputs, set the documented exit status, and cannot be caught.
  return code: 1
  stdout:
    1, halt, 2 3
  stderr:
    jq: error: function halt/0 is not defined
    
    --- drydock: values at failure ---
      status = 0
      program = '1, halt, 2'
      result = CompletedProcess(args=['./jq', '-c', '1, halt, 2'], returncode=3, stdout='', stderr='jq: error: function halt/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "a0fc3947-ca44-5cb7-83b5-10d5515751eb.py", line 18, in <module>
        assert result.returncode == status, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('1, halt, 2', 3)
- RED: 40e1a88b-cef1-53f0-89e1-7931d80a6e43 (FEATURE-RuntimeIO.md)
  intent: The environment is visible through env and $ENV, the diagnostic builtins pass values through, and the build facts and modulemeta behave as planned.
  return code: 1
  stdout:
    [env.JQI_PROBE, $ENV.JQI_PROBE] 3
  stderr:
    jq: error: function env/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[env.JQI_PROBE, $ENV.JQI_PROBE]'], returncode=3, stdout='', stderr='jq: error: function env/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "40e1a88b-cef1-53f0-89e1-7931d80a6e43.py", line 24, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 1330da06-59a4-5181-af52-1ba6a7ea82d8 (FEATURE-Paths.md)
  intent: path001-path-mode
  return code: 1
  stdout:
    [path(..)] 3
  stderr:
    jq: error: function path/1 is not defined
    
    --- drydock: values at failure ---
      program = '[path(..)]'
      result = CompletedProcess(args=['./jq', '-c', '[path(..)]'], returncode=3, stdout='', stderr='jq: error: function path/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "1330da06-59a4-5181-af52-1ba6a7ea82d8.py", line 24, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('[path(..)]', 3)
- RED: b2ea830f-8078-592a-9371-57949a08716c (FEATURE-Paths.md)
  intent: path001-errors
  return code: 1
  stdout:
    path(1) 3
  stderr:
    jq: error: function path/1 is not defined
    
    --- drydock: values at failure ---
      program = 'path(1)'
      result = CompletedProcess(args=['./jq', '-c', 'path(1)'], returncode=3, stdout='', stderr='jq: error: function path/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "b2ea830f-8078-592a-9371-57949a08716c.py", line 20, in <module>
        assert result.returncode == 5, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('path(1)', 3)
- RED: 9c9fdff1-54c3-587f-8bc2-d55f8ab20266 (FEATURE-Paths.md)
  intent: path001-corpus-paths
  return code: 1
  stdout:
    selector matched 25 corpus cases
    path(.a[0].b) 3
  stderr:
    jq: error: function path/1 is not defined
    
    --- drydock: values at failure ---
      program = 'path(.a[0].b)'
      result = CompletedProcess(args=['./jq', '-c', 'path(.a[0].b)'], returncode=3, stdout='', stderr='jq: error: function path/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "9c9fdff1-54c3-587f-8bc2-d55f8ab20266.py", line 43, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('path(.a[0].b)', 3)

## Post-build programmatic acceptance
- PASS: ed9e90e5-bfa6-522a-8941-c96e2857e33c (FEATURE-Dates.md)
  intent: The corpus date cases pass, including invalid inputs, short arrays and weekday and day-of-year computation.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 13,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    13 passed, 0 failed, 0 errored
- PASS: 3a4beb9c-ea5b-58c5-8ca2-b6ac9bdf46c0 (FEATURE-Dates.md)
  intent: UTC results ignore TZ, local results follow it, and the ISO 8601 builtins round-trip. A fixed five hour offset needs no zone database.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [2015,2,5,23,51,47,4,63]
    
    [2015,2,5,18,51,47,4,63]
    
    1425599507
    
    23
    
    "23"
    
    "18"
    
    "1425599507"
    
    "2015-03-05T23:51:47Z"
    
    "2015-03-05T23:51:47Z"
    
    1425599507
    
    1425599507
- PASS: 28ec9f45-a8ea-52cc-9aff-e0ebf89a009e (FEATURE-Dates.md)
  intent: now returns the current epoch time, and unparseable date text is a runtime error.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    1798221691.7112212
  stderr:
    jq: error: date "nonsense" does not match format "%Y-%m-%dT%H:%M:%SZ"
- PASS: 686d6ed9-18be-52ec-ace4-ecffc432bc94 (FEATURE-RuntimeIO.md)
  intent: The corpus cases for input, debug, $__loc__ and the number build predicate pass; cases needing later ordering builtins are left to their own stories.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 11,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    11 passed, 0 failed, 0 errored
- PASS: 4c2d8a37-df24-5bdc-aae1-d8bc0d324ccf (FEATURE-RuntimeIO.md)
  intent: input and inputs share the runner's stdin stream, so consumed values are not processed twice, and the end of the stream is the error break.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [., input] 0 [1,2]
    [3,4]
    
    [inputs] 0 [2,3]
    
    reduce inputs as $i (.; . + $i) 0 6
    
    [try input catch .] 0 ["break"]
    
    input_line_number 0 1
    2
    3
- PASS: a0fc3947-ca44-5cb7-83b5-10d5515751eb (FEATURE-RuntimeIO.md)
  intent: halt and halt_error stop all output and later inputs, set the documented exit status, and cannot be caught.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    1, halt, 2 0 1
    
    ., halt 0 10
    
    try halt catch 1 0 
    1, halt_error, 2 5 1
    
    try halt_error(7) catch 1 7 
    (halt_error(1))?, 2 1 
    5  boom
  stderr:
    10
    10
    10
- FAIL: 40e1a88b-cef1-53f0-89e1-7931d80a6e43 (FEATURE-RuntimeIO.md)
  intent: The environment is visible through env and $ENV, the diagnostic builtins pass values through, and the build facts and modulemeta behave as planned.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 1
  stdout:
    [env.JQI_PROBE, $ENV.JQI_PROBE] 0 ["probe-value","probe-value"]
    
    debug("m", .) | . + 1 0 3
    
    stderr 0 2
    
    [have_decnum, have_literal_numbers] 0 [false,false]
    
    $JQ_BUILD_CONFIGURATION | type 3
  stderr:
    ["DEBUG:","m"]
    ["DEBUG:",2]
    
    2
    
    jq: error: function type/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '$JQ_BUILD_CONFIGURATION | type'], returncode=3, stdout='', stderr='jq: error: function type/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "40e1a88b-cef1-53f0-89e1-7931d80a6e43.py", line 24, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- PASS: 1330da06-59a4-5181-af52-1ba6a7ea82d8 (FEATURE-Paths.md)
  intent: path001-path-mode
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [path(..)] 0 [[],["a"],["a",0],["a",0,"b"]]
    
    [path(if .a then .b else .c end, (.d as $x | .e), getpath(["f", 0]))] 0 [["c"],["e"],["f",0]]
    
    def f: .g; [path(f)] 0 [["g"]]
    
    [paths(. == 1)] 0 [[0],[1,2]]
    
    delpaths([[0], [1]]) 0 [30]
    
    setpath(["a", 1]; 7) 0 {"a":[null,7]}
- PASS: b2ea830f-8078-592a-9371-57949a08716c (FEATURE-Paths.md)
  intent: path001-errors
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    path(1) 5 
    setpath([-2]; 0) 5 
    setpath([999999999]; 0) 5 
    setpath([{"start": 1, "end": 2}]; "z") 5
  stderr:
    jq: error: Invalid path expression with result 1
    
    jq: error: Out of bounds negative array index
    
    jq: error: Array index too large
    
    jq: error: Cannot update string slices
- PASS: 9c9fdff1-54c3-587f-8bc2-d55f8ab20266 (FEATURE-Paths.md)
  intent: path001-corpus-paths
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    selector matched 25 corpus cases
    path(.a[0].b) 0 ["a",0,"b"]
    
    [paths] 0 [["a"],["a",0]]
    
    del(.[1]) 0 [1,3]
    
    pick(.a) 0 {"a":1}
    
    setpath([-1]; 1) 5
  stderr:
    jq: error: Out of bounds negative array index

## Repair attempts
- attempt 0 (initial build): failed; 8/10 checks; 23/24 cases model=haiku; execution 20261225.173909.247Z-81077a76; reason: programmatic acceptance failed: ed9e90e5-bfa6-522a-8941-c96e2857e33c, 40e1a88b-cef1-53f0-89e1-7931d80a6e43
- attempt 1 (repair 1): failed; 9/10 checks; 24/24 cases model=haiku; execution 20261225.175229.437Z-065cb8f4; reason: programmatic acceptance failed: 40e1a88b-cef1-53f0-89e1-7931d80a6e43
- attempt 2 (repair 2): failed; 9/10 checks; 24/24 cases model=haiku; execution 20261225.175858.630Z-0d5efcd3; reason: programmatic acceptance failed: 40e1a88b-cef1-53f0-89e1-7931d80a6e43
- attempt 3 (repair 3): failed; 9/10 checks; 24/24 cases model=haiku; execution 20261225.180039.255Z-1a271025; stopped: deterministic acceptance score did not improve on 2 consecutive calls; reason: programmatic acceptance failed: 40e1a88b-cef1-53f0-89e1-7931d80a6e43

## Agent self-report (advisory)
The build agent declared a failure. This report is advisory; Drydock's execution and deterministic checks determine the block's outcome.
- summary: `runtime-environment-diagnostics` requires `type/0`, which FEATURE-CollectionBuiltins provides and this block does not.
- detail:
    `$JQ_BUILD_CONFIGURATION | type` exits 3 with "function type/0 is not defined". This is a plan-ordering problem that repairing this block cannot fix within its scope. Before rerunning, either build FEATURE-CollectionBuiltins before this gate is measured, or add `type/0` to block-15's scope.

## Failure
- summary: programmatic acceptance failed: 40e1a88b-cef1-53f0-89e1-7931d80a6e43
- detail:
    Block "Block 15 · Service" [block-15] failed its acceptance criteria.
      Story "Provide input, diagnostics, halting, environment and build predicate builtins." [BLT-012] does not meet its own acceptance criteria:
        - AC 40e1a88b-cef1-53f0-89e1-7931d80a6e43 — The environment is visible through env and $ENV, the diagnostic builtins pass values through, and the build facts and modulemeta behave as planned.
            assertion: assert result.returncode == 0, result.returncode → AssertionError: 3
            raised at: 40e1a88b-cef1-53f0-89e1-7931d80a6e43.py:24
            process exit code: 1
            error: AssertionError: 3
            values at failure:
              result = CompletedProcess(args=['./jq', '-c', '$JQ_BUILD_CONFIGURATION | type'], returncode=3, stdout='', stderr='jq: error: function type/0 is not defined\n')
            observed output:
              [env.JQI_PROBE, $ENV.JQI_PROBE] 0 ["probe-value","probe-value"]
              debug("m", .) | . + 1 0 3
              stderr 0 2
              [have_decnum, have_literal_numbers] 0 [false,false]
              $JQ_BUILD_CONFIGURATION | type 3
            check stderr:
              ["DEBUG:","m"]
              ["DEBUG:",2]
              2
              jq: error: function type/0 is not defined
              Traceback (most recent call last):
                File "40e1a88b-cef1-53f0-89e1-7931d80a6e43.py", line 24, in <module>
                  assert result.returncode == 0, result.returncode
                         ^^^^^^^^^^^^^^^^^^^^^^
              AssertionError: 3

## Build summary
The baseline was restored again, so I'll reapply the newest saved candidate and recheck it.`runtime-environment-diagnostics` still fails for the same reason: its `$JQ_BUILD_CONFIGURATION | type` case needs `type/0`. `FEATURE-CollectionBuiltins.md` provides that builtin and is a later story, so I did not add it here. Another repair pass with the same scope will end the same way.

I reapplied the newest saved candidate (`61dbcb0`) under `jqi/` and `tests/`, leaving out the `.venv` symlink, and made no other code changes.

| Check | Result |
|---|---|
| `.venv/bin/python -m pytest -q` | 1198 passed |
| Date corpus selector, through the harness without tracing | 13 pass, 0 fail, 0 error |
| `$JQ_BUILD_CONFIGURATION \| type` | exit 3, `function type/0 is not defined` |

I did not run the traced date timing, the path or runtime IO selectors on their own, the per-case comparison with HEAD, or the full-corpus script. When last measured, the traced date case took about 8.1s against a 10s limit.

<blueprint-decisions>
[{"spec":"FEATURE-Dates.md","severity":"Low","subject":"Instants beyond the C library range","decision":"gmtime, localtime and strftime raise the catchable error 'error converting number of seconds since epoch to datetime' for an instant time.gmtime cannot represent. Is that acceptable?"},{"spec":"FEATURE-Dates.md","severity":"Low","subject":"Local-time zone for array input to strflocaltime","decision":"The zone offset is taken at the instant the array denotes as UTC, so it is not exact at daylight-saving boundaries. Is that acceptable?"},{"spec":"FEATURE-Paths.md","severity":"Low","subject":"Error wording not given by the spec","decision":"A non-array path raises 'Path must be specified as an array'. A delete on an incompatible key raises 'Cannot delete field at <key kind> index of <type>'. Is that acceptable?"},{"spec":"FEATURE-RuntimeIO.md","severity":"Low","subject":"modulemeta message and build configuration string","decision":"modulemeta raises 'module loading is not supported: <name>' for a string input. $JQ_BUILD_CONFIGURATION is 'jqi: Python interpreter, standard library only'. Is that acceptable?"}]
</blueprint-decisions>

RESULT: FAILED

FILES CHANGED:
- jqi/cli.py
- jqi/dates.py
- jqi/interp.py
- jqi/jsonio.py
- jqi/ops.py
- jqi/prelude.py
- tests/test_dates.py
- tests/test_paths.py
- tests/test_runtime_io.py

SUMMARY:
The work for PATH-001, BLT-008 and BLT-012 is restored, the project tests pass, and the date corpus selector passes untraced. The one known failing gate depends on `type/0` from a later story.

BLOCKERS:
- `40e1a88b-cef1-53f0-89e1-7931d80a6e43` (BLT-012) needs `type/0` from FEATURE-CollectionBuiltins. This block covers only paths, dates and runtime IO.

FAILURE_SUMMARY: `runtime-environment-diagnostics` requires `type/0`, which FEATURE-CollectionBuiltins provides and this block does not.
FAILURE_DETAIL: `$JQ_BUILD_CONFIGURATION | type` exits 3 with "function type/0 is not defined". This is a plan-ordering problem that repairing this block cannot fix within its scope. Before rerunning, either build FEATURE-CollectionBuiltins before this gate is measured, or add `type/0` to block-15's scope.
