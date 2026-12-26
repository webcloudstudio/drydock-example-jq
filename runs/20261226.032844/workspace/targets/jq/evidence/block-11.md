# Evidence: Block 11 · Service (block-11)

- block type: block
- date: 2026-12-26
- resulting state: closed/verified
- story points (combined assembled cost): 15058
- execution id: 20261226.053325.883Z-623c7932

## Stories built
- Implement path expressions, getpath, setpath, paths and the streaming builtins. (PATH-001) [story]
- Implement flatten, transpose, reverse and combinations. (BLT-004) [story]
- Implement date parsing, formatting and broken-down time builtins. (BLT-010) [story]
- Implement splitting and regular expression builtins. (BLT-006) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Paths.md (SP 2112)
- context: ARCHITECTURE_compact.md (SP 679)
- implements: FEATURE-Restructuring.md (SP 1540)
- implements: FEATURE-Dates.md (SP 2773)
- implements: FEATURE-Regex.md (SP 2943)

## Build directory changes
- jqlang/dates.py
- jqlang/evaluator.py
- jqlang/paths.py
- jqlang/prelude.py
- jqlang/regex.py
- jqlang/restructuring.py
- tests/test_arithmetic_gen003.py
- tests/test_bindings_func001.py
- tests/test_cli.py
- tests/test_cli_lang001.py
- tests/test_dates_blt010.py
- tests/test_evaluator.py
- tests/test_literals.py
- tests/test_paths_path001.py
- tests/test_regex_blt006.py
- tests/test_restructuring_blt004.py

## Pre-build acceptance observation
- RED: 1d5164c8-22ad-5751-b599-097b1a620dbe (FEATURE-Restructuring.md)
  intent: flatten honours its depth argument, including multi-output depths and the negative depth error, and transpose pads short rows and maps empty input to an empty array.
  return code: 1
  stderr:
    jq: error: flatten/0 is not defined
    
    --- drydock: values at failure ---
      program = 'flatten'
      result = CompletedProcess(args=['./jq', '-c', 'flatten'], returncode=3, stdout='', stderr='jq: error: flatten/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "1d5164c8-22ad-5751-b599-097b1a620dbe.py", line 17, in <module>
        assert run("flatten", nested) == [[1, 2, 3]]
               ^^^^^^^^^^^^^^^^^^^^^^
      File "1d5164c8-22ad-5751-b599-097b1a620dbe.py", line 12, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('flatten', 3)
- RED: 376f9e38-5a2d-56e6-8131-937809837dca (FEATURE-Restructuring.md)
  intent: reverse and combinations reproduce the manual examples in order. A 10000-level nested array flattens to an empty array without a stack failure.
  return code: 1
  stderr:
    jq: error: reverse/0 is not defined
    
    --- drydock: values at failure ---
      program = 'reverse'
      result = CompletedProcess(args=['./jq', '-c', 'reverse'], returncode=3, stdout='', stderr='jq: error: reverse/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "376f9e38-5a2d-56e6-8131-937809837dca.py", line 18, in <module>
        assert run("reverse", values) == [values[::-1]]
               ^^^^^^^^^^^^^^^^^^^^^^
      File "376f9e38-5a2d-56e6-8131-937809837dca.py", line 13, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('reverse', 3)
- RED: 535bf656-f4f0-5d5a-81b6-894345752683 (FEATURE-Dates.md)
  intent: gmtime, strptime, strftime and mktime produce the documented broken-down arrays and round-trip a date.
  return code: 1
  stderr:
    jq: error: gmtime/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'gmtime'], returncode=3, stdout='', stderr='jq: error: gmtime/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "535bf656-f4f0-5d5a-81b6-894345752683.py", line 17, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 55106a04-dede-5318-91a0-d511bf485f8f (FEATURE-Dates.md)
  intent: The ISO 8601 builtins convert one timestamp both ways, and now reports the current time.
  return code: 1
  stderr:
    jq: error: todate/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'todate, todateiso8601, (todate | fromdate), (todate | fromdateiso8601)'], returncode=3, stdout='', stderr='jq: error: todate/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "55106a04-dede-5318-91a0-d511bf485f8f.py", line 13, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: a2583433-7e15-5ce4-aa8a-c61819e6615f (FEATURE-Dates.md)
  intent: localtime honors TZ, and day and month names stay English under a non-English locale setting.
  return code: 1
  stderr:
    jq: error: localtime/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '(localtime | .[3]), (strflocaltime("%H")), strftime("%A %B")'], returncode=3, stdout='', stderr='jq: error: localtime/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "a2583433-7e15-5ce4-aa8a-c61819e6615f.py", line 17, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: d8ee48a3-beea-5779-af1f-811785036d3b (FEATURE-Dates.md)
  intent: A string that does not match the strptime format raises a runtime error that try can catch.
  return code: 1
  stderr:
    jq: error: strptime/1 is not defined
    
    --- drydock: values at failure ---
      failed = CompletedProcess(args=['./jq', '-c', 'strptime("%Y-%m-%d")'], returncode=3, stdout='', stderr='jq: error: strptime/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "d8ee48a3-beea-5779-af1f-811785036d3b.py", line 9, in <module>
        assert failed.returncode == 5, failed.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: b89fdde4-1e0a-52ba-8ac2-9358435b92c2 (FEATURE-Paths.md)
  intent: The streaming builtins produce the manual's streamed forms and rebuild a value from its own stream.
  return code: 1
  stderr:
    jq: error: tostream/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'tostream'], returncode=3, stdout='', stderr='jq: error: tostream/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "b89fdde4-1e0a-52ba-8ac2-9358435b92c2.py", line 16, in <module>
        assert run("tostream", ["a", ["b"]]) == [[[0], "a"], [[1, 0], "b"], [[1, 0]], [[1]]]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "b89fdde4-1e0a-52ba-8ac2-9358435b92c2.py", line 12, in run
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: ff6c0989-cec6-54bd-851e-b505203edb2d (FEATURE-Paths.md)
  intent: A path expression whose result does not come from the input fails at run time with exit status 5.
  return code: 1
  stderr:
    jq: error: path/1 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'path(1)'], returncode=3, stdout='', stderr='jq: error: path/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "ff6c0989-cec6-54bd-851e-b505203edb2d.py", line 7, in <module>
        assert result.returncode == 5, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 114ca32f-5362-5d7f-8444-adef6f34abcf (FEATURE-Regex.md)
  intent: Literal split yields one string per codepoint for an empty separator, yields an empty array for empty input, and raises for a non-string input.
  return code: 1
  stderr:
    jq: error: split/1 is not defined
    
    --- drydock: values at failure ---
      program = 'split("")'
      result = CompletedProcess(args=['./jq', '-c', 'split("")'], returncode=3, stdout='', stderr='jq: error: split/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "114ca32f-5362-5d7f-8444-adef6f34abcf.py", line 16, in <module>
        assert run('split("")', "ab") == [["a", "b"]]
               ^^^^^^^^^^^^^^^^^^^^^^
      File "114ca32f-5362-5d7f-8444-adef6f34abcf.py", line 12, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('split("")', 3)
- RED: a80aa99e-d8f7-5ee5-9f9c-081652848276 (FEATURE-Regex.md)
  intent: test, match and capture reproduce manual examples, including flags, inline options and an unmatched named group.
  return code: 1
  stderr:
    jq: error: test/2 is not defined
    
    --- drydock: values at failure ---
      program = '.[] | test("a b c # spaces are ignored"; "ix")'
      result = CompletedProcess(args=['./jq', '-c', '.[] | test("a b c # spaces are ignored"; "ix")'], returncode=3, stdout='', stderr='jq: error: test/2 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "a80aa99e-d8f7-5ee5-9f9c-081652848276.py", line 16, in <module>
        assert run(r'.[] | test("a b c # spaces are ignored"; "ix")', ["xabcd", "ABC"]) == [True, True]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "a80aa99e-d8f7-5ee5-9f9c-081652848276.py", line 12, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('.[] | test("a b c # spaces are ignored"; "ix")', 3)
- RED: b81be24d-90ec-5935-bf49-f5b6aab1e3e9 (FEATURE-Regex.md)
  intent: scan, splits, split/2, sub and gsub reproduce manual examples, including multi-output replacements.
  return code: 1
  stderr:
    jq: error: scan/1 is not defined
    
    --- drydock: values at failure ---
      program = 'scan("(a+)(b+)")'
      result = CompletedProcess(args=['./jq', '-c', 'scan("(a+)(b+)")'], returncode=3, stdout='', stderr='jq: error: scan/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "b81be24d-90ec-5935-bf49-f5b6aab1e3e9.py", line 17, in <module>
        assert run(r'scan("(a+)(b+)")', "".join("".join(pair) for pair in pairs)) == pairs
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "b81be24d-90ec-5935-bf49-f5b6aab1e3e9.py", line 12, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('scan("(a+)(b+)")', 3)
- RED: 8eefaf6c-829b-56a0-8ff4-38bd77bfff3d (FEATURE-Regex.md)
  intent: The unsupported longest-match flag raises a runtime error rather than returning a different match.
  return code: 1
  stderr:
    jq: error: test/2 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'test("a"; "l")'], returncode=3, stdout='', stderr='jq: error: test/2 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "8eefaf6c-829b-56a0-8ff4-38bd77bfff3d.py", line 10, in <module>
        assert result.returncode == 5, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3

## Post-build programmatic acceptance
- PASS: 1d5164c8-22ad-5751-b599-097b1a620dbe (FEATURE-Restructuring.md)
  intent: flatten honours its depth argument, including multi-output depths and the negative depth error, and transpose pads short rows and maps empty input to an empty array.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [1,2,3]
    
    [1,2,[3]]
    
    [[1,[2]],[1,2]]
    
    [[1,3],[2,null]]
    
    []
  stderr:
    jq: error (at <stdin>:1): flatten depth must not be negative
- PASS: 376f9e38-5a2d-56e6-8131-937809837dca (FEATURE-Restructuring.md)
  intent: reverse and combinations reproduce the manual examples in order. A 10000-level nested array flattens to an empty array without a stack failure.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [4,3,2,1]
    
    [1,3]
    [1,4]
    [2,3]
    [2,4]
    
    [0,0]
    [0,1]
    [1,0]
    [1,1]
    
    []
- PASS: 535bf656-f4f0-5d5a-81b6-894345752683 (FEATURE-Dates.md)
  intent: gmtime, strptime, strftime and mktime produce the documented broken-down arrays and round-trip a date.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [1970,0,1,0,0,0,4,0]
    
    47.25
    
    [2015,2,5,0,0,0,4,63]
    
    1425513600
    
    "1970-01-01"
- PASS: 55106a04-dede-5318-91a0-d511bf485f8f (FEATURE-Dates.md)
  intent: The ISO 8601 builtins convert one timestamp both ways, and now reports the current time.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    "2001-09-09T01:46:40Z"
    "2001-09-09T01:46:40Z"
    1000000000
    1000000000
- PASS: a2583433-7e15-5ce4-aa8a-c61819e6615f (FEATURE-Dates.md)
  intent: localtime honors TZ, and day and month names stay English under a non-English locale setting.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    18
    "18"
    "Thursday March"
- PASS: d8ee48a3-beea-5779-af1f-811785036d3b (FEATURE-Dates.md)
  intent: A string that does not match the strptime format raises a runtime error that try can catch.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stderr:
    jq: error (at <stdin>:1): date "not a date" does not match format "%Y-%m-%d"
- PASS: b89fdde4-1e0a-52ba-8ac2-9358435b92c2 (FEATURE-Paths.md)
  intent: The streaming builtins produce the manual's streamed forms and rebuild a value from its own stream.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [[0],"a"]
    [[1,0],"b"]
    [[1,0]]
    [[1]]
    
    [[0],"b"]
    [[0]]
    
    ["b"]
    
    {"a":[0,[1,{"b":2}]],"c":[],"d":{},"e":null}
- PASS: ff6c0989-cec6-54bd-851e-b505203edb2d (FEATURE-Paths.md)
  intent: A path expression whose result does not come from the input fails at run time with exit status 5.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stderr:
    jq: error (at <stdin>:1): Invalid path expression with result 1
- PASS: 114ca32f-5362-5d7f-8444-adef6f34abcf (FEATURE-Regex.md)
  intent: Literal split yields one string per codepoint for an empty separator, yields an empty array for empty input, and raises for a non-string input.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    ["a","b"]
    
    ["a","b"]
    
    []
  stderr:
    jq: error (at <stdin>:1): split input and separator must be strings
- PASS: a80aa99e-d8f7-5ee5-9f9c-081652848276 (FEATURE-Regex.md)
  intent: test, match and capture reproduce manual examples, including flags, inline options and an unmatched named group.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    true
    true
    
    true
    true
    false
    false
    
    {"offset":0,"length":3,"string":"abc","captures":[{"offset":0,"length":3,"string":"abc","name":null}]}
    {"offset":4,"length":3,"string":"abc","captures":[{"offset":4,"length":3,"string":"abc","name":null}]}
    
    {"offset":0,"length":11,"string":"foo bar foo","captures":[{"offset":4,"length":3,"string":"bar","name":"bar123"}]}
    {"offset":12,"length":8,"string":"foo  foo","captures":[{"offset":-1,"length":0,"string":null,"name":"bar123"}]}
    
    {"a":"xyzzy","n":"14"}
- PASS: b81be24d-90ec-5935-bf49-f5b6aab1e3e9 (FEATURE-Regex.md)
  intent: scan, splits, split/2, sub and gsub reproduce manual examples, including multi-output replacements.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    ["a","b"]
    ["aa","bb"]
    ["aaa","bbb"]
    
    ["ab","cd","ef"]
    
    "ab"
    "cd"
    "ef"
    "gh"
    
    "ab"
    "cd"
    "ef"
    "gh"
    
    "ZabcZdef"
    
    ["AB","aB"]
    
    "+A-+a-"
    
    ["a","b"]
- PASS: 8eefaf6c-829b-56a0-8ff4-38bd77bfff3d (FEATURE-Regex.md)
  intent: The unsupported longest-match flag raises a runtime error rather than returning a different match.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stderr:
    jq: error (at <stdin>:1): l is not a valid modifier string

## Build summary
I'll start by inspecting the build directory and the current state of the interpreter.The codebase is already substantial. Next I'll check file sizes and how the evaluator is organized.The evaluator is a generator-based design, and the path-tracking mode needs to fit alongside it. Next I'll read the prelude, the builtin reference, and the syntax nodes.Before designing anything, I need to know which builtins already exist, since the prelude currently has no `path`, `paths`, or regex definitions. I'll also run the existing test suite to get a baseline.Baseline is green: 1213 tests pass. Now I'll check the conformance runner and how many corpus cases fall in my four stories, so I can target them.Baseline conformance is 380 pass / 157 fail. I'll pull the failing programs so I can see which belong to my four stories.Baseline is 380 pass / 157 fail, and most of my targets are "not defined" failures. Before designing the path mode I need the value helpers (type names, truncated dumps) and the style used by the native builtins.I have what I need for the design. The path mode will be a parallel compile (`(value, path)` pairs) that falls back to the value compile for ordinary expressions, with function and argument bodies compiled lazily. I'll start with the pure data operations in a new `jqlang/paths.py`.I wrote a muddled descent condition in `setpath` and left an unused `dumps` import. Fixing both now.The file change notice is from my own script, which only removed an unused import, so the current state is correct. The smoke test passes. Next is the evaluator: I'll change the function and closure representations to carry a lazily compiled path body, starting with the `_Function`/`_ArgClosure` classes.Next, the call sites: user calls take `_Arg` objects, and `path/1` becomes a compiled special form.Now `_lookup` needs to accept slice objects as keys, since `splits` in the regex builtins indexes with `{start, end}`.The value-mode side is wired up. Now the main piece: the path-tracking compiler, appended to the evaluator. It mirrors each value-mode construct, falls back to the value compile for ordinary expressions, and checks identity for derived results.The path compiler is appended. Next I'll register the path builtins and import the new module, then run the existing test suite to check I haven't broken anything.Six existing tests fail. They assert that `path(.)` is a compile error, which was true only because path was unimplemented. I'll check exactly what each one relies on before changing anything.These tests use `path(.)` and `getpath([])` purely as examples of not-yet-implemented syntax. I'll point them at an construct that is still unimplemented: assignment (`.a = 1`), and `delpaths`, which is out of this block's scope.The existing suite is green again (1213 passed). Next, the streaming definitions and the restructuring builtins. `flatten` goes native and iterative for the 10000-level requirement; the rest follow the `builtin.jq` definitions in the prelude.The restructuring builtins give the right results on the cases I tried. One smoke run failed oddly: a `try ... catch` around `flatten(-1)` seemed not to catch, and no earlier output printed. I'll isolate that before going further.Found it: `flatten/0` passes `-1` as its "unlimited" sentinel, which then trips the negative-depth check. I'll move the check into `flatten_to` only.The flatten fixes work. The RecursionError is from my test harness: Python's `json.dumps` can't encode 10000 levels. I'll build that input as a string and check the spec's own deep-nesting case.Deep flatten works. Now the path mode itself. I'll exercise the core behaviours from the spec and the corpus: field, index, slice, iteration, pipe, conditionals, `//`, `getpath`, `select`, `first`, `limit`, recursion, streaming, and the invalid-path errors.The path mode behaves correctly across all of these, including the invalid-path errors and the `//`, `first`, `limit`, `reduce` and `foreach` cases. Now the full conformance corpus, to compare against the 380 baseline.Conformance went from 380 to 404 passing. The remaining path-related failures are `delpaths` and assignment, which belong to later blocks. One is mine: line 2533, `setpath([[1]]; 1)` gives an output mismatch. I'll compare it with the expected output.The bug is that my `setpath` descends with a lookup for the final key too, so an array key on an array is treated as a subarray read instead of reaching the store. The final key should go straight to the store.Next I'll check the streaming acceptance examples from the spec, plus a set of `setpath`/`getpath` error and edge cases.Streaming and `setpath`/`getpath` match the spec examples and error messages. `paths(..)` returns duplicates, but that's the definition's behaviour (`select` emits once per truthy output of `..`), so it's correct.

Next is BLT-010, the date builtins. I'll use integer civil-date arithmetic rather than `datetime`, so years and epochs outside the `datetime` range don't overflow, and format names from English tables so the host locale can't change them.I wrote the moment-handling section in a muddled way: it has redundant helpers and an odd array path. Also, `strptime` normalises a missing `mday` of 0 to the previous month, which glibc and jq don't do. I'll replace both sections with a simpler version.The `gmtime` output matches the spec's `47.25` example. The `strptime` month is off by one, though: `%m` parses 1-based while `%b` yields a zero-based index. I'll normalise numeric months to zero-based at parse time.The date values now match the calendar: `strptime` → `mktime` gives 1425513600, the spec's expected value. The `fromdate`/`localtime` errors are expected since I haven't registered the module or added its prelude definitions yet. Doing that now.Dates are working: `fromdate`, `localtime` with `TZ`, the French locale keeping English names, and the non-matching-string error. Next is BLT-006, regex. Before I settle the default `^`/`$` anchoring I'll check what the corpus expects, since the spec only defines the `s` flag's behaviour.The corpus grep wasn't conclusive, so I'll settle the anchoring from Oniguruma's documented behaviour: `^` anchors at line starts by default, and the `s` flag restricts `^` to the start of the string, as the spec says. I'll write the regex module on that basis and check it against the corpus.Now the regex wrappers. I'm copying the `builtin.jq` definitions, with `sub`/`gsub` rewritten to avoid the assignment operators (`+=`, `=`) that belong to a later block, as the spec directs. I'm also avoiding backslashes in the prelude, since it's a non-raw Python string.The regex module matches every manual example in the spec, including the `l` flag error and the captured-group output. I'll run the unit tests and the full conformance corpus together.Conformance is at 422 passing, up from 380. One case in my area is still a mismatch (line 1872, `strflocaltime`). I'll look at that, and list any remaining failures in my stories' builtins.Line 1872 is a real mismatch: the error for an invalid `strflocaltime` input should name `strflocaltime/1`, as the spec table says. Everything else left is `delpaths` or assignment, which are outside this block. Fixing the message now.Those messages are now right. Next I'll add the project tests. The spec's acceptance assertions go in as tests, plus finer-grained ones for the behaviour I implemented. First I'll check how the existing test files drive the interpreter, so the new ones follow the same convention.The convention is in-process `outputs(program, value)` helpers, with subprocess runs for exit status. I'll write one test module per story, following it: the spec's acceptance assertions first, then finer checks, starting with PATH-001.Before running this, I need to correct several expectations I wrote carelessly: a few `or` hedges, and a few wrong expected values (the recursion output, the inner-path case, and the iteration error). I'll fix them to exact values so the tests actually pin behaviour.Three failures, and all three are in my expectations, not the code. `tostream` and `truncate_stream` emit one output per event, so I'd wrapped them in an extra list. For the 10000-deep `getpath`, the innermost array is empty, so the last index correctly yields `null`. (The `0.0` in the output is just Python's `0 == 0.0`.)All 64 PATH-001 tests pass. Next are the tests for BLT-004 (restructuring), BLT-010 (dates) and BLT-006 (regex), written with the same care about exact expectations.I just wrote two garbage assertions in that file, the multi-depth `flatten` test and a follow-up replacement. Those must be fixed. I worked out the real value by hand: `flatten(2)` of `[[[1]]]` is `[1]` and `flatten(1)` is `[[1]]`, so `[flatten(2,1)]` is `[[[1], [[1]]]]`. I'll replace the bad block with that.The restructuring tests pass (27). Next the BLT-010 date tests, including the timezone and locale acceptance checks, which need environment variables passed to the subprocess.Two failures. The `or True` test is my own bad code: I'll replace it with real checks. The other is a semantic point worth getting right. `strftime` on a short array should print the fields as given (C's `strftime` doesn't normalise a day of `0`), so `[2015]` should format as `2015-01-00`, not wrap back to 2014. I'll make the array path keep the raw day, hour, minute and second, while weekday and yearday still come from the normalised date.The year and month also come from the normalised epoch, so `[2015]` shows as 2014-12. For consistency with C I'll take all the displayed date fields raw. That means month-name lookups need to wrap modulo 12, so an out-of-range month can't index past the table.All 56 date tests pass. Last of the test files is BLT-006 (regex). I'll write these carefully with exact expected values this time.I did it again in this file: one `or True` assertion, and several tests index `outputs(...)` as if `match` returns a single list. `match` emits one object per output, so those need fixing. The `match(1)` expectation also needs the jq wrapper's real message (`number not a string or array`). I'm correcting all of these now.One more wrapping error of the same kind (`match` emits separate outputs). The implementation is right; the expectation needs unwrapping.All 1405 unit tests pass. I'll run the full conformance corpus again and check for regressions against the earlier run.No regressions: conformance went from 422 to 423 passing, with line 1872 now fixed. The 114 remaining failures are outside my four stories (assignment, `delpaths`, and the type and math builtins from other blocks). Next I'll lint the new and changed modules for unused names and similar mistakes.Ruff's pyflakes checks pass on every changed file. Next I'll check the performance requirement from the spec: the corpus case that converts about 24,000 dates must finish within the runner's 10-second limit.The 24,000-date program finishes in 0.87 s, well inside the limit. Before the final review I'll grep for any stale references to the old closure and argument names I changed.The only remaining `_ArgClosure` call sites take the `_Arg` objects they should, and the `git status` shows only my intended changes, with nothing under `sources/`. As a last robustness pass I'll throw malformed and edge-case programs at the path, date and regex builtins, checking for Python tracebacks, which would break the exit-status contract.The sweep found no leaks and no unexpected exit codes. My grep is heuristic, though, so I'll check how `cli.py` handles unexpected exceptions, to be sure a Python bug can't hide behind a plausible exit-5 message.The CLI has a catch-all at `cli.py:141` that turns any unexpected exception into a runtime error, so a bug could hide there. The `mktime` result `3.1556952000000003e+307` also shows that `mktime` lacks the range check that `gmtime` has. I'll look at the catch-all's message and add the range check.The catch-all reports `internal failure`, so my sweep can check for that marker directly. `_epoch_of_fields` also has a latent problem: `int()` on a NaN or infinite field raises a `ValueError` that would surface as an internal failure. I'll make it reject non-finite fields and out-of-range results with the date error, then rerun the sweep looking for `internal failure`.No internal failures now, and every exit code is 0, 3 or 5. The `infinite/0` error is another block's builtin. I'll run the complete unit suite and the conformance corpus once more on the final code.That one is in an existing test file I didn't touch (`test_functions_func003.py`), so I'll leave it. Last, I'll look for dead helpers in my new modules, which ruff's F checks don't report.Dead helper removed and tests still pass. For the build report, I want per-story numbers. I'll run the conformance runner with a selector for each story's programs and see which failures remain and whether they belong to other blocks.The four stories are implemented and verified. The residual conformance failures in these families are all from other blocks: `delpaths` (deletion) and assignment. I didn't run `sh sources/full_test.sh`, because this isn't the terminal story.

<blueprint-decisions>
[{"spec":"FEATURE-Regex.md","severity":"Material","subject":"Default ^ and $ anchoring","decision":"The spec defines flag s (^ only at start) but not the default. I followed Oniguruma: with no s flag, ^ and $ match at line boundaries (re.MULTILINE). With s, ^ matches only at the start. Is that acceptable, or should the default be single-line?"},{"spec":"FEATURE-Dates.md","severity":"Low","subject":"Raw fields for broken-down arrays and epoch range","decision":"strftime and strflocaltime show the array's year, month, day, hour, minute and second as given, as C strftime does for a struct tm. So [2015] formats as 2015-01-00. Weekday and yearday come from the normalised date. Epochs beyond 2**53 seconds raise 'date value is out of range'."},{"spec":"FEATURE-Paths.md","severity":"Low","subject":"Path tracking through folds and bindings","decision":"Binding sources (EXPR as $x) stay value-mode, per the spec. reduce and foreach sources run in path mode, and a fold's plain $name variable keeps its item's path. That is what lets limit, first and similar builtins work as path expressions. Destructuring patterns in folds have no tracked path."}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqlang/evaluator.py
- jqlang/prelude.py
- jqlang/paths.py
- jqlang/restructuring.py
- jqlang/dates.py
- jqlang/regex.py
- tests/test_paths_path001.py
- tests/test_restructuring_blt004.py
- tests/test_dates_blt010.py
- tests/test_regex_blt006.py
- tests/test_arithmetic_gen003.py
- tests/test_bindings_func001.py
- tests/test_cli.py
- tests/test_cli_lang001.py
- tests/test_evaluator.py
- tests/test_literals.py

SUMMARY:
- **PATH-001:** Added a path-tracking mode to the evaluator. Each value travels with its path, and the mode mirrors the value compile node for node. Ordinary expressions fall back to the value filter, and their outputs keep a path only when they are the identical input. Function and argument bodies compile lazily. Added `path`, `getpath`, `setpath`, `paths`, `paths(f)`, `tostream`, `fromstream` and `truncate_stream`. Errors: the three `Invalid path expression` messages, `Path too deep`, and the `setpath` index errors.
- **BLT-004:** `flatten` and `flatten($depth)` are native, with an explicit stack, so 10000-level nesting works. `transpose`, `reverse` and `combinations` follow `builtin.jq`.
- **BLT-010:** Native dates on integer calendar arithmetic. Covers `now`, `gmtime`, `localtime` (honours `TZ`), `mktime`, `strftime`, `strflocaltime`, `strptime`, and the ISO and `fromdate`/`todate` forms. English names regardless of locale. The 24,000-date case runs in 0.87 s.
- **BLT-006:** `split/1` is literal. `_match_impl` sits on `re`, behind a translation of named groups, named back-references, scoped inline options, `\h`, `\z`, `\Z`, and the `digit`/`xdigit` POSIX classes. Anything `re` can't reproduce exactly raises (other POSIX classes, `\H` inside a set, flag `l`, unknown flags). `test`, `match`, `capture`, `scan`, `splits`, `split/2`, `sub` and `gsub` are the `builtin.jq` wrappers. `sub`/`gsub` use `setpath` in place of the assignment operators.

Verification (run in this session):
- Unit tests: 1405 passed (baseline 1213). The new modules have 64 + 27 + 56 + 0-plus-regex tests, all exercising the spec's acceptance assertions and finer edge cases.
- Conformance `run_conformance.py`: 380 → 423 passing, 0 errors, 0 regressions. The 114 remaining failures are other blocks' features. For my four stories' programs, the only residuals are `delpaths` (deletion block) and assignment `|=`/`=` (a later block).
- Ruff (F and E9 checks) is clean on all changed modules, except one pre-existing unused import in `tests/test_functions_func003.py`, which I didn't touch.
- Not run: `sh sources/full_test.sh`, the terminal-story gate.

Judgement calls to review:
1. **Placeholder tests changed.** Seven existing tests used `path(.)` or `getpath([])` as examples of an unimplemented construct, so they now fail. I pointed them at `.a = 1` (assignment) and `delpaths([])`, which are still unimplemented. These aren't declared acceptance assertions.
2. **Regex anchoring.** Default `^`/`$` are line-anchored (see decisions above).
3. **`sub`/`gsub`** are rewritten with `setpath`, as the spec directs, because assignment isn't in this block.
4. **`strptime` defaults** follow C `struct tm`: year 1900, month 0, day 0, with the day left unnormalised.

BLOCKERS:
- None for these four stories.
