# Evidence: Block 4 · Service (block-4)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 11980
- execution id: 20261225.162748.579Z-bce37bf1

## Stories built
- Parse every jq syntactic form into an AST with the grammar's precedence. (LANG-002) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Parser.md (SP 4253)
- context: ARCHITECTURE_compact.md (SP 663)

## Build directory changes
- jqi/nodes.py
- jqi/parser.py
- tests/test_parser.py

## Pre-build acceptance observation
- RED: ac18e99c-c43d-55cc-a1f5-83a9982d34c5 (FEATURE-Parser.md)
  intent: One expression using every binary level nests in grammar order, with correct associativity.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "ac18e99c-c43d-55cc-a1f5-83a9982d34c5.py", line 4, in <module>
        from jqi.nodes import Alternative, And, Assign, BinOp, Comma, Identity, Index, Literal, Or, Pipe
    ModuleNotFoundError: No module named 'jqi.nodes'
- RED: 8fd8adfe-6025-5904-b54e-78ad1afd55b6 (FEATURE-Parser.md)
  intent: def, as and label extend rightwards, and try and unary minus take single terms.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "8fd8adfe-6025-5904-b54e-78ad1afd55b6.py", line 4, in <module>
        from jqi.nodes import Alternative, BinOp, Bind, Break, Call, Comma, Def, Identity, Label, Literal, Neg, Pipe, Try, Var, VarPattern
    ModuleNotFoundError: No module named 'jqi.nodes'
- RED: 825deeca-b128-5cfe-a517-36ba7f2ead7d (FEATURE-Parser.md)
  intent: Chained field, index, slice and iteration suffixes keep their order and optional flags.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "825deeca-b128-5cfe-a517-36ba7f2ead7d.py", line 4, in <module>
        from jqi.nodes import Identity, Index, Iterate, Literal, Neg, Slice, Var
    ModuleNotFoundError: No module named 'jqi.nodes'
- RED: 059e4f01-bc92-53a8-b0d1-7da9e5577e65 (FEATURE-Parser.md)
  intent: A format applies to interpolations only, and constant strings are single literals.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "059e4f01-bc92-53a8-b0d1-7da9e5577e65.py", line 4, in <module>
        from jqi.nodes import BinOp, Format, Identity, Index, Literal, Pipe
    ModuleNotFoundError: No module named 'jqi.nodes'
- RED: 7bd7d153-d690-5299-ab69-9a03b6818041 (FEATURE-Parser.md)
  intent: Every object key form, including shorthands, keywords and $__loc__ with its line, is parsed.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "7bd7d153-d690-5299-ab69-9a03b6818041.py", line 4, in <module>
        from jqi.nodes import Identity, Index, Literal, Object, Pipe, Var
    ModuleNotFoundError: No module named 'jqi.nodes'
- RED: 3d97b2cb-15c4-5595-87f5-962117b30ef7 (FEATURE-Parser.md)
  intent: Destructuring alternatives, reduce, foreach and elif chains build their nodes.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "3d97b2cb-15c4-5595-87f5-962117b30ef7.py", line 4, in <module>
        from jqi.nodes import ArrayPattern, Bind, Foreach, Identity, If, Iterate, Literal, ObjectPattern, ObjectPatternEntry, Reduce, Var, VarPattern
    ModuleNotFoundError: No module named 'jqi.nodes'
- RED: 198bd63a-b86c-5506-8562-96cc638af458 (FEATURE-Parser.md)
  intent: Module directives, value parameters and definition-only libraries are parsed.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "198bd63a-b86c-5506-8562-96cc638af458.py", line 4, in <module>
        from jqi.nodes import Identity, Import, Literal, Object, Param
    ModuleNotFoundError: No module named 'jqi.nodes'
- RED: 2c618bfa-a640-572f-b63b-e5d090a414d1 (FEATURE-Parser.md)
  intent: Syntactically invalid programs raise CompileError.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "2c618bfa-a640-572f-b63b-e5d090a414d1.py", line 5, in <module>
        from jqi.parser import parse
    ModuleNotFoundError: No module named 'jqi.parser'

## Post-build programmatic acceptance
- PASS: ac18e99c-c43d-55cc-a1f5-83a9982d34c5 (FEATURE-Parser.md)
  intent: One expression using every binary level nests in grammar order, with correct associativity.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 8fd8adfe-6025-5904-b54e-78ad1afd55b6 (FEATURE-Parser.md)
  intent: def, as and label extend rightwards, and try and unary minus take single terms.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 825deeca-b128-5cfe-a517-36ba7f2ead7d (FEATURE-Parser.md)
  intent: Chained field, index, slice and iteration suffixes keep their order and optional flags.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 059e4f01-bc92-53a8-b0d1-7da9e5577e65 (FEATURE-Parser.md)
  intent: A format applies to interpolations only, and constant strings are single literals.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 7bd7d153-d690-5299-ab69-9a03b6818041 (FEATURE-Parser.md)
  intent: Every object key form, including shorthands, keywords and $__loc__ with its line, is parsed.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 3d97b2cb-15c4-5595-87f5-962117b30ef7 (FEATURE-Parser.md)
  intent: Destructuring alternatives, reduce, foreach and elif chains build their nodes.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 198bd63a-b86c-5506-8562-96cc638af458 (FEATURE-Parser.md)
  intent: Module directives, value parameters and definition-only libraries are parsed.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 2c618bfa-a640-572f-b63b-e5d090a414d1 (FEATURE-Parser.md)
  intent: Syntactically invalid programs raise CompileError.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
I'll start by checking the build directory's current state and the existing block-1 and block-2 modules.Block 1 and 2 modules and the block-3 lexer are present. Next I'll read the lexer, since the parser consumes its tokens, and the grammar.The grammar is clear. Before writing code, I'll check the existing test style so the new tests match it.The existing suite is green (209 passed). I'll write the AST node module first, then the parser.Next, the parser: a recursive-descent implementation with one function per precedence level, mirroring `parser.y`.The parser is written. Before writing the test file, I'll run each declared acceptance-criterion script verbatim from the spec, outside the application tree, to see whether they pass.All eight declared acceptance scripts pass verbatim. Next I'll check the parser against the real corpus: every non-`%%FAIL` program in `jq.test` should parse. I'll read the harness's case structure first.My script read the wrong attribute name, so the "fail" column is wrong. I'll rerun using `expect_failure`.All 550 corpus programs' valid forms parse: 0 valid programs were rejected, and all 8 `%%FAIL` cases with syntax errors are rejected. The 11 accepted-but-should-fail cases are mostly static checks (undefined variables and labels, constant-ness of `module`/`include`). One group is a parse-time rule in `parser.y`: a directly written constant non-string object key such as `{(0):1}` is rejected by `check_object_key`. I'll add that check to the parser, since the grammar enforces it there.Now the project test suite for the parser. It includes the declared acceptance checks, plus finer tests for each syntactic form, the precedence rules, and the error paths. Each test parses and compares the resulting AST.Two test lines need fixing before I run anything. `1.a` lexes as the number `1.` followed by an identifier, the same as upstream flex, so I'll use `(1).a` instead. The empty-program test also has a tautological assertion that I'll remove.Now I'll run the new parser tests together with the existing suite, using the project's declared runner.The failure is my test's mistake, not the parser's: `..a` has no field suffix token, and upstream jq rejects it too. I'll drop that assertion.All 325 tests pass, including the 116 new parser tests and the corpus sweep. The eight declared acceptance scripts also pass again. Last, I'll confirm which files changed.The parser is built: `jqi/parser.py` and `jqi/nodes.py`. All eight declared acceptance scripts pass when run verbatim, and the project suite is green at 325 tests (209 existing, 116 new). I didn't run the full conformance corpus, since that needs the interpreter and belongs to later blocks.

**What's in it**

- `jqi/nodes.py` defines the AST node types from the spec as frozen dataclasses.
- `jqi/parser.py` is a recursive-descent parser with one function per precedence level, following `sources/parser.y`. It covers every suffix form, both string-interpolation forms, object and pattern keys, `reduce`/`foreach`, `if`/`elif`/`else`, `try`/`catch`, labels, `def`, `$__loc__`, and `module`/`import`/`include`.
- Every syntax error raises `jqi.lexer.CompileError`.
- `tests/test_parser.py` has the declared acceptance checks, one test per form and precedence rule, the error paths, and a sweep of the staged corpus: all valid programs parse and every `%%FAIL` syntax case is rejected.

I read the corpus sweep as a check of valid programs only. Nothing else in the corpus was run.

**Choices I made that you may want to change**

- A program that holds only definitions gets `body=None`, as the spec says. Those definitions are still parsed, so their syntax errors are caught, but they are then dropped. A later static check that needs to see them, for example undefined function names, won't have them. Severity: Material.
- A parenthesised key that is a literal non-string (`{(0):1}`, `{(null):1}`) is rejected at parse time, because `parser.y` rejects it there. Keys that only fold to a constant, such as `{(1+2):3}`, are left to static checks. Severity: Low.
- Excessive nesting that would overflow Python's recursion limit is reported as `CompileError`, not a crash. Severity: Low.

**Not covered here**

Eleven corpus cases are rejected by upstream jq but not by this parser. They are not syntax errors, so they belong to the static-check block: undefined `$` variables and labels, non-constant `module`/`include`/`import` metadata, and the module-loader case.

`jq`'s launcher is unchanged, and the interpreter still exits 2.

RESULT: SUCCESS

FILES CHANGED:
- jqi/nodes.py
- jqi/parser.py
- tests/test_parser.py

SUMMARY:
Implemented the jq parser (`jqi.parser.parse`, `parse_library`) and AST nodes (`jqi.nodes`) per FEATURE-Parser.md and sources/parser.y. All eight declared acceptance scripts pass verbatim; `pytest -q` reports 325 passed. Verified against the staged corpus: no valid program is rejected, and all syntax-level `%%FAIL` cases are rejected. Static-check cases are out of scope for this block.

<blueprint-decisions>
[{"spec":"FEATURE-Parser.md","severity":"Material","subject":"Definition-only programs","decision":"Options were: (a) body=None and drop the definitions, or (b) keep them as a Def chain with rest=None as body. I implemented (a) because the spec says body is None when there are only definitions. The cost is that a definitions-only program keeps no AST for static checks. Is that acceptable, or should the definitions be retained on replan?"},{"spec":"FEATURE-Parser.md","severity":"Low","subject":"Constant object-key check","decision":"parser.y rejects non-string constant keys at parse time, so I reject literal non-string keys in object and pattern keys. Keys that only fold to a constant, such as (1+2), are left to static checks, since the parser does no folding. Acceptable?"}]
</blueprint-decisions>
