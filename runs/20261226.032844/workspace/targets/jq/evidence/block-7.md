# Evidence: Block 7 · Service (block-7)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 6820
- execution id: 20261226.044752.930Z-3863dc41

## Stories built
- Implement conditionals, select, empty and the alternative operator. (FLOW-001) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Conditionals.md (SP 1730)
- context: ARCHITECTURE_compact.md (SP 679)

## Build directory changes
- jqlang/evaluator.py
- tests/test_arithmetic_gen003.py
- tests/test_cli.py
- tests/test_cli_lang001.py
- tests/test_conditionals_flow001.py
- tests/test_evaluator.py
- tests/test_literals.py

## Pre-build acceptance observation
- RED: 6464e1cf-3f06-546f-8465-36d728356594 (FEATURE-Conditionals.md)
  intent: The interpreter evaluates the conditional, empty, alternative and keyword-key programs of this story.
  return code: 1
  stdout:
    if true then [.] else 0 end 3  jq: error: If expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = 'if true then [.] else 0 end'
      result = CompletedProcess(args=['./jq', '-c', 'if true then [.] else 0 end'], returncode=3, stdout='', stderr='jq: error: If expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "6464e1cf-3f06-546f-8465-36d728356594.py", line 15, in <module>
        assert result.returncode == 0, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: if true then [.] else 0 end
- RED: ba00b5b6-f53c-5d15-b70b-4063095749c3 (FEATURE-Conditionals.md)
  intent: select repeats its input per truthy condition output, and the alternative operator filters falsy left values or falls back.
  return code: 1
  stdout:
    [.[] | select(. >= 2)] 3  jq: error: Call expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '[.[] | select(. >= 2)]'
      result = CompletedProcess(args=['./jq', '-c', '[.[] | select(. >= 2)]'], returncode=3, stdout='', stderr='jq: error: Call expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "ba00b5b6-f53c-5d15-b70b-4063095749c3.py", line 16, in <module>
        assert result.returncode == 0, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: [.[] | select(. >= 2)]
- RED: f0a3c913-dc2a-5ae4-b12d-f8823628890f (FEATURE-Conditionals.md)
  intent: Errors on the left of the alternative operator are not suppressed, and earlier outputs are kept.
  return code: 1
  stdout:
    (1 / 0) // 42 3  jq: error: Binary expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '(1 / 0) // 42'
      result = CompletedProcess(args=['./jq', '-c', '(1 / 0) // 42'], returncode=3, stdout='', stderr='jq: error: Binary expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "f0a3c913-dc2a-5ae4-b12d-f8823628890f.py", line 11, in <module>
        assert result.returncode == 5, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: (1 / 0) // 42

## Post-build programmatic acceptance
- PASS: 6464e1cf-3f06-546f-8465-36d728356594 (FEATURE-Conditionals.md)
  intent: The interpreter evaluates the conditional, empty, alternative and keyword-key programs of this story.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    if true then [.] else 0 end 0 [1]
     
    [.[] | if . > 1 then "big" else "small" end] 0 ["small","big"]
     
    [1,2,empty] 0 [1,2]
     
    {x: 1 + 2, y: false or true} 0 {"x":3,"y":true}
     
    {if:0} 0 {"if":0}
     
    [(false, null) // 7] 0 [7]
- PASS: ba00b5b6-f53c-5d15-b70b-4063095749c3 (FEATURE-Conditionals.md)
  intent: select repeats its input per truthy condition output, and the alternative operator filters falsy left values or falls back.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [.[] | select(. >= 2)] 0 [5,3,7]
     
    [select(true, false, true)] 0 [4,4]
     
    [(false, null, 1, 2) // 42] 0 [1,2]
     
    [(false, null) // (7, false)] 0 [7,false]
     
    [empty // 42] 0 [42]
     
    [(false, null, 1) | . // 42] 0 [42,42,1]
     
    [if . then 1 end] 0 [false]
- PASS: f0a3c913-dc2a-5ae4-b12d-f8823628890f (FEATURE-Conditionals.md)
  intent: Errors on the left of the alternative operator are not suppressed, and earlier outputs are kept.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    (1 / 0) // 42 5  jq: error (at <stdin>:1): number (1) and number (0) cannot be divided because the divisor is zero
    
    (1, (1 / 0)) // 42 5 1
     jq: error (at <stdin>:1): number (1) and number (0) cannot be divided because the divisor is zero

## Build summary
I'll start by checking the build directory and the current state of the application files.The package already has a lexer, parser, and evaluator from earlier blocks. I'll read the core files that this block touches.The evaluator has no `if`, `//`, `empty`, or `select` yet. Next I'll check whether the parser and syntax tree already produce nodes for them.The parser already builds `If` nodes and `//` binaries, and `empty`/`select` arrive as `Call` nodes. The evaluator just doesn't compile them yet. Before changing anything, I'll check the operator tables, the CLI error mapping, an existing test's style, and the baseline test run.Baseline is 739 passing tests. I'll now add the four constructs to the evaluator: `if`, `//`, `empty`, and `select`. Each one is lazy and only consumes what it needs.Both edits applied. I'll update the module docstring so it lists the newly evaluated forms, then run the three declared acceptance checks by hand.All 20 declared program/expectation pairs match, including the three error cases that must exit 5. Next I'll add a test module in the project's existing `test_<feature>_<story>.py` pattern, covering the behaviors and boundaries the spec names.I wrote three assertions with `or True` in them, which can never fail. I'm fixing those now so the tests actually check the behavior.Now I'll run the full project test suite, then check the conformance runner's selector for this story's programs.Seven existing tests fail. They were written in earlier blocks to pin `1 // 2` and `if . then 1 end` as "not yet implemented" compile errors, and this story is what makes them valid. I'll look at each one to confirm they encode that old staging rather than a real guarantee.These tests use `1 // 2` and `if . then 1 end` as examples of forms that must still be rejected. This story implements both, so the tests are now wrong, not the code. I'll swap them for forms that are still unimplemented (`label`, `reduce`), and confirm those really raise `CompileError` before I edit anything.With those swapped, I'll rerun the full test suite and the conformance runner. For the runner I'm using `--list` first, to find programs in `jq.test` that exercise this story.All 784 tests pass (739 original plus 45 new, with the 7 updated). Now I'll find the corpus cases this story exercises and run them through the runner.The corpus has about 60 programs touching these constructs, many of which also need features from later stories (`def`, `try`, `label`, `?//`). I'll run the broader match to see which cases this block can already satisfy, and then pick a selector scoped to those.All 14 `if`/`elif`/`else` cases pass. The two failures use `try`, which is a later story. I'll check the `//` and `select` cases the same way.The broad regex also catches programs from later stories (`label`, `try`, assignment, `select` inside `walk`). I'll narrow it to the programs this block can satisfy, and confirm that the selector excludes the `try`-dependent `[if error ...]` case.The scoped conformance selector gives 16 passed, 0 failed, 0 errored, exit 0. Last, I'll confirm which files changed and that nothing under `sources/` was touched.Block 7 (FLOW-001) is implemented: `if`/`elif`/`else`, `empty`, `select(f)`, and `//` all evaluate now. The three declared acceptance programs pass, the project suite is green at 784 tests, and the story's conformance selector passes 16 of 16.

**Changes**

- **`jqlang/evaluator.py`**: added evaluation for four forms the parser already produced.
  - `if`: each condition output runs its branch against the original input. A missing `else` is identity. `elif` is a nested `if` in the else position, so it needed no separate case.
  - `empty` yields nothing.
  - `select(f)` yields its input once per truthy output of `f`.
  - `a // b` yields each truthy output of `a` as it is produced. It falls back to all of `b` only when `a` gave no truthy value. `b` is not evaluated when `a` gave a truthy value, and errors from `a` propagate.
- **`tests/test_conditionals_flow001.py`** (new): 45 tests for the behavior and boundaries above, including laziness, truthiness, the error cases, and keyword keys.

**Existing tests I changed (please review)**

Seven earlier-block tests used `1 // 2` or `if . then 1 end` as examples of forms that must still fail to compile. This story implements both, so those tests were wrong. I replaced the examples with still-unimplemented forms (`label $out | 1`, `reduce ...`) that I confirmed still raise `CompileError`. The files are `tests/test_arithmetic_gen003.py`, `test_cli.py`, `test_cli_lang001.py`, `test_evaluator.py`, and `test_literals.py`. The `if` case in `test_literals.py` is removed from the list, not just swapped.

**Verification (run here)**

- Declared FLOW-001 acceptance programs: all 20 program/expectation pairs match. The three `//` error cases exit 5 as specified. I ran these with an ad hoc script that mirrors the spec's cases, not through Drydock's acceptance runner.
- `.venv/bin/python -m pytest -q`: 784 passed (baseline was 739).
- Conformance, scoped selector `^(\[-if |\[if (1|null|true|false|empty)\b|\[\.\[\] \| if |\{x: (if|1 \+)|if true then|\[\.\[\] \| \[\.foo\[\] //)`: 16 passed, 0 failed, 0 errored, exit 0. I chose this selector myself; it matches only corpus programs that this block can satisfy.
- I did not run the full corpus, since this is a nonterminal story.

**Not done**

- Corpus cases that need `try` (for example `[if error then 1 else 2 end?]`), `label`, assignment, or `def` are out of scope here and still fail, as expected.
- `sources/` is unchanged. `git status` shows only the files above.

RESULT: SUCCESS

FILES CHANGED:
- jqlang/evaluator.py
- tests/test_conditionals_flow001.py
- tests/test_arithmetic_gen003.py
- tests/test_cli.py
- tests/test_cli_lang001.py
- tests/test_evaluator.py
- tests/test_literals.py

SUMMARY:
Implemented `if`/`elif`/`else` (missing else is identity), `empty`, `select(f)`, and `a // b` as lazy generator filters in the evaluator, per FEATURE-Conditionals. Added 45 tests in `tests/test_conditionals_flow001.py`. Updated seven earlier-block tests whose examples (`1 // 2`, `if . then 1 end`) became valid; the examples now use still-unimplemented forms. Full pytest: 784 passed. The FLOW-001 scoped conformance selector: 16 passed, 0 failed, 0 errored. The three declared acceptance programs all pass.

BLOCKERS:
- None.

<blueprint-decisions>
[{"spec":"FEATURE-Conditionals.md","severity":"Low","subject":"Existing tests that used now-valid programs as unevaluated examples","decision":"Seven project tests pinned `1 // 2` and `if . then 1 end` as compile errors from an earlier block. I replaced those examples with still-unimplemented forms (`label $out | 1`, `reduce . as $x (0; $x)`) and kept the tests' intent. Is that acceptable?"}]
</blueprint-decisions>
