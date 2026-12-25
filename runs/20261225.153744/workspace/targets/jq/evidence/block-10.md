# Evidence: Block 10 · Service (block-10)

- block type: block
- date: 2026-12-25
- resulting state: closed/verified
- story points (combined assembled cost): 9952
- execution id: 20261225.165236.166Z-2b48919f

## Stories built
- Bind variables and destructuring patterns, including the ?// alternative. (EVAL-004) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-Bindings.md (SP 2341)
- context: ARCHITECTURE_compact.md (SP 663)

## Build directory changes
- jqi/interp.py
- tests/test_bindings.py
- tests/test_interp.py

## Pre-build acceptance observation
- RED: 54c6bf7b-18a6-582a-892a-800b3a8dcb23 (FEATURE-Bindings.md)
  intent: Variables keep the original input for the body, patterns bind by position and key, and shadowing is lexical.
  return code: 1
  stdout:
    .bar as $x | .foo | . + $x 3  jq: error: Bind is not supported yet
  stderr:
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '.bar as $x | .foo | . + $x'], returncode=3, stdout='', stderr='jq: error: Bind is not supported yet\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "54c6bf7b-18a6-582a-892a-800b3a8dcb23.py", line 15, in <module>
        assert run(".bar as $x | .foo | . + $x", doc) == [doc["foo"] + doc["bar"]]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "54c6bf7b-18a6-582a-892a-800b3a8dcb23.py", line 10, in run
        assert result.returncode == 0
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
- RED: a513ad99-40fb-5351-b4d4-019024016104 (FEATURE-Bindings.md)
  intent: A failing body moves to the next alternative while keeping earlier output, and the last alternative's error propagates.
  return code: 1
  stdout:
    . as [$a] ?// [$b] | $b, $a.x, 1 3  jq: error: Bind is not supported yet
  stderr:
    --- drydock: values at failure ---
      code = 3
    --- drydock: end values ---
    Traceback (most recent call last):
      File "a513ad99-40fb-5351-b4d4-019024016104.py", line 14, in <module>
        assert code == 0
               ^^^^^^^^^
    AssertionError
- RED: ec6cc5ea-4649-514c-9664-31abb8532fa5 (FEATURE-Bindings.md)
  intent: In path mode the bound source is read by value and the body still reports paths.
  return code: 1
  stderr:
    --- drydock: values at failure ---
      node = Bind(source=Index(target=Identity(), key=Literal(value='k'), optional=False), patterns=(VarPattern(name='k'),), body=Index(target=Identity(), key=Var(name='k'), optional=False))
    --- drydock: end values ---
    Traceback (most recent call last):
      File "ec6cc5ea-4649-514c-9664-31abb8532fa5.py", line 9, in <module>
        observed = [json.loads(dumps(path)) for path, _ in compile_program(".k as $k | .[$k]").paths(doc)]
                                                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/interp.py", line 860, in compile_program
        return Program(_compile(tree.body))
                       ^^^^^^^^^^^^^^^^^^^
      File "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jqi/interp.py", line 164, in _compile
        raise CompileError(f"{type(node).__name__} is not supported yet")
    jqi.lexer.CompileError: Bind is not supported yet
- RED: 181a6914-900e-57bc-9e7b-6f66831c0597 (FEATURE-Bindings.md)
  intent: Corpus binding and destructuring cases that need no later feature pass.
  return code: 1
  stdout:
    {
      "candidate": [
        "/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/jq"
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
          "line": 498,
          "program": "1 as $x | 2 as $y | [$x,$y,$x]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,2,1]"
          ],
          "actual": []
        },
        {
          "line": 502,
          "program": "[1,2,3][] as $x | [[4,5,6,7][$x]]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[5]",
            "[6]",
            "[7]"
          ],
          "actual": []
        },
        {
          "line": 508,
          "program": "42 as $x | . | . | . + 432 | $x + 1",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "43"
          ],
          "actual": []
        },
        {
          "line": 512,
          "program": "1 + 2 as $x | -$x",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "-3"
          ],
          "actual": []
        },
        {
          "line": 516,
          "program": "\"x\" as $x | \"a\"+\"y\" as $y | $x+\",\"+$y",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "\"x,ay\""
          ],
          "actual": []
        },
        {
          "line": 520,
          "program": "1 as $x | [$x,$x,$x as $x | $x]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,1,1]"
          ],
          "actual": []
        },
        {
          "line": 524,
          "program": "[1, {c:3, d:4}] as [$a, {c:$b, b:$c}] | $a, $b, $c",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "1",
            "3",
            "null"
          ],
          "actual": []
        },
        {
          "line": 530,
          "program": ". as {as: $kw, \"str\": $str, (\"e\"+\"x\"+\"p\"): $exp} | [$kw, $str, $exp]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1, 2, 3]"
          ],
          "actual": []
        },
        {
          "line": 534,
          "program": ".[] as [$a, $b] | [$b, $a]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[null, 1]",
            "[2, 1]"
          ],
          "actual": []
        },
        {
          "line": 539,
          "program": ". as $i | . as [$i] | $i",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "0"
          ],
          "actual": []
        },
        {
          "line": 543,
          "program": ". as [$i] | . as $i | $i",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[0]"
          ],
          "actual": []
        },
        {
          "line": 637,
          "program": "[-1 as $x | 1,$x]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,-1]"
          ],
          "actual": []
        },
        {
          "line": 929,
          "program": ". as {$a, b: [$c, {$d}]} | [$a, $c, $d]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,2,3]"
          ],
          "actual": []
        },
        {
          "line": 933,
          "program": ". as {$a, $b:[$c, $d]}| [$a, $b, $c, $d]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1,[2,{\"d\":3}],2,{\"d\":3}]"
          ],
          "actual": []
        },
        {
          "line": 938,
          "program": ".[] | . as {$a, b: [$c, {$d}]} ?// [$a, {$b}, $e] ?// $f | [$a, $b, $c, $d, $e, $f]",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[1, null, 2, 3, null, null]",
            "[4, 5, null, null, 7, null]",
            "[null, null, null, null, null, \"foo\"]"
          ],
          "actual": []
        },
        {
          "line": 945,
          "program": ".[] | . as {a:$a} ?// {a:$a} ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [],
          "actual": []
        },
        {
          "line": 949,
          "program": ".[] as {a:$a} ?// {a:$a} ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [],
          "actual": []
        },
        {
          "line": 953,
          "program": "[[3],[4],[5],6][] | . as {a:$a} ?// {a:$a} ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [],
          "actual": []
        },
        {
          "line": 957,
          "program": "[[3],[4],[5],6] | .[] as {a:$a} ?// {a:$a} ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [],
          "actual": []
        },
        {
          "line": 961,
          "program": ".[] | . as {a:$a} ?// {a:$a} ?// $a | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 968,
          "program": ".[] as {a:$a} ?// {a:$a} ?// $a | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 975,
          "program": "[[3],[4],[5],6][] | . as {a:$a} ?// {a:$a} ?// $a | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 982,
          "program": "[[3],[4],[5],6] | .[] as {a:$a} ?// {a:$a} ?// $a | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 989,
          "program": ".[] | . as {a:$a} ?// $a ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 996,
          "program": ".[] as {a:$a} ?// $a ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 1003,
          "program": "[[3],[4],[5],6][] | . as {a:$a} ?// $a ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 1010,
          "program": "[[3],[4],[5],6] | .[] as {a:$a} ?// $a ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 1017,
          "program": ".[] | . as $a ?// {a:$a} ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 1024,
          "program": ".[] as $a ?// {a:$a} ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 1031,
          "program": "[[3],[4],[5],6][] | . as $a ?// {a:$a} ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 1038,
          "program": "[[3],[4],[5],6] | .[] as $a ?// {a:$a} ?// {a:$a} | $a",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "[3]",
            "[4]",
            "[5]",
            "6"
          ],
          "actual": []
        },
        {
          "line": 2281,
          "program": "123 as $label | $label",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "123"
          ],
          "actual": []
        },
        {
          "line": 2293,
          "program": "1 as $foreach | 2 as $and | 3 as $or | { $foreach, $and, $or, a }",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "{\"foreach\":1,\"and\":2,\"or\":3,\"a\":4}"
          ],
          "actual": []
        },
        {
          "line": 2308,
          "program": "1 as $x | \"2\" as $y | \"3\" as $z | { $x, as, $y: 4, ($z): 5, if: 6, foo: 7 }",
          "status": "fail",
          "detail": "program did not compile: jq: error: Bind is not supported yet",
          "expect_failure": false,
          "expected": [
            "{\"x\":1,\"as\":8,\"2\":4,\"3\":5,\"if\":6,\"foo\":7}"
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
      File "181a6914-900e-57bc-9e7b-6f66831c0597.py", line 23, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 34, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: 54c6bf7b-18a6-582a-892a-800b3a8dcb23 (FEATURE-Bindings.md)
  intent: Variables keep the original input for the body, patterns bind by position and key, and shadowing is lexical.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    .bar as $x | .foo | . + $x 0 210
     
    . as $i | [(. * 2 | . as $i | $i), $i] 0 [10,5]
     
    . as [$a, $b] | [$b, $a] 0 [null,1]
     
    . as {$a, $b: [$c, {$d}]} | [$a, $b, $c, $d] 0 [1,[2,{"d":3}],2,3]
     
    . as {("a" + "b"): $v} | $v 0 7
     
    .[] as $x | $x, .[0] 0 4
    4
    5
    4
     
    1 as $x | "k" as $y | {$x, $y: 2} 0 {"x":1,"k":2}
- PASS: a513ad99-40fb-5351-b4d4-019024016104 (FEATURE-Bindings.md)
  intent: A failing body moves to the next alternative while keeping earlier output, and the last alternative's error propagates.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    . as [$a] ?// [$b] | $b, $a.x, 1 0 null
    3
    null
    1
     
    . as {$a} ?// [$b] | [$a, $b] 0 [null,3]
     
    . as [$a] ?// [$b] | .x 5  jq: error: Cannot index array with string ("x")
- PASS: ec6cc5ea-4649-514c-9664-31abb8532fa5 (FEATURE-Bindings.md)
  intent: In path mode the bound source is read by value and the body still reports paths.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/build/.drydock-candidates/d451c882-6267-4e9d-afba-1d9c01537700/bd347da0-e938-455d-8c58-e1ef0b6aa211/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [['b']]
- PASS: 181a6914-900e-57bc-9e7b-6f66831c0597 (FEATURE-Bindings.md)
  intent: Corpus binding and destructuring cases that need no later feature pass.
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
        "pass": 34,
        "fail": 0,
        "error": 0,
        "skip": 0
      },
      "cases": []
    }
    
    34 passed, 0 failed, 0 errored

## Build summary
I'll start by checking the build directory's current state and the existing application files.The existing interpreter is in place. Next I'll read the core modules that the bindings work touches.The parser already produces `Bind` nodes with `?//` alternatives, but `interp.py` has no evaluator for `Bind`. Next I'll check how the static checks and the other modules handle patterns and variables.Key findings so far: `interp.py` has no evaluator for `Var`, `Bind`, `Reduce`, or `Foreach`, so `$name` doesn't work at all yet. Before designing the change, I'll check the test conventions and the current test baseline.Baseline is green: 766 tests pass. Before I decide where the new code goes, I'll check how earlier blocks wired their modules and what the conformance selector currently matches.Block 8 and block 9 both extended `interp.py` directly, so I'll follow that pattern. The plan:

- Register `Var` and `Bind` evaluators in `interp.py`.
- Put one shared pattern matcher behind them. It takes the outer environment for computed keys separately from the accumulating environment, so keys see only the outer scope as `checks.py` requires.
- Implement `?//` so the body's outputs are pulled outside the `try`. That keeps consumer errors from being mistaken for body failures.

I'll start with the module docstring and the evaluators.Next I'll add the compilers and register the two new node kinds.The `_pattern_names` docstring is inaccurate, so I'll fix it before running anything.Now I'll run the three declared binding acceptance checks and the conformance slice, using scratch scripts kept outside the project.All three declared binding checks pass. Next is the conformance slice, using the exact `--select` form from the criterion.The conformance slice passes: 34 selected cases, 0 failed, 0 errored. Before I write the project tests, I'll check the trickier behaviours (scope of computed keys, multiple key outputs, consumer and error boundaries, path mode) against the CLI, so I'm verifying the semantics and not just the code.Every result matches jq's documented semantics. The `error/0` and `[]` pattern results are correct for this stage (`error` isn't built yet, and empty array patterns are a syntax error). Next I'll write the project tests beside the code, mirroring the declared acceptance checks and adding finer coverage.Before running the file I re-checked my expected values by hand and found several I got wrong: the `| $x` after a parenthesised bind, the `(1, [2]) as ...` case, the sole-pattern `?//` case, and the per-source-output test. I also left an unused `note` builtin and a weak assertion with `or` clauses. I'll correct those now.Now I'll run the new test file on its own, then the full suite.One existing test now fails. I'll read it to see whether it depended on `Var` being unregistered.That test used `1 as $x | $x` as its example of an unregistered node kind. That premise is no longer true once bindings are registered. The test's intent is that an unregistered node kind is a compile error, so I'll point it at `reduce`, which is still unregistered, rather than deleting the check.Next, the full suite again, plus the three declared checks and the conformance slice, all re-run against the final code.Bindings are implemented and every declared check passes. The full suite is 823 passed (766 before, plus 57 new), with 0 failed.

RESULT: SUCCESS

FILES CHANGED:
- jqi/interp.py
- tests/test_bindings.py
- tests/test_interp.py

SUMMARY:
- **Evaluators:** `$name` (`_VarEval`) and `E as P1 ?// P2 | body` (`_BindEval`) are registered in `interp.py`. Both modes work: in path mode the source is read by value and the body keeps path tracking.
- **Shared matcher:** one matcher covers array patterns (missing elements bind null), object patterns (`{$a}`, `{$a: P}`, `{name: P}`, keyword and string keys) and computed keys. Keys see only the scope enclosing the pattern, and several key outputs give one binding set each, in order. `reduce` and `foreach` are not registered in this block; they can reuse the matcher later.
- **`?//`:** every name in any alternative starts as null. An alternative that fails to match or whose body raises a `JqError` is abandoned, and outputs already produced are kept. Only the last alternative's error propagates. The body's outputs are pulled outside the `try`, so an error raised by the consumer is never treated as a failed alternative. `Break` and `Halt` pass through.
- **Declared checks:** the three `bindings-*` acceptance checks pass as written. I ran them as scratch scripts copied verbatim from the spec, outside the project. The conformance slice passes: 34 selected cases, 0 failed, 0 errored.
- **Tests:** `tests/test_bindings.py` has 57 tests. They cover shadowing, source ordering, array and object patterns, `?//` edge cases, path mode, laziness, and CLI exit codes. I checked the expected values against the jq CLI before encoding them.
- **Existing test changed:** `test_unregistered_node_kind_is_a_compile_error` used `1 as $x | $x` as its unregistered-node example. Bindings are now registered, so that premise no longer held. I changed its example to `reduce ...`, which is still unregistered, and kept the test's intent.

Decisions (choices I made where the spec left room):
- When an alternative fails partway through, I abandon all of its remaining binding sets, not just the current one. This is my reading of "moves to the next alternative."
- Path-mode bound variables yield a non-path value, the same as literals.

BLOCKERS: none.

<blueprint-decisions>
[{"spec":"FEATURE-Bindings.md","severity":"Low","subject":"Scope of a failed ?// alternative when its pattern yields several binding sets","decision":"A computed key can yield several binding sets for one alternative. When matching or the body fails partway through, I abandon all remaining sets of that alternative and move to the next one. The spec says only 'moves to the next alternative', so I read it as the whole alternative. Is that acceptable, or should each binding set retry independently?"}]
</blueprint-decisions>
