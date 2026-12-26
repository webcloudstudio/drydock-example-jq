# Evidence: Block 8 · Service (block-8)

- block type: block
- date: 2026-12-26
- resulting state: closed/verified
- story points (combined assembled cost): 12299
- execution id: 20261226.050005.919Z-5c277980

## Stories built
- Implement the error model with error, try/catch and the optional operator. (FLOW-002) [story]
- Implement reduce and foreach over generators and patterns. (FLOW-003) [story]
- Support user-defined functions, closures and the jq-source prelude. (FUNC-003) [story]

## Acceptance tooling authorization
- FEATURE-Errors.md#07eb1a10-8aa7-58b6-b597-99039fa84806: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Errors.md (SP 2426)
- context: ARCHITECTURE_compact.md (SP 679)
- implements: FEATURE-Folds.md (SP 2131)
- implements: FEATURE-Functions.md (SP 2104)

## Build directory changes
- jqlang/cli.py
- jqlang/evaluator.py
- jqlang/prelude.py
- tests/test_errors_flow002.py
- tests/test_folds_flow003.py
- tests/test_functions_func003.py
- tests/test_literals.py

## Pre-build acceptance observation
- RED: 683dfd58-4e8b-55be-99e9-e64de016126d (FEATURE-Errors.md)
  intent: try, catch and ? handle raised errors, keep outputs produced before a raise, and report the documented message values.
  return code: 1
- RED: 07eb1a10-8aa7-58b6-b597-99039fa84806 (FEATURE-Errors.md)
  intent: An inner try does not catch an error raised downstream after it resumes, and an uncaught error keeps earlier outputs and exits 5.
  return code: 1
- RED: b60ae1a3-0454-5123-872a-7174927eb82b (FEATURE-Folds.md)
  intent: reduce and foreach fold their sources in order and bind destructuring patterns.
  return code: 1
- RED: 84f2ba0f-0b29-5167-a823-1679076cd39d (FEATURE-Folds.md)
  intent: Each init output folds separately, the last update output is the state, and foreach emits for every update output.
  return code: 1
- RED: 3922654e-45d2-5255-8be0-904b5dd3a330 (FEATURE-Folds.md)
  intent: A long source is folded to completion, showing that fold length does not grow the stack.
  return code: 1
- RED: e7dba19b-8421-55cf-8607-9f3eccd4db32 (FEATURE-Functions.md)
  intent: Function definitions resolve by name and arity and support closures, value parameters, redefinition, backtracking, recursion and map.
  return code: 1
  stdout:
    def f: 1; def f(a): 2; [f, f(0)] 3
  stderr:
    jq: error: Def expression is not implemented yet
    
    --- drydock: values at failure ---
      code = 3
      program = 'def f: 1; def f(a): 2; [f, f(0)]'
    --- drydock: end values ---
    Traceback (most recent call last):
      File "e7dba19b-8421-55cf-8607-9f3eccd4db32.py", line 37, in <module>
        assert code == 0, (program, code)
               ^^^^^^^^^
    AssertionError: ('def f: 1; def f(a): 2; [f, f(0)]', 3)
- RED: a38c1862-be9b-54a0-9d77-f275ee2e1d9a (FEATURE-Functions.md)
  intent: The prelude map works from an unrelated directory, and a user definition of map shadows it.
  return code: 1

## Post-build programmatic acceptance
- PASS: 683dfd58-4e8b-55be-99e9-e64de016126d (FEATURE-Errors.md)
  intent: try, catch and ? handle raised errors, keep outputs produced before a raise, and report the documented message values.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    "x"
    
    [1]
    
    7
    
    "string (\"foo\") cannot be negated"
    
    "Cannot index number with string (\"a\")"
    
    "number (1) and number (0) cannot be divided because the divisor is zero"
- PASS: 07eb1a10-8aa7-58b6-b597-99039fa84806 (FEATURE-Errors.md)
  intent: An inner try does not catch an error raised downstream after it resumes, and an uncaught error keeps earlier outputs and exits 5.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    1
    "down"
    
    
    1
    
    jq: error (at <stdin>:1): down
- PASS: b60ae1a3-0454-5123-872a-7174927eb82b (FEATURE-Folds.md)
  intent: reduce and foreach fold their sources in order and bind destructuring patterns.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    6
    
    [1,3,6]
    
    [1,4]
    
    3
- PASS: 84f2ba0f-0b29-5167-a823-1679076cd39d (FEATURE-Folds.md)
  intent: Each init output folds separately, the last update output is the state, and foreach emits for every update output.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    reduce .[] as $x (0, 10; . + $x) 0 3
    13
    
    reduce .[] as $x (0; . + $x, . + $x * 10) 0 30
    
    reduce empty as $x (7; . + 1) 0 7
    
    reduce .[] as $x (0; empty) 0 null
    
    [foreach .[] as $x (0; . + $x, . + 100)] 0 [1,100,102,200]
    
    [foreach empty as $x (0; . + 1)] 0 []
    
    foreach .[] as $x (0; . + $x) 5 1
  stderr:
    jq: error (at <stdin>:1): number (1) and string ("a") cannot be added
- PASS: 3922654e-45d2-5255-8be0-904b5dd3a330 (FEATURE-Folds.md)
  intent: A long source is folded to completion, showing that fold length does not grow the stack.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    reduce .[] as $x (0; . + $x) 0 4999950000
    
    reduce (foreach .[] as $x (0; . + 1)) as $n (0; $n) 0 100000
- PASS: e7dba19b-8421-55cf-8607-9f3eccd4db32 (FEATURE-Functions.md)
  intent: Function definitions resolve by name and arity and support closures, value parameters, redefinition, backtracking, recursion and map.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    def f: 1; def f(a): 2; [f, f(0)] 0 [1,2]
    
    def f: 1; def g: f; def f: 2; g 0 1
    
    def f(g): 10 | g; 1 | f(. + 1) 0 11
    
    def f($x): [x, $x]; [f(1, 2)] 0 [[1,2,1],[1,2,2]]
    
    def f($a; $b): [$a, $b]; [f(1, 2; 3, 4)] 0 [[1,3],[1,4],[2,3],[2,4]]
    
    def f: (1, 2); [f, f] 0 [1,2,1,2]
    
    def fac: if . <= 1 then 1 else . * (. - 1 | fac) end; 5 | fac 0 120
    
    def f: def g: 3; g; f 0 3
    
    def g: 9; def f(g): g; f(1) 0 1
    
    def x(a; b): a + b; x(1; 2) 0 3
    
    map(. + 1) 0 [2,3]
- PASS: a38c1862-be9b-54a0-9d77-f275ee2e1d9a (FEATURE-Functions.md)
  intent: The prelude map works from an unrelated directory, and a user definition of map shadows it.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [2,3]
     
    7

## Build summary
I'll start by checking the build directory's current state and the staged sources.The project already has a lot of prior blocks. I'll read the core modules to see how the evaluator and parser are built now.The evaluator has no `try`/`catch` handler, `error`, `reduce`/`foreach`, or function definitions yet. Next I'll read the syntax tree, CLI, and the existing parser surface.The syntax tree already has `Try`, `Reduce`, `Foreach`, `Def`, and `Param` nodes. I'll check how the parser builds them and look at the existing test style.Parser already produces the nodes I need. Before designing, I'll check the conformance harness, how the corpus exercises these features, and how arithmetic produces its error messages.The corpus covers far more than the story wording. I'll check the harness options and take a baseline run before changing anything.Baseline is 148 passed, 389 failed, which is expected because most of the corpus is out of scope for this block. Next I'll check how the harness grades runtime errors and the `error(null)` cases.Grading accepts exit 0 or 5 for ordinary cases and compares only output values, so the exit code for an uncaught `error(null)` is not scored here. I'll check the remaining details: the arithmetic messages, the existing tests that pin current behaviour, and the parser's pattern handling.Existing tests pin `?//` as a compile error for plain `as` bindings. I'll look at those before deciding how far `?//` support should reach.The `?//` test pins plain `as` bindings as unimplemented, and that belongs to the earlier Bindings story. I'll keep that behaviour and apply `?//` only to folds, which the FLOW-003 spec requires. Next I'll check which tests pin the other deferred forms I'm about to implement.I have what I need to build this. The plan:

- **FLOW-002:** a general `try`/`catch`/`?` built on a generator whose handler boundary covers only the production of the body's outputs. `error/0` and `error/1`. The CLI treats an uncaught `null` error as silent.
- **FLOW-003:** `reduce` and `foreach` on the shared pattern matcher, with `?//` alternatives handled by one helper.
- **FUNC-003:** `def` resolved through the runtime environment, with closures for filter parameters and value parameters. The prelude is parsed from `jqlang/prelude.py` and grafted in front of every program.

I'll start with the prelude source and the evaluator edits.Next, the compile entry point and the dispatch table.Now I'll update `_access` so it only handles the `?` forms on access nodes, and route everything else through the general `try`.Now the main new section: `try`, `error`, calls and closures, `def`, `reduce`/`foreach`, and the alternative-pattern helper. I'll add it just before `_describe`.Next, the CLI change: an uncaught `error(null)` ends that input without a diagnostic and still sets exit 5.Before writing new tests, I'll run the existing suite to see what the changes broke.Three failures, all in an earlier block's test that lists `reduce`, `try`, and `def` as still unimplemented. Those forms are exactly what this block implements, so I'll look at that test before changing it.Those three now compile by design, so I'll remove them from the not-yet-implemented list. `label`, `$x` and `import` stay.Next I'll smoke-test the spec's examples end to end through the `./jq` executable, including exit codes.Every spec example gives the expected output and exit code. Next I'll run the full conformance corpus and compare with the 148-pass baseline.Conformance went from 148 to 206 passing. The remaining failures are mostly unimplemented builtins from later stories. I'll filter out the "not implemented" messages to find any failures inside my three stories.All 331 remaining failures are compile-time "not implemented" messages for builtins or operators outside these three stories, so no failure in my area is hidden. Now I'll write the tests for the three stories in the project's existing style, `tests/test_<feature>_<story>.py`.A few of the tests I just wrote are weak. The truncation test uses an `or` that can pass without checking the value, the consumer-raise test doesn't exercise the evaluator, and the label test tests nothing about this story. I'll replace them with exact expected values.My `old_string` had a typo (an extra parenthesis), so the edit didn't match. Retrying with the exact text from the file.The consumer-stopping test is also redundant, since its second assertion repeats an earlier test. I'll remove it and the now-unused `CompileError` import, then run the file.All 40 FLOW-002 tests pass. Next, the fold tests.Two tests in that file are wrong. The missing-field case should yield `0`, since `null` is the identity for `+` in jq, not an error. The last-alternative test has an `or True` that checks nothing. I'll correct both to assert exact values.The input in that test is wrong. `.[]` on `["x"]` yields the string `"x"`, not an array, so the message would be about strings. The input should be `[["x"]]`, so the item is `["x"]`.All 38 fold tests pass. Last is the function-definition test file for FUNC-003.Some of these tests need fixing before I run them. Two are weak or wrong: the `or True` assertion, and the backtracking case, whose expected `[[2, 2]]` is not what the program produces. I'll also drop the misnamed prelude test and replace the backtracking case with one that really checks invocation-local bindings.Now I'll run the function tests.As I expected, the in-process test runs under Python's default recursion limit of 1000. Depth 300 needs more frames than that. The CLI raises the limit and runs on a large thread stack, so I'll move this check to a subprocess run of `./jq`.All 903 tests pass. The acceptance blocks in the feature specs are the gates, so I'll run the ones I haven't yet exercised directly through `./jq`: the 100,000-item long-source cases, and the folds-state cases with their exact inputs.The 100,000-item and folds-state checks pass through the executable. I'll finish with a conformance count for the constructs in these stories, and a final review of the changed files.Result: all three stories are built and verified. The project suite is green at 903 tests, and conformance went from 148 to 206 passing. All 331 remaining failures are "not implemented" compile errors for builtins and operators owned by later stories.

**What I built**

- **Errors (FLOW-002):** `try`/`catch`, `?`, `error`, and `error(msg)`. The handler guards only the production of the body's outputs, so an error raised downstream of a yielded value passes through, and the guard is re-established on each resume. A caught `null` reaches the handler as `null`. Access forms (`.a?`, `.[]?`) keep their existing rules.
- **Folds (FLOW-003):** `reduce` and `foreach` on the shared pattern matcher. Each init output folds independently. Source iteration does not recurse per item, and a 100,000-item source completes.
- **Functions (FUNC-003):** `def` resolved through the runtime environment, so closures and redefinition follow lexical order. Filter parameters are closures over the caller. `$x` parameters bind both the value and a callable filter. Recursion works. The prelude lives in `jqlang/prelude.py` and is grafted in front of every program, with `def map(f): [.[] | f];`.

**Choices I made (please review)**

1. **`?//` applies to folds only.** The FLOW-003 spec says folds accept `?//`, so I implemented it for `reduce` and `foreach`. A plain `. as [$a] ?// $a | ...` still raises a compile error, because `tests/test_bindings_func001.py` pins that deferral from the earlier Bindings block. Enabling it for `as` is a small follow-up if you want it. The helper is shared, so it's a one-line change.
2. **Uncaught `error(null)`** prints no diagnostic and ends that input, and the run still exits 5. The spec only lifts the diagnostic for this case, so I kept the exit status.
3. **Prior-block test edits.** `tests/test_literals.py` listed `reduce`, `try 1`, and `def f: 1; f` as unimplemented. Those now compile by design, so I removed those three entries from that list.

**Verification**

- `.venv/bin/python -m pytest -q`: 903 passed. New files: `tests/test_errors_flow002.py` (40 tests), `tests/test_folds_flow003.py` (38), `tests/test_functions_func003.py` (44).
- The spec examples I ran through `./jq` give the documented outputs and exit codes, including the message truncation and the `1 + try 2 catch 3 + 4` precedence.
- The folds acceptance checks, including the 100,000-item cases, pass through the executable.
- Not run: `sh sources/full_test.sh`, which the spec reserves for the final story. The Drydock `--list` probes are also Drydock's job.

**Files changed**

- `jqlang/evaluator.py`: `try`, `error`, calls and closures, `def`, `reduce`/`foreach`, and the alternatives helper.
- `jqlang/cli.py`: uncaught `null` error handling.
- `jqlang/prelude.py`: new file with the jq-source prelude.
- `tests/test_literals.py`: removed three now-implemented forms from the unimplemented list.
- `tests/test_errors_flow002.py`, `tests/test_folds_flow003.py`, `tests/test_functions_func003.py`: new test files.

No commit was made.

<blueprint-decisions>
[{"spec":"FEATURE-Folds.md","severity":"Material","subject":"?// alternatives on reduce and foreach","decision":"Implemented ?// for reduce and foreach through a shared alternatives helper, since the spec requires it for folds. Plain 'as' bindings still reject ?// because tests/test_bindings_func001.py pins that deferral from FEATURE-Bindings. Is it acceptable to keep 'as' deferred, or should ?// be enabled for 'as' too (which would mean changing that pinned test)?"},{"spec":"FEATURE-Errors.md","severity":"Low","subject":"Exit status for an uncaught error(null)","decision":"An uncaught error whose value is null prints no diagnostic and ends that input, but the run still exits 5. The spec only waives the diagnostic for this case. If the intent is exit 0, it is a one-line change in cli.py."}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqlang/evaluator.py
- jqlang/cli.py
- jqlang/prelude.py
- tests/test_literals.py
- tests/test_errors_flow002.py
- tests/test_folds_flow003.py
- tests/test_functions_func003.py

SUMMARY:
Implemented the error model (`error`, `error(msg)`, `try`/`catch`, `?`, with the handler boundary scoped to the body's outputs), `reduce` and `foreach` over generators and destructuring patterns (including `?//` for folds), and user-defined functions with closures, value parameters, recursion and a jq-source prelude (`map`). `.venv/bin/python -m pytest -q` passes 903 tests. Conformance moved from 148 to 206 passing. The 331 remaining failures are all "not implemented" compile errors for builtins and operators from later stories. Spec examples and the folds acceptance checks (including 100,000-item sources) pass through `./jq`. `sh sources/full_test.sh` was not run, since the spec reserves it for the final story.

BLOCKERS:
- None. Two choices need review (see blueprint-decisions): `?//` is enabled for folds but still rejected for plain `as`, and an uncaught `error(null)` exits 5.
