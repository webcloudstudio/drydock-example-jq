# Evidence: Block 13 · Service (block-13)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 11193
- execution id: 20261225.172400.844Z-b59df059

## Stories built
- Implement reduce and foreach over generator sources and patterns. (CTL-002) [story]
- Convert between values, JSON text, strings, numbers and booleans. (BLT-006) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Reductions.md (SP 1946)
- context: ARCHITECTURE_compact.md (SP 663)
- implements: FEATURE-Conversion.md (SP 1569)

## Build directory changes
- jqi/interp.py
- tests/test_conversion.py
- tests/test_folds.py
- tests/test_interp.py

## Pre-build acceptance observation
- RED: c01265f9-3bff-5fb5-ada9-12ad55b09442 (FEATURE-Reductions.md)
  intent: ctl002-fold-semantics
  return code: 1
  stdout:
    reduce (1, 2, 3) as $x (0; . + $x, . + $x * 10) 3
  stderr:
    jq: error: Reduce is not supported yet
    
    --- drydock: values at failure ---
      program = 'reduce (1, 2, 3) as $x (0; . + $x, . + $x * 10)'
      result = CompletedProcess(args=['./jq', '-c', 'reduce (1, 2, 3) as $x (0; . + $x, . + $x * 10)'], returncode=3, stdout='', stderr='jq: error: Reduce is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "c01265f9-3bff-5fb5-ada9-12ad55b09442.py", line 17, in <module>
        assert result.returncode == 0, (program, result.returncode)
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: ('reduce (1, 2, 3) as $x (0; . + $x, . + $x * 10)', 3)
- RED: 3c61bfc9-337f-587c-b3be-4a10288cfb1b (FEATURE-Reductions.md)
  intent: foreach yields results before a later source error, and a fold over 100000 items completes.
  return code: 1
  stdout:
    3
  stderr:
    jq: error: Foreach is not supported yet
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'foreach (1, 2, error(3)) as $x (0; . + $x)'], returncode=3, stdout='', stderr='jq: error: Foreach is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "3c61bfc9-337f-587c-b3be-4a10288cfb1b.py", line 9, in <module>
        assert result.returncode == 5, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: bcae7a88-3868-59db-97a2-ebf7922217a2 (FEATURE-Reductions.md)
  intent: The corpus reduce and foreach cases that need no later capability pass, including destructuring sources.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 15,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 341,
          "program": "[foreach .[] as [$i, $j] (0; . + $i - $j)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Foreach is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,3,5]"
          ],
          "actual": []
        },
        {
          "line": 345,
          "program": "[foreach .[] as {a:$a} (0; . + $a; -.)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Foreach is not supported yet",
          "expect_failure": false,
          "expected": [
            "[-1, -1, -4]"
          ],
          "actual": []
        },
        {
          "line": 349,
          "program": "[-foreach -.[] as $x (0; . + $x)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Foreach is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,3,6]"
          ],
          "actual": []
        },
        {
          "line": 353,
          "program": "[foreach .[] / .[] as $i (0; . + $i)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Foreach is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,3,3.5,4.5]"
          ],
          "actual": []
        },
        {
          "line": 357,
          "program": "[foreach .[] as $x (0; . + $x) as $x | $x]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Foreach is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,3,6]"
          ],
          "actual": []
        },
        {
          "line": 899,
          "program": "reduce .[] as $x (0; . + $x)",
          "status": "fail",
          "detail": "program did not compile: jq: error: Reduce is not supported yet",
          "expect_failure": false,
          "expected": [
            "7"
          ],
          "actual": []
        },
        {
          "line": 903,
          "program": "reduce .[] as [$i, {j:$j}] (0; . + $i - $j)",
          "status": "fail",
          "detail": "program did not compile: jq: error: Reduce is not supported yet",
          "expect_failure": false,
          "expected": [
            "5"
          ],
          "actual": []
        },
        {
          "line": 907,
          "program": "reduce [[1,2,10], [3,4,10]][] as [$i,$j] (0; . + $i * $j)",
          "status": "fail",
          "detail": "program did not compile: jq: error: Reduce is not supported yet",
          "expect_failure": false,
          "expected": [
            "14"
          ],
          "actual": []
        },
        {
          "line": 911,
          "program": "[-reduce -.[] as $x (0; . + $x)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Reduce is not supported yet",
          "expect_failure": false,
          "expected": [
            "[6]"
          ],
          "actual": []
        },
        {
          "line": 915,
          "program": "[reduce .[] / .[] as $i (0; . + $i)]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Reduce is not supported yet",
          "expect_failure": false,
          "expected": [
            "[4.5]"
          ],
          "actual": []
        },
        {
          "line": 919,
          "program": "reduce .[] as $x (0; . + $x) as $x | $x",
          "status": "fail",
          "detail": "program did not compile: jq: error: Reduce is not supported yet",
          "expect_failure": false,
          "expected": [
            "6"
          ],
          "actual": []
        },
        {
          "line": 924,
          "program": "reduce . as $n (.; .)",
          "status": "fail",
          "detail": "program did not compile: jq: error: Reduce is not supported yet",
          "expect_failure": false,
          "expected": [
            "null"
          ],
          "actual": []
        },
        {
          "line": 2289,
          "program": "reduce .[] as $then (4 as $else | $else; . as $elif | . + $then * $elif)",
          "status": "fail",
          "detail": "program did not compile: jq: error: Reduce is not supported yet",
          "expect_failure": false,
          "expected": [
            "96"
          ],
          "actual": []
        },
        {
          "line": 2297,
          "program": "[ foreach .[] as $try (1 as $catch | $catch - 1; . + $try; .) ]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Foreach is not supported yet",
          "expect_failure": false,
          "expected": [
            "[10,19,27,34]"
          ],
          "actual": []
        },
        {
          "line": 2538,
          "program": "foreach .[] as $x (0, 1; . + $x)",
          "status": "fail",
          "detail": "program did not compile: jq: error: Foreach is not supported yet",
          "expect_failure": false,
          "expected": [
            "1",
            "3",
            "2",
            "4"
          ],
          "actual": []
        }
      ]
    }
    
    0 passed, 15 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=15 error=0 skip=0 total=15 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 15, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "bcae7a88-3868-59db-97a2-ebf7922217a2.py", line 20, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 15, 'error': 0, 'skip': 0}
- RED: a0d28cc4-3a92-5dfe-8b26-5124232e2bea (FEATURE-Conversion.md)
  intent: The corpus conversion programs that need only conditionals, error handling and earlier features produce the upstream values and messages.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
      ],
      "corpus": "jq.test",
      "summary": {
        "pass": 0,
        "fail": 9,
        "error": 0,
        "skip": 0
      },
      "cases": [
        {
          "line": 106,
          "program": "[.[]|tojson|fromjson]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function tojson/0 is not defined",
          "expect_failure": false,
          "expected": [
            "[\"foo\",1,[\"a\",1,\"b\",2,{\"foo\":\"bar\"}]]"
          ],
          "actual": []
        },
        {
          "line": 697,
          "program": "1 + tonumber + (\"10\" | tonumber)",
          "status": "fail",
          "detail": "program did not compile: jq: error: function tonumber/0 is not defined",
          "expect_failure": false,
          "expected": [
            "15"
          ],
          "actual": []
        },
        {
          "line": 701,
          "program": "\"123\\u0000456\" | try tonumber catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function tonumber/0 is not defined",
          "expect_failure": false,
          "expected": [
            "\"string (\\\"123\\\\u0000456\\\") cannot be parsed as a number\""
          ],
          "actual": []
        },
        {
          "line": 705,
          "program": "map(toboolean)",
          "status": "fail",
          "detail": "program did not compile: jq: error: function toboolean/0 is not defined",
          "expect_failure": false,
          "expected": [
            "[false,true,false,true]"
          ],
          "actual": []
        },
        {
          "line": 709,
          "program": ".[] | try toboolean catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function toboolean/0 is not defined",
          "expect_failure": false,
          "expected": [
            "\"null (null) cannot be parsed as a boolean\"",
            "\"number (0) cannot be parsed as a boolean\"",
            "\"string (\\\"tru\\\") cannot be parsed as a boolean\"",
            "\"string (\\\"truee\\\") cannot be parsed as a boolean\"",
            "\"string (\\\"fals\\\") cannot be parsed as a boolean\"",
            "\"string (\\\"falsee\\\") cannot be parsed as a boolean\"",
            "\"array ([]) cannot be parsed as a boolean\"",
            "\"object ({}) cannot be parsed as a boolean\""
          ],
          "actual": []
        },
        {
          "line": 720,
          "program": "\"true\\u0000x\", \"false\\u0000\" | try toboolean catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function toboolean/0 is not defined",
          "expect_failure": false,
          "expected": [
            "\"string (\\\"true\\\\u0000x\\\") cannot be parsed as a boolean\"",
            "\"string (\\\"false\\\\u0000\\\") cannot be parsed as a boolean\""
          ],
          "actual": []
        },
        {
          "line": 2241,
          "program": ".[] as $n | $n+0 | [., tostring, . == $n]",
          "status": "fail",
          "detail": "program did not compile: jq: error: function tostring/0 is not defined",
          "expect_failure": false,
          "expected": [
            "[-9007199254740992,\"-9007199254740992\",true]",
            "[-9007199254740992,\"-9007199254740992\",true]",
            "[9007199254740992,\"9007199254740992\",true]",
            "[9007199254740992,\"9007199254740992\",true]",
            "[13911860366432392,\"13911860366432392\",true]"
          ],
          "actual": []
        },
        {
          "line": 2319,
          "program": "tojson | fromjson",
          "status": "fail",
          "detail": "program did not compile: jq: error: function tojson/0 is not defined",
          "expect_failure": false,
          "expected": [
            "{\"a\":null}"
          ],
          "actual": []
        },
        {
          "line": 2498,
          "program": "try fromjson catch .",
          "status": "fail",
          "detail": "program did not compile: jq: error: function fromjson/0 is not defined",
          "expect_failure": false,
          "expected": [
            "\"Invalid string literal; expected \\\", but got ' at line 1, column 5 (while parsing '{'a': 123}')\""
          ],
          "actual": []
        }
      ]
    }
    
    0 passed, 9 failed, 0 errored
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=9 error=0 skip=0 total=9 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 9, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "a0d28cc4-3a92-5dfe-8b26-5124232e2bea.py", line 32, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 9, 'error': 0, 'skip': 0}
- RED: 21bb0d9a-b80c-5421-a597-f88f002cb4e2 (FEATURE-Conversion.md)
  intent: tonumber rejects padded or partial text, tostring leaves strings alone and encodes containers, and invalid JSON text is a runtime error.
  return code: 1
  stdout:
    .[] | try tonumber catch empty 3  jq: error: function tonumber/0 is not defined
  stderr:
    --- drydock: values at failure ---
      code = 3
    --- drydock: end values ---
    Traceback (most recent call last):
      File "21bb0d9a-b80c-5421-a597-f88f002cb4e2.py", line 10, in <module>
        assert code == 0
               ^^^^^^^^^
    AssertionError

## Post-build programmatic acceptance
- PASS: c01265f9-3bff-5fb5-ada9-12ad55b09442 (FEATURE-Reductions.md)
  intent: ctl002-fold-semantics
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    reduce (1, 2, 3) as $x (0; . + $x, . + $x * 10) 0 60
    
    [foreach (1, 2) as $x (0; . + $x, . + $x * 10)] 0 [1,10,12,30]
    
    reduce (1, 2) as $x (0, 100; . + $x) 0 3
    103
- PASS: 3c61bfc9-337f-587c-b3be-4a10288cfb1b (FEATURE-Reductions.md)
  intent: foreach yields results before a later source error, and a fold over 100000 items completes.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    5 1
    3
    
    0 4999950000
  stderr:
    jq: error: number (3) (not a string)
- PASS: bcae7a88-3868-59db-97a2-ebf7922217a2 (FEATURE-Reductions.md)
  intent: The corpus reduce and foreach cases that need no later capability pass, including destructuring sources.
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
        "pass": 15,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    15 passed, 0 failed, 0 errored
- PASS: a0d28cc4-3a92-5dfe-8b26-5124232e2bea (FEATURE-Conversion.md)
  intent: The corpus conversion programs that need only conditionals, error handling and earlier features produce the upstream values and messages.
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
        "pass": 9,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    9 passed, 0 failed, 0 errored
- PASS: 21bb0d9a-b80c-5421-a597-f88f002cb4e2 (FEATURE-Conversion.md)
  intent: tonumber rejects padded or partial text, tostring leaves strings alone and encodes containers, and invalid JSON text is a runtime error.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .[] | try tonumber catch empty 0 5.43
    0.89
     
    tostring 0 "plain"
     
    tostring 0 "[1,\"a\",{\"b\":null}]"
     
    fromjson 5  jq: error: Unfinished JSON term at EOF at line 1, column 3 (while parsing '[1,')

## Build summary
I'll start by looking at the build directory and the current state of the application.The interpreter already exists. Next I'll check whether reduce/foreach and the conversion builtins are already present, and look at the current conformance state.Parser already produces `Reduce`/`Foreach` nodes, but the interpreter doesn't evaluate them yet, and the conversion builtins are absent. I'll read the interpreter's dispatch and pattern code next, and check the test layout.Next I'll read the static checks for Reduce/Foreach, the jsonio and values APIs I need for the conversion builtins, and the existing test style.I have the picture of the code. Before writing anything, I'll record the baseline: the existing test suite, and the two acceptance selectors against the current code.Baseline: 936 unit tests pass; the reduce/foreach selector has 15 failing cases and the conversion selector has 9. Now I'll read the corpus cases those selectors cover.The corpus confirms the semantics, including one subtle case: `foreach .[] / .[]` depends on binary operators evaluating the right operand as the outer loop, which the existing `BinOp` code should already do. Before editing, I'll confirm the Label/break and reduce-related parser paths work, and check the JSON reader error text the `fromjson` case needs.The reader's error text matches the corpus, and `parse_number` behaves as the spec requires. `label`/`break` belongs to a later story, so my laziness tests will use `error` rather than `break`. Now the edits: fold evaluators first, placed before the `_IDENTITY` constant.Next, the compile functions and node registrations.Now the five conversion builtins, placed before the prelude section.Now I'll run the two acceptance selectors, the conformance slices, and the ACs' program-level checks against the real binary.Both corpus slices are green: 15/15 fold cases and 9/9 conversion cases, with exit 0. Now I'll run the declared acceptance-criterion bodies as written in the spec, from the application root, using a scratch script outside the app directory.All five acceptance-criterion bodies pass against the binary. Next I'll add the project's own tests beside the code, following the pattern in `tests/test_bindings.py`: act on the system, read values back, compare.Before running, I re-derived one expected value by hand: `foreach (1, 2) as $x (0; (. + $x, . - $x); .)` gives `[1, -1, 1, -3]`, not `[1, -1, 1, -1]`, since the second item starts from the state -1. Correcting that expectation:Now the conversion tests, covering each builtin's accepted inputs, rejected inputs, and exact error values.Reviewing the file before running it, I see two defects of mine: `infinite` is not a registered builtin, so that test would fail at compile time, and the NaN test has a stray `.replace` that should be removed. Fixing both to use input text instead:Both failures are errors in my expectations, not the implementation. For the reduce case, I miscounted: item 1 leaves state 100 and item 2 yields max-of-last 200, so `200` is correct. For the `fromjson` case, I passed the quoted text `"1 2"` through `json.dumps`, so the input was the string including its quotes, which is valid JSON. Correcting both:Re-running the two new test files, then the full project suite so I can confirm nothing earlier regressed:Two things. My `fromjson` expectation was wrong again: the shared reader formats errors as `<reason> at line L, column C`, which is what the spec requires. But the second failure is a pre-existing test, `test_unregistered_node_kind_is_a_compile_error`, which now breaks. I need to see what it relies on before changing anything.This test encodes the block-12 state ("reduce has no evaluator yet"), which this block intentionally changes. It is the project's own unit test, not one of the declared acceptance assertions, so updating it is in bounds. I'll keep its purpose, which is that an unregistered node kind is still a compile error, and point it at `label`, which is still unimplemented, rather than deleting the check.I'll also bring the interpreter's module docstring up to date, since it lists what each story owns.Now the final verification pass after all edits: the full unit suite, the two scoped conformance slices (the exact criteria the spec declares), and the acceptance bodies again.RESULT: SUCCESS

FILES CHANGED:
- jqi/interp.py
- tests/test_interp.py
- tests/test_folds.py
- tests/test_conversion.py

SUMMARY:
Both stories are implemented. The parser already produced `Reduce`/`Foreach` nodes, and the interpreter now evaluates them.

- **reduce / foreach (CTL-002):** each runs once per output of INIT and consumes SOURCE lazily, one item at a time, in a loop. Patterns use the shared bindings matcher, including `?//`. `reduce` keeps the last UPDATE output, or null when there is none. `foreach` yields each EXTRACT output as it is produced, with identity as the default extract. The 100000-item fold runs without recursion per item.
- **Conversions (BLT-006):** `tojson`, `fromjson`, `tostring`, `tonumber`, `toboolean` are native builtins. They reuse `jqi.jsonio` for reading, writing and number formatting.

Verification, all run in this session:
- Scoped conformance: `--select` for reduce/foreach gives 15 pass, 0 fail, 0 error, exit 0. The conversion selector gives 9 pass, 0 fail, 0 error, exit 0.
- The acceptance-criterion bodies from both specs pass against `./jq` (fold semantics, lazy/iterative, strictness).
- Unit suite: 994 passed (936 before, plus 58 new). The full corpus was not run, since this is not the terminal story.

Choices I made where the spec was silent, so you can redirect them:
- `fromjson` on a non-string errors with `<type> (<value>) only strings can be parsed`, matching jq's type-error wording.
- `tonumber` uses `jsonio.parse_number`, so the text `nan` converts to NaN, as jq does.
- `reduce`/`foreach` outputs are not paths, so `path(...)` over them is rejected the same way as other computed values.

I changed one existing test. `test_interp.py::test_unregistered_node_kind_is_a_compile_error` used `reduce` as its example of an unregistered node, which this block makes false. I switched its example to `label`, which is still unimplemented. The check itself is unchanged.

Nothing was committed or staged.

BLOCKERS:
- None.

<blueprint-decisions>
[{"spec":"FEATURE-Conversion.md","severity":"Low","subject":"fromjson on a non-string input","decision":"The spec says only that a non-string input is an error. I raise '<type> (<value>) only strings can be parsed', following jq's type_error wording. Is that acceptable, or should it match another message?"},{"spec":"FEATURE-Conversion.md","severity":"Low","subject":"tonumber accepts nan and infinity text","decision":"parse_number accepts the NaN and Infinity spellings, so tonumber on 'nan' yields NaN, as in jq 1.8. The spec's 'numeric text' wording does not settle this. Should it reject those spellings instead?"},{"spec":"FEATURE-Reductions.md","severity":"Low","subject":"Path mode of reduce and foreach","decision":"The spec does not cover path mode. Fold results are computed values, so paths() yields (None, value), the same as other computed values. Is that acceptable?"}]
</blueprint-decisions>

FAILED
