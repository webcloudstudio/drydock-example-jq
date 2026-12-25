# Evidence: Block 8 · Service (block-8)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 9845
- execution id: 20261225.164437.700Z-e0479a38

## Stories built
- Construct arrays, objects and interpolated strings with correct cartesian products. (EVAL-002) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Construction.md (SP 2232)
- context: ARCHITECTURE_compact.md (SP 663)

## Build directory changes
- jqi/interp.py
- tests/test_construction.py

## Pre-build acceptance observation
- RED: f1cad8ad-00a8-5032-8300-71e23fc934e6 (FEATURE-Construction.md)
  intent: Arrays collect every output, and objects multiply out with earlier pairs as the outer loops.
  return code: 1
  stdout:
    [.user, .projects[]] 3  jq: error: Array is not supported yet
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[.user, .projects[]]'], returncode=3, stdout='', stderr='jq: error: Array is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "f1cad8ad-00a8-5032-8300-71e23fc934e6.py", line 15, in <module>
        assert run("[.user, .projects[]]", doc) == [[doc["user"], *doc["projects"]]]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "f1cad8ad-00a8-5032-8300-71e23fc934e6.py", line 10, in run
        assert result.returncode == 0
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: e856caf7-844b-5ca7-bfe9-cd411a27514f (FEATURE-Construction.md)
  intent: Interpolation converts non-strings to JSON text and makes the rightmost stream the outer loop.
  return code: 1
  stdout:
    "\(.xs[]),\(.ys[])" 3  jq: error: BinOp is not supported yet
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '"\\(.xs[]),\\(.ys[])"'], returncode=3, stdout='', stderr='jq: error: BinOp is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "e856caf7-844b-5ca7-bfe9-cd411a27514f.py", line 15, in <module>
        out = run(r'"\(.xs[]),\(.ys[])"', doc)
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "e856caf7-844b-5ca7-bfe9-cd411a27514f.py", line 10, in run
        assert result.returncode == 0
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: e55388d4-b702-5eba-a626-f56f6b852eb0 (FEATURE-Construction.md)
  intent: A computed key that is not a string is a runtime error.
  return code: 1
  stdout:
    3  jq: error: Object is not supported yet
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '{(.a): 1}'], returncode=3, stdout='', stderr='jq: error: Object is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "e55388d4-b702-5eba-a626-f56f6b852eb0.py", line 7, in <module>
        assert result.returncode == 5
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: b0c23371-2eff-55c8-b441-2e36f4aa9b2c (FEATURE-Construction.md)
  intent: Corpus construction cases that need no later feature pass.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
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
          "line": 31,
          "program": "{}",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not supported yet",
          "expect_failure": false,
          "expected": [
            "{}"
          ],
          "actual": []
        },
        {
          "line": 35,
          "program": "[]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Array is not supported yet",
          "expect_failure": false,
          "expected": [
            "[]"
          ],
          "actual": []
        },
        {
          "line": 114,
          "program": "{a: 1}",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not supported yet",
          "expect_failure": false,
          "expected": [
            "{\"a\":1}"
          ],
          "actual": []
        },
        {
          "line": 118,
          "program": "{a,b,(.d):.a,e:.b}",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not supported yet",
          "expect_failure": false,
          "expected": [
            "{\"a\":1, \"b\":2, \"c\":1, \"e\":2}"
          ],
          "actual": []
        },
        {
          "line": 179,
          "program": "[.[]|.foo?]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Array is not supported yet",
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
          "detail": "program did not compile: jq: error: Array is not supported yet",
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
          "detail": "program did not compile: jq: error: Array is not supported yet",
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
          "detail": "program did not compile: jq: error: Array is not supported yet",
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
          "detail": "program did not compile: jq: error: Array is not supported yet",
          "expect_failure": false,
          "expected": [
            "[null,\"bc\",[],[2,3],[2]]"
          ],
          "actual": []
        },
        {
          "line": 253,
          "program": "[.]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Array is not supported yet",
          "expect_failure": false,
          "expected": [
            "[[2]]"
          ],
          "actual": []
        },
        {
          "line": 257,
          "program": "[[2]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Array is not supported yet",
          "expect_failure": false,
          "expected": [
            "[[2]]"
          ],
          "actual": []
        },
        {
          "line": 261,
          "program": "[{}]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Array is not supported yet",
          "expect_failure": false,
          "expected": [
            "[{}]"
          ],
          "actual": []
        },
        {
          "line": 265,
          "program": "[.[]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Array is not supported yet",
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
          "detail": "program did not compile: jq: error: Array is not supported yet",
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
          "detail": "program did not compile: jq: error: Array is not supported yet",
          "expect_failure": false,
          "expected": [
            "[5,5,[1,2,3],1,2,3]"
          ],
          "actual": []
        },
        {
          "line": 277,
          "program": "{x: (1,2)},{x:3} | .x",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not supported yet",
          "expect_failure": false,
          "expected": [
            "1",
            "2",
            "3"
          ],
          "actual": []
        },
        {
          "line": 754,
          "program": "[1,2,empty,3,empty,4]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Array is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,2,3,4]"
          ],
          "actual": []
        },
        {
          "line": 826,
          "program": "[1,2,3]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Array is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,2,3]"
          ],
          "actual": []
        },
        {
          "line": 2042,
          "program": "{if:0,and:1,or:2,then:3,else:4,elif:5,end:6,as:7,def:8,reduce:9,foreach:10,try:11,catch:12,label:13,import:14,include:15,module:16}",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not supported yet",
          "expect_failure": false,
          "expected": [
            "{\"if\":0,\"and\":1,\"or\":2,\"then\":3,\"else\":4,\"elif\":5,\"end\":6,\"as\":7,\"def\":8,\"reduce\":9,\"foreach\":10,\"try\":11,\"catch\":12,\"label\":13,\"import\":14,\"include\":15,\"module\":16}"
          ],
          "actual": []
        },
        {
          "line": 2304,
          "program": "{ a, $__loc__, c }",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not supported yet",
          "expect_failure": false,
          "expected": [
            "{\"a\":[1,2,3],\"__loc__\":{\"file\":\"<top-level>\",\"line\":1},\"c\":{\"hi\":\"hey\"}}"
          ],
          "actual": []
        }
      ]
    }
    
    0 passed, 20 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=20 error=0 skip=0 total=20 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 20, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "b0c23371-2eff-55c8-b441-2e36f4aa9b2c.py", line 20, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 20, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: f1cad8ad-00a8-5032-8300-71e23fc934e6 (FEATURE-Construction.md)
  intent: Arrays collect every output, and objects multiply out with earlier pairs as the outer loops.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [.user, .projects[]] 0 ["u1","p1","p2"]
     
    {a: .a[], b: .b[]} 0 {"a":1,"b":3}
    {"a":1,"b":4}
    {"a":2,"b":3}
    {"a":2,"b":4}
     
    {user, (.user): .projects} 0 {"user":"u1","u1":["p1","p2"]}
     
    {if: .user, and: 2} 0 {"if":"u1","and":2}
     
    [], {} 0 []
    {}
     
    {$__loc__} 0 {"__loc__":{"file":"<top-level>","line":1}}
- PASS: e856caf7-844b-5ca7-bfe9-cd411a27514f (FEATURE-Construction.md)
  intent: Interpolation converts non-strings to JSON text and makes the rightmost stream the outer loop.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    "\(.xs[]),\(.ys[])" 0 "1,3"
    "2,3"
    "1,4"
    "2,4"
     
    "\(.)" 0 "{\"a\":[1,true,null]}"
     
    "\(.)" 0 "plain text"
- PASS: e55388d4-b702-5eba-a626-f56f6b852eb0 (FEATURE-Construction.md)
  intent: A computed key that is not a string is a runtime error.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    5  jq: error: Cannot use number (5) as object key
- PASS: b0c23371-2eff-55c8-b441-2e36f4aa9b2c (FEATURE-Construction.md)
  intent: Corpus construction cases that need no later feature pass.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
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
    
    20 passed, 0 failed, 0 errored

## Build summary
I'll start by checking the build directory's current state and the existing application files.Next I'll read the evaluator core in full, plus the AST node definitions for arrays, objects and strings.Now the parser's handling of object entries and string interpolation, and how the static checks treat those nodes.The parser lowers interpolated strings into a `BinOp("+")` chain with `Pipe(..., Format("text"))` parts, and object keys arrive as `Literal`, `Var`, or string nodes. Before deciding how to compile `+` and `Format`, I need to check what the existing tests pin down and whether those node types are already handled.The existing parser tests pin the `BinOp("+")` shape for interpolation, so I'll leave the parser alone. I still need to see how modules get registered, how the existing tests are written, and whether `1 + 2` is expected to fail at compile time today.I have what I need to decide the design. Summary of the plan before I edit:

- **Arrays, objects, `@text`** get compilers registered in `jqi/interp.py`, which is where earlier stories put their nodes. `interp.py` is the only module that registers nodes, so a separate file would never be imported.
- **String interpolation** arrives as a `BinOp("+")` chain. Full `+` belongs to the operators story, so I'll compile `+` only when both sides are statically known to yield strings. Any other `+` stays a compile error (exit 3), as it is today. That avoids wrong answers for `1 + 2`.
- **Object shorthand `{"s"}`** must use the current key, not re-evaluate the key expression, or an interpolated key would multiply out wrongly.

Now the evaluator classes:Next, the node compilers and their registration:I'll update the module docstring so it lists the new nodes, then write the test file.Now I'll run the new tests and the full existing suite with the project's own test command.Both failures are my expected text, not the code: the existing `_index_error` produces `Cannot index number with string ("a")`, which matches jq. I'll correct the two expectations.Now I'll run the full suite again, plus the three declared acceptance criteria verbatim from the spec (scripts kept outside the project tree) and the conformance slice criterion.The three declared criteria pass, and the conformance slice reports 20 passed, 0 failed, 0 errored. Now the full project suite again after the two expectation fixes, and a check of which files changed:Block 8 (construction) is built. Arrays, objects and interpolated strings work, and the three declared criteria and the conformance slice pass.

I changed `jqi/interp.py` (modified) and added `tests/test_construction.py` (new). Nothing under `sources/` was touched.

**What I built**
- **Arrays:** `[Q]` collects every output of `Q`. An error inside `Q` yields no array.
- **Objects:** one object per combination, with earlier pairs as the outer loops and the key outer to the value within a pair. Later duplicate keys replace earlier ones. A non-string computed key raises `Cannot use number (5) as object key`.
- **Shorthands:** `{a}`, `{"s"}`, keyword keys and `{$__loc__}` are handled. `{"s"}` reads the current key rather than re-evaluating the key expression, so an interpolated key does not multiply out.
- **`@text`:** strings pass through unchanged, and other values are written as compact JSON. It is kept in a name-to-converter table so a later formats story can add `@html` and the rest.
- **Interpolation:** the parser lowers `"a\(Q)b"` to a `+` chain. I compile `+` only when both sides are statically known to yield strings, with the rightmost as the outer loop. Any other `+`, such as `1 + 2`, is still a compile error (exit 3), as before. This is a choice you can redirect: the operators story will need to take over `BinOp` and keep string concatenation in that order.

**Checks run**
- Full project suite: `.venv/bin/python -m pytest -q` → 631 passed. This includes 51 new construction tests; two of my own expectations were wrong and I corrected them.
- Declared criteria `construction-collections`, `construction-interpolation` and `construction-bad-key`: all pass, run as standalone scripts from outside the project tree.
- `construction-conformance-slice` (`--select … --json` against `sources/run_conformance.py`): 20 passed, 0 failed, 0 errored.
- Did not run `sources/full_test.sh`. Construction is not the terminal story, so the whole corpus was not run.

**Conflict to note**
- The spec's `construction-conformance-slice` header declares `Probe: --list`. COMPASS forbids that flag in any criterion. The criterion body itself uses `--select … --json` and never passes `--list`, so I did not act on the header. The blueprint is protected, so I did not edit it. Someone should remove that header line.

RESULT: SUCCESS

FILES CHANGED:
- jqi/interp.py
- tests/test_construction.py

SUMMARY:
Added array, object, `@text` and string-concatenation evaluators, and registered compilers for `nodes.Array`, `nodes.Object`, `nodes.Format` and `nodes.BinOp` (the last restricted to statically string operands) in `jqi/interp.py`. Added `tests/test_construction.py` with 51 tests covering the declared behaviour, boundaries, error propagation, path mode and the excluded operator cases. Full suite: 631 passed. The three declared criteria and the conformance slice (20 passed, 0 failed, 0 errored) pass. The full corpus was not run, as this is not the terminal story.

<blueprint-decisions>
[{"spec":"FEATURE-Construction.md","severity":"Material","subject":"Registration of BinOp for string interpolation","decision":"The parser lowers interpolated strings to BinOp('+') chains, and the parser tests pin that shape. I registered a BinOp compiler in jqi/interp.py that compiles '+' only when both operands are statically known to yield strings (string literals, @text conversions, or such concatenations). All other BinOp forms still raise CompileError 'operator X is not supported yet'. Alternatives were to implement full '+' now (which overlaps the operators story) or to change the parser's lowering (which breaks existing parser tests). The operators story must extend or replace this BinOp registration and keep string concatenation in rightmost-outer order. Is that acceptable, or should it change on replan?"}]
</blueprint-decisions>
