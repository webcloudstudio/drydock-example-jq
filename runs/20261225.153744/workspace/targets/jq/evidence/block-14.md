# Evidence: Block 14 · Service (block-14)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 12734
- execution id: 20261225.172853.526Z-bbfed755

## Stories built
- Implement label/break and the generator control builtins. (CTL-003) [story]
- Provide the @ format filters and formatted string interpolation. (BLT-005) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-GeneratorControl.md (SP 2896)
- context: ARCHITECTURE_compact.md (SP 663)
- implements: FEATURE-Formats.md (SP 2158)

## Build directory changes
- jqi/interp.py
- jqi/prelude.py
- tests/test_construction.py
- tests/test_formats.py
- tests/test_generators.py
- tests/test_interp.py

## Pre-build acceptance observation
- RED: 69cdd237-c5ce-52bc-bed1-b8adc105c463 (FEATURE-Formats.md)
  intent: Every corpus case that starts with a format filter passes, covering all formats and formatted interpolation.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 6,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 72,
          "program": "@text,@json,([1,.]|@csv,@tsv),@html,(@uri|.,@urid),@sh,(@base64|.,@base64d)",
          "status": "fail",
          "detail": "program did not compile: jq: error: format @json is not supported yet",
          "expect_failure": false,
          "expected": [
            "\"!()<>&'\\\"\\t\"",
            "\"\\\"!()<>&'\\\\\\\"\\\\t\\\"\"",
            "\"1,\\\"!()<>&'\\\"\\\"\\t\\\"\"",
            "\"1\\t!()<>&'\\\"\\\\t\"",
            "\"!()&lt;&gt;&amp;&apos;&quot;\\t\"",
            "\"%21%28%29%3C%3E%26%27%22%09\"",
            "\"!()<>&'\\\"\\t\"",
            "\"'!()<>&'\\\\''\\\"\\t'\"",
            "\"ISgpPD4mJyIJ\"",
            "\"!()<>&'\\\"\\t\""
          ],
          "actual": []
        },
        {
          "line": 86,
          "program": "@base64",
          "status": "fail",
          "detail": "program did not compile: jq: error: format @base64 is not supported yet",
          "expect_failure": false,
          "expected": [
            "\"Zm/Ds2Jhcgo=\""
          ],
          "actual": []
        },
        {
          "line": 90,
          "program": "@base64d",
          "status": "fail",
          "detail": "program did not compile: jq: error: format @base64d is not supported yet",
          "expect_failure": false,
          "expected": [
            "\"fo\u00f3bar\\n\""
          ],
          "actual": []
        },
        {
          "line": 94,
          "program": "@uri",
          "status": "fail",
          "detail": "program did not compile: jq: error: format @uri is not supported yet",
          "expect_failure": false,
          "expected": [
            "\"%CE%BC\""
          ],
          "actual": []
        },
        {
          "line": 98,
          "program": "@urid",
          "status": "fail",
          "detail": "program did not compile: jq: error: format @urid is not supported yet",
          "expect_failure": false,
          "expected": [
            "\"\\u03bc\""
          ],
          "actual": []
        },
        {
          "line": 102,
          "program": "@html \"<b>\\(.)</b>\"",
          "status": "fail",
          "detail": "program did not compile: jq: error: format @html is not supported yet",
          "expect_failure": false,
          "expected": [
            "\"<b>&lt;script&gt;hax&lt;/script&gt;</b>\""
          ],
          "actual": []
        }
      ]
    }
    
    0 passed, 6 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=6 error=0 skip=0 total=6 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 6, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "69cdd237-c5ce-52bc-bed1-b8adc105c463.py", line 20, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 6, 'error': 0, 'skip': 0}
- RED: 9752b334-7abc-517e-b02c-0b95931600c4 (FEATURE-Formats.md)
  intent: Shell, CSV, TSV, URI and base64 output can be read back by standard parsers to the original values.
  return code: 1
  stderr:
    jq: error: format @sh is not supported yet
    
    --- drydock: values at failure ---
      program = '@sh'
      result = CompletedProcess(args=['./jq', '-c', '@sh'], returncode=3, stdout='', stderr='jq: error: format @sh is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "9752b334-7abc-517e-b02c-0b95931600c4.py", line 21, in <module>
        assert shlex.split(run("@sh", words)) == words
                           ^^^^^^^^^^^^^^^^^
      File "9752b334-7abc-517e-b02c-0b95931600c4.py", line 15, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('@sh', 3)
- RED: 265440e9-5e9b-57be-bc12-7d2cfcdc7057 (FEATURE-Formats.md)
  intent: An unknown format or unsupported input is a runtime error that try can catch.
  return code: 1
  stderr:
    jq: error: format @nope is not supported yet
    
    --- drydock: values at failure ---
      program = '@nope'
      uncaught = CompletedProcess(args=['./jq', '-c', '@nope'], returncode=3, stdout='', stderr='jq: error: format @nope is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "265440e9-5e9b-57be-bc12-7d2cfcdc7057.py", line 11, in <module>
        assert uncaught.returncode == 5, (program, uncaught.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('@nope', 3)
- RED: 9d4210a3-3ee8-5642-9e70-8fec5c6a44bd (FEATURE-GeneratorControl.md)
  intent: A break passes through try and unwinds to its lexical label, even when another label of the same name is inside it.
  return code: 1
  stdout:
    [label $out | try (1, break $out, 2) catch 9] 3
  stderr:
    jq: error: Label is not supported yet
    
    --- drydock: values at failure ---
      program = '[label $out | try (1, break $out, 2) catch 9]'
      result = CompletedProcess(args=['./jq', '-c', '[label $out | try (1, break $out, 2) catch 9]'], returncode=3, stdout='', stderr='jq: error: Label is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "9d4210a3-3ee8-5642-9e70-8fec5c6a44bd.py", line 13, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('[label $out | try (1, break $out, 2) catch 9]', 3)
- RED: 1d57b57f-f996-5ea9-9c36-ab3f9ef7c957 (FEATURE-GeneratorControl.md)
  intent: repeat and recurse follow the manual examples, and empty streams make first, last and nth yield nothing.
  return code: 1
  stdout:
    [limit(3; repeat(. * 2))] 3
  stderr:
    jq: error: function limit/2 is not defined
    
    --- drydock: values at failure ---
      program = '[limit(3; repeat(. * 2))]'
      result = CompletedProcess(args=['./jq', '-c', '[limit(3; repeat(. * 2))]'], returncode=3, stdout='', stderr='jq: error: function limit/2 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "1d57b57f-f996-5ea9-9c36-ab3f9ef7c957.py", line 18, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('[limit(3; repeat(. * 2))]', 3)
- RED: bca1a749-ef3f-57db-b9de-1f34b098f81f (FEATURE-GeneratorControl.md)
  intent: range, until, while, repeat and recurse run 100000 single-output steps without exhausting the stack.
  return code: 1
  stdout:
    last(range(100000)) 3
  stderr:
    jq: error: function last/1 is not defined
    
    --- drydock: values at failure ---
      program = 'last(range(100000))'
      result = CompletedProcess(args=['./jq', '-c', 'last(range(100000))'], returncode=3, stdout='', stderr='jq: error: function last/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "bca1a749-ef3f-57db-b9de-1f34b098f81f.py", line 17, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('last(range(100000))', 3)
- RED: 1c4302f2-f24b-5d59-966f-5f40e3900667 (FEATURE-GeneratorControl.md)
  intent: The corpus label, range, limit, skip, nth, isempty, while and until cases that need no later capability pass.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 1,
        "fail": 41,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 287,
          "program": "[range(0;10)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,1,2,3,4,5,6,7,8,9]"
          ],
          "actual": []
        },
        {
          "line": 291,
          "program": "[range(0,1;3,4)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,1,2, 0,1,2,3, 1,2, 1,2,3]"
          ],
          "actual": []
        },
        {
          "line": 295,
          "program": "[range(0;10;3)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/3 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,3,6,9]"
          ],
          "actual": []
        },
        {
          "line": 299,
          "program": "[range(0;10;-1)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/3 is not defined",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 303,
          "program": "[range(0;-5;-1)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/3 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,-1,-2,-3,-4]"
          ],
          "actual": []
        },
        {
          "line": 307,
          "program": "[range(0,1;4,5;1,2)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/3 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,1,2,3,0,2, 0,1,2,3,4,0,2,4, 1,2,3,1,3, 1,2,3,4,1,3]"
          ],
          "actual": []
        },
        {
          "line": 311,
          "program": "[while(.<100; .*2)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function while/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[1,2,4,8,16,32,64]"
          ],
          "actual": []
        },
        {
          "line": 315,
          "program": "[(label $here | .[] | if .>1 then break $here else . end), \"hi!\"]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Label is not supported yet",
          "expect_failure": false,
          "expected": [
            "[0,1,\"hi!\"]"
          ],
          "actual": []
        },
        {
          "line": 319,
          "program": "[(label $here | .[] | if .>1 then break $here else . end), \"hi!\"]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Label is not supported yet",
          "expect_failure": false,
          "expected": [
            "[0,\"hi!\"]"
          ],
          "actual": []
        },
        {
          "line": 329,
          "program": "[.[]|[.,1]|until(.[0] < 1; [.[0] - 1, .[1] * .[0]])|.[1]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function until/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[1,2,6,24,120]"
          ],
          "actual": []
        },
        {
          "line": 333,
          "program": "[label $out | foreach .[] as $item ([3, null]; if .[0] < 1 then break $out else [.[0] -1, $item] end; .[1])]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Label is not supported yet",
          "expect_failure": false,
          "expected": [
            "[11,22,33]"
          ],
          "actual": []
        },
        {
          "line": 337,
          "program": "[foreach range(5) as $item (0; $item)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,1,2,3,4]"
          ],
          "actual": []
        },
        {
          "line": 361,
          "program": "[limit(3; .[])]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function limit/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[11,22,33]"
          ],
          "actual": []
        },
        {
          "line": 365,
          "program": "[limit(0; error)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function limit/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 369,
          "program": "[limit(1; 1, error)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function limit/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[1]"
          ],
          "actual": []
        },
        {
          "line": 373,
          "program": "try limit(-1; error) catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function limit/2 is not defined",
          "expect_failure": false,
          "expected": [
            "\"limit doesn't support negative count\""
          ],
          "actual": []
        },
        {
          "line": 377,
          "program": "[skip(3; .[])]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function skip/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[4,5,6,7,8,9]"
          ],
          "actual": []
        },
        {
          "line": 381,
          "program": "[skip(0,2,3,4; .[])]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function skip/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[1,2,3,3]"
          ],
          "actual": []
        },
        {
          "line": 385,
          "program": "[skip(3; .[])]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function skip/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 389,
          "program": "try skip(-1; error) catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function skip/2 is not defined",
          "expect_failure": false,
          "expected": [
            "\"skip doesn't support negative count\""
          ],
          "actual": []
        },
        {
          "line": 393,
          "program": "nth(1; 0,1,error(\"foo\"))",
          "status": "fail",
          "detail": "program did not compile: jq: error: function nth/2 is not defined",
          "expect_failure": false,
          "expected": [
            "1"
          ],
          "actual": []
        },
        {
          "line": 397,
          "program": "[first(range(.)), last(range(.))]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function first/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,9]"
          ],
          "actual": []
        },
        {
          "line": 401,
          "program": "[first(range(.)), last(range(.))]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function first/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 405,
          "program": "[nth(0,5,9,10,15; range(.)), try nth(-1; range(.)) catch .]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function nth/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,5,9,\"nth doesn't support negative indices\"]"
          ],
          "actual": []
        },
        {
          "line": 410,
          "program": "first(1,error(\"foo\"))",
          "status": "fail",
          "detail": "program did not compile: jq: error: function first/1 is not defined",
          "expect_failure": false,
          "expected": [
            "1"
          ],
          "actual": []
        },
        {
          "line": 420,
          "program": "[limit(5,7; range(9))]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function limit/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,1,2,3,4,0,1,2,3,4,5,6]"
          ],
          "actual": []
        },
        {
          "line": 425,
          "program": "[nth(5,7; range(9;0;-1))]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function nth/2 is not defined",
          "expect_failure": false,
          "expected": [
            "[4,2]"
          ],
          "actual": []
        },
        {
          "line": 430,
          "program": "[range(0,1,2;4,3,2;2,3)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/3 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,2,0,3,0,2,0,0,0,1,3,1,1,1,1,1,2,2,2,2]"
          ],
          "actual": []
        },
        {
          "line": 435,
          "program": "[range(3,5)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,1,2,0,1,2,3,4]"
          ],
          "actual": []
        },
        {
          "line": 2005,
          "program": "\"x\" * range(0; 12; 2) + \"\u2606\" * 8 | try -. catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/3 is not defined",
          "expect_failure": false,
          "expected": [
            "\"string (\\\"\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\"",
            "\"string (\\\"xx\u2606\u2606\u2606\u2606\u2606\u2606\u2606\u2606\\\") cannot be negated\"",
            "\"string (\\\"xxxx\u2606\u2606\u2606\u2606\u2606\u2606...\\\") cannot be negated\"",
            "\"string (\\\"xxxxxx\u2606\u2606\u2606\u2606\u2606\u2606...\\\") cannot be negated\"",
            "\"string (\\\"xxxxxxxx\u2606\u2606\u2606\u2606\u2606...\\\") cannot be negated\"",
            "\"string (\\\"xxxxxxxxxx\u2606\u2606\u2606\u2606...\\\") cannot be negated\""
          ],
          "actual": []
        },
        {
          "line": 2139,
          "program": "isempty(empty)",
          "status": "fail",
          "detail": "program did not compile: jq: error: function isempty/1 is not defined",
          "expect_failure": false,
          "expected": [
            "true"
          ],
          "actual": []
        },
        {
          "line": 2143,
          "program": "isempty(range(3))",
          "status": "fail",
          "detail": "program did not compile: jq: error: function isempty/1 is not defined",
          "expect_failure": false,
          "expected": [
            "false"
          ],
          "actual": []
        },
        {
          "line": 2147,
          "program": "isempty(1,error(\"foo\"))",
          "status": "fail",
          "detail": "program did not compile: jq: error: function isempty/1 is not defined",
          "expect_failure": false,
          "expected": [
            "false"
          ],
          "actual": []
        },
        {
          "line": 2285,
          "program": "[ label $if | range(10) | ., (select(. == 5) | break $if) ]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[0,1,2,3,4,5]"
          ],
          "actual": []
        },
        {
          "line": 2372,
          "program": "first(.?,.?)",
          "status": "fail",
          "detail": "program did not compile: jq: error: function first/1 is not defined",
          "expect_failure": false,
          "expected": [
            "null"
          ],
          "actual": []
        },
        {
          "line": 2435,
          "program": "[range(10)] | .[1.2:3.5]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[1,2,3]"
          ],
          "actual": []
        },
        {
          "line": 2439,
          "program": "[range(10)] | .[1.5:3.5]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[1,2,3]"
          ],
          "actual": []
        },
        {
          "line": 2443,
          "program": "[range(10)] | .[1.7:3.5]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[1,2,3]"
          ],
          "actual": []
        },
        {
          "line": 2447,
          "program": "[range(10)] | .[1.7:4294967295]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[1,2,3,4,5,6,7,8,9]"
          ],
          "actual": []
        },
        {
          "line": 2451,
          "program": "[range(10)] | .[1.7:-4294967296]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 2455,
          "program": "[[range(10)] | .[1.1,1.5,1.7]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function range/1 is not defined",
          "expect_failure": false,
          "expected": [
            "[1,1,1]"
          ],
          "actual": []
        }
      ]
    }
    
    1 passed, 41 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=1 fail=41 error=0 skip=0 total=42 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 1, 'fail': 41, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "1c4302f2-f24b-5d59-966f-5f40e3900667.py", line 20, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 1, 'fail': 41, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: 69cdd237-c5ce-52bc-bed1-b8adc105c463 (FEATURE-Formats.md)
  intent: Every corpus case that starts with a format filter passes, covering all formats and formatted interpolation.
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
        "pass": 6,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    6 passed, 0 failed, 0 errored
- PASS: 9752b334-7abc-517e-b02c-0b95931600c4 (FEATURE-Formats.md)
  intent: Shell, CSV, TSV, URI and base64 output can be read back by standard parsers to the original values.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    "'it'\\''s a \"b\", c & d\\e' 'x y'"
    
    "\"it's a \"\"b\"\", c & d\\e\",7,true,"
    
    "a\\tb\tc\\nd\te\\\\f\tg\\rh"
    
    "it%27s%20a%20%22b%22%2C%20c%20%26%20d%5Ce"
    
    "it's a \"b\", c & d\\e"
    
    "aXQncyBhICJiIiwgYyAmIGRcZQ=="
    
    "it's a \"b\", c & d\\e"
    
    "q=it%27s%20a%20%22b%22%2C%20c%20%26%20d%5Ce"
- PASS: 265440e9-5e9b-57be-bc12-7d2cfcdc7057 (FEATURE-Formats.md)
  intent: An unknown format or unsupported input is a runtime error that try can catch.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    0
    
    
    0
    
    
    0
    
    
    0
    
    
    0
  stderr:
    jq: error: nope is not a valid format
    
    
    jq: error: string ("a") cannot be csv-formatted, only an array can be
    
    
    jq: error: array ([1]) is not valid in a tsv row
    
    
    jq: error: object ({"a":1}) can not be escaped for shell
    
    
    jq: error: !!!! is not valid base64 data
- PASS: 9d4210a3-3ee8-5642-9e70-8fec5c6a44bd (FEATURE-GeneratorControl.md)
  intent: A break passes through try and unwinds to its lexical label, even when another label of the same name is inside it.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [label $out | try (1, break $out, 2) catch 9] 0 [1]
    
    def g(f): label $x | f, 3; [label $x | g(break $x), 4] 0 []
- PASS: 1d57b57f-f996-5ea9-9c36-ab3f9ef7c957 (FEATURE-GeneratorControl.md)
  intent: repeat and recurse follow the manual examples, and empty streams make first, last and nth yield nothing.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [limit(3; repeat(. * 2))] 0 [2,2,2]
    
    [repeat(. * 2, error)?] 0 [2]
    
    recurse(. * .; . < 20) 0 2
    4
    16
    
    [recurse] 0 [{"a":0,"b":[1]},0,[1],1]
    
    [first(empty), last(empty), nth(5; empty)] 0 []
    
    [first, last, nth(1)] 0 [10,30,20]
- PASS: bca1a749-ef3f-57db-b9de-1f34b098f81f (FEATURE-GeneratorControl.md)
  intent: range, until, while, repeat and recurse run 100000 single-output steps without exhausting the stack.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    last(range(100000)) 0 99999
    
    0 | until(. >= 100000; . + 1) 0 100000
    
    last(0 | while(. < 100000; . + 1)) 0 99999
    
    last(limit(100000; repeat(1))) 0 1
    
    last(0 | recurse(if . < 100000 then . + 1 else empty end)) 0 100000
- PASS: 1c4302f2-f24b-5d59-966f-5f40e3900667 (FEATURE-GeneratorControl.md)
  intent: The corpus label, range, limit, skip, nth, isempty, while and until cases that need no later capability pass.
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
        "pass": 42,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    42 passed, 0 failed, 0 errored

## Build summary
I'll start by checking the working directory and the staged sources.The interpreter is large, so I'll locate the relevant pieces rather than read it all.Some pieces already exist (`Break`, `_FormatEval`, `_to_text`). I'll read the core sections: the node/registry plumbing, the format and try code, and the builtin registrations.Next, the parser and node definitions, to see how `label`, `break`, `@name "..."` and `format` are lowered today.The checker already handles `Label`/`Break` scoping. Now the end of `interp.py` (prelude resolution and `compile_program`) and the `ops` module.No `Label`, `Break`, `limit`, `range` or `format/1` compilers exist yet. I'll read `_each_then` and the fold evaluator for house style, plus the CLI's exception handling.I have the evaluator and CLI shape. Now the reference definitions in `sources/builtin.jq` and the existing test style.Before changing anything, I'll record the baseline: the existing test suite and the two corpus slices this block targets.Baseline is green: 994 tests pass. Now the corpus slices for this block, to see the current failure picture.The format slice currently fails 6 of 6. Now the generator-control slice from the acceptance criterion.The corpus slice is 1 pass and 41 fail, all unimplemented. Before designing, I need a few specifics: the `Label`/`Break` node fields, the `@html` quote escaping the corpus expects (the spec says `&apos;`, jq itself uses `&#39;`), any `except` clauses that could swallow `Break`, and the ops helpers.The `@html` expectation is in the multi-output case at lines 72–75. I'll read that block in full, along with the `range` and `limit` cases so I can confirm argument order.The corpus settles the open questions:

- `@html` expects `&apos;` for `'` (matching the spec, not jq's `&#39;`).
- `range` takes its arguments outer-to-inner, `from` then `upto` then `by`.
- `limit(1; 1, error)` yields `[1]`, so the count-reaching break must not pull the next item.

I'll look at the remaining registration block and the conversion section, then write the code.I have what I need. The plan:

- **Labels:** each `label` evaluation creates a fresh signal object in the environment. `break` raises that signal, and only the matching label catches it. `try` and `?` only catch `JqError`, so they never see it.
- **Generator builtins:** the ones that are recursive in `builtin.jq` (`while`, `until`, `repeat`, `recurse/1,2`, `range`, `last/1`) become native walks with explicit stacks, so they run in constant Python stack. The non-recursive ones (`limit`, `skip`, `first/1`, `nth`, `isempty`, `range/1`, and `first`/`last`/`nth` with 0–1 args) go in the jq-source prelude, copied from `builtin.jq`, so they keep jq's exact edge semantics and path mode.
- **Formats:** unknown names become a runtime error rather than a compile error, which is what the spec requires for `@nope`.

I'll start with the format section in `interp.py`.Next, the compiler for `@name` now defers unknown-name errors to run time.Now the `label`/`break` evaluators. They must be defined before the node-registration loop, so I'll insert them just above it.Now I'll register the two new node kinds.Next is the generator section, placed before the prelude. The native walks keep an explicit stack, so their Python depth stays constant.Now the `base64` import, then the prelude entries.Before writing tests, a quick smoke run of the acceptance-criterion programs and a few edge cases.Most of those errors are my test inputs, not bugs: the acceptance cases use specific inputs such as `1` and `null`. The outputs that matter are right. Now the long-stream acceptance criterion, which will show whether the native walks really run in constant stack and within time.All five long-stream cases pass, in about half a second each. Memory is 180–220 MB at 100,000 levels, because each pending level keeps a suspended iterator on the heap. I'll note that in the summary. Now the two corpus slices.The format slice passes 6 of 6. The generator slice is at 41 of 42. The one failure, `[range(10)] | .[1.7:-4294967296]`, is in the core slicing code, which the spec's "Range and core indexing" section makes part of this block. I'll read the slice helpers.The mismatch is in rounding order. `_slice_range` clamps a negative end against the unfloored start (`1.7`), so the end becomes `ceil(1.7) = 2` and yields `[1]`. jq floors the start first and clamps the end to that integer, so the end collapses to `1` and the slice is empty. I'll change `_slice_range` to match, which keeps the spec's rule of rounding start down and end up.Now I'll re-run the corpus slice, and the full existing test suite to catch any regression from the slice change.The corpus slice is now 42 of 42 passing. The full pytest run has 3 failures, and all three assert pre-block stub behavior: `@nope` as a compile error, and `label` as an unregistered node. The spec now requires both to behave differently. I'll look at each before changing it.These three tests encode the stub state before this block, so I'll update them to the spec and keep their intent:

- `@nope` now compiles and fails when it runs.
- An interpolated format now runs.
- `label` is registered, so the "unregistered node" example moves to assignment, which is still unimplemented.`JqError` is already imported. Next, the interpolation test.Now the `label` example in `test_interp.py`, which moves to assignment:The old-behavior assertions are updated. Now I'll write the new tests, following the existing `test_folds.py` style: act on the system, read back parsed output, compare. First the generator-control tests, which mirror the declared acceptance assertions and add the edge cases.I made two mistakes in that file that I need to fix before running it. The `test_ctl003_corpus_generator_cases...` test ends in `or True`, so it can never fail; I'll delete it, because the scoped corpus run is the real check for those cases. The last test's name also doesn't describe what it checks.Next, the format tests. They mirror the two declared format acceptance assertions (the stdlib round-trip and the catchable-error CLI checks), then add per-format behavior, the error paths, and the interpolation rules.Now I'll run the two new test files and the three updated tests.264 pass. The one failure is my test's fault: it uses `length`, which belongs to a later story. I'll count with `reduce`, which is already implemented.Now the full pytest suite again, plus the two scoped corpus slices and a couple of selectors covering the code I touched (slicing and string interpolation). I'm keeping to scoped selectors, not the unscoped corpus run, since the build directives forbid that for this story.The scoped results:

- The block's corpus slice is 42/42, the format slice is 6/6, and the full pytest suite is 1084/1084 passing.
- The slicing and interpolation selectors each have failures, but every one is `did not compile` for something from a later story: `del`, `Assign`, `nan`, `INDEX`, `rindex`, `builtins`. None is a wrong answer from code I changed.

Last, I'll update the module docstring so it describes this block, as the earlier stories did.I'll run the final verification after the docstring edit, check the change set, and confirm no stray files were created.Block 14 is implemented. Both stories' scoped checks pass, and the full pytest suite is green at 1084 tests, up from 994.

**Verification (all run here):**
- Generator-control corpus slice (`--select` for the CTL-003 selector): 42 pass, 0 fail.
- Format corpus slice (`--select '^@'`): 6 pass, 0 fail.
- `pytest -q`: 1084 passed.
- Acceptance programs and the long-stream cases (100,000 steps each): all match. Each finishes in about 0.5 s.
- I did not run the unscoped corpus, since this is a scoped story.

**What I built**
- **`label`/`break`:** each label evaluation creates a fresh signal. Only the matching label catches its own break. `try` and `?` don't catch it.
- **Native generator walks:** `while`, `until`, `repeat`, `recurse/1,2`, `range/2,3`, and `last/1` keep an explicit stack instead of recursing, so their Python stack depth stays constant.
- **Prelude entries** (copied from `sources/builtin.jq`): `limit`, `skip`, `first`, `nth`, `isempty`, `range/1`, plus the 0-arity `first`/`last`. These keep jq's exact edge behavior and path mode.
- **Formats:** all ten `@` formats and `format/1`. An unknown name is a catchable run-time error, not a compile error.
- **Core slicing fix:** `.[1.7:-4294967296]` returned `[1]` instead of `[]`. The end is now clamped to the floored start before rounding up. This is the one change outside the two stories' own code, and it came from the corpus case in the spec's "Range and core indexing" section.

**Decisions I made (where the spec was open)**
- `@html` escapes `'` as `&apos;`, as the spec and corpus say. Real jq uses `&#39;`.
- `repeat(f)` follows `builtin.jq` (outputs of `f` on the same input), because the acceptance case expects `[2,2,2]`.
- `@text` now uses `tostring` semantics, so it no longer keeps number literals. This also changes interpolation: `"\(1.0)"` gives `1`, not `1.0`. The spec asks for this, and the existing tests still pass.

**Things to know**
- **Memory:** `until`, `while`, and `recurse` keep one suspended iterator per pending level. At 100,000 levels that is about 180–220 MB. The stack is constant, but the heap is not.
- **Three existing tests changed.** They encoded pre-block stub behavior, so I updated them to the spec rather than leave them failing:
  - `test_unknown_format_is_a_compile_error` now expects a run-time error.
  - `test_non_text_format_inside_a_string_is_a_compile_error` now expects `xeQ==`.
  - `test_unregistered_node_kind_is_a_compile_error` now uses `.a = 1`, since `label` is registered.
- **New tests:** `tests/test_generators.py` and `tests/test_formats.py` cover the declared acceptance cases and edge cases. Each one acts, reads back, and compares.
- **Later-story failures in the wider selectors:** the slicing and interpolation selectors each still have failures, all `did not compile` for `del`, `Assign`, `nan`, `INDEX`, `rindex`, or `builtins`. These are not from this block.
- Nothing under `sources/` changed, and I did not run `git add` or `git commit`.

FILES CHANGED:
- jqi/interp.py
- jqi/prelude.py
- tests/test_construction.py
- tests/test_interp.py
- tests/test_generators.py
- tests/test_formats.py

<blueprint-decisions>
[{"spec":"FEATURE-Formats.md","severity":"Low","subject":"@html apostrophe escape","decision":"Implemented ' as &apos; per the spec table and the corpus case at jq.test:72-80. Upstream jq uses &#39;. Kept the spec's and corpus's form."},{"spec":"FEATURE-Formats.md","severity":"Material","subject":"@text and string interpolation number form","decision":"@text now follows tostring (literals not kept), so \"\\(1.0)\" yields 1 rather than 1.0. The spec says text is the same as tostring. Confirm this is the intended change for interpolation as well."},{"spec":"FEATURE-GeneratorControl.md","severity":"Low","subject":"repeat(f) semantics","decision":"Implemented repeat as builtin.jq defines it (outputs of f on the same input, repeated), not as the manual's ., (f|_repeat). The acceptance case [limit(3; repeat(. * 2))] on 1 expects [2,2,2], which only this definition gives."},{"spec":"FEATURE-GeneratorControl.md","severity":"Material","subject":"Memory of until, while and recurse at 100000 levels","decision":"Python stack depth is constant, but each pending level keeps a suspended iterator alive, so 100000 levels use about 180-220 MB of heap. Acceptable for the acceptance cases; a flatter representation would need a different design."}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqi/interp.py
- jqi/prelude.py
- tests/test_construction.py
- tests/test_interp.py
- tests/test_generators.py
- tests/test_formats.py

SUMMARY:
Implemented label/break and the generator control builtins (CTL-003) and the @ format filters with formatted interpolation and format/1 (BLT-005). Verified: scoped CTL-003 corpus slice 42/42 pass; scoped BLT-005 corpus slice (`^@`) 6/6 pass; pytest 1084 passed (up from 994); acceptance programs and 100,000-step long streams pass through the launcher. Full corpus not run (scoped story). Also fixed core slice rounding (`.[1.7:-4294967296]` → `[]`) to match the corpus. Three pre-block stub tests updated to the spec's behavior (listed in the final message).

BLOCKERS:
- none
