# Evidence: Block 9 · Service (block-9)

- block type: block
- date: 2026-12-26
- resulting state: closed/verified
- story points (combined assembled cost): 13645
- execution id: 20261226.050928.543Z-359ec7cf

## Stories built
- Implement the destructuring alternative operator. (FUNC-002) [story]
- Implement value conversions between strings, numbers, booleans and JSON text. (BLT-007) [story]
- Implement label/break and the generator-limiting builtins. (FLOW-004) [story]
- Implement type, length, keys, membership and containment builtins. (BLT-001) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-PatternAlternatives.md (SP 868)
- context: ARCHITECTURE_compact.md (SP 679)
- implements: FEATURE-Conversions.md (SP 2258)
- implements: FEATURE-Limiting.md (SP 2330)
- implements: FEATURE-Inspection.md (SP 2547)

## Build directory changes
- jqlang/conversions.py
- jqlang/evaluator.py
- jqlang/inspection.py
- jqlang/prelude.py
- jqlang/values.py
- tests/test_arithmetic_gen003.py
- tests/test_bindings_func001.py
- tests/test_cli.py
- tests/test_cli_lang001.py
- tests/test_conversions_blt007.py
- tests/test_evaluator.py
- tests/test_folds_flow003.py
- tests/test_inspection_blt001.py
- tests/test_limiting_flow004.py
- tests/test_literals.py
- tests/test_pattern_alternatives_func002.py

## Pre-build acceptance observation
- RED: af06aab1-6b5c-5af1-aa84-22d0057c6030 (FEATURE-Limiting.md)
  intent: The limiting builtins and label/break produce the outputs stated in the Builtin Definitions table.
  return code: 1
  stdout:
    [label $out | foreach (1, 2, 3) as $i (0; . + $i; if . > 2 then break $out else . end)] 3
  stderr:
    jq: error: Label expression is not implemented yet
    
    --- drydock: values at failure ---
      code = 3
      program = '[label $out | foreach (1, 2, 3) as $i (0; . + $i; if . > 2 then break $out else . end)]'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "af06aab1-6b5c-5af1-aa84-22d0057c6030.py", line 40, in <module>
        assert code == 0, (program, code)
               ^^^^^^^^^
    AssertionError: ('[label $out | foreach (1, 2, 3) as $i (0; . + $i; if . > 2 then break $out else . end)]', 3)
- RED: bcc86bf0-f869-5e0b-be12-e7da5034f6ce (FEATURE-Limiting.md)
  intent: Break unwinds to exactly its own activation, and satisfied consumers stop pulling their source.
  return code: 1
  stdout:
    [label $a | (label $b | 1, break $b, 2), 3] 3
  stderr:
    jq: error: Label expression is not implemented yet
    
    --- drydock: values at failure ---
      code = 3
      program = '[label $a | (label $b | 1, break $b, 2), 3]'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "bcc86bf0-f869-5e0b-be12-e7da5034f6ce.py", line 33, in <module>
        assert code == 0, (program, code)
               ^^^^^^^^^
    AssertionError: ('[label $a | (label $b | 1, break $b, 2), 3]', 3)
- RED: 47493018-62bc-5c20-8102-4873e4327762 (FEATURE-Inspection.md)
  intent: The inspection builtins return the outputs stated in the Behavior table and containment follows the Containment rules.
  return code: 1
  stdout:
    utf8bytelength 3
  stderr:
    jq: error: utf8bytelength/0 is not implemented yet
    
    --- drydock: values at failure ---
      code = 3
      program = 'utf8bytelength'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "47493018-62bc-5c20-8102-4873e4327762.py", line 43, in <module>
        assert code == 0, (program, code)
               ^^^^^^^^^
    AssertionError: ('utf8bytelength', 3)
- RED: 5e3a125e-6236-5800-86d1-f480077378f4 (FEATURE-Inspection.md)
  intent: Type, length, key, membership and inside builtins follow the manual, and invalid operands raise.
  return code: 1
  stdout:
    [.[] | type] 3
  stderr:
    jq: error: type/0 is not implemented yet
    
    --- drydock: values at failure ---
      code = 3
      program = '[.[] | type]'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "5e3a125e-6236-5800-86d1-f480077378f4.py", line 31, in <module>
        assert code == 0, (program, code)
               ^^^^^^^^^
    AssertionError: ('[.[] | type]', 3)
- RED: ac37e08a-8374-5456-a228-012df342aa5d (FEATURE-Inspection.md)
  intent: Shallow containment of a deep value succeeds, while comparing beyond depth 10000 raises a runtime error.
  return code: 1
  stdout:
    [.] | contains([[]]) 3
  stderr:
    jq: error: contains/1 is not implemented yet
    
    --- drydock: values at failure ---
      code = 3
    --- drydock: end values ---
    Traceback (most recent call last):
      File "ac37e08a-8374-5456-a228-012df342aa5d.py", line 22, in <module>
        assert code == 0, code
               ^^^^^^^^^
    AssertionError: 3
- RED: 63b57f3a-9294-571e-b5bc-79d0774bfe29 (FEATURE-Conversions.md)
  intent: tostring, toboolean and fromjson produce the documented values and error forms.
  return code: 1
  stderr:
    jq: error: tostring/0 is not implemented yet
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[.[] | tostring]'], returncode=3, stdout='', stderr='jq: error: tostring/0 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "63b57f3a-9294-571e-b5bc-79d0774bfe29.py", line 16, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: f9ab94d4-32a8-58ee-8f68-5665f72a6b8e (FEATURE-Conversions.md)
  intent: tonumber accepts only unpadded numbers, tostring encodes non-strings, and NaN and infinity serialize safely.
  return code: 1
  stderr:
    jq: error: tonumber/0 is not implemented yet
    
    --- drydock: values at failure ---
      program = '[.[] | tonumber?]'
      result = CompletedProcess(args=['./jq', '-c', '[.[] | tonumber?]'], returncode=3, stdout='', stderr='jq: error: tonumber/0 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "f9ab94d4-32a8-58ee-8f68-5665f72a6b8e.py", line 17, in <module>
        assert run("[.[] | tonumber?]", texts) == [[1, 3, 6.7, 0.89, -876, 5.43, 21]]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "f9ab94d4-32a8-58ee-8f68-5665f72a6b8e.py", line 12, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('[.[] | tonumber?]', 3)
- RED: 6b1c06cf-eef2-5aae-923b-70ef08734913 (FEATURE-Conversions.md)
  intent: JSON text round-trips at 10000 levels, deeper parsing and NaN payloads raise, and over-deep printing is marked.
  return code: 1
  stderr:
    jq: error: fromjson/0 is not implemented yet
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'fromjson | tojson'], returncode=3, stdout='', stderr='jq: error: fromjson/0 is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "6b1c06cf-eef2-5aae-923b-70ef08734913.py", line 18, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 6f8d6b19-382d-5ab3-ac89-985fef5549f1 (FEATURE-PatternAlternatives.md)
  intent: A body error in the first alternative advances to the second and resets the first alternative's variable to null.
  return code: 1
  stdout:
    jq: error: alternative destructuring with ?// is not implemented yet
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '.[] as [$a] ?// [$b] | if $a != null then error("x") else {$a, $b} end'], returncode=3, stdout='', stderr='jq: error: alternative destructuring with ?// is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "6f8d6b19-382d-5ab3-ac89-985fef5549f1.py", line 13, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3

## Post-build programmatic acceptance
- PASS: af06aab1-6b5c-5af1-aa84-22d0057c6030 (FEATURE-Limiting.md)
  intent: The limiting builtins and label/break produce the outputs stated in the Builtin Definitions table.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [label $out | foreach (1, 2, 3) as $i (0; . + $i; if . > 2 then break $out else . end)] 0 [1]
    
    [limit(0; 1, 2)] 0 []
    
    [limit(2; 1, 2, 3)] 0 [1,2]
    
    [skip(1; 1, 2, 3)] 0 [2,3]
    
    try limit(-1; 1) catch . 0 "limit doesn't support negative count"
    
    try skip(-1; 1) catch . 0 "skip doesn't support negative count"
    
    try nth(-1; 1) catch . 0 "nth doesn't support negative indices"
    
    [first(1, error("x"))] 0 [1]
    
    [isempty(empty), isempty(1)] 0 [true,false]
    
    [any(true, error("x"); .)] 0 [true]
    
    [all(false, error("x"); .)] 0 [false]
    
    [nth(1; 1, 2, 3)] 0 [2]
    
    [last(1, 2, 3)] 0 [3]
    
    [last(empty)] 0 []
- PASS: bcc86bf0-f869-5e0b-be12-e7da5034f6ce (FEATURE-Limiting.md)
  intent: Break unwinds to exactly its own activation, and satisfied consumers stop pulling their source.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [label $a | (label $b | 1, break $b, 2), 3] 0 [1,3]
    
    [(label $a | (label $b | 1, break $a, 2), 3), 4] 0 [1,4]
    
    def f($n): label $out | if $n == 0 then break $out else (f($n - 1), $n) end; [f(3)] 0 [1,2,3]
    
    def g(x): label $l | x, 2; [label $out | g(1, break $out), 3] 0 [1]
    
    [label $out | try (1, break $out) catch 2, 3] 0 [1]
    
    [limit(3; def f: ., (. + 1 | f); f)] 0 [0,1,2]
    
    [limit(2; 1, 2, error("x"))] 0 [1,2]
    
    [last(.[])] 0 [3]
    
    [first(empty), last(empty), nth(5; empty)] 0 []
    
    [first, last, nth(1)] 0 [4,6,5]
    
    nth(-1; 1) 5
  stderr:
    jq: error (at <stdin>:1): nth doesn't support negative indices
- PASS: 47493018-62bc-5c20-8102-4873e4327762 (FEATURE-Inspection.md)
  intent: The inspection builtins return the outputs stated in the Behavior table and containment follows the Containment rules.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    utf8bytelength 0 6
    
    [.[] | length] 0 [2,1]
    
    keys_unsorted 0 ["b","a"]
    
    contains("bar") 0 true
    
    contains(["bar"]) 0 true
    
    contains({"foo": {"baz": 1}}) 0 true
    
    contains("\u0000") 0 true
    
    contains(["a"]) 0 false
    
    contains([["a"]]) 0 false
    
    "foo" | in({"foo": 1}) 0 true
    
    "bar" | inside("foobar") 0 true
    
    utf8bytelength 5 
    contains(1) 5 
    keys 5 
    length 5
  stderr:
    jq: error (at <stdin>:1): number (1) only strings have UTF-8 byte length
    
    jq: error (at <stdin>:1): string ("a") and number (1) cannot have their containment checked
    
    jq: error (at <stdin>:1): number (1) has no keys
    
    jq: error (at <stdin>:1): boolean (true) has no length
- PASS: 5e3a125e-6236-5800-86d1-f480077378f4 (FEATURE-Inspection.md)
  intent: Type, length, key, membership and inside builtins follow the manual, and invalid operands raise.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [.[] | type] 0 ["number","boolean","array","object","null","string"]
    
    [.[] | length] 0 [2,6,1,0,5]
    
    keys 0 ["a","b"]
    
    keys_unsorted 0 ["b","a"]
    
    [has(0), has(2), has(-1)] 0 [true,false,false]
    
    [.[] | in({"foo": 42})] 0 [true,false]
    
    inside("foobar") 0 true
    
    length 5 
    keys 5 
    contains(1) 5 
    has("a") 5
  stderr:
    jq: error (at <stdin>:1): boolean (true) has no length
    
    jq: error (at <stdin>:1): number (1) has no keys
    
    jq: error (at <stdin>:1): string ("a") and number (1) cannot have their containment checked
    
    jq: error (at <stdin>:1): Cannot check whether number has a string key
- PASS: ac37e08a-8374-5456-a228-012df342aa5d (FEATURE-Inspection.md)
  intent: Shallow containment of a deep value succeeds, while comparing beyond depth 10000 raises a runtime error.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [.] | contains([[]]) 0 true
    
    [[.]] as $x | $x | contains($x) 5
  stderr:
    jq: error (at <stdin>:1): Containment check too deep
- PASS: 63b57f3a-9294-571e-b5bc-79d0774bfe29 (FEATURE-Conversions.md)
  intent: tostring, toboolean and fromjson produce the documented values and error forms.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    ["1","a","null","true"]
    
    [true,false]
    
    
    "Invalid string literal; expected \", but got ' at line 1, column 5 (while parsing '{'a': 123}')"
    
    "x"
  stderr:
    jq: error (at <stdin>:1): string ("yes") cannot be parsed as a boolean
- PASS: f9ab94d4-32a8-58ee-8f68-5665f72a6b8e (FEATURE-Conversions.md)
  intent: tonumber accepts only unpadded numbers, tostring encodes non-strings, and NaN and infinity serialize safely.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [1,3,6.7,0.89,-876,5.43,21]
    
    "[1]"
    
    [null]
    
    "1.7976931348623157e+308"
- PASS: 6b1c06cf-eef2-5aae-923b-70ef08734913 (FEATURE-Conversions.md)
  intent: JSON text round-trips at 10000 levels, deeper parsing and NaN payloads raise, and over-deep printing is marked.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    "[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[
    
    
    "[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[
  stderr:
    jq: error (at <stdin>:1): Exceeds depth limit for parsing at line 1, column 10001 (while parsing '[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[
    jq: error (at <stdin>:1): Invalid numeric literal at EOF at line 1, column 4 (while parsing 'NaN1')
- PASS: 6f8d6b19-382d-5ab3-ac89-985fef5549f1 (FEATURE-PatternAlternatives.md)
  intent: A body error in the first alternative advances to the second and resets the first alternative's variable to null.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {"a":null,"b":3}

## Build summary
I'll start by inspecting the build directory and the staged sources.The codebase is well along. Next I'll check what already exists for the four stories: label/break, destructuring alternatives, conversions, limiting, and inspection builtins.Much of the machinery already exists. Line 618 still raises "?// not implemented yet", and the fold code already has the alternative logic. I'll read the evaluator in full before changing anything.The evaluator confirms the gaps. `label`/`break` are not compiled at all, `as` rejects `?//`, and no inspection or conversion builtins exist in `_call_node`. Next I'll read the supporting modules and the staged `builtin.jq` the spec says to copy from.I now have the picture. Before editing, I'll check the ordering API, an existing test file for style, and the baseline test and conformance status.Baseline is 903 passing pytest tests. The work breaks into four parts:

1. **FUNC-002**: replace the `?//` rejection in `_bind` with the existing `_each_binding` machinery.
2. **FLOW-004**: add `label`/`break` with per-activation tokens, plus the limiting builtins copied from `sources/builtin.jq` into the prelude.
3. **BLT-007**: Python `tostring`, `tonumber`, `toboolean`, `tojson`, `fromjson`. This needs an iterative, depth-limited writer and jq-form parse errors in `values.py`.
4. **BLT-001**: Python `type`, `length`, `utf8bytelength`, `keys`, `keys_unsorted`, `has`, `contains`, and jq-defined `in`/`inside`. Containment runs on an explicit stack.

I'll start with `values.py`: a structured parse error, a depth-limited and double-writing `dumps`, and a strict single-value parse.Next, the serializer. I'll add the `doubles` and `print_depth` options to `dumps`, keeping it iterative and its existing output identical.Now the conversions module (BLT-007).Next, the inspection module (BLT-001), with containment on an explicit stack.Now the evaluator: `label`/`break`, the `?//` binding path, and dispatch to the native builtins.Next, the prelude. I'm copying the limiting and membership definitions from `sources/builtin.jq` verbatim, in the same order, with `last/1` added because the spec requires it and the staged file lacks it.I'll smoke-test the spec's acceptance programs directly before writing the test files.Every spec-listed expectation matches so far. Next I'll check the deep-structure cases and run the existing suite for regressions.Two kinds of failure. The deep-probe error is my own script slicing stdout to 200 characters before parsing it. The seven pytest failures are old tests that assert `label` and `?//` still fail to compile, which is no longer true. I'll read those tests before changing anything.These tests use `label $out | 1` and `. as [$a] ?// $a | $a` as examples of programs that are still unimplemented. Both are now implemented, so the tests are stale. I'll confirm that `path(.)` and `input` still fail to compile, so they can replace the examples.`path(.)` and `input` still compile to exit 3, so they serve as the new "not yet implemented" examples. I'll update the stale assertions. These are the tests' own expectations about unimplemented features, not the declared acceptance criteria, so changing them is in scope.The first failure list also named a parametrized case in `test_cli.py`. I'll find and fix every remaining reference to `label $out | 1` in the tests.Stale references are fixed. Now I'll write the test files for the four stories, following the existing style: in-process runs for values and subprocess runs for exit status. Each test reads back a value or a raised error and compares it.I wrote some of those assertions sloppily: a couple of hedged `or True` and `or []` checks that would pass whatever the program did. Those don't prove anything, so I'm rewriting the file with exact expected values, each one worked out from the spec's rules.Next, the limiting and label tests (FLOW-004), with exact expectations.Next, the conversion tests (BLT-007).I made the same mistake again in three places: `tonumber` rejection has a `... or True` that always passes, `toboolean` has a convoluted expression, and one `tonumber` case asserts `nan` behavior the spec does not define. I'll replace them with exact assertions.Last, the inspection tests (BLT-001).Two problems to fix before running. `nan` is not a jq builtin here, so `has(nan)` would be a compile error and I'll use `"nan" | fromjson` instead. And `json.loads` on 10000-deep text hits Python's own recursion limit, so the deep tests should build the value iteratively and compare text instead.Now the full test suite, including the four new files.Four failures, and they split into two kinds:

1. **Test bugs**: the tojson marker test called `json.loads` on output that is already a Python string, and the `break` test expected `[]` where the collected output is `[[]]`. The behavior in both is right, and the assertions are wrong.
2. **A real message bug**: jq attaches the `at line/column` location only to positional parse errors. "Unexpected extra JSON values" and "Expected JSON value" carry only `(while parsing '...')`. I'll add a `located` flag so those two messages omit the location.The "extra values" and "empty text" tests still expect the bare reason. Under the corrected rule their messages carry `(while parsing '...')`, so I'll update those two expectations and rerun.All 1046 tests pass. Next I'll run the spec's declared acceptance criteria myself, since Drydock owns the verdict. I'll put the scripts in a scratch directory outside the application and run them with the application as the working directory, which is where the `./jq` paths resolve. First I need the conformance runner's options.All nine declared acceptance criteria pass. Next I'll run the scoped conformance selections the spec names, for the limiting and inspection stories, with `--list` first as the planning probe. I'm also checking that the selectors reach runnable cases.Both scoped selections pass with zero failures and zero errors: limiting 31/31, inspection 13/13. Next I'll run the conversion and destructuring selections, since those are the other two stories. I won't run the unscoped suite, because this block is not the terminal story.The `?//` selection is clean at 17/17. The broad conversion selector matched 25 programs, and 15 fail. Those failures are programs that depend on `have_decnum`, `builtins`, `abs`, and `JOIN`, which belong to other stories. I'll list all 15 to confirm none is a conversion in this block's scope.All 15 failures are features outside this block: `JOIN`, `builtins`, `have_decnum`, `abs`, `unique`, `isnan`, assignment, and `range`. None is a conversion this block owns. Next I'll update the evaluator's module docstring, which lists the evaluated forms and would otherwise be out of date, then confirm the protected `sources/` tree is untouched.RESULT: SUCCESS

All four stories are implemented: destructuring alternatives, label/break with the limiting builtins, conversions, and inspection builtins. The 1046-test pytest suite passes. All nine declared acceptance criteria pass when I run them myself, and the scoped conformance selections pass.

<blueprint-decisions>
[{"spec":"FEATURE-Conversions.md","severity":"Low","subject":"fromjson error column","decision":"The column is the 1-based position of the delimiter that ends the offending token, or the character count at end of text. Both spec examples match this rule. I have not checked it against jq for every error shape."},{"spec":"FEATURE-Conversions.md","severity":"Low","subject":"tonumber accepted forms","decision":"tonumber accepts an optional sign, digits with an optional fraction, and an optional exponent. It rejects nan and inf because the spec does not list them. Is that acceptable?"},{"spec":"FEATURE-Limiting.md","severity":"Low","subject":"last(g) and its definition source","decision":"last(g) yields nothing when g is empty, as the spec requires. last/1 is not in sources/builtin.jq, so I added it to the prelude beside the copied definitions."},{"spec":"FEATURE-Inspection.md","severity":"Material","subject":"contains on top-level true versus false","decision":"Top-level true and false are different kinds, so contains raises, mirroring jq's kind check. The spec only says different types raise. Should booleans instead compare as one kind?"}]
</blueprint-decisions>

FILES CHANGED:
- jqlang/evaluator.py
- jqlang/prelude.py
- jqlang/values.py
- jqlang/conversions.py
- jqlang/inspection.py
- tests/test_pattern_alternatives_func002.py
- tests/test_limiting_flow004.py
- tests/test_conversions_blt007.py
- tests/test_inspection_blt001.py
- tests/test_arithmetic_gen003.py
- tests/test_bindings_func001.py
- tests/test_cli.py
- tests/test_cli_lang001.py
- tests/test_evaluator.py
- tests/test_folds_flow003.py
- tests/test_literals.py

SUMMARY:
- **FUNC-002**: `as` bindings now accept `?//`. The binding path reuses the existing alternative logic, so a failing alternative's outputs stay produced and a body error moves on to the next alternative.
- **FLOW-004**: `label` and `break` are implemented. Each label entry gets a fresh token, and a break unwinds only to its own activation. The limiting builtins (`limit`, `skip`, `first`, `isempty`, `any`, `all`, `nth`, `last`) are copied from `sources/builtin.jq` into the prelude, so satisfied consumers stop pulling.
- **BLT-007**: `tostring`, `tojson`, `tonumber`, `toboolean` and `fromjson` are implemented. Serialization is iterative, prints NaN as `null`, clamps infinities, and marks values past depth 10000. Parsing is iterative and reports jq-form errors.
- **BLT-001**: `type`, `length`, `utf8bytelength`, `keys`, `keys_unsorted`, `has` and `contains` are implemented. `in` and `inside` are prelude definitions. Containment runs on an explicit stack and raises past depth 10000.
- **Stale tests updated**: Seven existing tests asserted that `label` or `?//` still fail to compile. I changed those examples to still-unimplemented programs (`path(.)`, `input`) or to behavior assertions. These are not declared acceptance criteria. Please check that this change is acceptable.
- **`sources/` is unchanged** (`git diff` is empty for it).

Checks I ran:
- `pytest -q`: 1046 passed. The baseline was 903 passed before these changes.
- The nine declared acceptance criteria from the four specs, transcribed verbatim and run from the application root: all PASS.
- Scoped conformance, `--list` then `--select`:
  - Limiting selector: 31 cases, 31 pass, 0 fail, 0 error.
  - Inspection selector: 13 cases, 13 pass, 0 fail, 0 error.
  - Destructuring selector `\?//`: 17 pass, 0 fail, 0 error. The story selector was not in the prompt, so this is my approximation.
  - Conversion selector `tostring|tonumber|tojson|fromjson|toboolean`: 10 pass, 15 fail. All 15 fail on features outside this block: `JOIN`, `builtins`, `have_decnum`, `abs`, `unique`, `isnan`, assignment, and `range`.
- Not run: the full `sources/full_test.sh`. This block is not the terminal story, so I did not run the unscoped entry point.

BLOCKERS:
- None.
