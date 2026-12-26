# Evidence: Block 16 · Service (block-16)

- block type: block
- date: 2026-12-26
- resulting state: closed/verified
- story points (combined assembled cost): 6883
- execution id: 20261226.061631.437Z-f96fed69

## Stories built
- Implement the SQL-style operators, walk and builtins. (BLT-011) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-QueryHelpers.md (SP 1830)
- context: ARCHITECTURE_compact.md (SP 679)

## Build directory changes
- jqlang/evaluator.py
- jqlang/prelude.py
- tests/test_query_helpers_blt011.py

## Pre-build acceptance observation
- RED: 8f26dc5a-93e2-5b9c-af9d-61c882528942 (FEATURE-QueryHelpers.md)
  intent: JOIN with a stream, JOIN with an index expression and IN over one and two arguments return the declared results.
  return code: 1
  stderr:
    jq: error: JOIN/3 is not defined
    
    --- drydock: values at failure ---
      program = 'JOIN({"1": "one", "3": "three"}; .[]; tostring)'
      result = CompletedProcess(args=['./jq', '-c', 'JOIN({"1": "one", "3": "three"}; .[]; tostring)'], returncode=3, stdout='', stderr='jq: error: JOIN/3 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "8f26dc5a-93e2-5b9c-af9d-61c882528942.py", line 16, in <module>
        assert run('JOIN({"1": "one", "3": "three"}; .[]; tostring)', [1, 2, 3]) == [[1, "one"], [2, None], [3, "three"]]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "8f26dc5a-93e2-5b9c-af9d-61c882528942.py", line 12, in run
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('JOIN({"1": "one", "3": "three"}; .[]; tostring)', 3)
- RED: b3b8d4d7-d1d9-5c30-8262-d441bc60b80f (FEATURE-QueryHelpers.md)
  intent: walk sorts inner arrays before outer ones, and INDEX keys rows by the string form of the index expression.
  return code: 1
  stderr:
    jq: error: walk/1 is not defined
    
    --- drydock: values at failure ---
      walked = CompletedProcess(args=['./jq', '-c', 'walk(if type == "array" then sort else . end)'], returncode=3, stdout='', stderr='jq: error: walk/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "b3b8d4d7-d1d9-5c30-8262-d441bc60b80f.py", line 12, in <module>
        assert walked.returncode == 0, walked.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 01932fbd-76f7-5b50-85ce-314a66c64c11 (FEATURE-QueryHelpers.md)
  intent: builtins lists unique public name/arity entries across the library, and every listed entry compiles.
  return code: 1
  stderr:
    jq: error: builtins/0 is not defined
    
    --- drydock: values at failure ---
      listing = CompletedProcess(args=['./jq', '-c', 'builtins'], returncode=3, stdout='', stderr='jq: error: builtins/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "01932fbd-76f7-5b50-85ce-314a66c64c11.py", line 7, in <module>
        assert listing.returncode == 0, listing.returncode
               ^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3

## Post-build programmatic acceptance
- PASS: 8f26dc5a-93e2-5b9c-af9d-61c882528942 (FEATURE-QueryHelpers.md)
  intent: JOIN with a stream, JOIN with an index expression and IN over one and two arguments return the declared results.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [1,"one"]
    [2,null]
    [3,"three"]
    
    true
    
    false
    
    true
    
    false
- PASS: b3b8d4d7-d1d9-5c30-8262-d441bc60b80f (FEATURE-QueryHelpers.md)
  intent: walk sorts inner arrays before outer ones, and INDEX keys rows by the string form of the index expression.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [[1,4,7],[2,5,8],[3,6,9]]
    
    {"1":{"id":1,"v":"a"},"2":{"id":2,"v":"b"}}
- PASS: 01932fbd-76f7-5b50-85ce-314a66c64c11 (FEATURE-QueryHelpers.md)
  intent: builtins lists unique public name/arity entries across the library, and every listed entry compiles.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    221 builtins

## Build summary
Baseline: 1753 pytest tests pass; conformance is 522 pass / 15 fail, and the failures are exactly the missing `INDEX`, `JOIN`, `IN`, and `builtins` cases in this block. I'll add the jq definitions to the prelude and a native `builtins/0` derived from the registry.Now the evaluator: `builtins/0` in `_call_node`, plus a helper that derives the list from the registry and the prelude.The path in that edit was mistyped; retrying with the correct one.Now a quick check of the declared acceptance behaviour and the conformance slice before writing the tests.Conformance is now 537 pass, 0 fail, 0 errored (the 13 skips are the module-loader exclusions). Next I'll look at an existing test file for the project's style before writing the tests for this block.I wrote that test file too quickly. Several assertions use `or True` fallbacks or wrong output shapes, and they would pass without checking anything. I'm rewriting the file with exact expected values, each worked out from the jq definitions.The one failure is my expected value, not the implementation. `map(w)` walks each original element once, so `[2]` becomes `["c",2]` and the outer result is `["c",1,["c",2]]`. I'll correct the expectation.Now the full verification: the complete pytest suite, the two declared-AC slices (`^\.$` is not mine, so I check the BLT-011 programs), and the conformance run.RESULT: SUCCESS

FILES CHANGED:
- jqlang/prelude.py
- jqlang/evaluator.py
- tests/test_query_helpers_blt011.py

SUMMARY:
- **Prelude (`jqlang/prelude.py`):** added `walk/1`, `INDEX/1,2`, `JOIN/2,3,4` and `IN/1,2` at the end of `PRELUDE`, copied from `sources/builtin.jq`. They follow `map_values`, `map` and `any`, which they depend on.
- **`builtins/0` (`jqlang/evaluator.py`):** `_call_node` dispatches `builtins/0` to a new `_builtins` function. `_builtin_names()` (cached) builds the list from `_NATIVE_BUILTINS`, `_FILTER_BUILTINS`, the compiler's special cases (`builtins/0`, `empty/0`, `error/0`, `error/1`, `not/0`, `path/1`, `select/1`) and the prelude `Def` chain. It drops names starting with `_` or `@`, dedupes, and returns them sorted. A user definition of the same name and arity still shadows it, because the scope check runs first.
- **Tests (`tests/test_query_helpers_blt011.py`):** 105 tests covering each operator form, empty and single inputs, multi-output multiplicity, idempotence, shadowing, the `builtins` listing invariants, compile-resolution of every listed entry, and executable exit codes.
- **Checks run:**
  - `pytest -q` (full suite, via the project venv): 2039 passed, 0 failed. Baseline before this step was 1753.
  - `JQ=$PWD/jq python3 sources/run_conformance.py`: 537 passed, 0 failed, 0 errored, 13 skipped (the module-loader exclusions). Baseline was 522 passed, 15 failed. The 15 failures are all now passing.
  - Selector `INDEX|JOIN|IN\(|walk|builtins`: 15 passed, 0 failed.
  - The declared AC programs (JOIN, IN, walk, INDEX, builtins listing) were run as direct executable calls and produce the expected values.
- `sources/` is unmodified. Nothing was committed.

Choices I made (for you to redirect if needed):
- `builtins` output is sorted, since the spec does not fix an order.
- The compiler-special-cased builtins are listed explicitly in `_SPECIAL_BUILTINS`, because they are not in any registry.

Pre-existing issue I did not change: `jqlang/prelude.py` lines 1–54 hold a stale copy of prelude definitions inside the module docstring. It is harmless at runtime because it is never executed, but it is misleading and could be removed in a cleanup step.

BLOCKERS:
- None.
