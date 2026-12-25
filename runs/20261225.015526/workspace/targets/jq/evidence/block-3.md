# Evidence: Block 3 · Service (block-3)

- block type: block
- date: 2026-12-24
- resulting state: closed/verified
- story points (combined assembled cost): 12941
- execution id: 20261225.024117.568Z-60dbbd20

## Stories built
- Decode the stream of JSON values on standard input. (JSON-001) [story]
- Tokenize jq programs. (LANG-001) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-JsonInput.md (SP 2557)
- context: ARCHITECTURE_compact.md (SP 915)
- implements: FEATURE-Lexer.md (SP 2349)

## Build directory changes
- jqi/decoder.py
- jqi/errors.py
- jqi/lexer.py
- tests/test_decoder.py
- tests/test_lexer.py

## Pre-build acceptance observation
- RED: ca3a1532-f985-504a-b5df-d0a398d15edd (FEATURE-JsonInput.md)
  intent: Successive values decode in order with their types, number spellings are kept and a byte order mark is skipped.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "ca3a1532-f985-504a-b5df-d0a398d15edd.py", line 5, in <module>
        from jqi.decoder import read_values
    ModuleNotFoundError: No module named 'jqi.decoder'
- RED: fac93602-3592-5aa9-99fb-a9380e2714e9 (FEATURE-JsonInput.md)
  intent: JSON escapes including surrogate pairs decode to the original string, and the NaN and Infinity forms are accepted.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "fac93602-3592-5aa9-99fb-a9380e2714e9.py", line 7, in <module>
        from jqi.decoder import read_values
    ModuleNotFoundError: No module named 'jqi.decoder'
- RED: 2d46cf71-6819-5361-b9a9-021b7b42b779 (FEATURE-JsonInput.md)
  intent: Malformed texts raise JsonError with the corpus position forms, and earlier values are delivered first.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "2d46cf71-6819-5361-b9a9-021b7b42b779.py", line 5, in <module>
        from jqi.decoder import JsonError, read_values
    ModuleNotFoundError: No module named 'jqi.decoder'
- RED: 59fd5702-830c-5b4b-a403-2ad0cdda4b5c (FEATURE-JsonInput.md)
  intent: Ten thousand nested containers decode and one more raises the depth-limit error.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "59fd5702-830c-5b4b-a403-2ad0cdda4b5c.py", line 5, in <module>
        from jqi.decoder import JsonError, read_values
    ModuleNotFoundError: No module named 'jqi.decoder'
- RED: 9d8b4e93-4d2a-55df-9c8d-f77ec7a96b5d (FEATURE-Lexer.md)
  intent: Keywords, names and multi-character operators split by longest match, and name tokens drop their prefixes.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "9d8b4e93-4d2a-55df-9c8d-f77ec7a96b5d.py", line 5, in <module>
        from jqi.lexer import tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'
- RED: ce432bd7-8ff0-5992-b803-562573c1a989 (FEATURE-Lexer.md)
  intent: Number literals keep their spelling and tokens record their offset and line.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "ce432bd7-8ff0-5992-b803-562573c1a989.py", line 5, in <module>
        from jqi.lexer import tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'
- RED: f9aa5fce-027a-561f-9b41-1210371cdb26 (FEATURE-Lexer.md)
  intent: Interpolation nests inside a string and escaped text decodes back to the original characters.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "f9aa5fce-027a-561f-9b41-1210371cdb26.py", line 6, in <module>
        from jqi.lexer import tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'
- RED: 220b2a99-c8b5-599a-ad8f-ea32832cdf20 (FEATURE-Lexer.md)
  intent: A comment continues past a newline only after an odd number of backslashes.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "220b2a99-c8b5-599a-ad8f-ea32832cdf20.py", line 5, in <module>
        from jqi.lexer import tokenize
    ModuleNotFoundError: No module named 'jqi.lexer'
- RED: 8440e65c-9c6d-5a79-b792-059ec6aee734 (FEATURE-Lexer.md)
  intent: Invalid characters, mismatched closers and invalid escapes are compile errors.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "8440e65c-9c6d-5a79-b792-059ec6aee734.py", line 5, in <module>
        from jqi.errors import CompileError
    ModuleNotFoundError: No module named 'jqi.errors'

## Post-build programmatic acceptance
- PASS: ca3a1532-f985-504a-b5df-d0a398d15edd (FEATURE-JsonInput.md)
  intent: Successive values decode in order with their types, number spellings are kept and a byte order mark is skipped.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: fac93602-3592-5aa9-99fb-a9380e2714e9 (FEATURE-JsonInput.md)
  intent: JSON escapes including surrogate pairs decode to the original string, and the NaN and Infinity forms are accepted.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 2d46cf71-6819-5361-b9a9-021b7b42b779 (FEATURE-JsonInput.md)
  intent: Malformed texts raise JsonError with the corpus position forms, and earlier values are delivered first.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 59fd5702-830c-5b4b-a403-2ad0cdda4b5c (FEATURE-JsonInput.md)
  intent: Ten thousand nested containers decode and one more raises the depth-limit error.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 9d8b4e93-4d2a-55df-9c8d-f77ec7a96b5d (FEATURE-Lexer.md)
  intent: Keywords, names and multi-character operators split by longest match, and name tokens drop their prefixes.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: ce432bd7-8ff0-5992-b803-562573c1a989 (FEATURE-Lexer.md)
  intent: Number literals keep their spelling and tokens record their offset and line.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: f9aa5fce-027a-561f-9b41-1210371cdb26 (FEATURE-Lexer.md)
  intent: Interpolation nests inside a string and escaped text decodes back to the original characters.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 220b2a99-c8b5-599a-ad8f-ea32832cdf20 (FEATURE-Lexer.md)
  intent: A comment continues past a newline only after an odd number of backslashes.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 8440e65c-9c6d-5a79-b792-059ec6aee734 (FEATURE-Lexer.md)
  intent: Invalid characters, mismatched closers and invalid escapes are compile errors.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
Block 2 is in place and its 109 tests pass. Block 3 adds the JSON decoder (JSON-001) and the lexer (LANG-001). The lexer needs `jqi/errors.py`, which doesn't exist yet. I'll write the decoder first, then the lexer.Now the lexer. It follows `lexer.l`: each step tries every rule active in the current start state, takes the longest match, and breaks ties by rule order.Both modules are written. Next, tests in the project's style: each declared acceptance assertion, plus finer cases. Every oracle is a returned value or a raised error type, not message text.Two failures, and they're different in kind:

1. **Decoder bug (mine):** for `{'a': 123}` the spec expects the string-literal diagnostic on the bare token `'a'`, with the column at the `:`. My object-key path rejected `'` immediately, so it reported "Object keys must be strings" at column 2. Fix: in key position, read a bare token and let the scalar validation report it.
2. **Test bug (mine):** the lexer splits the text into several QQSTRING_TEXT runs, exactly as `lexer.l` does. The test should compare the joined text, not per-token values.Now I'll rerun the suite. I'll also run the declared acceptance assertions verbatim from the specs, as standalone scripts outside the project tree, since they are the Definition of Done.All 263 tests pass, and all nine declared acceptance scripts pass verbatim. Last, I'll confirm the changed files and that `sources/` is untouched.RESULT: SUCCESS

FILES CHANGED:
- jqi/decoder.py
- jqi/lexer.py
- jqi/errors.py
- tests/test_decoder.py
- tests/test_lexer.py

SUMMARY:
Block 3 implements JSON-001 (JSON input) and LANG-001 (lexer), both standard library only.

- **`jqi/decoder.py`**: `read_values(text)` is a lazy generator, so values before a malformed part are delivered first. Parsing is iterative with an explicit stack, and the nesting limit is 10000. Numbers are `JNum` values that keep their source spelling. `NaN`, `nan`, `-NaN`, `-nan`, `Infinity` and `-Infinity` are accepted, and a payload such as `NaN1` is rejected. Surrogate pairs decode to one code point, an unpaired low surrogate becomes U+FFFD, and an unpaired high surrogate is an error. Errors take the form `<reason> at line L, column C (while parsing '<text>')`, with ` at EOF` at end of text. `decode_json_string` is also public, for the lexer's escape rule.
- **`jqi/lexer.py`**: `tokenize(program)` mirrors `sources/lexer.l`. For each step it takes the longest match among the rules active in the current start state, with ties going to the earlier rule. A state stack handles brackets, interpolation, strings and comments. Invalid characters, mismatched closers and invalid escapes raise `CompileError`.
- **`jqi/errors.py`**: a minimal `CompileError`, which the lexer needs. I did not add `JqError` because no story in this block uses it.

Verification, run in this session:
- `.venv/bin/python -m pytest -q`: **263 passed**, 0 failed. This includes the 109 tests from block 2.
- The nine declared acceptance scripts (input-stream-values, input-strings-and-specials, input-errors, input-depth-limit, lexer-tokens, lexer-literals-and-positions, lexer-strings, lexer-comments, lexer-rejections) were run verbatim outside the project tree. All pass.
- `sources/` has no changes.
- I did not run the conformance harness. This block's criteria are unit-level, and the corpus runs only in the terminal story.

Two bugs were caught and fixed during the run. A bare `'a'` in key position now reports the string-literal diagnostic at the `:`, as the spec's example requires. A test that assumed one QQSTRING_TEXT token per run was corrected to join the text, which is how `lexer.l` splits it.

Choices I made where the spec left room:
- The decoder's "other malformed" reasons are short wordings of my own, such as "Expected separator or ']' after value", "Unfinished string" and "Unpaired UTF-16 surrogate". Callers should check the error type, not the wording.
- The lexer raises `CompileError` as soon as it meets an invalid character, instead of emitting an INVALID token for the parser to reject. The result is the same compile failure.

<blueprint-decisions>
[{"spec":"FEATURE-JsonInput.md","severity":"Low","subject":"Wording of non-corpus malformed-input reasons","decision":"The spec fixes the reasons for numeric, literal and string-literal tokens and the EOF/column rules. For other malformed input (separators, keys, escapes, control characters, surrogates, unfinished text) I chose short reasons of my own. Callers should rely on JsonError, not on that wording. Acceptable as is?"},{"spec":"FEATURE-Lexer.md","severity":"Low","subject":"Invalid character raises CompileError immediately","decision":"lexer.l returns INVALID_CHARACTER as a token for the parser to reject. I raise CompileError from the lexer at once, which gives the same compile failure (exit 3) without a parser. Acceptable, or should it emit a token for the parser to report?"}]
</blueprint-decisions>

RESULT: SUCCESS
