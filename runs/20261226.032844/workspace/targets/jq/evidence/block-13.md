# Evidence: Block 13 · Service (block-13)

- block type: block
- date: 2026-12-26
- resulting state: closed/verified
- story points (combined assembled cost): 6914
- execution id: 20261226.055810.890Z-751c0cc0

## Stories built
- Implement plain, update and compound assignment operators. (PATH-003) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Assignment.md (SP 1687)
- context: ARCHITECTURE_compact.md (SP 679)

## Build directory changes
- jqlang/assignment.py
- jqlang/evaluator.py
- tests/test_arithmetic_gen003.py
- tests/test_assignment_path003.py
- tests/test_cli.py
- tests/test_cli_lang001.py
- tests/test_evaluator.py
- tests/test_literals.py

## Pre-build acceptance observation
- RED: 78967c0f-bd5c-5356-8531-2a11a29c3827 (FEATURE-Assignment.md)
  intent: The interpreter applies plain, update, arithmetic and alternative assignment, including multiple outputs and deletion by empty, on declared inputs.
  return code: 1
  stdout:
    .a = 1 3  jq: error: Assign expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '.a = 1'
      result = CompletedProcess(args=['./jq', '-c', '.a = 1'], returncode=3, stdout='', stderr='jq: error: Assign expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "78967c0f-bd5c-5356-8531-2a11a29c3827.py", line 20, in <module>
        assert result.returncode == 0, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: .a = 1
- RED: 4421a46b-655f-5e75-8cff-95f0a3a45ceb (FEATURE-Assignment.md)
  intent: Assignment leaves the original value intact, and plain assignment uses every right-hand output while update uses only the first.
  return code: 1
  stderr:
    jq: error: Assign expression is not implemented yet
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '(.a.b |= 3), .'], returncode=3, stdout='', stderr='jq: error: Assign expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "4421a46b-655f-5e75-8cff-95f0a3a45ceb.py", line 17, in <module>
        assert run("(.a.b |= 3), .", original) == [{"a": {"b": 3}}, original]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "4421a46b-655f-5e75-8cff-95f0a3a45ceb.py", line 12, in run
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3

## Post-build programmatic acceptance
- PASS: 78967c0f-bd5c-5356-8531-2a11a29c3827 (FEATURE-Assignment.md)
  intent: The interpreter applies plain, update, arithmetic and alternative assignment, including multiple outputs and deletion by empty, on declared inputs.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .a = 1 0 {"a":1}
     
    .a = (1, 2) 0 {"a":1}
    {"a":2}
     
    .a |= . + 1 0 {"a":2}
     
    .a += 2 0 {"a":3}
     
    .a //= 5 0 {"a":5}
     
    .[] = 1 0 [1,1]
     
    (.[] | select(. >= 2)) |= empty 0 [1]
- PASS: 4421a46b-655f-5e75-8cff-95f0a3a45ceb (FEATURE-Assignment.md)
  intent: Assignment leaves the original value intact, and plain assignment uses every right-hand output while update uses only the first.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {"a":{"b":3}}
    {"a":{"b":1}}
    
    {"a":0,"b":0}
    {"a":1,"b":1}
    {"a":2,"b":2}
    
    {"a":0,"b":0}

## Build summary
Baseline: 1464 unit tests pass, and the 36 selected conformance cases all fail with "Assign expression is not implemented yet". The evaluator has path-mode machinery (`_compile_path`) and `paths.setpath`/`delpaths`/`getpath`, so I'll add a focused `jqlang/assignment.py` and hook `s.Assign` into the compiler.I imported `truthy` from `jqlang.values`, but the evaluator defines its own `_truthy`. Let me check which exists before wiring it in.Now I'll wire the `Assign` node into the evaluator, importing the new module and adding a compile branch.Now let me run the 36 selected conformance cases.All 36 selected cases pass. Next I'll write the project test file for the new module, then run the full suite and the full conformance run to check for regressions.A few test names and one assertion are sloppy (a misnamed non-path test and a stray `$__loc__` in the intact-value test). I'll fix those before running.All 54 new tests pass. Now the full unit suite, the full conformance corpus (to compare against the 440/97 baseline), and the two declared `FEATURE-Assignment.md` acceptance checks.The conformance count rose from 440 to 480 passing and no case errored. Five older unit tests now fail, though. Let me see what they assert.These five tests use `.a = 1` as their canonical "still unimplemented, must not compile" example. Assignment is now implemented, so that example is stale. I'll find a form that still fails to compile so I can swap it in, rather than deleting the checks.`include "a"; .` still fails to compile (module imports are not supported yet), so it preserves the intent: valid syntax that must exit 3 at compile time. I'll swap it in at each of the five stale spots and leave the tests otherwise unchanged.Now the full unit suite again, plus the conformance run, and a git status to confirm exactly what changed.Unit suite: 1518 passed. Conformance went from 440 to 480 passing with no errors. Since the net count could hide a regression, I'll diff the per-case results against the committed HEAD in a scratch copy.The per-case list only includes failures and skips, so passes are implicit. Let me redo the comparison on that basis.No regressions: 40 cases moved from fail to pass and none moved the other way. Let me check whether any of the 57 remaining failures are assignment programs I should have covered.The two remaining hits fail on `add/1` and `with_entries/1`, which are missing builtins from later blocks and not assignment operators. Last, I'll add the assignment forms to the evaluator's list of evaluated forms in its module docstring, so the documentation matches the code.The assignment operators are implemented, and the 36 selected conformance cases pass. I did not commit anything.

RESULT: SUCCESS

FILES CHANGED:
- jqlang/assignment.py (new): `=`, `|=`, `op=` (`+= -= *= /= %=`) and `//=`, each as a builder over a path filter and a value filter.
- jqlang/evaluator.py: compiles `s.Assign` through a new `_assign_node`, and notes the forms in the module docstring.
- tests/test_assignment_path003.py (new): 54 in-process tests for the operators, covering multiple outputs, the original input being kept intact, first-output-only and deletion-by-empty for `|=`, error propagation, and non-path left sides.
- tests/test_arithmetic_gen003.py, tests/test_cli.py, tests/test_cli_lang001.py, tests/test_evaluator.py, tests/test_literals.py: each swapped the stale `.a = 1` "must not compile" example for `include "a"; .`. That still fails to compile, so the intent is unchanged.

SUMMARY:
- Scoped selection (`--list`): 36 cases, all now pass. Before the change they all failed with "Assign expression is not implemented yet".
- Full conformance `run_conformance.py`: 480 pass, 57 fail, 0 errors (HEAD: 440 pass, 97 fail). I diffed per-case results against a `git archive` of HEAD: 40 cases fixed, 0 regressions.
- Unit suite `pytest -q`: 1518 passed (1464 before, plus 54 new).
- The two programmatic acceptance checks in FEATURE-Assignment.md (`assignment-corpus`, `assignment-semantics`) passed when run as a standalone script. I did not run them through Drydock's runner.
- Of the 57 remaining conformance failures, two contain assignment syntax and fail on missing `add/1` and `with_entries/1`, which are later-block builtins. The other 55 are outside this block.
- The `Infinity`/`NaN` input tokens were already accepted; the `.[] = 1` case passes without a reader change.
- Choices I made: the `|=` update and `op=` operators copy the container on each path set (`setpath` is non-mutating), which is O(n²) for very large arrays. I did not optimise that here.

BLOCKERS:
- None.
