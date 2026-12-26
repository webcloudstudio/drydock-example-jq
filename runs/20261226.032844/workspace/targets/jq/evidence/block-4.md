# Evidence: Block 4 · Service (block-4)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 8243
- execution id: 20261226.042955.703Z-e2a23340

## Stories built
- Construct arrays and objects, including cartesian products and recursive descent. (GEN-002) [story]
- Parse module grammar and reject invalid or unsupported module directives without touching the filesystem. (LANG-004) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Construction.md (SP 1664)
- context: ARCHITECTURE_compact.md (SP 679)
- implements: FEATURE-ModuleGrammar.md (SP 1297)

## Build directory changes
- jqlang/evaluator.py
- tests/test_cli.py
- tests/test_construction_gen002.py
- tests/test_evaluator.py
- tests/test_literals.py

## Pre-build acceptance observation
- GREEN (prepassed): 5da029d0-2f45-5dfa-bdc4-5a118c6482bd (FEATURE-ModuleGrammar.md)
  intent: A constant object module declaration is accepted and the program after it runs.
  return code: 0
  stdout:
    {"a":1}
- GREEN (prepassed): 495bb421-2565-527e-a3ce-dcbddae56518 (FEATURE-ModuleGrammar.md)
  intent: Well-formed import and include directives exit 3 even when a matching module file is in the working directory.
  return code: 0
  stdout:
    import "a" as a; . 3  jq: error: module imports are not supported yet
    
    import "a" as $a; . 3  jq: error: module imports are not supported yet
    
    include "a"; . 3  jq: error: module imports are not supported yet
    
    include "a" {"search": "./"}; . 3  jq: error: module imports are not supported yet
    
    module {}; module {}; . 3  jq: error: syntax error at offset 11: expected a term, found 'module'
- RED: c3e3c73c-3d61-591f-af9b-638d08a83660 (FEATURE-Construction.md)
  intent: The interpreter evaluates the construction programs of this story that need only literals, access and construction.
  return code: 1
  stdout:
    [1,2,3] 3  jq: error: Array expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '[1,2,3]'
      result = CompletedProcess(args=['./jq', '-c', '[1,2,3]'], returncode=3, stdout='', stderr='jq: error: Array expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "c3e3c73c-3d61-591f-af9b-638d08a83660.py", line 17, in <module>
        assert result.returncode == 0, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: [1,2,3]
- RED: 23a05f79-ce16-5a87-b375-cc5c81867676 (FEATURE-Construction.md)
  intent: Multi-output keys and values form products in jq order, and recursive descent is pre-order.
  return code: 1
  stdout:
    {a: .x[], b: .y[]} 3  jq: error: Object expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '{a: .x[], b: .y[]}'
      result = CompletedProcess(args=['./jq', '-c', '{a: .x[], b: .y[]}'], returncode=3, stdout='', stderr='jq: error: Object expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "23a05f79-ce16-5a87-b375-cc5c81867676.py", line 25, in <module>
        assert result.returncode == 0, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {a: .x[], b: .y[]}
- RED: 4bd18c59-5e92-5ad6-a212-f33bd2372762 (FEATURE-Construction.md)
  intent: A computed key that is not a string raises at run time.
  return code: 1
  stdout:
    3  jq: error: Object expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '{(.n): 1}'], returncode=3, stdout='', stderr='jq: error: Object expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "4bd18c59-5e92-5ad6-a212-f33bd2372762.py", line 8, in <module>
        assert result.returncode == 5
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError

## Post-build programmatic acceptance
- PASS: 5da029d0-2f45-5dfa-bdc4-5a118c6482bd (FEATURE-ModuleGrammar.md)
  intent: A constant object module declaration is accepted and the program after it runs.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {"a":1}
- PASS: 495bb421-2565-527e-a3ce-dcbddae56518 (FEATURE-ModuleGrammar.md)
  intent: Well-formed import and include directives exit 3 even when a matching module file is in the working directory.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    import "a" as a; . 3  jq: error: module imports are not supported yet
    
    import "a" as $a; . 3  jq: error: module imports are not supported yet
    
    include "a"; . 3  jq: error: module imports are not supported yet
    
    include "a" {"search": "./"}; . 3  jq: error: module imports are not supported yet
    
    module {}; module {}; . 3  jq: error: syntax error at offset 11: expected a term, found 'module'
- PASS: c3e3c73c-3d61-591f-af9b-638d08a83660 (FEATURE-Construction.md)
  intent: The interpreter evaluates the construction programs of this story that need only literals, access and construction.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [1,2,3] 0 [1,2,3]
     
    [] 0 []
     
    [{}] 0 [{}]
     
    {a: 1} 0 {"a":1}
     
    {a, b} 0 {"a":1,"b":2}
     
    [..] 0 [[1],1]
     
    [.[]] 0 [1,2]
     
    {x: (1,2)}, {x: 3} | .x 0 1
    2
    3
- PASS: 23a05f79-ce16-5a87-b375-cc5c81867676 (FEATURE-Construction.md)
  intent: Multi-output keys and values form products in jq order, and recursive descent is pre-order.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {a: .x[], b: .y[]} 0 {"a":1,"b":3}
    {"a":1,"b":4}
    {"a":2,"b":3}
    {"a":2,"b":4}
     
    {(.k[]): .v[]} 0 {"p":1}
    {"p":2}
    {"q":1}
    {"q":2}
     
    {a: .x[]} 0  
    {"a"} 0 {"a":5}
     
    .. 0 {"a":[1,{"b":2}]}
    [1,{"b":2}]
    1
    {"b":2}
    2
- PASS: 4bd18c59-5e92-5ad6-a212-f33bd2372762 (FEATURE-Construction.md)
  intent: A computed key that is not a string raises at run time.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    5  jq: error (at <stdin>:1): Cannot use number (5) as object key

## Build summary
I'll start by checking the build directory's current state and the staged sources.Earlier blocks already left a `jqlang` package, a `jq` launcher, and tests. I'll read those before changing anything.The evaluator output was truncated. I'll look at how it currently handles the construction and module nodes, then run the existing tests for a baseline.The module-grammar basics already work, and 469 existing tests pass. Construction, `[]`-style arrays, and `..` are still unimplemented. Next I'll read the compile dispatch and check the module-grammar edge cases.The construction dispatch is missing and `..` isn't handled. Before writing the code, I need to see how the parser shapes object keys and `..`.I have what I need. The parser already produces `Array`, `Object` (with keys normalized for `{a}` and `{"a"}`), and `Recurse` nodes. The plan is to add three compile cases to `evaluator.py`: arrays collect the body, objects form the key/value product in jq order with a run-time key-type check, and `..` walks the tree pre-order with an explicit stack.Both edits applied. I'll update the module docstring's list of evaluated forms, then run the acceptance programs from the spec against the real `./jq`.The construction and recursion behavior matches the acceptance cases, and the module directives behave as specified. The one error at the end is my own probe input: `.[]` on a number is correctly an error. Seven existing tests now fail, so I'll check whether they pin the old "not implemented" behavior.These seven tests use `[1]`, `{a: 1}`, `..`, and `[.]` as examples of forms that must be rejected. That was true before this story, and it is no longer true. I'll update the examples to forms that are still unimplemented, keeping the rejection assertion intact.The stale examples are straightforward to swap. I'll replace each with a still-unimplemented form (`1 + 2`) so the rejection assertion still means what it says.Next I'll add a test file for the new GEN-002 behavior. It follows the existing `outputs` / `error_value` style and checks parsed values rather than text.One test uses `error("boom")`, but `error` is a builtin that isn't implemented in this story, so that would be a compile error rather than a run-time one. I'll switch it to a real run-time failure: indexing a number.Now the full project test suite, then the spec's acceptance scripts and the conformance runner with `--list` and a scoped selector.Every acceptance script and the 493 project tests pass. As a final check, I'll run the conformance runner on the construction-shaped corpus programs. This is informational, since the spec says only the final story runs the full corpus.The 168 failures shown are mostly unimplemented features from later stories (negation, calls, string interpolation, slices, `range`). I'll confirm that none of them is a failure in the construction code itself.My quoting broke the inline Python. I'll rerun the same check from a heredoc.RESULT: SUCCESS

Array and object construction and recursive descent (`..`) now work in `./jq`, and the LANG-004 module-grammar checks still pass. I did not run the full corpus, since the spec reserves it for the final story. I did not commit anything.

**What changed**
- `jqlang/evaluator.py`: added three compile cases.
  - **Arrays:** `[f]` collects every output of `f` into one array. An error inside `f` propagates and no array is yielded.
  - **Objects:** keys and values form a cartesian product, first entry slowest and key slower than value within an entry. Each output is a fresh dict. A later duplicate key replaces the value, and a non-string key raises `Cannot use <describe> as object key`, exit 5.
  - **`..`:** pre-order recursive descent with an explicit stack, lazy, so deep nesting does not hit Python's recursion limit.
- Updated the module docstring's list of evaluated forms.
- Three existing test files (`test_evaluator.py`, `test_cli.py`, `test_literals.py`) asserted that `[1]`, `[.]`, `{a: 1}` and `..` are rejected as not-yet-implemented. Those forms are now implemented, so I swapped each for a still-unimplemented form (`1 + 2`). The rejection assertions are otherwise unchanged.
- New `tests/test_construction_gen002.py` with 30 behavior tests, named per behavior and checking parsed values.

**Checks run**
- `python -m pytest -q` (project suite): **493 passed**, 0 failed. Before my test edits the earlier run showed 469 passing and 7 failing, all from the stale rejection examples above.
- Acceptance scripts from the spec, run against `./jq`:
  - `construction-corpus`: OK
  - `construction-product-order`: OK
  - `construction-key-type`: OK (exit 5, empty stdout)
  - `lang-004-module-accepted`: OK
  - `lang-004-loading-rejected`: OK
- `run_conformance.py --list`: exit 0, 550 cases, 13 excluded.
- `run_conformance.py --select '^\.$'`: pass 2, fail 0, error 0, exit 0.
- Corpus programs starting with `[`, `{` or `..`: 23 pass, 168 fail. I checked that none of the 168 failures is a bug in this construction code. Each one is a compile-time "not implemented yet" for a later story: negation, function calls, string interpolation, `try` on slices, `range`.

**Not verified**
- The `sources/` corpus was not modified and the excluded module-loader cases were not touched.
- The final `sh sources/full_test.sh` gate was not run, as it belongs to the final story.
