# Evidence: Block 10 · Service (block-10)

- block type: block
- date: 2026-12-26
- resulting state: closed/verified
- story points (combined assembled cost): 17887
- execution id: 20261226.051915.991Z-c32a3337

## Stories built
- Implement range, while, until, repeat and recurse. (FLOW-005) [story]
- Implement sorting, grouping, uniqueness, extrema and binary search. (BLT-003) [story]
- Implement string search, trimming, joining, case and codepoint builtins. (BLT-005) [story]
- Report undefined names and non-string constant keys as compile errors. (FUNC-004) [story]
- Implement the @ format strings. (BLT-008) [story]
- Implement input, diagnostics, environment and halting builtins. (BLT-012) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Loops.md (SP 1660)
- context: ARCHITECTURE_compact.md (SP 679)
- implements: FEATURE-Sorting.md (SP 1617)
- implements: FEATURE-StringBuiltins.md (SP 1855)
- implements: FEATURE-StaticResolution.md (SP 1874)
- implements: FEATURE-Formats.md (SP 1955)
- implements: FEATURE-Io.md (SP 2880)

## Build directory changes
- jqlang/cli.py
- jqlang/evaluator.py
- jqlang/formats.py
- jqlang/io_builtins.py
- jqlang/loops.py
- jqlang/prelude.py
- jqlang/sorting.py
- jqlang/string_builtins.py
- jqlang/values.py
- tests/test_bindings_func001.py
- tests/test_formats_blt008.py
- tests/test_io_builtins_blt012.py
- tests/test_loops_flow005.py
- tests/test_sorting_blt003.py
- tests/test_static_resolution_func004.py
- tests/test_string_builtins_blt005.py
- tests/test_strings_lang003.py

## Pre-build acceptance observation
- RED: 6a3d1d78-cc25-57e7-bb8a-c9fe5bf2416f (FEATURE-Sorting.md)
  intent: The interpreter evaluates the corpus programs for sorting, grouping, uniqueness, extrema and binary search.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/jq"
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
          "line": 1673,
          "program": "sort",
          "status": "fail",
          "detail": "program did not compile: jq: error: sort/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[null,null,false,true,2,10,42,\"ab\",\"abc\",\"abcd\",\"hello\",[2,5,3,11],[2,5,6],[2,6],[3,10],{},{\"a\":42},{\"a\":42,\"b\":2},{\"a\":[],\"b\":1}]"
          ],
          "actual": []
        },
        {
          "line": 1677,
          "program": "(sort_by(.b) | sort_by(.a)), sort_by(.a, .b), sort_by(.b, .c), group_by(.b), group_by(.a + .b - .c == 2)",
          "status": "fail",
          "detail": "program did not compile: jq: error: sort_by/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[{\"a\": 0, \"b\": 2, \"c\": 43}, {\"a\": 1, \"b\": 4, \"c\": 14}, {\"a\": 1, \"b\": 4, \"c\": 3}, {\"a\": 4, \"b\": 1, \"c\": 3}]",
            "[{\"a\": 0, \"b\": 2, \"c\": 43}, {\"a\": 1, \"b\": 4, \"c\": 14}, {\"a\": 1, \"b\": 4, \"c\": 3}, {\"a\": 4, \"b\": 1, \"c\": 3}]",
            "[{\"a\": 4, \"b\": 1, \"c\": 3}, {\"a\": 0, \"b\": 2, \"c\": 43}, {\"a\": 1, \"b\": 4, \"c\": 3}, {\"a\": 1, \"b\": 4, \"c\": 14}]",
            "[[{\"a\": 4, \"b\": 1, \"c\": 3}], [{\"a\": 0, \"b\": 2, \"c\": 43}], [{\"a\": 1, \"b\": 4, \"c\": 14}, {\"a\": 1, \"b\": 4, \"c\": 3}]]",
            "[[{\"a\": 1, \"b\": 4, \"c\": 14}, {\"a\": 0, \"b\": 2, \"c\": 43}], [{\"a\": 4, \"b\": 1, \"c\": 3}, {\"a\": 1, \"b\": 4, \"c\": 3}]]"
          ],
          "actual": []
        },
        {
          "line": 1685,
          "program": "unique",
          "status": "fail",
          "detail": "program did not compile: jq: error: unique/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[1,2,3,5]"
          ],
          "actual": []
        },
        {
          "line": 1689,
          "program": "unique",
          "status": "fail",
          "detail": "program did not compile: jq: error: unique/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 1693,
          "program": "[min, max, min_by(.[1]), max_by(.[1]), min_by(.[2]), max_by(.[2])]",
          "status": "fail",
          "detail": "program did not compile: jq: error: min/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[[1,3,\"a\"],[4,2,\"a\"],[3,1,\"a\"],[2,4,\"a\"],[4,2,\"a\"],[1,3,\"a\"]]"
          ],
          "actual": []
        },
        {
          "line": 1697,
          "program": "[min,max,min_by(.),max_by(.)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: min/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[null,null,null,null]"
          ],
          "actual": []
        },
        {
          "line": 1827,
          "program": "bsearch(0,1,2,3,4)",
          "status": "fail",
          "detail": "program did not compile: jq: error: bsearch/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "-1",
            "0",
            "1",
            "2",
            "-4"
          ],
          "actual": []
        },
        {
          "line": 1835,
          "program": "bsearch({x:1})",
          "status": "fail",
          "detail": "program did not compile: jq: error: bsearch/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "1"
          ],
          "actual": []
        },
        {
          "line": 1839,
          "program": "try [\"OK\", bsearch(0)] catch [\"KO\",.]",
          "status": "fail",
          "detail": "program did not compile: jq: error: bsearch/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"KO\",\"string (\\\"aa\\\") cannot be searched from\"]"
          ],
          "actual": []
        }
      ]
    }
    
    0 passed, 9 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=9 error=0 skip=0 total=9 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 9, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "6a3d1d78-cc25-57e7-bb8a-c9fe5bf2416f.py", line 19, in <module>
        assert tally["pass"] > 0, tally
               ^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 9, 'error': 0, 'skip': 0}
- RED: ba29f9a3-fa73-5cfd-a0c4-d5b15105798a (FEATURE-Sorting.md)
  intent: Sorting is stable, groups and unique keys follow key order, and tied extrema pick the first minimum and last maximum.
  return code: 1
  stderr:
    jq: error: sort_by/1 is not implemented yet
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'sort_by(.k)'], returncode=3, stdout='', stderr='jq: error: sort_by/1 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "ba29f9a3-fa73-5cfd-a0c4-d5b15105798a.py", line 20, in <module>
        assert run("sort_by(.k)", rows) == [sorted(rows, key=lambda row: row["k"])]
               ^^^^^^^^^^^^^^^^^^^^^^^^
      File "ba29f9a3-fa73-5cfd-a0c4-d5b15105798a.py", line 13, in run
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: f2b02cbe-e507-5dcf-85fb-40d2219106b9 (FEATURE-Sorting.md)
  intent: Sorting a value that is not an array fails at run time with exit status 5.
  return code: 1
  stderr:
    jq: error: sort/0 is not implemented yet
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'sort'], returncode=3, stdout='', stderr='jq: error: sort/0 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "f2b02cbe-e507-5dcf-85fb-40d2219106b9.py", line 7, in <module>
        assert result.returncode == 5, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- GREEN (prepassed): 98632ca4-3a85-5ae4-91a4-fe6e58107310 (FEATURE-StaticResolution.md)
  intent: The interpreter rejects the corpus programs with undefined names or non-string constant keys.
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 5,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    5 passed, 0 failed, 0 errored
- RED: b6c35971-f9ce-52d0-8e78-ac68a41520f2 (FEATURE-StaticResolution.md)
  intent: Unresolved names exit 3 even when unreached and before input is read, while visible names compile and run.
  return code: 1
  stdout:
    if false then nosuchfn else 1 end 3 
    def f: $nope; 1 3 
    def f(a): a; f 3 
    def f: g; def g: 1; f 3 
    def f: break $out; label $out | f 3 
    label $x | $x 3 
    1, $later, (2 as $later | 3) 3 
    reduce .[] as $x ($x; .) 3 
    {(1 + 1): 2} 5
  stderr:
    jq: error: nosuchfn/0 is not implemented yet
    
    jq: error: $nope is not defined
    
    jq: error: f/0 is not implemented yet
    
    jq: error: g/0 is not implemented yet
    
    jq: error: $*label-out is not defined
    
    jq: error: $x is not defined
    
    jq: error: $later is not defined
    
    jq: error: $x is not defined
    
    jq: error (at <stdin>:0): malformed JSON input: Unfinished JSON term
    
    --- drydock: values at failure ---
      code = 5
      program = '{(1 + 1): 2}'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "b6c35971-f9ce-52d0-8e78-ac68a41520f2.py", line 35, in <module>
        assert code == 3, (program, code)
               ^^^^^^^^^
    AssertionError: ('{(1 + 1): 2}', 5)
- RED: 82e17024-134e-59eb-9e40-d3891535658b (FEATURE-Io.md)
  intent: Input consumption, debug output and source location follow the Input and Diagnostics sections.
  return code: 1
  stdout:
    try input catch . 3
  stderr:
    jq: error: input/0 is not implemented yet
    
    --- drydock: values at failure ---
      program = 'try input catch .'
      result = CompletedProcess(args=['./jq', '-c', 'try input catch .'], returncode=3, stdout='', stderr='jq: error: input/0 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "82e17024-134e-59eb-9e40-d3891535658b.py", line 27, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('try input catch .', 3)
- RED: 4674e207-a317-5401-8c95-e8ee43c9c0e7 (FEATURE-Io.md)
  intent: input and inputs share the main loop's stdin stream, and exhaustion of input is a runtime error.
  return code: 1
  stderr:
    jq: error: input/0 is not implemented yet
    
    --- drydock: values at failure ---
      code = 3
    --- drydock: end values ---
    Traceback (most recent call last):
      File "4674e207-a317-5401-8c95-e8ee43c9c0e7.py", line 16, in <module>
        assert code == 0, code
               ^^^^^^^^^
    AssertionError: 3
- RED: 41bf9fe0-e421-55c3-9e6f-29c07d748c09 (FEATURE-Io.md)
  intent: halt and halt_error stop all processing with their exit statuses, raw stderr text, and no interception by try.
  return code: 1
  stderr:
    jq: error: halt/0 is not implemented yet
    
    --- drydock: values at failure ---
      halted = CompletedProcess(args=['./jq', '-c', '., halt'], returncode=3, stdout='', stderr='jq: error: halt/0 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "41bf9fe0-e421-55c3-9e6f-29c07d748c09.py", line 14, in <module>
        assert halted.returncode == 0, halted.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 6247bcce-9b10-5352-955d-113d32877890 (FEATURE-Io.md)
  intent: Environment variables, source location, fixed stdin-only values and unsupported module metadata behave as specified.
  return code: 1
  stderr:
    jq: error: env/0 is not implemented yet
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'env.UAT_PROBE, $ENV.UAT_PROBE, input_filename, $JQ_BUILD_CONFIGURATION,\n$__loc__.line'], returncode=3, stdout='', stderr='jq: error: env/0 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "6247bcce-9b10-5352-955d-113d32877890.py", line 14, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 95ed1797-831c-57bc-8115-b86bf3c5eaef (FEATURE-Loops.md)
  intent: Loop builtins keep jq stream order, including branching updates and a zero range step.
  return code: 1
  stdout:
    [range(0; 10; 0)] 3
  stderr:
    jq: error: range/3 is not implemented yet
    
    --- drydock: values at failure ---
      program = '[range(0; 10; 0)]'
      result = CompletedProcess(args=['./jq', '-c', '[range(0; 10; 0)]'], returncode=3, stdout='', stderr='jq: error: range/3 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "95ed1797-831c-57bc-8115-b86bf3c5eaef.py", line 31, in <module>
        values = run(program, value)
                 ^^^^^^^^^^^^^^^^^^^
      File "95ed1797-831c-57bc-8115-b86bf3c5eaef.py", line 16, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('[range(0; 10; 0)]', 3)
- RED: eed34926-56f0-587d-ac96-ced9e940a2f0 (FEATURE-Loops.md)
  intent: Chains of one hundred thousand steps complete without exhausting the stack.
  return code: 1
  stdout:
    reduce range(100000) as $x (0; . + 1) 3
  stderr:
    jq: error: range/1 is not implemented yet
    
    --- drydock: values at failure ---
      program = 'reduce range(100000) as $x (0; . + 1)'
      result = CompletedProcess(args=['./jq', '-c', 'reduce range(100000) as $x (0; . + 1)'], returncode=3, stdout='', stderr='jq: error: range/1 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "eed34926-56f0-587d-ac96-ced9e940a2f0.py", line 22, in <module>
        assert run(f"reduce range({steps}) as $x (0; . + 1)", None) == steps
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "eed34926-56f0-587d-ac96-ced9e940a2f0.py", line 18, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('reduce range(100000) as $x (0; . + 1)', 3)
- RED: f408a772-1208-5ee3-bf8f-02a0d9bf96a7 (FEATURE-StringBuiltins.md)
  intent: The supplied prefix, suffix, trim, search, join, case and implode cases pass, including their error messages.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 40,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 440,
          "program": "[(index(\",\",\"|\"), rindex(\",\",\"|\")), indices(\",\",\"|\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: index/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[1,3,22,19,[1,5,7,12,14,16,18,20,22],[3,9,10,17,19]]"
          ],
          "actual": []
        },
        {
          "line": 445,
          "program": "join(\",\",\"/\")",
          "status": "fail",
          "detail": "program did not compile: jq: error: join/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"a,b,c,d\"",
            "\"a/b/c/d\""
          ],
          "actual": []
        },
        {
          "line": 450,
          "program": "[.[]|join(\"a\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: join/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"\",\"\",\"a\",\"aa\"]"
          ],
          "actual": []
        },
        {
          "line": 1504,
          "program": "[.[]|startswith(\"foo\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: startswith/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[false, true, false, true, false]"
          ],
          "actual": []
        },
        {
          "line": 1508,
          "program": "[.[]|endswith(\"foo\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: endswith/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[false, true, true, false, false]"
          ],
          "actual": []
        },
        {
          "line": 1520,
          "program": "[.[]|ltrimstr(\"foo\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: ltrimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"fo\",\"\",\"barfoo\",\"bar\",\"afoo\"]"
          ],
          "actual": []
        },
        {
          "line": 1524,
          "program": "[.[]|rtrimstr(\"foo\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: rtrimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"fo\",\"\",\"bar\",\"foobar\",\"foob\"]"
          ],
          "actual": []
        },
        {
          "line": 1528,
          "program": "[.[]|trimstr(\"foo\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: trimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"fo\",\"\",\"bar\",\"bar\",\"b\"]"
          ],
          "actual": []
        },
        {
          "line": 1532,
          "program": "[.[]|ltrimstr(\"\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: ltrimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"a\", \"xx\", \"\"]"
          ],
          "actual": []
        },
        {
          "line": 1536,
          "program": "[.[]|rtrimstr(\"\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: rtrimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"a\", \"xx\", \"\"]"
          ],
          "actual": []
        },
        {
          "line": 1540,
          "program": "[.[]|trimstr(\"\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: trimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"a\", \"xx\", \"\"]"
          ],
          "actual": []
        },
        {
          "line": 1544,
          "program": "[(index(\",\"), rindex(\",\")), indices(\",\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: index/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[1,13,[1,4,8,13]]"
          ],
          "actual": []
        },
        {
          "line": 1548,
          "program": "[ index(\"aba\"), rindex(\"aba\"), indices(\"aba\") ]",
          "status": "fail",
          "detail": "program did not compile: jq: error: index/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[1,7,[1,3,5,7]]"
          ],
          "actual": []
        },
        {
          "line": 1553,
          "program": "try _strindices(\"abc\") catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: _strindices/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"number (123) cannot be searched, as it is not a string\""
          ],
          "actual": []
        },
        {
          "line": 1557,
          "program": "try _strindices(123) catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: _strindices/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"number (123) is not a string\""
          ],
          "actual": []
        },
        {
          "line": 1563,
          "program": "map(trim), map(ltrim), map(rtrim)",
          "status": "fail",
          "detail": "program did not compile: jq: error: trim/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"\", \"\", \"\", \"a\", \"a\", \"abc\", \"abc\", \"abc\", \"abc\"]",
            "[\"\", \"\", \"\", \"a\", \"a \", \"abc\", \"abc  \", \"abc\", \"abc  \"]",
            "[\"\", \"\", \"\", \"a\", \" a\", \"abc\", \"  abc\", \"  abc\", \"abc\"]"
          ],
          "actual": []
        },
        {
          "line": 1569,
          "program": "trim, ltrim, rtrim",
          "status": "fail",
          "detail": "program did not compile: jq: error: trim/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"abc\"",
            "\"abc\\u0009\\u000A\\u000B\\u000C\\u000D\\u0020\\u0085\\u00A0\\u1680\\u2000\\u2001\\u2002\\u2003\\u2004\\u2005\\u2006\\u2007\\u2008\\u2009\\u200A\\u2028\\u2029\\u202F\\u205F\\u3000\"",
            "\"\\u0009\\u000A\\u000B\\u000C\\u000D\\u0020\\u0085\\u00A0\\u1680\\u2000\\u2001\\u2002\\u2003\\u2004\\u2005\\u2006\\u2007\\u2008\\u2009\\u200A\\u2028\\u2029\\u202F\\u205F\\u3000abc\""
          ],
          "actual": []
        },
        {
          "line": 1575,
          "program": "try trim catch ., try ltrim catch ., try rtrim catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: trim/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"trim input must be a string\"",
            "\"trim input must be a string\"",
            "\"trim input must be a string\""
          ],
          "actual": []
        },
        {
          "line": 1581,
          "program": "indices(1)",
          "status": "fail",
          "detail": "program did not compile: jq: error: indices/1 is not implemented yet",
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
          "detail": "program did not compile: jq: error: indices/1 is not implemented yet",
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
          "detail": "program did not compile: jq: error: indices/1 is not implemented yet",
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
          "detail": "program did not compile: jq: error: indices/1 is not implemented yet",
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
          "detail": "program did not compile: jq: error: index/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "14"
          ],
          "actual": []
        },
        {
          "line": 1601,
          "program": ".[:rindex(\"x\")]",
          "status": "fail",
          "detail": "program did not compile: jq: error: rindex/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"\u6b63\""
          ],
          "actual": []
        },
        {
          "line": 1605,
          "program": "indices(\"o\")",
          "status": "fail",
          "detail": "program did not compile: jq: error: indices/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[2,3]"
          ],
          "actual": []
        },
        {
          "line": 1609,
          "program": "indices(\"o\")",
          "status": "fail",
          "detail": "program did not compile: jq: error: indices/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[1,2]"
          ],
          "actual": []
        },
        {
          "line": 1823,
          "program": "ascii_upcase",
          "status": "fail",
          "detail": "program did not compile: jq: error: ascii_upcase/0 is not implemented yet",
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
          "detail": "program did not compile: jq: error: join/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"1,2,true,false,3.4\""
          ],
          "actual": []
        },
        {
          "line": 2022,
          "program": ".[] | join(\",\")",
          "status": "fail",
          "detail": "program did not compile: jq: error: join/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"\"",
            "\"\"",
            "\",\"",
            "\",,\""
          ],
          "actual": []
        },
        {
          "line": 2029,
          "program": ".[] | join(\",\")",
          "status": "fail",
          "detail": "program did not compile: jq: error: join/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"a,\"",
            "\",a\""
          ],
          "actual": []
        },
        {
          "line": 2034,
          "program": "try join(\",\") catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: join/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"string (\\\"1,2,\\\") and object ({\\\"a\\\":{\\\"b\\\":{\\\"c\\\":33}}}) cannot be added\""
          ],
          "actual": []
        },
        {
          "line": 2038,
          "program": "try join(\",\") catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: join/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"string (\\\"1,2,\\\") and array ([3,4,5]) cannot be added\""
          ],
          "actual": []
        },
        {
          "line": 2152,
          "program": "index(\"\")",
          "status": "fail",
          "detail": "program did not compile: jq: error: index/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "null"
          ],
          "actual": []
        },
        {
          "line": 2403,
          "program": "implode|explode",
          "status": "fail",
          "detail": "program did not compile: jq: error: implode/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[65533,0,1,2,3,1114111,65533,55295,65533,65533,57344,1,1]"
          ],
          "actual": []
        },
        {
          "line": 2407,
          "program": "map(try implode catch .)",
          "status": "fail",
          "detail": "program did not compile: jq: error: implode/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"implode input must be an array\",\"string (\\\"a\\\") can't be imploded, unicode codepoint needs to be numeric\",\"number (null) can't be imploded, unicode codepoint needs to be numeric\"]"
          ],
          "actual": []
        },
        {
          "line": 2411,
          "program": "try 0[implode] catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: implode/0 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"Cannot index number with string (\\\"\\\")\""
          ],
          "actual": []
        },
        {
          "line": 2504,
          "program": "try ltrimstr(1) catch \"x\", try rtrimstr(1) catch \"x\" | \"ok\"",
          "status": "fail",
          "detail": "program did not compile: jq: error: ltrimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"ok\"",
            "\"ok\""
          ],
          "actual": []
        },
        {
          "line": 2509,
          "program": "try ltrimstr(\"x\") catch \"x\", try rtrimstr(\"x\") catch \"x\" | \"ok\"",
          "status": "fail",
          "detail": "program did not compile: jq: error: ltrimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"ok\"",
            "\"ok\""
          ],
          "actual": []
        },
        {
          "line": 2516,
          "program": ".[] as [$x, $y] | try [\"ok\", ($x | ltrimstr($y))] catch [\"ko\", .]",
          "status": "fail",
          "detail": "program did not compile: jq: error: ltrimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"ko\",\"startswith() requires string inputs\"]",
            "[\"ko\",\"startswith() requires string inputs\"]",
            "[\"ok\",\"\"]",
            "[\"ko\",\"startswith() requires string inputs\"]"
          ],
          "actual": []
        },
        {
          "line": 2523,
          "program": ".[] as [$x, $y] | try [\"ok\", ($x | rtrimstr($y))] catch [\"ko\", .]",
          "status": "fail",
          "detail": "program did not compile: jq: error: rtrimstr/1 is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"ko\",\"endswith() requires string inputs\"]",
            "[\"ko\",\"endswith() requires string inputs\"]",
            "[\"ok\",\"\"]",
            "[\"ko\",\"endswith() requires string inputs\"]"
          ],
          "actual": []
        }
      ]
    }
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=40 error=0 skip=0 total=40 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 40, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "f408a772-1208-5ee3-bf8f-02a0d9bf96a7.py", line 18, in <module>
        assert tally["pass"] > 0, tally
               ^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 40, 'error': 0, 'skip': 0}
- RED: f7fb5e39-af3a-518d-b1ce-194b52113ada (FEATURE-StringBuiltins.md)
  intent: trim leaves U+001F in place because it lacks the Unicode whitespace property.
  return code: 1
  stderr:
    jq: error: trim/0 is not implemented yet
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'trim'], returncode=3, stdout='', stderr='jq: error: trim/0 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "f7fb5e39-af3a-518d-b1ce-194b52113ada.py", line 11, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 794f0cb7-e00e-5ad2-82ef-835b6d45996a (FEATURE-Formats.md)
  intent: The @ format filters produce the outputs stated in the Behavior table.
  return code: 1
  stdout:
    @text "1"
    
    @json
  stderr:
    jq: error: @json is not implemented yet
    
    --- drydock: values at failure ---
      program = '@json'
      result = CompletedProcess(args=['./jq', '-c', '@json'], returncode=3, stdout='', stderr='jq: error: @json is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "794f0cb7-e00e-5ad2-82ef-835b6d45996a.py", line 34, in <module>
        assert run(program, value) == expected, (program, value)
               ^^^^^^^^^^^^^^^^^^^
      File "794f0cb7-e00e-5ad2-82ef-835b6d45996a.py", line 15, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('@json', 3)
- RED: 77c90d59-8d8d-560c-a910-813fb836beae (FEATURE-Formats.md)
  intent: Shell and URI interpolation escape only the interpolated value and leave literal text unchanged.
  return code: 1
  stderr:
    jq: error: @sh strings are not implemented yet
    
    --- drydock: values at failure ---
      program = '@sh "echo \\(.)"'
      result = CompletedProcess(args=['./jq', '-c', '@sh "echo \\(.)"'], returncode=3, stdout='', stderr='jq: error: @sh strings are not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "77c90d59-8d8d-560c-a910-813fb836beae.py", line 19, in <module>
        command = run(r'@sh "echo \(.)"', name)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "77c90d59-8d8d-560c-a910-813fb836beae.py", line 14, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('@sh "echo \\(.)"', 3)
- RED: e39beb11-f5f9-5a8e-a477-e8e08ac3c84a (FEATURE-Formats.md)
  intent: Invalid element types, invalid encodings and unknown format names raise at run time.
  return code: 1
  stdout:
    @csv
  stderr:
    jq: error: @csv is not implemented yet
    
    --- drydock: values at failure ---
      program = '@csv'
      result = CompletedProcess(args=['./jq', '-c', '@csv'], returncode=3, stdout='', stderr='jq: error: @csv is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "e39beb11-f5f9-5a8e-a477-e8e08ac3c84a.py", line 19, in <module>
        assert result.returncode == 5, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('@csv', 3)

## Post-build programmatic acceptance
- PASS: 6a3d1d78-cc25-57e7-bb8a-c9fe5bf2416f (FEATURE-Sorting.md)
  intent: The interpreter evaluates the corpus programs for sorting, grouping, uniqueness, extrema and binary search.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/jq"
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
    
    9 passed, 0 failed, 0 errored
- PASS: ba29f9a3-fa73-5cfd-a0c4-d5b15105798a (FEATURE-Sorting.md)
  intent: Sorting is stable, groups and unique keys follow key order, and tied extrema pick the first minimum and last maximum.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [{"k":1,"id":1},{"k":1,"id":3},{"k":2,"id":0},{"k":2,"id":2}]
    
    [[{"k":1,"id":1},{"k":1,"id":3}],[{"k":2,"id":0},{"k":2,"id":2}]]
    
    [{"k":1,"id":1},{"k":2,"id":0}]
    
    {"k":1,"id":1}
    {"k":2,"id":2}
    
    -1
    -3
    -4
    
    1
- PASS: f2b02cbe-e507-5dcf-85fb-40d2219106b9 (FEATURE-Sorting.md)
  intent: Sorting a value that is not an array fails at run time with exit status 5.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stderr:
    jq: error (at <stdin>:1): number (1) cannot be sorted, as it is not an array
- PASS: 98632ca4-3a85-5ae4-91a4-fe6e58107310 (FEATURE-StaticResolution.md)
  intent: The interpreter rejects the corpus programs with undefined names or non-string constant keys.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 5,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    5 passed, 0 failed, 0 errored
- PASS: b6c35971-f9ce-52d0-8e78-ac68a41520f2 (FEATURE-StaticResolution.md)
  intent: Unresolved names exit 3 even when unreached and before input is read, while visible names compile and run.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    if false then nosuchfn else 1 end 3 
    def f: $nope; 1 3 
    def f(a): a; f 3 
    def f: g; def g: 1; f 3 
    def f: break $out; label $out | f 3 
    label $x | $x 3 
    1, $later, (2 as $later | 3) 3 
    reduce .[] as $x ($x; .) 3 
    {(1 + 1): 2} 3 
    {([]): 1} 3 
    . as {(null): $a} | $a 3 
    if false then $ENV else 1 end 0 1
    
    $__loc__ | .line 0 1
    
    $JQ_BUILD_CONFIGURATION 0 ""
    
    def f: if . < 3 then . + 1 | f else . end; f 0 3
    
    label $out | def f: 1, break $out; f, 2 0 1
    
    def f(g): g; . as $x | f($x) 0 5
    
    {("a" + "b"): 1} 0 {"ab":1}
    
    {(.): 1} 5
  stderr:
    jq: error: nosuchfn/0 is not defined
    
    jq: error: $nope is not defined
    
    jq: error: f/0 is not defined
    
    jq: error: g/0 is not defined
    
    jq: error: $*label-out is not defined
    
    jq: error: $x is not defined
    
    jq: error: $later is not defined
    
    jq: error: $x is not defined
    
    jq: error: Cannot use number (2) as object key
    
    jq: error: object keys must be strings
    
    jq: error: object keys must be strings
    
    
    
    
    
    
    
    
    jq: error (at <stdin>:1): Cannot use number (0) as object key
- PASS: 82e17024-134e-59eb-9e40-d3891535658b (FEATURE-Io.md)
  intent: Input consumption, debug output and source location follow the Input and Diagnostics sections.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    try input catch . 0 2
    
    try input catch . 0 "break"
    
    $__loc__ 0 {"file":"<top-level>","line":1}
    
    {$__loc__} 0 {"__loc__":{"file":"<top-level>","line":1}}
    
    debug(1) 0 5
    
    debug 0 5
  stderr:
    ["DEBUG:",1]
    
    ["DEBUG:",5]
- PASS: 4674e207-a317-5401-8c95-e8ee43c9c0e7 (FEATURE-Io.md)
  intent: input and inputs share the main loop's stdin stream, and exhaustion of input is a runtime error.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [1,2]
    [3,4]
    
    [1,2,3,4]
    
    1
    2
    3
    4
  stderr:
    jq: error (at <stdin>:1): break
- PASS: 41bf9fe0-e421-55c3-9e6f-29c07d748c09 (FEATURE-Io.md)
  intent: halt and halt_error stop all processing with their exit statuses, raw stderr text, and no interception by try.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    1
  stderr:
    boom
    boom
- PASS: 6247bcce-9b10-5352-955d-113d32877890 (FEATURE-Io.md)
  intent: Environment variables, source location, fixed stdin-only values and unsupported module metadata behave as specified.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    "probe-value"
    "probe-value"
    null
    ""
    2
  stderr:
    jq: error (at <stdin>:1): modulemeta is not supported: no module search path is available
    
    ["DEBUG:","note"]
    5
- PASS: 95ed1797-831c-57bc-8115-b86bf3c5eaef (FEATURE-Loops.md)
  intent: Loop builtins keep jq stream order, including branching updates and a zero range step.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [range(0; 10; 0)] 0 []
    
    [while(. < 3; . + 1, . + 2)] 0 [0,1,2,2]
    
    [recurse(. * .; . < 20)] 0 [2,4,16]
    
    [recurse] 0 [{"a":0,"b":[1]},0,[1],1]
    
    [repeat(. * 2, error)?] 0 [2]
    
    [limit(3; repeat(. * 2))] 0 [2,2,2]
    
    [.,1] | until(.[0] < 1; [.[0] - 1, .[1] * .[0]]) | .[1] 0 24
- PASS: eed34926-56f0-587d-ac96-ced9e940a2f0 (FEATURE-Loops.md)
  intent: Chains of one hundred thousand steps complete without exhausting the stack.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    reduce range(100000) as $x (0; . + 1) 0 100000
    
    reduce while(. < 100000; . + 1) as $x (0; . + 1) 0 100000
    
    until(. >= 100000; . + 1) 0 100000
    
    reduce recurse(if . < 100000 then . + 1 else empty end) as $x (0; . + 1) 0 100001
    
    last(limit(100000; repeat(.))) 0 7
- PASS: f408a772-1208-5ee3-bf8f-02a0d9bf96a7 (FEATURE-StringBuiltins.md)
  intent: The supplied prefix, suffix, trim, search, join, case and implode cases pass, including their error messages.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 40,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
- PASS: f7fb5e39-af3a-518d-b1ce-194b52113ada (FEATURE-StringBuiltins.md)
  intent: trim leaves U+001F in place because it lacks the Unicode whitespace property.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    "\u001fabc\u001f"
- PASS: 794f0cb7-e00e-5ad2-82ef-835b6d45996a (FEATURE-Formats.md)
  intent: The @ format filters produce the outputs stated in the Behavior table.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    @text "1"
    
    @json "{\"a\":1}"
    
    @html "&lt;&amp;&gt;&apos;&quot;"
    
    @uri "a%20b%2F%C3%A9"
    
    @urid "a b/é"
    
    @urid "a+b"
    
    @csv "1,\"a\"\"b\",,true,\"x\""
    
    @tsv "a\\tb\tc\\\\d\t\t1"
    
    @sh "'it'\\''s'"
    
    @sh "1 'a b' null"
    
    @base64 "aGVsbG8="
    
    @base64d "hello"
- PASS: 77c90d59-8d8d-560c-a910-813fb836beae (FEATURE-Formats.md)
  intent: Shell and URI interpolation escape only the interpolated value and leave literal text unchanged.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    "echo 'O'\\''Hara'\\''s Ale'"
    
    "https://www.google.com/search?q=what%20is%20jq%3F"
- PASS: e39beb11-f5f9-5a8e-a477-e8e08ac3c84a (FEATURE-Formats.md)
  intent: Invalid element types, invalid encodings and unknown format names raise at run time.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    @csv 
    @tsv 
    @sh 
    @base64d 
    @urid 
    @nosuchformat
  stderr:
    jq: error (at <stdin>:1): array ([1]) is not valid in a csv row
    
    jq: error (at <stdin>:1): string ("text") cannot be tsv-formatted, only an array can be
    
    jq: error (at <stdin>:1): object ({"a":1}) can not be escaped for shell
    
    jq: error (at <stdin>:1): string ("!!!!") is not valid base64 data
    
    jq: error (at <stdin>:1): string ("%zz") is not a valid URI-encoded string
    
    jq: error (at <stdin>:1): nosuchformat is not a valid format

## Build summary
I'll start by inspecting the build directory and the current state of the application.The prior blocks left a `jqlang` package and a `tests` directory. I'll read the existing code before changing anything.There is a substantial existing implementation. I'll read the core modules: the prelude, CLI, errors, and how builtins are registered.The evaluator is a generator-based design with a native builtin registry. Next I'll read the existing builtin modules, the ordering and values helpers, and the test conventions.Most of the foundation is in place. Before writing anything, I'll take a baseline: the existing test suite, the conformance selectors for this block, and the harness's listing output.Baseline is green at 1046 passing. Now I'll check the conformance runner's interface and see which corpus cases this block's selectors reach.Baseline conformance: 282 pass, 255 fail, 13 skipped. I'll group the failures by the reason the compiler gives, to see which unimplemented builtins dominate.Most failures belong to other blocks (paths, assignment, math). This block's share is the loops, sort/group, string, `@` format, IO/halt, and static-resolution stories. Before designing the loop code I need the upstream definitions in `sources/builtin.jq`, since the spec says semantics must match them.Two findings change the plan. `builtin.jq` defines `repeat(exp)` as `exp, _repeat`, which yields `exp`'s outputs on the same input. That is why the `[2]` and `[2,2,2]` acceptance expectations are consistent. Also, `sort_by`, `group_by`, and related helpers are jq definitions over `_..._impl` natives, so I'll copy them into the prelude. I'll read the exact text of the definitions I'm going to copy.I now have the exact upstream text for the prelude copies. Next I need the JSON stream parser (for `input_line_number`), the parser's handling of `$__loc__`, and the corpus cases for this block's selectors so I can check the edge semantics (NaN, fractional ranges, `@html`, `bsearch` ties).The parser already handles `$__loc__` and the `{$__loc__}` shorthand. Two spec-versus-corpus points need checking before I write `@html` and `ltrimstr`: the apostrophe escape, and whether non-string arguments raise or pass through.The corpus settles both questions. The apostrophe escape is `&apos;` (line 78), which matches the spec, and the `ltrimstr` case is not informative, so I'll follow the spec there. I have enough to build. Here's the plan:

- **New modules:** `loops.py` (iterative walker for range/while/until/repeat/recurse), `sorting.py`, `string_builtins.py`, `formats.py`, and `io_builtins.py` (shared input stream, diagnostics, env, halting).
- **Prelude:** verbatim copies of the `builtin.jq` definitions for sort/group helpers, `indices`, `join`, the trim-str family, `debug/1`, and `inputs`.
- **Evaluator:** a filter-builtin registry, `@format` dispatch, `_lookup` for array-in-array indexing, constant-key compile errors, and `$ENV`/`$JQ_BUILD_CONFIGURATION` in the global scope.
- **CLI:** the shared input source, halt handling, and malformed-input exit 5.

I'll start with the lowest-level change, a position-aware JSON stream parser in `values.py`, which `input_line_number` needs.Next, the iterative loop module. A single depth-first walker keeps an explicit stack of live generators, so chain length never grows the Python call stack.I left an unused `ordering` import and a pointless `__all__` in that file. Removing them now.Next, sorting, grouping, uniqueness, extrema, and binary search, all using the shared `ordering.compare`.Now the string builtins: codepoint-based search, the Unicode trim set from the spec, case mapping, and implode with the replacement rules.Next, the `@` format filters. Each one is a function from a value to a string, and an unknown name becomes a run-time error rather than a compile error, as the spec requires.Next, the I/O module: the shared input stream used by both the main loop and `input`/`inputs`, plus diagnostics, environment, and halting.I again left a stray `MAX_DEPTH` import and an `__all__` in the module. Removing both.Now the prelude. I'm adding verbatim copies of the `builtin.jq` definitions, ordered so each one follows the definitions it uses.Next, the evaluator. I'll wire in the registries, the global scope and environment, the list-key lookup, `@` formats, and the constant-key compile check.Next, the constant-key check on object constructions. Only keys that fold to a non-string constant are rejected at compile time; non-constant keys stay a run-time error.Now the string formats: interpolated strings and bare `@name` filters both route through `formats`.The edit didn't match. I'll check the exact text of those functions in the file.The mismatch was my annotation: the file says `Iterator[Any]` on `string`, not `Iterator[str]`. Retrying with the exact text.Next, the three remaining evaluator hooks: array-in-array lookup for `indices`, the filter-builtin dispatch in `_call_node`, and the constant-key check for destructuring patterns.Now the CLI: the run loop must read from the shared `InputSource`, treat `HaltSignal` as a clean stop, and report malformed input as exit 5.Next I'll run a quick smoke test of the new behavior, then the existing test suite to check for regressions.The smoke outputs match the spec and the acceptance expectations I checked by hand. Next, the existing pytest suite for regressions, then the conformance run.Two existing tests assert the old "not implemented yet" behavior that this block replaces. I'll look at what they use as their unimplemented example before changing anything.Both tests pin behavior this block deliberately replaces. I'll repoint the first at a builtin still owned by a later block (`getpath`), and turn the second into a positive check of the `@base64` interpolation.Now the conformance run, to see what moved in this block's scope.Conformance went from 282 to 375 passing. The remaining failures are mostly other blocks' builtins. Two things to check here: `nan/0` is in my scope (the Loops spec says to define it if no earlier block has), and I need to see any failure in my own areas that isn't a simple "not defined".Everything left in this block's scope is either another block's builtin or `nan/0`. The Loops spec asks me to define `nan` here, since no earlier block did. I'll add it as a native next to the loop registry and register it.Next I'll run the acceptance assertions from the specs. They are the Definition of Done, so I'm copying each one verbatim into a script kept outside the application tree and running it from the application root.All acceptance assertions for the loops, sorting, string, static-scope, formats, and I/O specs pass. Next, the scoped corpus selectors from each spec, run through the conformance runner with failures shown.All scoped selectors pass for sorting, strings, static resolution, I/O, and formats. The five loop-selector failures are other blocks' (`Assign`, `pow`, `flatten`). Now I'll add project tests in the established style. First I need the existing helper convention.I'll write one test module per story. Each runs programs in-process and reads back the values, with subprocess checks for exit statuses.I spotted a bad expectation before running: `recurse(.[]; ...)` on `[1]` would fail, because `1 | .[]` is an error. Switching it to `.[]?`, which is the form the spec uses.Next, the string-builtin tests. These cover codepoint offsets, the whitespace set, implode's replacement rules, and the trim/prefix error messages.I'm cleaning up two things in that file: a muddled expected value in the multi-output join test, and a trailing comment with no content.Next, the formats tests, covering each format's table row, the interpolation rule, and the error paths.One expected value is written awkwardly (`['…'][0]`). Simplifying it.Next, the I/O and halting tests. They run the `./jq` executable and read back exit status and parsed stdout, plus unit tests for the shared input stream.I wrote two sloppy assertions in that file: one accepts either of two outputs, and the other is meaningless. Replacing them with exact checks.Last test module: static resolution. It checks that unreached branches and unused definitions are resolved, and that constant non-string keys fail at compile time, not at run time.I wrote two weak tests there: a last one that asserts nothing useful, and a run-time-error test that checks the class name by string. Replacing both with direct checks.Now the full project test suite, which should include the new modules and the two updated tests.One failure, and the mistake is in my test. `[., inputs]` collects the main value and the rest into one array, so `[1,2,3]` is correct. Fixing the expectation.All 1213 project tests pass. Conformance is at 380 passing, up from 282. I'll confirm nothing that passed at baseline now fails.The "newly passing: 0" result contradicts the summary counts, so I'll check how the report lists cases before trusting that comparison.The JSON report lists only non-passing cases, so the regression check has to run the other way: every current failure should also have been a failure at baseline.There are no regressions against baseline, and 98 cases that failed before now pass. Before wrapping up I'll check the working tree: `sources/` must be untouched, and I want to see the full list of changed files.`sources/` is untouched and all changes are confined to `jqlang/` and `tests/`. Last checks: the plan-time listing probe for one of this block's selectors, then removing my scratch files from `/tmp`, since the write guardrail covers paths outside the build directory.The probe lists 8 runnable cases. The `/tmp` count shows three matching files left; I'll check their names to confirm none are mine.RESULT: SUCCESS

All six stories in this block are implemented. Every declared acceptance assertion in the block's specs passes, and the project suite is green at 1213 tests (baseline 1046). Nothing is committed; Drydock checkpoints the changes.

<blueprint-decisions>
[{"spec":"FEATURE-Io.md","severity":"Low","subject":"input_line_number counting","decision":"The line is the count of newlines consumed through the whitespace after the value, which is what the AC expects (1,2,3,4 for '1\\n2\\n3\\n4\\n'). A final value with no trailing newline therefore reports one line fewer. Is that acceptable?"},{"spec":"FEATURE-Loops.md","severity":"Low","subject":"range bounds and NaN","decision":"range/2 and range/3 compare with plain numeric comparisons, so a NaN bound yields nothing and cannot loop forever. A non-number bound raises 'Range bounds must be numeric'. The spec did not say either case."},{"spec":"FEATURE-Sorting.md","severity":"Low","subject":"bsearch with duplicates","decision":"bsearch uses a standard binary search, so with duplicate elements it returns some matching index, not necessarily the first. The spec allows any index."},{"spec":"FEATURE-Io.md","severity":"Low","subject":"halt_error with a NaN or infinite code","decision":"Treated as a runtime error (exit 5) rather than an exit status, because no integer status exists for it. Is that acceptable?"}]
</blueprint-decisions>

FILES CHANGED:
- jqlang/cli.py
- jqlang/evaluator.py
- jqlang/prelude.py
- jqlang/values.py
- jqlang/loops.py (new)
- jqlang/sorting.py (new)
- jqlang/string_builtins.py (new)
- jqlang/formats.py (new)
- jqlang/io_builtins.py (new)
- tests/test_loops_flow005.py (new)
- tests/test_sorting_blt003.py (new)
- tests/test_string_builtins_blt005.py (new)
- tests/test_formats_blt008.py (new)
- tests/test_io_builtins_blt012.py (new)
- tests/test_static_resolution_func004.py (new)
- tests/test_bindings_func001.py
- tests/test_strings_lang003.py

SUMMARY:
- **Loops (FLOW-005):** `range/1,2,3`, `while`, `until`, `repeat` and `recurse/0,1,2` run through one depth-first walker with an explicit stack, so 100000-step chains do not grow the Python stack. `repeat` follows `builtin.jq` (`exp, _repeat`), which is why the `[2]` and `[2,2,2]` expectations hold. `nan/0` is defined here because no earlier block did.
- **Sorting (BLT-003):** `sort`, `sort_by`, `group_by`, `unique`, `unique_by`, `min`/`max` and `_by` forms, and `bsearch`, all using the shared `ordering.compare`. The `_by` helpers are the `builtin.jq` definitions copied into the prelude.
- **Strings (BLT-005):** prefix/suffix, `ltrimstr`/`rtrimstr`/`trimstr` (copied from `builtin.jq`), the spec's trim whitespace set, `_strindices` (codepoint offsets, overlapping), `indices`/`index`/`rindex`, `join`, ASCII case, `explode`, and `implode` with replacement rules. Array-in-array indexing is added to `_lookup`, which `indices` needs.
- **Static resolution (FUNC-004):** names were already resolved eagerly, so unreached code is covered. Added: `$ENV` and `$JQ_BUILD_CONFIGURATION` in the global scope, and compile-time rejection of constant non-string keys in constructions and patterns. Non-constant keys stay runtime errors.
- **Formats (BLT-008):** all ten `@` formats as filters and interpolation prefixes. Unknown names compile and raise at run time.
- **I/O (BLT-012):** `input`/`inputs` share the main loop's stream through `InputSource`. `debug`, `stderr`, `env`/`$ENV`, `$__loc__`, `input_filename`, `input_line_number`, `halt`, `halt_error` and `modulemeta` are included. `halt` and `halt_error` raise `HaltSignal`, which `try` never catches. Malformed stdin reached through `input` exits 5.

Choices I made beyond the specs:
- `Program.run` gained an optional `inputs` argument. The existing one-argument calls still work.
- An unresolved function now reports "is not defined" rather than "is not implemented yet", since it is a real compile error.
- I changed two existing tests that pinned the previous "not implemented" state. One now uses `getpath` as its unimplemented example. The other asserts that `@base64` interpolation works.

Verification (all run from the application root):
- `.venv/bin/python -m pytest -q`: 1213 passed.
- `python3 sources/run_conformance.py --json`: 380 pass, 157 fail, 13 skip (baseline 282 / 255 / 13). Comparing against the baseline, no case that passed before now fails, and 98 previously failing cases now pass.
- The acceptance assertions for the loops, sorting, string, static-scope, formats and I/O specs, run as standalone scripts: all pass.
- Scoped selectors: sorting 9/9, string 40/40, static 5/5, I/O 4/4, formats 6/6, plus the `--list` probe for sorting (8 cases).
- Loops selector (my own guess; I was not given the STORY_GUIDANCE selectors): 30 pass, 5 fail. All five are other blocks' builtins (`Assign`, `pow/2`, `flatten/0`).
- Not run: `sh sources/full_test.sh`, which is the terminal story and not part of this block.

The remaining conformance failures are other blocks' builtins (assignment, paths, math, dates, and others).

BLOCKERS:
- None. No acceptance criterion is broken, so no AC_BROKEN token is emitted.
