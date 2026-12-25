# Evidence: Block 2 · Service (block-2)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 15768
- execution id: 20261225.162051.515Z-a08b64bf

## Stories built
- Provide the jq value model, the JSON reader and writer, number formatting and the runtime error type. (json-values) [story]

## Reusable compacts
- ARCHITECTURE_compact.md

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-JsonValues.md (SP 6124)
- context: ARCHITECTURE.md (SP 2404)

## Build directory changes
- jqi/jsonio.py
- jqi/values.py
- tests/test_json_values.py

## Pre-build acceptance observation
- RED: a2caf3db-5d25-55d1-859b-ddfc71aca7c8 (FEATURE-JsonValues.md)
  intent: json-roundtrip
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "a2caf3db-5d25-55d1-859b-ddfc71aca7c8.py", line 9, in <module>
        from jqi import jsonio
    ImportError: cannot import name 'jsonio' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)
- RED: 63f44b6e-cb9f-5f06-82f8-dfae61392d5c (FEATURE-JsonValues.md)
  intent: json-stream
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "63f44b6e-cb9f-5f06-82f8-dfae61392d5c.py", line 9, in <module>
        from jqi import jsonio
    ImportError: cannot import name 'jsonio' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)
- RED: a55c9b11-b8cc-5c72-85fa-a50886f48e56 (FEATURE-JsonValues.md)
  intent: json-number-format
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "a55c9b11-b8cc-5c72-85fa-a50886f48e56.py", line 9, in <module>
        from jqi import jsonio
    ImportError: cannot import name 'jsonio' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)
- RED: aa4127b1-4dc3-5a2b-bf3c-05420c2ae422 (FEATURE-JsonValues.md)
  intent: json-literal-drop
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "aa4127b1-4dc3-5a2b-bf3c-05420c2ae422.py", line 9, in <module>
        from jqi import jsonio
    ImportError: cannot import name 'jsonio' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)
- RED: 1552fe50-a52a-59f0-b3cc-6f076d5ad7bc (FEATURE-JsonValues.md)
  intent: json-nonfinite
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "1552fe50-a52a-59f0-b3cc-6f076d5ad7bc.py", line 10, in <module>
        from jqi import jsonio
    ImportError: cannot import name 'jsonio' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)
- RED: 5a87d0b9-5bc0-5414-ab9f-b3d8c3650b89 (FEATURE-JsonValues.md)
  intent: json-errors
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "5a87d0b9-5bc0-5414-ab9f-b3d8c3650b89.py", line 10, in <module>
        from jqi import jsonio
    ImportError: cannot import name 'jsonio' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)
- RED: 5844a6aa-8801-5cc5-a0e4-c2c06447f2c5 (FEATURE-JsonValues.md)
  intent: json-parse-number
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "5844a6aa-8801-5cc5-a0e4-c2c06447f2c5.py", line 9, in <module>
        from jqi import jsonio
    ImportError: cannot import name 'jsonio' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)
- RED: 6d41a93a-0b8b-5b37-aa05-992008d2dfd2 (FEATURE-JsonValues.md)
  intent: json-depth
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "6d41a93a-0b8b-5b37-aa05-992008d2dfd2.py", line 9, in <module>
        from jqi import jsonio
    ImportError: cannot import name 'jsonio' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)
- RED: e240dba9-4819-5836-9657-c62c62f287e1 (FEATURE-JsonValues.md)
  intent: json-truncation
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "e240dba9-4819-5836-9657-c62c62f287e1.py", line 11, in <module>
        from jqi import jsonio, values
    ImportError: cannot import name 'jsonio' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)
- RED: 744446d8-8889-5630-982d-b6feed6775bc (FEATURE-JsonValues.md)
  intent: json-value-model
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "744446d8-8889-5630-982d-b6feed6775bc.py", line 9, in <module>
        from jqi import values
    ImportError: cannot import name 'values' from 'jqi' (/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/__init__.py)

## Post-build programmatic acceptance
- PASS: a2caf3db-5d25-55d1-859b-ddfc71aca7c8 (FEATURE-JsonValues.md)
  intent: json-roundtrip
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 63f44b6e-cb9f-5f06-82f8-dfae61392d5c (FEATURE-JsonValues.md)
  intent: json-stream
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: a55c9b11-b8cc-5c72-85fa-a50886f48e56 (FEATURE-JsonValues.md)
  intent: json-number-format
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: aa4127b1-4dc3-5a2b-bf3c-05420c2ae422 (FEATURE-JsonValues.md)
  intent: json-literal-drop
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 1552fe50-a52a-59f0-b3cc-6f076d5ad7bc (FEATURE-JsonValues.md)
  intent: json-nonfinite
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 5a87d0b9-5bc0-5414-ab9f-b3d8c3650b89 (FEATURE-JsonValues.md)
  intent: json-errors
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 5844a6aa-8801-5cc5-a0e4-c2c06447f2c5 (FEATURE-JsonValues.md)
  intent: json-parse-number
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 6d41a93a-0b8b-5b37-aa05-992008d2dfd2 (FEATURE-JsonValues.md)
  intent: json-depth
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: e240dba9-4819-5836-9657-c62c62f287e1 (FEATURE-JsonValues.md)
  intent: json-truncation
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 744446d8-8889-5630-982d-b6feed6775bc (FEATURE-JsonValues.md)
  intent: json-value-model
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
I'll start by looking at what's already in the build directory.The package has only stubs, so `jqi/values.py` and `jqi/jsonio.py` need to be written from scratch. Before writing the reader's error positions, I'll check how the corpus reports multi-line errors.The corpus confirms the reader's error format, including `Invalid string literal; expected ", but got '` for a bad object key. I'll write the value model first, then the JSON codec.Next, the JSON codec: an iterative reader with jq-style error positions, and an iterative writer.Both modules are written. Next I'll add a test file that pins the declared assertions plus finer cases, then run it.One test I just wrote has a convoluted expected value, so I'll simplify it before running anything.58 pass. The one failure is my own substring guard matching `from jqi import jsonio`, which is not the stdlib codec. I'll make that check AST-based so it tests the actual import.Next I'll run the declared acceptance criteria verbatim from the spec, from the application root, alongside the full suite.All ten declared criteria pass and the full suite is green (59 tests). I'll confirm which files changed and that nothing under `sources/` was touched.Block 2 is built: the value model, the JSON reader and writer, number formatting, and `JqError`. All ten declared acceptance criteria pass, and so does the full pytest suite (59 tests).

Scope and checks:
- **Declared criteria:** I ran each `implements` assertion verbatim from the application root. All ten passed.
- **Test suite:** `.venv/bin/python -m pytest -q` gives 59 passed. The file is `tests/test_json_values.py`.
- **Conformance harness:** not run. This block exposes only the Python interface, and the spec defines no harness slice for it.
- **Staged assets:** `sources/` is unchanged.

Files changed:
- `jqi/values.py` holds `Number`, `JqError`, `type_name`, `equal` (iterative), `format_number`, `truncated_dump`, and `describe`.
- `jqi/jsonio.py` holds `parse_stream`, `parse_value`, `parse_number`, and `dumps`. Both the reader and the writer use explicit stacks.
- `tests/test_json_values.py` holds the declared behaviours plus finer cases.

Choices I made where the spec was silent:
- `-0` formats as `-0`, matching jq 1.8.
- `parse_number` and the reader accept `nan`/`inf`/`infinity` (any case, optional sign), so `parse_number("nan")` returns a `Number`.
- The depth error is exactly `Exceeds depth limit for parsing`, without a position suffix.
- Error reasons follow the corpus where it gives them. A bad object key reads `Invalid string literal; expected ", but got '`. Other bad tokens use `Invalid literal` or `Invalid numeric literal`.

<reusable-compact filename="ARCHITECTURE.md">
Modules delivered by block-2 (jqi.values, jqi.jsonio). Contract surface only.

jqi.values
- Number(text): float subclass; attribute .literal holds source text; arithmetic returns plain float.
- JqError(value): Exception; .value carries any jq value.
- type_name(v) -> "null"|"boolean"|"number"|"string"|"array"|"object"; TypeError for non-jq values.
- equal(a, b) -> bool: structural, object key order ignored, bool never equals number, NaN != NaN.
- format_number(x) -> str: NaN "null"; +/-inf "+/-1.7976931348623157e+308"; -0 "-0"; shortest round-trip digits.
- truncated_dump(v) -> str: jsonio.dumps(v, literals=False) cut to <=29 UTF-8 bytes on whole code points; suffix '..."' string, '...]' array, '...}' object, '...' otherwise.
- describe(v) -> "<type_name> (<truncated_dump>)".

jqi.jsonio
- parse_stream(text) -> iterator of values; lazy; raises JqError after yielding earlier values; BOM ignored at start.
- parse_value(text) -> one value; JqError otherwise; error text suffixed " (while parsing '<text>')".
- parse_number(text) -> Number or None (jq number syntax incl. leading +, leading/trailing '.', nan/inf forms; no surrounding whitespace).
- dumps(value, literals=True) -> str; literals=True writes a Number's literal when it is JSON number syntax; literals=False always formats from the double.
- Depth: reader limit 10000 open containers (JqError "Exceeds depth limit for parsing"); writer writes "<skipped: too deep>" below depth 10000.
- Error text: "<reason>[ at EOF] at line L, column C".
- No stdlib json codec is used. Reader/writer/equal never recurse.
</reusable-compact>

<blueprint-decisions>
[{"spec":"FEATURE-JsonValues.md","severity":"Low","subject":"Negative zero formatting","decision":"format_number(-0.0) returns \"-0\", matching jq 1.8 output. The spec does not state this case. Change it to \"0\" if the corpus disagrees on replan."},{"spec":"FEATURE-JsonValues.md","severity":"Low","subject":"NaN/Infinity forms in parse_number","decision":"parse_number accepts nan/inf/infinity (any case, optional sign) as well as numeric syntax, so the reader and parse_number agree. The spec names only numeric forms. Restrict it to numeric syntax if the later tonumber story needs that."}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqi/values.py
- jqi/jsonio.py
- tests/test_json_values.py

SUMMARY:
Implemented the jq value model (`jqi/values.py`) and the JSON reader/writer, number formatting, and runtime error type (`jqi/jsonio.py`). All ten declared acceptance criteria for json-values pass when run verbatim from the application root. The pytest suite is green at 59 tests, including new tests in `tests/test_json_values.py`. The conformance harness was not run because this block has no harness slice. Nothing under `sources/` was modified.
