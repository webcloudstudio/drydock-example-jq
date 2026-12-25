# Evidence: Block 9 · Service (block-9)

- block type: block
- date: 2026-12-24
- resulting state: closed/verified
- story points (combined assembled cost): 11415
- execution id: 20261225.025843.449Z-d12380ee

## Stories built
- Apply arithmetic operators and negation by type. (CORE-004) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Arithmetic.md (SP 3522)
- context: ARCHITECTURE_compact.md (SP 915)

## Build directory changes
- jqi/compiler.py
- jqi/errors.py
- jqi/ops/arithmetic.py
- tests/test_arithmetic.py

## Pre-build acceptance observation
- RED: f3f57038-8f12-5c67-9ed7-5a30bec94331 (FEATURE-Arithmetic.md)
  intent: The corpus arithmetic cases that need only earlier constructs produce the specified streams.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 34,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 577,
          "program": "1+1",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "2"
          ],
          "actual": []
        },
        {
          "line": 581,
          "program": "1+1",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "2.0"
          ],
          "actual": []
        },
        {
          "line": 585,
          "program": "2-1",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "1"
          ],
          "actual": []
        },
        {
          "line": 589,
          "program": "2-(-1)",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "3"
          ],
          "actual": []
        },
        {
          "line": 593,
          "program": "1e+0+0.001e3",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "20e-1"
          ],
          "actual": []
        },
        {
          "line": 597,
          "program": ".+4",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "19.0"
          ],
          "actual": []
        },
        {
          "line": 601,
          "program": ".+null",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "{\"a\":42}"
          ],
          "actual": []
        },
        {
          "line": 605,
          "program": "null+.",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "null"
          ],
          "actual": []
        },
        {
          "line": 609,
          "program": ".a+.b",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "42"
          ],
          "actual": []
        },
        {
          "line": 613,
          "program": "[1,2,3] + [.]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[1,2,3,null]"
          ],
          "actual": []
        },
        {
          "line": 617,
          "program": "{\"a\":1} + {\"b\":2} + {\"c\":3}",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "{\"a\":1, \"b\":2, \"c\":3}"
          ],
          "actual": []
        },
        {
          "line": 621,
          "program": "\"asdf\" + \"jkl;\" + . + . + .",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"asdfjkl;some stringsome stringsome string\""
          ],
          "actual": []
        },
        {
          "line": 625,
          "program": "\"\\u0000\\u0020\\u0000\" + .",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"\\u0000 \\u0000\\u0000 \\u0000\""
          ],
          "actual": []
        },
        {
          "line": 629,
          "program": "42 - .",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "31"
          ],
          "actual": []
        },
        {
          "line": 633,
          "program": "[1,2,3,4,1] - [.,3]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[2,4]"
          ],
          "actual": []
        },
        {
          "line": 641,
          "program": "[10 * 20, 20 / .]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[200, 5]"
          ],
          "actual": []
        },
        {
          "line": 645,
          "program": "1 + 2 * 2 + 10 / 2",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "10"
          ],
          "actual": []
        },
        {
          "line": 649,
          "program": "[16 / 4 / 2, 16 / 4 * 2, 16 - 4 - 2, 16 - 4 + 2]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[2, 8, 10, 14]"
          ],
          "actual": []
        },
        {
          "line": 653,
          "program": "1e-19 + 1e-20 - 5e-21",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "1.05e-19"
          ],
          "actual": []
        },
        {
          "line": 657,
          "program": "1 / 1e-17",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "1e+17"
          ],
          "actual": []
        },
        {
          "line": 681,
          "program": "25 % 7",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "4"
          ],
          "actual": []
        },
        {
          "line": 685,
          "program": "49732 % 472",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "172"
          ],
          "actual": []
        },
        {
          "line": 812,
          "program": "([1,2] + [4,5])",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[1,2,4,5]"
          ],
          "actual": []
        },
        {
          "line": 1241,
          "program": "[.[] % 7]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[0,-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,6,0]"
          ],
          "actual": []
        },
        {
          "line": 1621,
          "program": "[.[] * 3]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"aaa\", \"ababab\", \"abcabcabc\"]"
          ],
          "actual": []
        },
        {
          "line": 1625,
          "program": "[.[] * \"abc\"]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[null,null,\"\",\"\",\"abc\",\"abc\",\"abcabcabc\",\"abcabcabcabcabcabcabcabcabcabc\"]"
          ],
          "actual": []
        },
        {
          "line": 1633,
          "program": ". * 100000 | [.[:10],.[-10:]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"abcabcabca\",\"cabcabcabc\"]"
          ],
          "actual": []
        },
        {
          "line": 1637,
          "program": ". * 1000000000",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "\"\""
          ],
          "actual": []
        },
        {
          "line": 1645,
          "program": "[.[] / \",\"]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[[\"a\",\" bc\",\" def\",\" ghij\",\" jklmn\",\" a\",\"b\",\" c\",\"d\",\" e\",\"f\"],[\"a\",\"b\",\"c\",\"d\",\" e\",\"f\",\"g\",\"h\"]]"
          ],
          "actual": []
        },
        {
          "line": 1649,
          "program": "[.[] / \", \"]",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[[\"a\",\"bc\",\"def\",\"ghij\",\"jklmn\",\"a,b\",\"c,d\",\"e,f\"],[\"a,b,c,d\",\"e,f,g,h\"]]"
          ],
          "actual": []
        },
        {
          "line": 1751,
          "program": "{\"k\": {\"a\": 1, \"b\": 2}} * .",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "{\"k\": {\"a\": 0, \"b\": 2, \"c\": 3}}"
          ],
          "actual": []
        },
        {
          "line": 1755,
          "program": "{\"k\": {\"a\": 1, \"b\": 2}, \"hello\": {\"x\": 1}} * .",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "{\"k\": {\"a\": 0, \"b\": 2, \"c\": 3}, \"hello\": 1}"
          ],
          "actual": []
        },
        {
          "line": 1759,
          "program": "{\"k\": {\"a\": 1, \"b\": 2}, \"hello\": 1} * .",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "{\"k\": {\"a\": 0, \"b\": 2, \"c\": 3}, \"hello\": {\"x\": 1}}"
          ],
          "actual": []
        },
        {
          "line": 1763,
          "program": "{\"a\": {\"b\": 1}, \"c\": {\"d\": 2}, \"e\": 5} * .",
          "status": "fail",
          "detail": "program did not compile: jq: error: BinOp is not implemented yet",
          "expect_failure": false,
          "expected": [
            "{\"a\": {\"b\": 2}, \"c\": {\"d\": 3, \"f\": 9}, \"e\": 5}"
          ],
          "actual": []
        }
      ]
    }
    
    0 passed, 34 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=34 error=0 skip=0 total=34 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 34, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "f3f57038-8f12-5c67-9ed7-5a30bec94331.py", line 20, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 34, 'error': 0, 'skip': 0}
- RED: 3a1093ac-e87c-51a0-8063-15349fd02721 (FEATURE-Arithmetic.md)
  intent: The right operand is the outer loop, remainder follows the dividend's sign, and division and difference follow the per-type rules.
  return code: 1
  stdout:
    [(.[0][]) - (.[1][])] 3  jq: error: BinOp is not implemented yet
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[(.[0][]) - (.[1][])]'], returncode=3, stdout='', stderr='jq: error: BinOp is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "3a1093ac-e87c-51a0-8063-15349fd02721.py", line 16, in <module>
        observed = run("[(.[0][]) - (.[1][])]", [left, right])
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "3a1093ac-e87c-51a0-8063-15349fd02721.py", line 11, in run
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 9d187408-da51-594b-8184-a0bac723bac7 (FEATURE-Arithmetic.md)
  intent: Unsupported operands, zero divisors and oversized repetition exit 5, and earlier output stays written.
  return code: 1
  stdout:
    1 / . 3  jq: error: BinOp is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '1 / .'
      result = CompletedProcess(args=['./jq', '-c', '1 / .'], returncode=3, stdout='', stderr='jq: error: BinOp is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "9d187408-da51-594b-8184-a0bac723bac7.py", line 17, in <module>
        assert result.returncode == 5, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('1 / .', 3)
- RED: 3f610094-63d8-5c49-a4d3-2762f0ea29c6 (FEATURE-Arithmetic.md)
  intent: The operand dump is kept whole when short and cut on a UTF-8 byte budget at a codepoint boundary when long.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "3f610094-63d8-5c49-a4d3-2762f0ea29c6.py", line 1, in <module>
        from jqi.errors import describe
    ImportError: cannot import name 'describe' from 'jqi.errors' (/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jqi/errors.py)

## Post-build programmatic acceptance
- PASS: f3f57038-8f12-5c67-9ed7-5a30bec94331 (FEATURE-Arithmetic.md)
  intent: The corpus arithmetic cases that need only earlier constructs produce the specified streams.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 34,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    34 passed, 0 failed, 0 errored
- PASS: 3a1093ac-e87c-51a0-8063-15349fd02721 (FEATURE-Arithmetic.md)
  intent: The right operand is the outer loop, remainder follows the dividend's sign, and division and difference follow the per-type rules.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [(.[0][]) - (.[1][])] 0 [9,19,8,18]
     
    .[0] % .[1] 0 -1
     
    .[0] % .[1] 0 1
     
    .[0] % .[1] 0 -1
     
    .[0] / .[1] 0 ["a","b","","c"]
     
    . / "," 0 []
     
    .[0] - .[1] 0 [1,3,1]
- PASS: 9d187408-da51-594b-8184-a0bac723bac7 (FEATURE-Arithmetic.md)
  intent: Unsupported operands, zero divisors and oversized repetition exit 5, and earlier output stays written.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    1 / . 5  jq: error (at <stdin>:0): number (1) and number (0) cannot be divided because the divisor is zero
    
    1 % . 5  jq: error (at <stdin>:0): number (1) and number (0) cannot be divided (remainder) because the divisor is zero
    
    {} - 1 5  jq: error (at <stdin>:0): object ({}) and number (1) cannot be subtracted
    
    . * null 5  jq: error (at <stdin>:0): number (1) and null (null) cannot be multiplied
    
    -. 5  jq: error (at <stdin>:0): string ("a") cannot be negated
    
    . * 1000000000 5  jq: error (at <stdin>:0): Repeat string result too long
    
    5 1
     jq: error (at <stdin>:0): number (1) and number (0) cannot be divided because the divisor is zero
- PASS: 3f610094-63d8-5c49-a4d3-2762f0ea29c6 (FEATURE-Arithmetic.md)
  intent: The operand dump is kept whole when short and cut on a UTF-8 byte budget at a codepoint boundary when long.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
I'll start by checking the build directory's current state and the staged assets.`jqi/ops/arithmetic.py` and `jqi/errors.py` already exist and the tree is clean. I'll read the current implementations and the related tests before deciding what's missing.The existing `arithmetic.py` only has `negate`, and `errors.py` has `describe_value` with the wrong budget, not the spec's `describe`. Next I'll check the parser's node types, where these helpers are used, and the existing tests.The parser already produces `BinOp` nodes, but the compiler has no branch for them. I'll check the operator spellings the parser emits and how the CLI reports runtime errors.I have what I need. The plan:

- **`jqi/errors.py`**: add `describe(value)` per the spec's byte-budget rules. Keep `describe_value`, which `JqError.__str__` uses for stderr.
- **`jqi/ops/arithmetic.py`**: add `+ - * / %` per type, a structural equality for array difference (so `[1] - [true]` keeps the `1`), string repeat with the length limit, and the int64 remainder rules.
- **`jqi/compiler.py`**: compile `BinOp` nodes for the five arithmetic operators, right operand as the outer loop.
- **`tests/test_arithmetic.py`**: behavior tests, then run the spec's acceptance checks and the scoped conformance slice.

Writing the arithmetic module first.Next, the `describe` helper in `errors.py`, with the spec's byte budgets.Now the compiler: wire the five arithmetic `BinOp` tokens to the new operators, with the right operand as the outer loop.Now the behavior tests. They act through `compile_program`, read back the returned values, and check exception types for failure paths.Before running, I checked several expectations by hand and found errors in my own tests. `49732 % 472` is 172, not 453. The 40-`a` string keeps 24 `a`s under the 25-byte budget, not 23. The `nan`/`infinite` builtins aren't compiled until a later story, so those cases need input values instead. The long-number describe case also fits in 29 bytes. I'll correct them.Running the new tests and the full project suite in the project venv.Seven failures, all from one cause: integer literals like `1` reach arithmetic as Python `int`, and `is_number` only accepts `float`. I need to see where the int comes from before deciding the fix.Literals are `JNum`, and the decoder only produces `JNum`, so the int came from my test inputs. The jq value model defines numbers as `float` or `JNum`, so the fix belongs in the tests, not in widening `is_number`. I'll pass float inputs in those seven tests.All 755 project tests pass, including the 97 new ones. Next I'll run the spec's three programmatic acceptance criteria verbatim, plus the scoped conformance criterion, since those are the Definition of Done. I'm writing them to a scratch directory outside the build tree. I'm skipping the `--list` probe the spec header names, because COMPASS forbids running it.All four acceptance criteria pass, and the scoped conformance slice reports 34 passed, 0 failed, 0 errored. I'll confirm the changed-file list and clean up the scratch scripts.The arithmetic operators and `describe` are implemented, and all 755 project tests pass, including 97 new ones in `tests/test_arithmetic.py`. The spec's three acceptance criteria and the scoped conformance criterion also pass when run verbatim.

Several things I checked along the way:

- **Conformance slice:** `--select` with the spec's regex gives 34 passed, 0 failed, 0 errored.
- **Acceptance criteria:** `core-004-order-and-types`, `core-004-runtime-errors`, and `core-004-describe` pass.
- **Not run:** the spec's `core-004-*` headers say `Probe: --list`. COMPASS forbids that flag, so I didn't run it. The spec conflicts with COMPASS here and should be corrected on replan.

Choices I made:

- **`describe_value` kept:** `JqError.__str__` still uses the old `describe_value` for stderr. `describe` is the spec's operand helper and is used for every error message. The two are separate for now.
- **Int inputs:** tests pass floats, because numbers are `float` or `JNum` in the value model. `is_number` is unchanged.
- **Zero repeat count:** `"ab" * 0` gives `""`, following the spec's truncation rule.

RESULT: SUCCESS

FILES CHANGED:
- jqi/ops/arithmetic.py
- jqi/errors.py
- jqi/compiler.py
- tests/test_arithmetic.py

SUMMARY:
- `jqi/ops/arithmetic.py`: `add`, `subtract`, `multiply`, `divide`, `modulo` by type, per the spec's table. Array difference uses structural equality, so `[1] - [true]` keeps the `1`. String repeat returns null for NaN or negative counts and raises `Repeat string result too long` past the byte limit. Remainder converts to int64 with saturation and handles the -1 and zero divisors. `BINARY_OPERATORS` maps the five tokens.
- `jqi/errors.py`: `describe(value)` implements the 29-byte whole limit, and the 25-byte (string/array/object, closing character kept) and 26-byte (other) cut budgets, on codepoint boundaries.
- `jqi/compiler.py`: `BinOp` nodes for the five operators compile to `_binary`, with the right operand as the outer loop and both operands sharing the input.
- `tests/test_arithmetic.py`: behavior tests for each type rule, the error paths, operand order, laziness, and `describe` boundaries.

Checks run (in `.venv`):
- `python -m pytest -q tests/test_arithmetic.py`: 97 passed.
- `python -m pytest -q`: 755 passed.
- Spec AC `core-004-corpus` (`--select` regex with `--json`): 34 passed, 0 failed, 0 errored; the criterion's assertions held.
- Spec AC `core-004-order-and-types`, `core-004-runtime-errors`, `core-004-describe`: all pass as written.
- Not run: the `Probe: --list` step (forbidden by COMPASS); the terminal `full_test.sh` (not this block's story).

BLOCKERS:
- None.

<blueprint-decisions>
[{"spec":"FEATURE-Arithmetic.md","severity":"Low","subject":"describe alongside describe_value","decision":"The spec's describe helper is implemented as jqi.errors.describe and used for every arithmetic error message. The existing describe_value is kept unchanged because JqError.__str__ uses it for stderr diagnostics. Both can be merged on replan if preferred."}]
</blueprint-decisions>
