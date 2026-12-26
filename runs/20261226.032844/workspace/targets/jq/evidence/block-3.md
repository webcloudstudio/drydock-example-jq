# Evidence: Block 3 · Service (block-3)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 8871
- execution id: 20261226.042545.304Z-f5014dab

## Stories built
- Evaluate field access, index, iteration, optional forms, pipe and comma as ordered streams. (GEN-001) [story]
- Reject syntactically invalid programs with exit 3. (LANG-002) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Access.md (SP 2215)
- context: ARCHITECTURE_compact.md (SP 679)
- implements: FEATURE-SyntaxErrors.md (SP 1323)

## Build directory changes
- jqlang/evaluator.py
- jqlang/parser.py
- tests/test_access_gen001.py
- tests/test_cli.py
- tests/test_evaluator.py
- tests/test_literals.py
- tests/test_parser.py
- tests/test_syntax_lang002.py

## Pre-build acceptance observation
- GREEN (prepassed): ccc148f3-7255-5f41-92e1-c780b6f3761f (FEATURE-SyntaxErrors.md)
  intent: The interpreter rejects the invalid programs of the supplied corpus at compile time.
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/jq"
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
- RED: 22c405f1-ca48-5f5d-9526-75e3574cfd4d (FEATURE-SyntaxErrors.md)
  intent: Each invalid form exits 3 with no output, even when stdin is malformed, so compilation happens first.
  return code: 1
  stdout:
    '' 5 jq: error (at <stdin>:0): malformed JSON input: expected object key at offset 1
  stderr:
    --- drydock: values at failure ---
      program = ''
      result = CompletedProcess(args=['./jq', '-c', ''], returncode=5, stdout='', stderr='jq: error (at <stdin>:0): malformed JSON input: expected object key at offset 1\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "22c405f1-ca48-5f5d-9526-75e3574cfd4d.py", line 33, in <module>
        assert result.returncode == 3, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: 5a65f24d-eee6-5cb2-8190-0cde1676591d (FEATURE-Access.md)
  intent: The interpreter evaluates the field, iteration, pipe and comma forms of the access story on their declared inputs.
  return code: 1
  stdout:
    .foo 3  jq: error: Index expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '.foo'
      result = CompletedProcess(args=['./jq', '-c', '.foo'], returncode=3, stdout='', stderr='jq: error: Index expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "5a65f24d-eee6-5cb2-8190-0cde1676591d.py", line 20, in <module>
        assert result.returncode == 0, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: .foo
- RED: e057a2ba-cd43-59af-bcda-528029f308f7 (FEATURE-Access.md)
  intent: Indexing and iteration keep jq's order and multiplicity, including generator keys, null input and optional forms.
  return code: 1
  stdout:
    .[4,2] 3  jq: error: Index expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '.[4,2]'
      result = CompletedProcess(args=['./jq', '-c', '.[4,2]'], returncode=3, stdout='', stderr='jq: error: Index expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "e057a2ba-cd43-59af-bcda-528029f308f7.py", line 20, in <module>
        assert result.returncode == 0, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: .[4,2]
- RED: 5ef2491e-d0ee-5776-b228-1a74927f3904 (FEATURE-Access.md)
  intent: Invalid access exits 5, keeps the outputs produced before it, and names the offending type and key.
  return code: 1
  stdout:
    .[] | .a 3  jq: error: Pipe expression is not implemented yet
  stderr:
    --- drydock: values at failure ---
      partial = CompletedProcess(args=['./jq', '-c', '.[] | .a'], returncode=3, stdout='', stderr='jq: error: Pipe expression is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "5ef2491e-d0ee-5776-b228-1a74927f3904.py", line 14, in <module>
        assert partial.returncode == 5
               ^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError

## Post-build programmatic acceptance
- PASS: ccc148f3-7255-5f41-92e1-c780b6f3761f (FEATURE-SyntaxErrors.md)
  intent: The interpreter rejects the invalid programs of the supplied corpus at compile time.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/jq"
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
- PASS: 22c405f1-ca48-5f5d-9526-75e3574cfd4d (FEATURE-SyntaxErrors.md)
  intent: Each invalid form exits 3 with no output, even when stdin is malformed, so compilation happens first.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    '' 3 jq: error: syntax error at offset 0: program has no main expression, found end of program
    
    'def f: 1;' 3 jq: error: syntax error at offset 9: program has no main expression, found end of program
    
    '(' 3 jq: error: syntax error at offset 1: expected a term, found end of program
    
    ')' 3 jq: error: invalid character ')' at offset 0
    
    '[1' 3 jq: error: syntax error at offset 2: expected ']', found end of program
    
    ']' 3 jq: error: invalid character ']' at offset 0
    
    '(1]' 3 jq: error: invalid character ']' at offset 2
    
    '{a:1' 3 jq: error: syntax error at offset 4: expected '}', found end of program
    
    '"abc' 3 jq: error: unterminated string
    
    '"a\\(1' 3 jq: error: syntax error at offset 5: expected 'QQSTRING_INTERP_END', found end of program
    
    '~' 3 jq: error: invalid character '~' at offset 0
    
    '@' 3 jq: error: invalid character '@' at offset 0
    
    'if . then 1' 3 jq: error: syntax error at offset 11: expected 'elif', 'else' or 'end', found end of program
    
    'try . catch' 3 jq: error: syntax error at offset 11: expected a term, found end of program
    
    'break' 3 jq: error: syntax error at offset 5: expected 'BINDING', found end of program
    
    'break foo' 3 jq: error: syntax error at offset 6: expected 'BINDING', found 'IDENT'
    
    '.[' 3 jq: error: syntax error at offset 2: expected a term, found end of program
    
    '. a' 3 jq: error: syntax error at offset 2: expected end of program, found 'IDENT'
    
    '..a' 3 jq: error: syntax error at offset 2: expected end of program, found 'IDENT'
    
    '1 == 2 == 3' 3 jq: error: syntax error at offset 7: operator '==' cannot be chained, found '=='
    
    '.a = .b = .c' 3 jq: error: syntax error at offset 8: operator '=' cannot be chained, found '='
    
    '{.a:1}' 3 jq: error: syntax error at offset 1: expected an object entry, found 'FIELD'
    
    '{(.a)}' 3 jq: error: syntax error at offset 5: expected ':', found '}'
    
    '. as [] | .' 3 jq: error: syntax error at offset 6: expected a pattern, found ']'
    
    '. as {} | .' 3 jq: error: syntax error at offset 6: expected an object pattern key, found '}'
- PASS: 5a65f24d-eee6-5cb2-8190-0cde1676591d (FEATURE-Access.md)
  intent: The interpreter evaluates the field, iteration, pipe and comma forms of the access story on their declared inputs.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .foo 0 42
     
    .foo | .bar 0 42
     
    .["foo"].bar 0 42
     
    ."foo"."bar" 0 42
     
    .[] 0 1
    2
     
    1,1 0 1
    1
     
    1,. 0 1
    null
- PASS: e057a2ba-cd43-59af-bcda-528029f308f7 (FEATURE-Access.md)
  intent: Indexing and iteration keep jq's order and multiplicity, including generator keys, null input and optional forms.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .[4,2] 0 "e"
    "c"
     
    .[-2] 0 2
     
    (.a,.b)[0,1] 0 1
    3
    2
    4
     
    .foo[.baz] 0 4
     
    .[] 0 1
    2
     
    .a, .[0] 0 null
    null
     
    .[5], .[-5] 0 null
    null
     
    .[]?, .a? 0  
    .[] | .a 0 1
    2
- PASS: 5ef2491e-d0ee-5776-b228-1a74927f3904 (FEATURE-Access.md)
  intent: Invalid access exits 5, keeps the outputs produced before it, and names the offending type and key.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/1343f5cc-c6fb-4c01-89d0-21f268860b4d/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .[] | .a 5 1
     jq: error (at <stdin>:1): Cannot index number with string ("a")
    
    .[] 5  jq: error (at <stdin>:1): Cannot iterate over null (null)
    
    .a 5  jq: error (at <stdin>:1): Cannot index number with string ("a")
    
    .[0] 5  jq: error (at <stdin>:1): Cannot index object with number (0)
    
    Cannot index number with string ("zzz")

## Build summary
The build directory already has blocks 1 and 2 in place. I'll read the existing interpreter before changing anything.The evaluator is the file this block changes, so I'll read it directly.The parser already covers the full grammar from block 2, so this block mainly adds evaluation. I'll read the syntax node shapes and the postfix/pipe parsing it produces.The syntax tree gives me what I need: `Index`, `Iterate`, `Try`, `Pipe`, `Comma`, and string literals. Before editing, I'll check the existing tests for anything that pins current behaviour, and get a baseline run.Baseline is green: 357 unit tests pass, and the conformance selector `^\.$` gives 2 passes. One block-1 test, `test_other_programs_are_rejected_at_compile_time`, expects `.a`, `. | .` and `.[]` to be rejected. Those are now in scope, so that test has to change. I'll check `test_literals.py` for the same issue.Three block-1/2 tests pin forms this block now implements: `.a` in `test_cli.py`, and `1, 2` and `"x"` in `test_literals.py`. I'll look at those before changing them.I have what I need. Plan:

- **`evaluator.py`:** add field/index (with generator keys, K outer), iteration, the `?` suffix (suppresses only the operation's own error), pipe, comma, and constant strings. Everything else stays a `CompileError`.
- **Tests:** remove the now-supported forms from the block-1/2 "must be rejected" lists, and add a new test module for GEN-001 and LANG-002.

Writing the evaluator now.Now I'll update the three block-1/2 lists that pinned forms this block now evaluates. Each edit removes only entries that are now valid.Next, a quick smoke run of the programs from the acceptance criteria, before writing the test module.The access behaviour matches the spec, including partial output before a raise and the `?` scoping. Syntax errors already exit 3. Next I'll run the declared acceptance criteria themselves, as scripts outside the project tree, so the verdicts come from the spec text rather than my own tests.The one failure is the empty program `""`. FEATURE-SyntaxErrors.md, which is authoritative for LANG-002, lists an empty program as a compile error, and the acceptance criterion requires exit 3. But `compile_program` currently treats an empty program as identity. I'll find where that is decided and which tests depend on it.Nothing in the tests depends on an empty program meaning identity, but I'll confirm before changing the parser. The rule belongs in `parse_program`, where the empty body becomes `Identity` today.The block-2 parser tests (`test_empty_program_is_identity`, `test_defs_only_program_has_identity_body`) assert the opposite of the LANG-002 spec. The spec and its acceptance criterion are the fixed Definition of Done, so I'll change the parser to match and update those two tests. Let me look at them.The `compile_program` docstring still describes the old identity behaviour, so I'll correct it.Next I'll rerun all five criteria and the full unit suite.Now the project tests for this block. I'll add one module for GEN-001 that drives the evaluator directly, and one for LANG-002 that runs the real `./jq` and reads back exit status and stdout.I left a placeholder test in that file (`test_empty_generator_key_yields_nothing`), and one expected message is wrong: `.[.a]?` on `[1]` fails because `.a` is applied to the array, not to the number. I'll fix both before running anything.Now the LANG-002 module. It runs the real `./jq` and checks exit status and empty stdout, with malformed stdin so the rejection has to happen before input is read.The last test in that file only checks that stderr is non-empty, which is a text oracle the project rules say to avoid. The exit-code and stdout checks already cover the contract, so I'll remove it and run the suite.Both failures are mistakes in my test expectations, not in the evaluator:

- `.[-1.5]` truncates toward zero to `-1`, which is the last element, `3`. I had written `2`.
- In `.[]? | .a`, the `?` is on `.[]` only, so `.a` on `2` correctly raises. The case I meant to test is `.[].a?`, where the suffix sits on the field access.Unit suite is green at 469 passing, and the five acceptance scripts exit 0. I'll confirm the set of changed files against git before reporting.The access and syntax-rejection behaviour is in place, and the five declared acceptance criteria pass. I changed the empty-program rule, which overrides earlier block-2 tests, so please check that choice.

**What changed**

- **`jqlang/evaluator.py`:** implemented field access (`.foo`, `."foo"`, `.["foo"]`), indexing with negative, fractional and NaN keys, iteration over arrays and objects, pipe, comma, constant string literals, and the `?` suffix. Generator keys loop outer, targets inner. Errors use jq's message form, and outputs already produced are kept before a raise. Everything outside this scope still raises `CompileError`.
- **`jqlang/parser.py`:** a program with no main expression (empty, or only definitions) is now a compile error. This follows FEATURE-SyntaxErrors and the `""` in the `syntax-rejections` criterion. Previously it compiled to identity.
- **Tests:**
  - New `tests/test_access_gen001.py` covers GEN-001 in-process.
  - New `tests/test_syntax_lang002.py` runs `./jq` and checks exit 3 with empty stdout.
  - Updated the block-1/2 tests that pinned forms now in scope (`.a`, `.[]`, `. | .`, `1, 2`, `"x"`, and the empty-program identity tests). I removed only the entries that are now valid.

**Verification**

- `./.venv/bin/python -m pytest -q`: 469 passed, 0 failed.
- The five acceptance criteria, run as standalone scripts from `/tmp` (not added to the project), all exit 0: `access_corpus`, `access_streams`, `access_errors`, `syntax_corpus` (6 passed), `syntax_rejections`.
- Conformance slice for the access programs (`--select` on the GEN-001 selector): 10 passed, 0 failed, 0 errored. I did not run the full corpus, since the Compass reserves that for the terminal story.

**Choices you may want to revisit**

- `?` only suppresses the error of the access operation itself. Errors from the target or key still propagate, so `.a.b?` on `1` raises. `?` on anything other than a field, index or iteration stays unimplemented.
- `.[null]` on a `null` input raises rather than yielding null, because the spec only covers string and number keys.

<blueprint-decisions>
[{"spec":"FEATURE-SyntaxErrors.md","severity":"Material","subject":"Empty program and definitions-only program","decision":"The block-2 parser returned identity for an empty program and for a program holding only definitions. FEATURE-SyntaxErrors lists both as compile errors, and its acceptance criterion requires exit 3 for the empty program. I changed parse_program to raise CompileError and updated the two block-2 tests that asserted identity. If identity for an empty program is wanted for real jq compatibility, the spec and the syntax-rejections criterion must change together. Is the spec's behaviour acceptable, or should this change on replan?"}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqlang/evaluator.py
- jqlang/parser.py
- tests/test_access_gen001.py
- tests/test_syntax_lang002.py
- tests/test_cli.py
- tests/test_evaluator.py
- tests/test_literals.py
- tests/test_parser.py

SUMMARY:
GEN-001 (field access, index, iteration, optional forms, pipe and comma as ordered streams) is implemented in `jqlang/evaluator.py`. LANG-002 (syntax errors exit 3 before input is read) was already enforced by the block-2 parser; this block adds the empty-program rule and verifies the rejections. Checks run: full unit suite 469 passed; acceptance scripts `access_corpus`, `access_streams`, `access_errors`, `syntax_corpus` and `syntax_rejections` all exit 0; conformance GEN-001 slice 10 passed, 0 failed. The full conformance corpus was not run, since the Compass reserves it for the terminal story.

BLOCKERS:
- None.
