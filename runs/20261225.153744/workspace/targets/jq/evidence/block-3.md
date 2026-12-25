# Evidence: Block 3 · Service (block-3)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 9725
- execution id: 20261225.162433.504Z-0b11b0a9

## Stories built
- Tokenize jq programs, including comments, strings, escapes and interpolation. (LANG-001) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Lexer.md (SP 2081)
- context: ARCHITECTURE_compact.md (SP 663)

## Build directory changes
- jqi/lexer.py
- tests/test_lexer.py

## Pre-build acceptance observation
- RED: 3e3a63f2-1320-5ce4-80a9-0532539932d9 (FEATURE-Lexer.md)
  intent: Multi-character operators, bindings, fields and literals are tokenized by longest match.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "3e3a63f2-1320-5ce4-80a9-0532539932d9.py", line 4, in <module>
        from jqi.lexer import tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'
- RED: 51f46f61-727f-5f94-971c-234cf5f1095f (FEATURE-Lexer.md)
  intent: Keywords, identifiers, qualified names, fields, bindings and formats are told apart.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "51f46f61-727f-5f94-971c-234cf5f1095f.py", line 4, in <module>
        from jqi.lexer import tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'
- RED: 8a4a6534-f74f-5139-a419-0691f8107a0a (FEATURE-Lexer.md)
  intent: Nested interpolation and escapes produce the string token sequence with decoded text.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "8a4a6534-f74f-5139-a419-0691f8107a0a.py", line 4, in <module>
        from jqi.lexer import tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'
- RED: 6ebcd494-2334-5533-91e0-f6d4301f85db (FEATURE-Lexer.md)
  intent: An odd number of trailing backslashes continues a comment and an even number does not.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "6ebcd494-2334-5533-91e0-f6d4301f85db.py", line 4, in <module>
        from jqi.lexer import tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'
- RED: 672c9ecb-3bf6-57dc-a783-099eb61ccc74 (FEATURE-Lexer.md)
  intent: Invalid escapes raise CompileError and a mismatched closer is an invalid character.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "672c9ecb-3bf6-57dc-a783-099eb61ccc74.py", line 4, in <module>
        from jqi.lexer import CompileError, tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'
- RED: 31729812-f350-56b9-8baf-8476c2479092 (FEATURE-Lexer.md)
  intent: Tokens carry offsets and line numbers for later stages.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "31729812-f350-56b9-8baf-8476c2479092.py", line 4, in <module>
        from jqi.lexer import tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'

## Post-build programmatic acceptance
- PASS: 3e3a63f2-1320-5ce4-80a9-0532539932d9 (FEATURE-Lexer.md)
  intent: Multi-character operators, bindings, fields and literals are tokenized by longest match.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 51f46f61-727f-5f94-971c-234cf5f1095f (FEATURE-Lexer.md)
  intent: Keywords, identifiers, qualified names, fields, bindings and formats are told apart.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 8a4a6534-f74f-5139-a419-0691f8107a0a (FEATURE-Lexer.md)
  intent: Nested interpolation and escapes produce the string token sequence with decoded text.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 6ebcd494-2334-5533-91e0-f6d4301f85db (FEATURE-Lexer.md)
  intent: An odd number of trailing backslashes continues a comment and an even number does not.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 672c9ecb-3bf6-57dc-a783-099eb61ccc74 (FEATURE-Lexer.md)
  intent: Invalid escapes raise CompileError and a mismatched closer is an invalid character.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 31729812-f350-56b9-8baf-8476c2479092 (FEATURE-Lexer.md)
  intent: Tokens carry offsets and line numbers for later stages.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
I'll start by looking at the build directory and the existing state of the application.The lexer spec names `sources/lexer.l` as the authority, so I'll read it in full now, at build time.I have the full lexer rule set. Next I need the JSON reader's `parse_value` contract (used to decode escapes) and the existing test style.Before writing anything I'll record the baseline: the existing test suite and the block's acceptance checks against the current code (they should fail, since `jqi.lexer` doesn't exist yet).Baseline is green (59 tests). The `jsonio` decoder behaves as the spec requires: it rejects `\v`, `\ `, and `\u12`, and decodes surrogate pairs. I'm writing `jqi/lexer.py` as a direct port of the `lexer.l` rules: the same regexes, the same rule order for tie-breaks, and the same inclusive/exclusive start-state behaviour.I left a placeholder condition (`or True`) and an unused constant in the `enter` branch. Cleaning those up before testing.Next, the test file. The six declared acceptance checks go in verbatim as named tests, followed by finer tests for each rule. Every test reads back `tokenize()` output and compares it to expected values.One test I just wrote is sloppy: the lone-backslash case uses an `or` and a helper, so it can't fail cleanly. I'll split that case out into its own test.All three failures are errors in my test expectations, not the lexer. Working through what `lexer.l` actually does:

1. `"a\tb\n"`: the `b` between the two escapes is plain text, so flex yields `a`, `\t`, `b`, `\n`. Only *adjacent* escapes merge. The test should use `\t\n`.
2. `"\(1]"`: the `]` is invalid and doesn't pop, so the `"` that follows opens a new string (flex does the same). The test should check an interpolation that continues after the bad closer.
3. `"a\tb"`: three text tokens, `a`, `\t`, `b`. My expected slice was wrong.

Correcting the three expectations:Now the full suite, plus the six declared acceptance checks run verbatim as standalone scripts (the way Drydock executes them), not just my copies of them.All 209 tests pass (the 59 existing plus the new lexer tests), and the six declared checks pass when run verbatim. Last, I'll confirm which files changed and that nothing under `sources/` was touched.The lexer for LANG-001 is in place and every declared assertion passes when run verbatim. Nothing under `sources/` was touched.

**Files changed**
- `jqi/lexer.py` (new): `tokenize(source) -> list[Token]` and `CompileError`.
- `tests/test_lexer.py` (new): 150 tests.

**Checks run**
- `.venv/bin/python -m pytest -q`: 209 passed (59 existing, 150 new).
- The six declared `lexer-*` assertions, run as standalone scripts: all `ok`.
- Not run: the conformance harness. The story's criterion is conformance through `./jq`, but the launcher still exits 2 on every invocation, so no corpus case can run yet. That check belongs to a later block.

**How it's built**
- The rules are a direct port of `sources/lexer.l`: same regexes, same order, longest match with the earlier rule winning ties. I read `lexer.l` at build time only. The module does not read it at run time.
- Start states mirror flex. Code rules apply in the inclusive states, and string and comment states are exclusive.
- Escape runs are decoded with `jqi.jsonio.parse_value`. A `JqError` there becomes `CompileError`.
- Mismatched closers yield `INVALID_CHARACTER` and do not pop the state, as in `lexer.l`.

**Decisions I made**
- An unterminated string (`"abc`) is not a lexer error. It yields `QQSTRING_TEXT` and then `EOF`, and the parser rejects it. That matches flex. Recorded as a Low decision for FEATURE-Lexer.md.
- Non-ASCII characters outside strings are `INVALID_CHARACTER` one character at a time, not one byte at a time as in flex.

RESULT: SUCCESS

FILES CHANGED:
- jqi/lexer.py
- tests/test_lexer.py

SUMMARY:
Implemented `jqi.lexer.tokenize` and `CompileError` as a port of `sources/lexer.l`, covering longest-match tokenization, keywords vs identifiers, module-qualified names, FIELD/BINDING/FORMAT/LITERAL tokens, multi-character operators, string interpolation with nesting, escape decoding via JSON rules, comments with odd-backslash continuation, and line/offset positions. The six declared `lexer-*` acceptance assertions pass when run verbatim. The full pytest suite passes (209 tests). The conformance harness was not run because `./jq` cannot execute programs until later blocks.

<blueprint-decisions>
[{"spec":"FEATURE-Lexer.md","severity":"Low","subject":"Unterminated string literal","decision":"The lexer does not raise on an unterminated string. It emits QQSTRING_TEXT for the remaining text and then EOF, which matches flex's behaviour, and leaves rejection to the parser. Acceptable, or should the lexer raise CompileError here?"}]
</blueprint-decisions>
