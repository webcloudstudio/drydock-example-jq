# Evidence: Block 5 · Service (block-5)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 8027
- execution id: 20261226.043225.973Z-68b3720d

## Stories built
- Evaluate arithmetic, negation and the type-dependent operators with catchable errors. (GEN-003) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Arithmetic.md (SP 2759)
- context: ARCHITECTURE_compact.md (SP 679)

## Build directory changes
- jqlang/arithmetic.py
- jqlang/evaluator.py
- tests/test_arithmetic_gen003.py
- tests/test_cli.py
- tests/test_cli_lang001.py
- tests/test_evaluator.py
- tests/test_literals.py

## Pre-build acceptance observation
- RED: 28d4682f-fde1-5fb5-9a89-2733d39f0950 (FEATURE-Arithmetic.md)
  intent: The interpreter evaluates the arithmetic and construction programs of the story on their declared inputs.
  return code: 1
  stdout:
    1+1 3  jq: error: Binary expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '1+1'
      result = CompletedProcess(args=['./jq', '-c', '1+1'], returncode=3, stdout='', stderr='jq: error: Binary expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "28d4682f-fde1-5fb5-9a89-2733d39f0950.py", line 21, in <module>
        assert result.returncode == 0, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 1+1
- RED: 6e7ecf88-c0ea-5112-94ba-45a497290828 (FEATURE-Arithmetic.md)
  intent: Multi-output operands iterate the right side in the outer loop, shown by subtraction where the order is visible.
  return code: 1
  stdout:
    jq: error: Binary expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[(1,2) - (10,20)]'], returncode=3, stdout='', stderr='jq: error: Binary expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "6e7ecf88-c0ea-5112-94ba-45a497290828.py", line 10, in <module>
        assert result.returncode == 0
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: 7bbd071e-4b15-582e-a617-57b413d48a3d (FEATURE-Arithmetic.md)
  intent: Zero divisors, type mismatches and oversize repetition exit 5 and keep the output produced before the error.
  return code: 1
  stdout:
    1, (1 / 0) 3  jq: error: Binary expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '1, (1 / 0)'
      result = CompletedProcess(args=['./jq', '-c', '1, (1 / 0)'], returncode=3, stdout='', stderr='jq: error: Binary expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "7bbd071e-4b15-582e-a617-57b413d48a3d.py", line 15, in <module>
        assert result.returncode == 5, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 1, (1 / 0)

## Post-build programmatic acceptance
- PASS: 28d4682f-fde1-5fb5-9a89-2733d39f0950 (FEATURE-Arithmetic.md)
  intent: The interpreter evaluates the arithmetic and construction programs of the story on their declared inputs.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    1+1 0 2
     
    2-1 0 1
     
    1 + 2 * 2 + 10 / 2 0 10
     
    {"a":1} + {"b":2} + {"c":3} 0 {"a":1,"b":2,"c":3}
     
    25 % 7 0 4
     
    [1,2,3,4,1] - [.,3] 0 [2,4]
     
    [1,2,3] + [.] 0 [1,2,3,9]
     
    "asdf" + "jkl;" + . + . + . 0 "asdfjkl;xxx"
- PASS: 6e7ecf88-c0ea-5112-94ba-45a497290828 (FEATURE-Arithmetic.md)
  intent: Multi-output operands iterate the right side in the outer loop, shown by subtraction where the order is visible.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [-9,-8,-19,-18]
- PASS: 7bbd071e-4b15-582e-a617-57b413d48a3d (FEATURE-Arithmetic.md)
  intent: Zero divisors, type mismatches and oversize repetition exit 5 and keep the output produced before the error.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    1, (1 / 0) 5 1
     jq: error (at <stdin>:1): number (1) and number (0) cannot be divided because the divisor is zero
    
    1, (1 % 0) 5 1
     jq: error (at <stdin>:1): number (1) and number (0) cannot be divided (remainder) because the divisor is zero
    
    1, ({} + 1) 5 1
     jq: error (at <stdin>:1): object ({}) and number (1) cannot be added
    
    1, ([1] * 2) 5 1
     jq: error (at <stdin>:1): array ([1]) and number (2) cannot be multiplied
    
    1, -"a" 5 1
     jq: error (at <stdin>:1): string ("a") cannot be negated
    
    1, ("abc" * 1000000000) 5 1
     jq: error (at <stdin>:1): Repeat string result too long

## Build summary
The existing tests reject `1 + 2`, `-.a` and `[1]` as "unimplemented", so those will need updating once `+` and unary minus compile. I'll put the operators in a new `jqlang/arithmetic.py` (the spec's `Provides: jqlang.arithmetic`) and wire them into the evaluator.Now wire the operators into the evaluator, replacing the constant-only negation path.Now the existing suite, to see which old "unimplemented" assertions now conflict:These six failures are old tests that used `1 + 2`, `-.a` and `-.b` as "not yet implemented" probes. Those forms now compile, so I'll move the probes to `==` (still unimplemented) and update the dash-word test to check it reaches run time.Now I'll check the conformance corpus for arithmetic-only programs, using `--list` first to see what the selector reaches.Many arithmetic-looking cases also need `reduce`, `try`, variables or builtins, which belong to other stories. I'll build a selector for the cases that need only construction and operators, excluding NaN and infinity cases, and run the runner with it.The only miss is a non-parenthesized `[1,2] + [4,5]` that the corpus doesn't contain (it has the parenthesized form, which is already listed). I'll drop that entry and run the runner with the selector.All 28 selected cases pass. Next, the three declared GEN-003 acceptance checks from the spec, run from outside the application tree:All three declared GEN-003 checks pass. Next I'll add project tests for the behaviour beyond those checks, following the existing `test_construction_gen002.py` style.Two lines in that file are sloppy (a meaningless `__class__` line and an odd NaN sanity assertion). I'll clean them up before running.The three failures are a bug in my test, not the code: the negative-zero check should only apply when the expected result is zero. Fixing the test:Everything is green. Last, confirm the staged `sources/` assets are untouched and list the changed files.RESULT: SUCCESS

FILES CHANGED:
- jqlang/arithmetic.py (new)
- jqlang/evaluator.py
- tests/test_arithmetic_gen003.py (new)
- tests/test_cli.py
- tests/test_cli_lang001.py
- tests/test_evaluator.py
- tests/test_literals.py

SUMMARY:
`+ - * / %` and unary minus now evaluate over IEEE754 doubles, with the type rules, error messages and multi-output order from FEATURE-Arithmetic.md. The operators live in `jqlang/arithmetic.py`, and the evaluator wires them in with the right operand as the outer loop.

Checks run in this step:
- **Declared acceptance checks (run from outside the tree, against `./jq`):** `gen-003-corpus`, `gen-003-order` and `gen-003-errors` all pass.
- **Conformance selector (GEN-003 slice, `run_conformance.py --select`):** 28 pass, 0 fail, 0 error. The selector covers the spec's programs plus the other arithmetic and construction programs that need only operators. It excludes NaN and infinity cases, `try`, `reduce`, variables and builtins. Those belong to other stories.
- **pytest (`.venv/bin/python -m pytest -q`):** 568 passed. That includes the 75 new GEN-003 tests.
- The staged `sources/` directory is untouched.

I did not run the final full-suite gate `sh sources/full_test.sh`, because this is not the terminal story.

Changes to existing tests: six tests used `1 + 2`, `-.a` or `-.b` as "not yet implemented" probes, and those forms now compile. I moved the probes to `1 == 2`, which is still unimplemented. The dash-word test now expects exit 5 (negating null at run time) rather than 3. These are project tests, not declared acceptance assertions.

Choices I made where the spec was open:
- **`"" * -1`:** the negative or NaN check runs first, so this yields `null`. The spec's bullets conflict here, so I followed the order it lists them in.
- **Object merge depth:** the top-level merge is depth 0 and a nested merge raises past depth 10000. This matches the corpus, where 10000 nested levels succeed and 10001 raise.
- **Remainder zero:** a zero remainder is never negative zero.

<blueprint-decisions>
[{"spec":"FEATURE-Arithmetic.md","severity":"Low","subject":"Empty string repeated by a negative count","decision":"The spec says an empty string yields \"\" for any count, and also that a negative or NaN count yields null. I checked the negative/NaN null rule first, so \"\" * -1 yields null. Is the empty-string rule meant to take precedence?"}]
</blueprint-decisions>
