# Evidence: Block 5 · Service (block-5)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 9698
- execution id: 20261225.163251.482Z-22aa12b1

## Stories built
- Reject statically invalid programs, including module metadata and import grammar rules. (LANG-003) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-StaticChecks.md (SP 2030)
- context: ARCHITECTURE_compact.md (SP 663)

## Build directory changes
- jqi/checks.py
- tests/test_checks.py

## Pre-build acceptance observation
- RED: 5990891f-110a-537f-8253-8722e5c4752f (FEATURE-StaticChecks.md)
  intent: The compile-failure programs of the corpus are rejected by parsing or checking.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "5990891f-110a-537f-8253-8722e5c4752f.py", line 4, in <module>
        from jqi.checks import check
    ModuleNotFoundError: No module named 'jqi.checks'
- RED: ae525c7d-cd2b-5d37-909f-26dc138b9b48 (FEATURE-StaticChecks.md)
  intent: Undefined or out-of-scope functions, variables and labels are rejected.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "ae525c7d-cd2b-5d37-909f-26dc138b9b48.py", line 4, in <module>
        from jqi.checks import check
    ModuleNotFoundError: No module named 'jqi.checks'
- RED: f01d48cb-24e3-5970-9663-5cf5a8d65adc (FEATURE-StaticChecks.md)
  intent: Recursion, parameters, closures, supplied globals and runtime-only errors compile.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "f01d48cb-24e3-5970-9663-5cf5a8d65adc.py", line 4, in <module>
        from jqi.checks import check
    ModuleNotFoundError: No module named 'jqi.checks'
- RED: c68aa0d5-a951-5f3a-a137-bcae698e4eab (FEATURE-StaticChecks.md)
  intent: Valid import and include directives are rejected without opening any file.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "c68aa0d5-a951-5f3a-a137-bcae698e4eab.py", line 6, in <module>
        from jqi.checks import check
    ModuleNotFoundError: No module named 'jqi.checks'

## Post-build programmatic acceptance
- PASS: 5990891f-110a-537f-8253-8722e5c4752f (FEATURE-StaticChecks.md)
  intent: The compile-failure programs of the corpus are rejected by parsing or checking.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: ae525c7d-cd2b-5d37-909f-26dc138b9b48 (FEATURE-StaticChecks.md)
  intent: Undefined or out-of-scope functions, variables and labels are rejected.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: f01d48cb-24e3-5970-9663-5cf5a8d65adc (FEATURE-StaticChecks.md)
  intent: Recursion, parameters, closures, supplied globals and runtime-only errors compile.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: c68aa0d5-a951-5f3a-a137-bcae698e4eab (FEATURE-StaticChecks.md)
  intent: Valid import and include directives are rejected without opening any file.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
I'll start by inspecting the build directory and the existing application files.The output was large, so I'll read the key modules directly, starting with the AST nodes and the lexer's error type.Next, the parser, since the checks consume the nodes it produces. I need to see how it builds `Program`, `Import`, object keys, and patterns.The parser already rejects literal non-string keys and resolves no names, so the checks module needs to handle folded keys, scope, labels, and module/import metadata. Before designing it, I'll check the lexer's literal values, the existing test style, and the `Number` type.I have what I need for the design. Before writing anything, I'll record a baseline of the existing test suite.Baseline is green: 325 passed. My plan is a new `jqi/checks.py` with:

- A lexical scope walk (functions by name and arity, variables, labels) that follows the spec's visibility rules.
- A constant folder that decides constness, including the spec's rule that division or remainder by zero does not fold.
- Checks on object keys, module metadata, and imports, with no file access.

I'll write the module first.The module is written. Next I'll run the four declared acceptance assertions from the spec. I'm feeding them over stdin so no scratch files land outside the build directory.All four declared assertions pass. Next I'll add a test module that mirrors those assertions and adds finer coverage for folding, scope edge cases, and the no-file-access guarantee.Reading the test file back before running it, I see several mistakes: one scope test asserts the wrong result (`g` can see `f` defined earlier), a few tests use `or`/`in` string checks that can't fail meaningfully, one import test uses a syntax error instead of the non-constant path case, and a couple of lines are garbled. I'll rewrite the file with each case stated explicitly.Now I'll run the new test module and then the whole suite.All 106 new tests pass and the full suite is green at 431. Last, I'll confirm which files changed, to make sure nothing under `sources/` was touched and nothing outside the build directory was written.The static checks are in place. The four declared acceptance assertions pass, and the full suite is green at 431 tests (325 existing plus 106 new).

I added two files and changed nothing else:

- **`jqi/checks.py`**: `check(program, functions, variables)` raises `CompileError` for statically invalid programs.
  - **Scope**: functions are checked by name and arity, variables and labels by lexical visibility, following the spec's rules.
  - **Constants**: a folder decides constness. Division or remainder by zero never folds, and neither does `Neg`.
  - **Keys and metadata**: a folded non-string object key is rejected. Module metadata must be a constant object.
  - **Imports**: every `import` and `include` is rejected. The path and metadata are validated first, so the diagnostic is accurate.
  - **File access**: no file is ever opened.
- **`tests/test_checks.py`**: mirrors the four declared assertions and adds finer tests for scope edges, folding, and metadata. Each test reads back the accept/reject outcome, not message text.

Decisions I made where the spec was silent:

- Comparisons fold for any pair of constants, using jq's type order. This is needed so that `module {a: 1 == 1}` counts as constant.
- NaN orders below every number, and `NaN == NaN` is false. Neither choice changes any accept/reject outcome in this block.

Not covered here:

- The corpus compile-failure cases are not run through the `jq` executable yet. The spec defers them until the executable exists.
- Unknown `@format` names are not rejected. The spec doesn't mention them, so I left them for a later block.

RESULT: SUCCESS

FILES CHANGED:
- jqi/checks.py
- tests/test_checks.py

SUMMARY:
Implemented `jqi.checks.check` (lexical name resolution, constant folding, object-key and module/import metadata checks, no file access). Added `tests/test_checks.py` with 106 tests.

Checks run:
- Four spec acceptance assertions (`checks-corpus-rejections`, `checks-scoping`, `checks-accepts`, `checks-imports`), run via stdin: all OK.
- `.venv/bin/python -m pytest -q tests/test_checks.py`: 106 passed.
- `.venv/bin/python -m pytest -q`: 431 passed (325 pre-existing).

<blueprint-decisions>
[{"spec":"FEATURE-StaticChecks.md","severity":"Low","subject":"Comparison folding and NaN ordering","decision":"The spec says folding covers comparisons but does not define them for arbitrary constants. I fold comparisons of any two constants using jq's type order, with NaN ordered below every number and NaN equal to nothing. Neither choice changes any accept/reject outcome in this block. Is that acceptable?"}]
</blueprint-decisions>

BLOCKERS:
- None.
