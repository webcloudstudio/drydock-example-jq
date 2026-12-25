# Evidence: Block 4 · Service (block-4)

- block type: block
- date: 2026-12-24
- resulting state: closed/verified
- story points (combined assembled cost): 11446
- execution id: 20261225.024505.448Z-a8f7f2ef

## Stories built
- Parse tokens into an abstract syntax tree. (LANG-002) [story]

## Acceptance tooling authorization
- FEATURE-Parser.md#d7dfd0d7-8465-56e7-bc3b-a981e315fb33: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-Parser.md#19faa735-7c0d-5228-a694-cf9e40dfc5c6: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-Parser.md#233e8047-f553-556d-8cec-4c0fffcec9f7: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Parser.md (SP 3566)
- context: ARCHITECTURE_compact.md (SP 915)

## Build directory changes
- jqi/parser.py
- tests/test_parser.py

## Pre-build acceptance observation
- RED: d7dfd0d7-8465-56e7-bc3b-a981e315fb33 (FEATURE-Parser.md)
  intent: Operator precedence and associativity follow parser.y. Each program mixes adjacent levels so a wrong binding changes the root node.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "d7dfd0d7-8465-56e7-bc3b-a981e315fb33.py", line 1, in <module>
        from jqi.parser import parse
    ModuleNotFoundError: No module named 'jqi.parser'
- RED: 19faa735-7c0d-5228-a694-cf9e40dfc5c6 (FEATURE-Parser.md)
  intent: Suffixes, slices, objects, keywords, control forms, definitions and destructuring alternatives produce the declared node shapes.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "19faa735-7c0d-5228-a694-cf9e40dfc5c6.py", line 1, in <module>
        from jqi.parser import parse
    ModuleNotFoundError: No module named 'jqi.parser'
- RED: 233e8047-f553-556d-8cec-4c0fffcec9f7 (FEATURE-Parser.md)
  intent: Syntax errors and the module grammar checks raise the compile error, while valid directives parse.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "233e8047-f553-556d-8cec-4c0fffcec9f7.py", line 2, in <module>
        from jqi.parser import parse
    ModuleNotFoundError: No module named 'jqi.parser'

## Post-build programmatic acceptance
- PASS: d7dfd0d7-8465-56e7-bc3b-a981e315fb33 (FEATURE-Parser.md)
  intent: Operator precedence and associativity follow parser.y. Each program mixes adjacent levels so a wrong binding changes the root node.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 19faa735-7c0d-5228-a694-cf9e40dfc5c6 (FEATURE-Parser.md)
  intent: Suffixes, slices, objects, keywords, control forms, definitions and destructuring alternatives produce the declared node shapes.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 233e8047-f553-556d-8cec-4c0fffcec9f7 (FEATURE-Parser.md)
  intent: Syntax errors and the module grammar checks raise the compile error, while valid directives parse.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
I'll start by checking the working directory and the current state of the files this block touches.The lexer exists and its token kinds are clear. Next I'll read the grammar authority, `parser.y`, and the rest of the lexer tests for string token shapes.I have what I need from the spec, the lexer, and `parser.y`. Before writing, I'm checking the lexer's token shapes against the parser's needs by running it on the tricky inputs.The lexer produces the token shapes I expected, and the existing 263 tests pass. Now I'll write the parser: one recursive-descent function per precedence level in `parser.y`, with the node classes from the spec.The parser is written. The `JNum` import is unused, so I'm removing it, then smoke-testing the spec's tricky inputs before writing the test file.All of the spec's acceptance inputs produce the declared shapes. Now I'll write `tests/test_parser.py`: the three acceptance assertions as declared, then finer tests named for behavior. Each test compares the returned tree to an expected value.All 151 parser tests pass. Next I'll run the full project suite to confirm nothing earlier broke, and check that only the two intended files changed.The parser is in place and the full suite is green (414 passed: 263 existing plus 151 new). Only the two new files were written; `sources/` is untouched.

RESULT: SUCCESS

FILES CHANGED:
- jqi/parser.py
- tests/test_parser.py

SUMMARY:
- **`jqi/parser.py`** adds `parse(source) -> Node`. It tokenizes with `jqi.lexer.tokenize` and builds the tree by recursive descent, with one function per precedence level in `sources/parser.y`. Operator precedence and associativity follow that file. The node classes match the FEATURE-Parser tree table, with tuples for sequences. Every lexical or syntax failure raises `jqi.errors.CompileError`. The module never touches the filesystem.
- Covered: `def`, `label`/`break`, `as` with `?//` patterns, pipe and comma, `//`, assignments, boolean and comparison operators, arithmetic, unary minus, all suffix forms (including `?`), slices, object construction with its shorthands, `reduce`, `foreach`, `if`/`elif`, `try`/`catch`, formats and interpolated strings, `$__loc__`, and the `module`/`import`/`include` grammar with constant-metadata checks.
- **`tests/test_parser.py`** has 151 tests. The three declared acceptance blocks (`parser-precedence`, `parser-term-forms`, `parser-rejects`) are included as written. The other tests are named for behavior and compare whole returned trees to expected trees.
- Checks run: `.venv/bin/python -m pytest -q tests/test_parser.py` gave 151 passed. `.venv/bin/python -m pytest -q` gave 414 passed. No `jq` executable exists yet, so no conformance `--select` run applies to this block.

Choices I made where the spec was silent, so you can redirect them:
- **Empty program is a compile error.** The grammar requires a main query, and a program of only definitions is rejected as the spec says.
- **Format with no interpolation is a plain `Literal`.** `@base64 "x"` yields `Literal("x")` because upstream applies no format to constant text.
- **Constant metadata.** I count literals, `[]`, objects with constant keys and values, and `BinOp`/`And`/`Or`/`Alternative`/`Negate` over constants as constant. Non-string key rejection is left to LANG-003, as the spec says.
- **Names not fixed by the spec.** `Import`, `ObjectEntry`, `PatternEntry`, and the `Node`/`Pattern` aliases are my naming.

<blueprint-decisions>
[{"spec":"FEATURE-Parser.md","severity":"Low","subject":"Empty program","decision":"An empty or whitespace-only program raises CompileError, because the grammar requires a main query. Is that acceptable, or should an empty program mean identity as some jq front ends do?"},{"spec":"FEATURE-Parser.md","severity":"Low","subject":"Format on a string without interpolation","decision":"@name \"text\" with no \\( ) yields Literal(text), since the format is never applied to constant text. The Interpolation node is used only when a \\( ) is present."},{"spec":"FEATURE-Parser.md","severity":"Low","subject":"Node names not fixed by the spec","decision":"I named the import record Import, the object-literal entry ObjectEntry, and the object-pattern entry PatternEntry. Renaming them is mechanical if the contract names differ."}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqi/parser.py
- tests/test_parser.py

SUMMARY:
Implemented `jqi.parser.parse` per FEATURE-Parser.md (LANG-002) as a recursive-descent parser following `sources/parser.y`, and added `tests/test_parser.py` with the three declared acceptance blocks plus finer tests. `pytest -q` over the whole project: 414 passed. No `jq` executable exists yet, so no conformance `--select` run applies to this block.

BLOCKERS:
- None.
