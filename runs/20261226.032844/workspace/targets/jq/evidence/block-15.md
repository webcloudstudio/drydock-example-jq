# Evidence: Block 15 · Service (block-15)

- block type: block
- date: 2026-12-26
- resulting state: closed/verified
- story points (combined assembled cost): 8132
- execution id: 20261226.060804.407Z-72d04449

## Stories built
- Implement math builtins and numeric edge behavior. (BLT-009) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Math.md (SP 2900)
- context: ARCHITECTURE_compact.md (SP 679)

## Build directory changes
- jqlang/evaluator.py
- jqlang/math_builtins.py
- jqlang/prelude.py
- jqlang/values.py
- tests/test_math_blt009.py
- tests/test_values.py

## Pre-build acceptance observation
- RED: 34d8c518-eddc-5e37-b2ac-49ab93dc79f6 (FEATURE-Math.md)
  intent: Representative one, two and three argument functions agree with the C math library on inputs inside their domains.
  return code: 1
  stderr:
    jq: error: sin/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[sin, cos, tan, asin, acos, atan, sinh, cosh, tanh, exp, log, log2, log10, log1p, expm1, sqrt, erf, erfc, lgamma, tgamma, pow(2.0;10.0), atan2(1.0;2.0), hypot(3.0;4.0), fmod(7.5;2.0), copysign(3.0;-1.0), fmax(1.0;2.0), fmin(1.0;2.0), fma(2.0;3.0;4.0)]'], returncode=3, stdout='', stderr='jq: error: sin/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "34d8c518-eddc-5e37-b2ac-49ab93dc79f6.py", line 26, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 391757ef-89a4-54da-bf18-7073ccdc22ec (FEATURE-Math.md)
  intent: Domain errors become NaN or infinity, classification builtins answer as specified, and decimal support reports false.
  return code: 1
  stderr:
    jq: error: infinite/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[(infinite|isinfinite), (nan|isnan), (1|isnormal), (0|isnormal), (nan|isfinite), (infinite|isfinite), have_decnum, have_literal_numbers, (-1|sqrt|isnan), (0|log|isinfinite), (1000|exp|isinfinite)]'], returncode=3, stdout='', stderr='jq: error: infinite/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "391757ef-89a4-54da-bf18-7073ccdc22ec.py", line 13, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: bedfcc30-eded-5acb-af5a-42ac61dbb7f6 (FEATURE-Math.md)
  intent: An unavailable function raises a catchable runtime error, and an unmodified large literal survives output unchanged.
  return code: 1
  stderr:
    jq: error: j0/0 is not defined
    
    --- drydock: values at failure ---
      uncaught = CompletedProcess(args=['./jq', '-c', 'j0'], returncode=3, stdout='', stderr='jq: error: j0/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "bedfcc30-eded-5acb-af5a-42ac61dbb7f6.py", line 7, in <module>
        assert uncaught.returncode == 5, uncaught.returncode
               ^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3

## Post-build programmatic acceptance
- PASS: 34d8c518-eddc-5e37-b2ac-49ab93dc79f6 (FEATURE-Math.md)
  intent: Representative one, two and three argument functions agree with the C math library on inputs inside their domains.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [0.479425538604203,0.8775825618903728,0.5463024898437905,0.5235987755982989,1.0471975511965979,0.4636476090008061,0.5210953054937474,1.1276259652063807,0.46211715726000974,1.6487212707001282,-0.6931471805599453,-1,-0.3010299956639812,0.4054651081081644,0.6487212707001282,0.7071067811865476,0.5204998778130465,0.4795001221869535,0.5723649429247004,1.7724538509055159,1024,0.4636476090008061,5,1.5,-3,2,1,10]
- PASS: 391757ef-89a4-54da-bf18-7073ccdc22ec (FEATURE-Math.md)
  intent: Domain errors become NaN or infinity, classification builtins answer as specified, and decimal support reports false.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [true,true,true,false,true,false,false,false,true,true,true]
- PASS: bedfcc30-eded-5acb-af5a-42ac61dbb7f6 (FEATURE-Math.md)
  intent: An unavailable function raises a catchable runtime error, and an unmodified large literal survives output unchanged.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [100000000000000000001]
  stderr:
    jq: error (at <stdin>:1): j0/0 is not available: the Bessel functions are not implemented

## Build summary
Baseline is clear: 1565 pytest cases pass, and the conformance run is at 495 passed / 42 failed, with the math-related failures among them. I'll add a `math_builtins` module, register it, and make the small literal and prelude changes the spec needs.A couple of cleanups before wiring it in: `_fmod` is needlessly convoluted, and `fabs` is listed twice.Now I'll register the module in the evaluator, add the jq-level definitions to the prelude, and fix the out-of-range literal form in `values.py`.`values.py` now uses `decimal` but doesn't import it yet. Adding that, then running the conformance corpus and the unit tests.Conformance went from 495 to 521 passing; every remaining failure except `jq.test:2014` belongs to other stories (`IN`, `INDEX`, `JOIN`, `builtins`, `walk`). Looking at 2014 now.The mismatch is real: `describe` (used for error messages) writes the literal text, but the spec says error messages and string interpolation use the double value. Checking where `describe` and interpolation's `_text` are used before changing them.I'll switch `describe` (error messages) and the evaluator's `_text` (string interpolation) to double values. Output and `@json` keep the literal text.One existing unit test encodes the old literal-in-error-message behaviour, which the FEATURE-Math spec explicitly changes ("error messages use the double value"). The corpus case 2014 is the authority here. I'll update that test to the double form.Now the project test file for this block, covering the math builtins, classification, literal and error-form behaviour, and the unavailable Bessel functions.I wrote a few sloppy assertions in that file (`or True` placeholders, a `if False` expression, and a predicted `1e-05` format I haven't verified). I'll clean those up and check the uncertain expectations against actual output instead of guessing.Case 2014 still fails, and the reason is real: jq truncates number dumps with the `...` ellipsis too (`12345678901234568000000000...`, 26 digits plus the ellipsis, 29 bytes), but `describe` only added it for strings and containers. Fixing `describe` to apply the ellipsis to every truncated dump.The old `_CLOSERS` table is now unused, so I'll remove it, and fix the sloppy assertions in the test file.The `fma` overflow-based test I wrote was wrong: `-1e308 * 10` overflows to `-inf` before `fma` sees it. Replacing it with a case where single rounding is observable.Two failures. The `fma` overflow path converts the exact numerator to float, which overflows; I'll use the sign of the value instead. The `-infinite` program produced no stdout, so I need to see what it did before deciding anything.That's the CLI treating `-infinite` as an option, which is the same as real jq; the implementation is fine. I'll change the test to `-(infinite)` and fix the `fma` overflow sign.All 1753 unit tests pass. Conformance is at 522 passed; I checked that none of the 15 remaining failures involve math (they are `IN`, `INDEX`, `JOIN`, `builtins`, and `walk`, which belong to other blocks). Next I'll run the three FEATURE-Math acceptance criteria verbatim from a scratch directory outside the application, plus the story's corpus slice.All three acceptance criteria pass when run verbatim, and the story's corpus slice passes 22/22. Last, I'll confirm that only the intended files changed and that nothing under `sources/` was touched.RESULT: SUCCESS

FILES CHANGED:
- jqlang/math_builtins.py (new)
- jqlang/evaluator.py
- jqlang/prelude.py
- jqlang/values.py
- tests/test_math_blt009.py (new)
- tests/test_values.py

SUMMARY:
- **Math builtins** (`jqlang/math_builtins.py`): all one-, two- and three-argument functions in FEATURE-Math, plus `infinite`, `isinfinite`, `isnan`, `isnormal`, `fabs`, `have_decnum` and `have_literal_numbers`. Domain errors give NaN, poles and overflow give signed infinity, and no Python exception escapes. Non-number inputs raise `<type> (<value>) number required`. `j0 j1 jn y0 y1 yn` are defined and raise a catchable error. `fma` is computed exactly with `Fraction`. `nan` was already in `loops.py`, so I left it there.
- **Prelude**: `abs`, `isfinite`, `normals` and `finites` are jq definitions copied from `sources/builtin.jq`.
- **Numeric edge behaviour** (`values.py`): a literal outside the double range is written in canonical `Decimal` form (`9E+999999999`). `describe` (error messages) and string interpolation now use double values. Truncated dumps end in `...`, including numbers; the corpus expects `number (12345678901234568000000000...)`.
- **Tests**: `tests/test_math_blt009.py` adds 140+ cases. In `tests/test_values.py` I replaced one test that asserted literal digits in error messages. The spec now says error messages use doubles, so it asserts the double form.

Verification, all run:
- `.venv/bin/python -m pytest -q`: 1753 passed (baseline was 1565).
- Conformance `sources/run_conformance.py`: 522 passed, 15 failed, 0 errored, 13 skipped. Baseline was 495 passed, 42 failed. The 15 remaining failures are `IN`, `INDEX`, `JOIN`, `builtins` and `walk`, which belong to other blocks. Math-related failures are now 0.
- The three FEATURE-Math acceptance criteria (`math-functions`, `math-classification`, `math-unavailable-and-literals`), run verbatim from a scratch directory: all pass.
- The story's corpus slice (`abs`, `fabs`, `have_decnum`, `isnan`, `infinite`, `del(.[nan`, `has(nan)`, `fromjson | isnan`, `{x:-1}`): 22 passed, 0 failed.

Choices I made where the spec left room:
- `@json` and `output` still write the literal text of unmodified numbers. The spec names only tostring, tojson, interpolation and error messages as double-valued.
- Non-finite multi-argument edge cases (for example `scalb` with a non-integer exponent) are NaN, following C.
- The jq-level `isfinite` returns true for NaN, matching `builtin.jq`.

Not done: I did not commit. `-infinite` as a bare CLI argument is parsed as an option (exit 2), the same as real jq, so the test uses `-(infinite)`.

<blueprint-decisions>
[{"spec":"FEATURE-Math.md","severity":"Low","subject":"Truncated describe dumps for numbers","decision":"Truncated numeric dumps in error messages now end with the ellipsis, as the corpus case jq.test:2014 expects (12345678901234568000000000...). I changed the existing describe test to match. Is that the intended form?"}]
</blueprint-decisions>
