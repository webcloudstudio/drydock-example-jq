# Evidence: Block 7 · Service (block-7)

- block type: block
- date: 2026-12-24
- resulting state: closed/verified
- story points (combined assembled cost): 10174
- execution id: 20261225.025310.097Z-94550101

## Stories built
- Access fields, indexes, slices, iteration and recursive descent. (CORE-002) [story]

## Acceptance tooling authorization
- FEATURE-Access.md#04507640-0d6c-5dd5-84c6-19e8c3d3d61e: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-Access.md#1f00acf7-4661-5834-b340-8f7a49a8684b: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-Access.md#c31dc829-2dcb-5aaa-b14f-91b5fee0c6ed: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Access.md (SP 2372)
- context: ARCHITECTURE_compact.md (SP 915)

## Build directory changes
- jqi/compiler.py
- jqi/ops/access.py
- tests/test_access.py

## Pre-build acceptance observation
- RED: 04507640-0d6c-5dd5-84c6-19e8c3d3d61e (FEATURE-Access.md)
  intent: The corpus access, iteration, slice and recursion cases that need only this and earlier stories pass.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 20,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 148,
          "program": ".foo",
          "status": "fail",
          "detail": "program did not compile: jq: error: Index is not implemented yet",
          "expect_failure": false,
          "expected": [
            "42"
          ],
          "actual": []
        },
        {
          "line": 152,
          "program": ".foo | .bar",
          "status": "fail",
          "detail": "program did not compile: jq: error: Index is not implemented yet",
          "expect_failure": false,
          "expected": [
            "42"
          ],
          "actual": []
        },
        {
          "line": 156,
          "program": ".foo.bar",
          "status": "fail",
          "detail": "program did not compile: jq: error: Index is not implemented yet",
          "expect_failure": false,
          "expected": [
            "42"
          ],
          "actual": []
        },
        {
          "line": 160,
          "program": ".foo_bar",
          "status": "fail",
          "detail": "program did not compile: jq: error: Index is not implemented yet",
          "expect_failure": false,
          "expected": [
            "2"
          ],
          "actual": []
        },
        {
          "line": 164,
          "program": ".[\"foo\"].bar",
          "status": "fail",
          "detail": "program did not compile: jq: error: Index is not implemented yet",
          "expect_failure": false,
          "expected": [
            "42"
          ],
          "actual": []
        },
        {
          "line": 168,
          "program": ".\"foo\".\"bar\"",
          "status": "fail",
          "detail": "program did not compile: jq: error: Index is not implemented yet",
          "expect_failure": false,
          "expected": [
            "20"
          ],
          "actual": []
        },
        {
          "line": 179,
          "program": "[.[]|.foo?]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Iterate is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[3,null,5]"
          ],
          "actual": []
        },
        {
          "line": 183,
          "program": "[.[]|.foo?.bar?]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Iterate is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[4,null]"
          ],
          "actual": []
        },
        {
          "line": 187,
          "program": "[..]",
          "status": "fail",
          "detail": "program did not compile: jq: error: recurse/0 is not defined",
          "expect_failure": false,
          "expected": [
            "[[1,[[2]],{\"a\":[1]}],1,[[2]],[2],2,{\"a\":[1]},[1],1]"
          ],
          "actual": []
        },
        {
          "line": 191,
          "program": "[.[]|.[]?]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Iterate is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[1,[2,[[3]]],{},{\"a\":[1,[2]]}]"
          ],
          "actual": []
        },
        {
          "line": 195,
          "program": "[.[]|.[1:3]?]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Iterate is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[null,\"bc\",[],[2,3],[2]]"
          ],
          "actual": []
        },
        {
          "line": 237,
          "program": ".[]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Iterate is not implemented yet",
          "expect_failure": false,
          "expected": [
            "1",
            "2",
            "3"
          ],
          "actual": []
        },
        {
          "line": 265,
          "program": "[.[]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Iterate is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"a\"]"
          ],
          "actual": []
        },
        {
          "line": 269,
          "program": "[(.,1),((.,.[]),(2,3))]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Iterate is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[[\"a\",\"b\"],1,[\"a\",\"b\"],\"a\",\"b\",2,3]"
          ],
          "actual": []
        },
        {
          "line": 273,
          "program": "[([5,5][]),.,.[]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Iterate is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[5,5,[1,2,3],1,2,3]"
          ],
          "actual": []
        },
        {
          "line": 283,
          "program": "[.[-4,-3,-2,-1,0,1,2,3]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Index is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[null,1,2,3,1,2,3,null]"
          ],
          "actual": []
        },
        {
          "line": 466,
          "program": "[.[3:2], .[-5:4], .[:-2], .[-2:], .[3:3][1:], .[10:]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Slice is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[[], [2,3], [0,1,2,3,4], [5,6], [], []]"
          ],
          "actual": []
        },
        {
          "line": 470,
          "program": "[.[3:2], .[-5:4], .[:-2], .[-2:], .[3:3][1:], .[10:]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Slice is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[\"\",\"\",\"abcdefg\",\"hi\",\"\",\"\"]"
          ],
          "actual": []
        },
        {
          "line": 1701,
          "program": ".foo[.baz]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Index is not implemented yet",
          "expect_failure": false,
          "expected": [
            "4"
          ],
          "actual": []
        },
        {
          "line": 1741,
          "program": "[][.]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Index is not implemented yet",
          "expect_failure": false,
          "expected": [
            "null"
          ],
          "actual": []
        }
      ]
    }
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=20 error=0 skip=0 total=20 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 20, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "04507640-0d6c-5dd5-84c6-19e8c3d3d61e.py", line 19, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 20, 'error': 0, 'skip': 0}
- RED: 1f00acf7-4661-5834-b340-8f7a49a8684b (FEATURE-Access.md)
  intent: Index evaluation order, negative, fractional and NaN indexes, subarray search, slice rounding and codepoint slicing behave as specified.
  return code: 1
  stdout:
    [(.[0], .[1])[0, 1]] 3  jq: error: Index is not implemented yet
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[(.[0], .[1])[0, 1]]'], returncode=3, stdout='', stderr='jq: error: Index is not implemented yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "1f00acf7-4661-5834-b340-8f7a49a8684b.py", line 12, in <module>
        assert run("[(.[0], .[1])[0, 1]]", rows) == [expected]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "1f00acf7-4661-5834-b340-8f7a49a8684b.py", line 7, in run
        assert result.returncode == 0
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: c31dc829-2dcb-5aaa-b14f-91b5fee0c6ed (FEATURE-Access.md)
  intent: Accessing the wrong type exits 5, and the optional forms suppress that error.
  return code: 1
  stdout:
    .a 3  jq: error: Index is not implemented yet
  stderr:
    --- drydock: values at failure ---
      program = '.a'
      value = 1
    --- drydock: end values ---
    Traceback (most recent call last):
      File "c31dc829-2dcb-5aaa-b14f-91b5fee0c6ed.py", line 11, in <module>
        assert run(program, value) == (5, []), program
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: .a

## Post-build programmatic acceptance
- PASS: 04507640-0d6c-5dd5-84c6-19e8c3d3d61e (FEATURE-Access.md)
  intent: The corpus access, iteration, slice and recursion cases that need only this and earlier stories pass.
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
        "pass": 20,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
- PASS: 1f00acf7-4661-5834-b340-8f7a49a8684b (FEATURE-Access.md)
  intent: Index evaluation order, negative, fractional and NaN indexes, subarray search, slice rounding and codepoint slicing behave as specified.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [(.[0], .[1])[0, 1]] 0 ["a","c","b","d"]
     
    .items[.i, .j] 0 "b"
    "d"
     
    [.[-1], .[1.7], .[10], .[-10]] 0 ["e","b",null,null]
     
    .a[.i] 0 null
     
    .[1.2:2.5] 0 ["b","c"]
     
    .a, .[0], .[1:2] 0 null
    null
    null
     
    .[["b","c"]] 0 [1,3]
     
    .[0:2] 0 "正x"
- PASS: c31dc829-2dcb-5aaa-b14f-91b5fee0c6ed (FEATURE-Access.md)
  intent: Accessing the wrong type exits 5, and the optional forms suppress that error.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .a 5  jq: error (at <stdin>:0): Cannot index number with string ("a")
    
    .[] 5  jq: error (at <stdin>:0): Cannot iterate over number (1)
    
    .[] 5  jq: error (at <stdin>:0): Cannot iterate over null (null)
    
    .[0] 5  jq: error (at <stdin>:0): Cannot index object with number (0)
    
    .[0] 5  jq: error (at <stdin>:0): Cannot index string with number (0)
    
    .[0:1] 5  jq: error (at <stdin>:0): Cannot index number with object
    
    .a? 0  
    .[]? 0  
    .[0]? 0  
    .[0:1]? 0

## Build summary
Current state: the parser already produces `Index`, `Slice`, `Iterate`, and `Call("recurse")` nodes, but the compiler rejects them and `recurse` is not registered. I'll check the existing tests and the test runner before writing code.Baseline is 527 passing. Now I'll write the access operators module.Now I'll wire the three node types into the compiler.Next, the project tests. They read back returned values and compare them, and check error types rather than messages.Several tests I just wrote use `error`, `nan`, `infinite`, `{}` literals, and an invalid expectation for `..[0]`. Those builtins and the object literal are not implemented yet, so I'll rewrite those cases to use input-supplied values.Now the test suite, then the two acceptance criteria and the scoped conformance slice.Three failures, all in my tests rather than the implementation:
- The test data passed Python `int`s, but the value model uses `float` for numbers (the decoder produces floats).
- `[1.2:2.5]` on `items` is `items[1:3]` = `['b','c']`, so my expected value was wrong.Pytest is 619 passing, and the scoped corpus slice passes with 20 cases. Now the two inline acceptance criteria, run as written.Both inline criteria pass. Last, I'll confirm which files changed and clean up my temporary check scripts.Field, index, slice, iteration, and recursive-descent access are implemented, and all three declared acceptance criteria pass. The full pytest suite is green at 619 tests (527 before this block).

Two things I did not run:
- The whole conformance corpus. This is a non-terminal story, so the COMPASS rules say to run only the selected slice.
- The `--list` probe that the `access-corpus-slice` criterion header names. COMPASS prohibits `--list` in any criterion, so I did not run it. The criterion text is human-owned, so I left it alone. This is a conflict between the specification and COMPASS to flag for the owner.

**Changes**
- `jqi/ops/access.py` (new): `Index`, `Slice`, `Iterate`, and `..` (registered as `recurse/0`), each with value and path mode. Errors use the specified messages.
- `jqi/compiler.py`: compiles `Index`, `Slice`, and `Iterate` nodes into the new closures.
- `tests/test_access.py` (new): 92 tests covering the spec's rules, path mode, and `?` suppression.

**Choices made where the spec was silent**
- A `null` slice bound is treated as omitted, matching jq.
- In path mode, a fractional array key is kept as given in the path (`path(.[1.7])` gives `[1.7]`). The spec does not settle this.
- In path mode, a slice component is `{"start": s, "end": e}`, with `null` for an omitted bound.
- Subarray matching uses jq's type-aware equality, so `true` does not match `1`.
- Optional `?` suppresses only errors from the access itself. The `Recurse` walk uses an explicit stack, so deep documents do not hit Python recursion.

<blueprint-decisions>
[{"spec":"FEATURE-Access.md","severity":"Low","subject":"Path component for a fractional array key","decision":"Options were to keep the key as written (path(.[1.7]) gives [1.7]) or to truncate it to the index used (gives [1]). I kept the key as written, which matches how jq records path components. Should the path show the truncated index instead?"},{"spec":"FEATURE-Access.md","severity":"Low","subject":"Null slice bounds","decision":"The spec does not say how a null bound behaves. I treated null the same as an omitted bound, so .[null:2] equals .[:2], as in jq. Confirm this is acceptable."}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqi/compiler.py
- jqi/ops/access.py
- tests/test_access.py

SUMMARY:
Implemented CORE-002 access operators. Checks run:
- `pytest -q` (in `.venv`): 619 passed, 0 failed.
- `AC access-corpus-slice`: harness run with `--select ... --json`. Tally: 20 pass, 0 fail, 0 error, 0 skip. Exit 0.
- `AC access-index-and-slice`: run as written against `./jq`. Passed.
- `AC access-errors`: run as written against `./jq`. Passed.
- Not run: the full corpus (non-terminal story), and the `--list` probe named in the criterion header (see the conflict note above).

BLOCKERS:
- None.
