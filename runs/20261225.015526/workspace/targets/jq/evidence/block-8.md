# Evidence: Block 8 · Service (block-8)

- block type: block
- date: 2026-12-24
- resulting state: closed/verified
- story points (combined assembled cost): 9228
- execution id: 20261225.025635.492Z-a8965890

## Stories built
- Construct objects with cartesian products over keys and values. (CORE-003) [story]

## Acceptance tooling authorization
- FEATURE-ObjectConstruction.md#6024c088-6345-5560-82e1-5c3028028299: executable=python3; scope=test; authorization=existing Target environment
- FEATURE-ObjectConstruction.md#e5f94b4c-a424-5d55-b5fa-f51f47c4cc53: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-ObjectConstruction.md (SP 1484)
- context: ARCHITECTURE_compact.md (SP 915)

## Build directory changes
- jqi/compiler.py
- jqi/ops/objects.py
- tests/test_objects.py

## Pre-build acceptance observation
- RED: 6024c088-6345-5560-82e1-5c3028028299 (FEATURE-ObjectConstruction.md)
  intent: The corpus object construction cases that need only this and earlier stories pass.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 6,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 31,
          "program": "{}",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not implemented yet",
          "expect_failure": false,
          "expected": [
            "{}"
          ],
          "actual": []
        },
        {
          "line": 114,
          "program": "{a: 1}",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not implemented yet",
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
          "detail": "program did not compile: jq: error: Object is not implemented yet",
          "expect_failure": false,
          "expected": [
            "{\"a\":1, \"b\":2, \"c\":1, \"e\":2}"
          ],
          "actual": []
        },
        {
          "line": 261,
          "program": "[{}]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not implemented yet",
          "expect_failure": false,
          "expected": [
            "[{}]"
          ],
          "actual": []
        },
        {
          "line": 277,
          "program": "{x: (1,2)},{x:3} | .x",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not implemented yet",
          "expect_failure": false,
          "expected": [
            "1",
            "2",
            "3"
          ],
          "actual": []
        },
        {
          "line": 2042,
          "program": "{if:0,and:1,or:2,then:3,else:4,elif:5,end:6,as:7,def:8,reduce:9,foreach:10,try:11,catch:12,label:13,import:14,include:15,module:16}",
          "status": "fail",
          "detail": "program did not compile: jq: error: Object is not implemented yet",
          "expect_failure": false,
          "expected": [
            "{\"if\":0,\"and\":1,\"or\":2,\"then\":3,\"else\":4,\"elif\":5,\"end\":6,\"as\":7,\"def\":8,\"reduce\":9,\"foreach\":10,\"try\":11,\"catch\":12,\"label\":13,\"import\":14,\"include\":15,\"module\":16}"
          ],
          "actual": []
        }
      ]
    }
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=6 error=0 skip=0 total=6 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 6, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "6024c088-6345-5560-82e1-5c3028028299.py", line 19, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 6, 'error': 0, 'skip': 0}
- RED: e5f94b4c-a424-5d55-b5fa-f51f47c4cc53 (FEATURE-ObjectConstruction.md)
  intent: Multi-output keys and values give the ordered product, duplicates and shorthands behave as specified, and non-string keys raise.
  return code: 1
  stdout:
    {(.k[]): .f[], c: .s[]} 3  jq: error: Object is not implemented yet
  stderr:
    --- drydock: values at failure ---
      data = {'k': ['a', 'b'], 'f': ['p', 'q'], 's': ['x', 'y']}
      expected = [{'a': 'p', 'c': 'x'}, {'a': 'p', 'c': 'y'}, {'a': 'q', 'c': 'x'}, {'a': 'q', 'c': 'y'}, {'b': 'p', 'c': 'x'}, {'b': 'p', 'c': 'y'}, {'b': 'q', 'c': 'x'}, {'b': 'q', 'c': 'y'}]
    --- drydock: end values ---
    Traceback (most recent call last):
      File "e5f94b4c-a424-5d55-b5fa-f51f47c4cc53.py", line 13, in <module>
        assert run("{(.k[]): .f[], c: .s[]}", data) == (0, expected)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError

## Post-build programmatic acceptance
- PASS: 6024c088-6345-5560-82e1-5c3028028299 (FEATURE-ObjectConstruction.md)
  intent: The corpus object construction cases that need only this and earlier stories pass.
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
        "pass": 6,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
- PASS: e5f94b4c-a424-5d55-b5fa-f51f47c4cc53 (FEATURE-ObjectConstruction.md)
  intent: Multi-output keys and values give the ordered product, duplicates and shorthands behave as specified, and non-string keys raise.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    {(.k[]): .f[], c: .s[]} 0 {"a":"p","c":"x"}
    {"a":"p","c":"y"}
    {"a":"q","c":"x"}
    {"a":"q","c":"y"}
    {"b":"p","c":"x"}
    {"b":"p","c":"y"}
    {"b":"q","c":"x"}
    {"b":"q","c":"y"}
     
    {a: .x, b: .x, a: .y} 0 {"a":"q","b":"p"}
     
    {a, "b c"} 0 {"a":"p","b c":"q"}
     
    {out: .a | .b} 0 {"out":"v"}
     
    {a: empty} 0  
    {(.k): 1} 5  jq: error (at <stdin>:0): Object keys must be strings
    
    {$nope} 3  jq: error: $nope is not defined

## Build summary
I'll start by checking the build directory's current state and the staged assets.The output was too large to read in one pass, so I'll read the key files directly.Now the parser's existing object and variable handling, plus the lexer's keyword tokens.I have what I need from the existing code. The parser already produces `Object`/`ObjectEntry` nodes (shorthand has `value=None`, `{$x}` gives `Var` as value), and the compiler raises `CompileError` for unbound `Var`. Before writing code, I'll check the corpus cases the scoped criterion selects and get a baseline on the existing tests.Baseline is green (619 passed). The corpus cases use shorthand, parenthesized keys, multi-output values, and keyword keys, all of which the parser already yields. Now I'll write the operator module.Next, wire the `Object` node into the compiler. I'll read the import block and the dispatch area again to make exact edits.All three edits applied. Now I'll run the declared product-and-keys criterion and the scoped corpus slice as they are written, before adding tests.Both declared checks pass: the product criterion's assertions all hold (the trailing `exit=0` is `tail`'s status, not the criterion's), and the scoped corpus slice reports 6 pass, 0 fail, 0 error. Now I'll add the project's own tests beside the code, in the same style as `tests/test_access.py`.A few tests I just wrote are sloppy: a duplicated parametrize entry, a muddled error-ordering test, and one test that duplicates another. I'll fix those before running anything.Now the full project suite, which includes the existing tests plus the new file.Suite is green: 658 passed, which is the 619 existing tests plus 39 new ones. Last, I'll confirm the write scope: only `jqi/` and `tests/` changed, nothing under `sources/`, and no `--list` string in what I wrote.RESULT: SUCCESS

FILES CHANGED:
- jqi/ops/objects.py
- jqi/compiler.py
- tests/test_objects.py

SUMMARY:
Object construction (CORE-003) is implemented. The parser already produced `Object` nodes, so the work was the operator module and compiler wiring.

- `jqi/ops/objects.py`: `object_values` builds the cartesian product of key and value outputs. The leftmost entry varies slowest, and within an entry the key is the outer loop. Duplicate keys follow `dict` semantics, so the later value wins and keeps the first position. A non-string key raises `JqError`. Outputs are lazy, so earlier objects are yielded before a later error, and each output is a fresh dict.
- `jqi/compiler.py`: `Object` is dispatched to the new module. A shorthand entry such as `{a}` or `{"b c"}` compiles to `.[key]` on the input through the existing `index_closures`, so the key is evaluated once per input. `{$x}` and `{$x: v}` fail at compile time because variables are unbound.
- `tests/test_objects.py`: 39 tests covering key forms, shorthand, multi-output ordering, duplicates, insertion order, non-string keys, partial output before an error, laziness, and non-mutation.

Checks run:
- `.venv/bin/python -m pytest -q`: 658 passed (619 existing plus 39 new).
- `objects-product-and-keys` criterion, run as written with `python3 -I`: all assertions pass.
- `objects-corpus-slice` criterion, run as `JQ="$PWD/jq" python3 sources/run_conformance.py --select '<SELECT>' --json`: exit 0, summary pass 6, fail 0, error 0, skip 0. The full corpus was not run, since this is a scoped story.
- `sources/` is untouched. `git status` shows only the three files above.

Choices I made:
- The key-type check runs after the value for that key is produced, which I believe matches jq's insert order.
- Interpolated string keys such as `{"a\(.x)"}` still raise a compile error, because string interpolation is not in this story.
- `{$__loc__}` is still a compile error.

Source conflict to review (not changed):
- The `objects-corpus-slice` criterion in `FEATURE-ObjectConstruction.md` contains `Probe: --list`. COMPASS says `--list` must never be run or appear anywhere in this project. I did not run it or write it in any file I created. The spec text is preserved as published.

<blueprint-decisions>
[{"spec":"FEATURE-ObjectConstruction.md","severity":"Low","subject":"Ordering of the non-string key check","decision":"The key-type check runs after the value for that key is produced, so a value error raised first wins over the key error. I chose this to mirror jq's sequential key/value/insert order. Is that acceptable, or should the key be validated before its value is evaluated?"}]
</blueprint-decisions>
