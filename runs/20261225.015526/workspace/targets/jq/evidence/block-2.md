# Evidence: Block 2 · Service (block-2)

- block type: block
- date: 2026-12-24
- resulting state: closed/verified
- story points (combined assembled cost): 14514
- execution id: 20261225.023911.857Z-8cd8f5cf

## Stories built
- Prove the staged conformance assets parse, agree and are complete. (HARN-001) [story]
- Represent jq numbers and encode values as compact JSON. (JSON-002) [story]

## Reusable compacts
- ARCHITECTURE_compact.md

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 5223)
- implements: FEATURE-HarnessReadiness.md (SP 993)
- context: ARCHITECTURE.md (SP 2338)
- stack: common_compact.md (SP 1653)
- implements: FEATURE-NumbersAndOutput.md (SP 2214)

## Build directory changes
- jqi/encoder.py
- jqi/values.py
- tests/test_encoder.py
- tests/test_harness_readiness.py
- tests/test_values.py

## Pre-build acceptance observation
- GREEN (prepassed): 9f6b2935-27f4-5435-8507-a69633b9b0f8 (FEATURE-HarnessReadiness.md)
  intent: The corpus parses into the expected number of cases and every declared exclusion matches a case.
  return code: 0
- RED: b660d75f-24b0-5f45-a9f3-6bff4e4af60e (FEATURE-NumbersAndOutput.md)
  intent: A valid JSON literal keeps its spelling in stdout form, while the tojson form and arithmetic use the double.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "b660d75f-24b0-5f45-a9f3-6bff4e4af60e.py", line 5, in <module>
        from jqi.encoder import dumps
    ModuleNotFoundError: No module named 'jqi.encoder'
- RED: f8d33a0d-2174-52b6-914d-8fb80a7fe2e7 (FEATURE-NumbersAndOutput.md)
  intent: Computed doubles use jq's plain or exponent form, and NaN, infinity and non-JSON spellings are normalized.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "f8d33a0d-2174-52b6-914d-8fb80a7fe2e7.py", line 5, in <module>
        from jqi.encoder import dumps
    ModuleNotFoundError: No module named 'jqi.encoder'
- RED: 97ced2e8-d94e-5259-b6a7-f838aca89bcd (FEATURE-NumbersAndOutput.md)
  intent: Values encode compactly in insertion order, booleans stay booleans and control characters are escaped.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "97ced2e8-d94e-5259-b6a7-f838aca89bcd.py", line 6, in <module>
        from jqi.encoder import dumps
    ModuleNotFoundError: No module named 'jqi.encoder'
- RED: ffed8594-7155-50d6-a2d5-3481a32924fa (FEATURE-NumbersAndOutput.md)
  intent: Deep arrays encode without recursion failure, and only a value deeper than 10000 is replaced by the marker.
  return code: 1
  stderr:
    Traceback (most recent call last):
      File "ffed8594-7155-50d6-a2d5-3481a32924fa.py", line 5, in <module>
        from jqi.encoder import dumps
    ModuleNotFoundError: No module named 'jqi.encoder'

## Post-build programmatic acceptance
- UNVERIFIED: 9f6b2935-27f4-5435-8507-a69633b9b0f8 (FEATURE-HarnessReadiness.md)
  intent: The corpus parses into the expected number of cases and every declared exclusion matches a case.
  provisioning: not required
  error: excluded check: PREBUILD_PASSES empty-tree
- PASS: b660d75f-24b0-5f45-a9f3-6bff4e4af60e (FEATURE-NumbersAndOutput.md)
  intent: A valid JSON literal keeps its spelling in stdout form, while the tojson form and arithmetic use the double.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: f8d33a0d-2174-52b6-914d-8fb80a7fe2e7 (FEATURE-NumbersAndOutput.md)
  intent: Computed doubles use jq's plain or exponent form, and NaN, infinity and non-JSON spellings are normalized.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: 97ced2e8-d94e-5259-b6a7-f838aca89bcd (FEATURE-NumbersAndOutput.md)
  intent: Values encode compactly in insertion order, booleans stay booleans and control characters are escaped.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0
- PASS: ffed8594-7155-50d6-a2d5-3481a32924fa (FEATURE-NumbersAndOutput.md)
  intent: Deep arrays encode without recursion failure, and only a value deeper than 10000 is replaced by the marker.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/build/.drydock-candidates/1458333c-216d-4d4e-bf23-87bdb469988a/d7c6b096-702c-49ef-bf48-591e855f0881/application/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
I'll start by inspecting the build directory and the current state of the application.The package foundation is in place. Next I'll read the harness functions the staging story depends on, and check the corpus counts before writing any code.The `cd` in that command moved me out of the application directory. I'll rerun with absolute paths.The staged assets already agree: 550 cases, 13 exclusions, all matched. Now I'll write the number representation.Next, the encoder. It is iterative, so deep arrays never hit Python's recursion limit.Now the tests. Each declared acceptance assertion gets a test, plus boundary and negative-path tests that read values back through the public interface.Two expectations in that file are wrong, so I'll fix them before running anything: `1.25e16` is plain form under the rule (decimal exponent 17 does not exceed 3+15), and the deep-object assertion uses a sloppy `or`. Also `float("0x10")` raises, so that spelling has to go.Now I'll run the project's test suite with its own environment, then check that `sources/` was not touched.Two failures, both mine. `1.25e17` is plain form by the rule (point 18 does not exceed 3+15), so the test expectation was wrong. The integer-overflow path breaks because `math.copysign` converts its argument to float, so it needs an explicit sign.All 109 tests pass. Next I'll run the declared acceptance assertions verbatim from the blueprint, from the application root, using scripts kept outside the application directory.All five declared assertions pass when run verbatim, and `sources/` is unchanged. Here is the summary.

<reusable-compact filename="ARCHITECTURE.md">
# ARCHITECTURE: jq Interpreter (compact)

- Product: executable `jq` at application root, invoked `./jq -c '<program>'`; Python >=3.11, stdlib only at runtime; reads JSON on stdin, writes one compact JSON value per line per output.
- Package `jqi/` with `jqi/__init__.py`; `pyproject.toml` name `jqi`, empty runtime `dependencies`, pytest only in dev group; committed `uv.lock`; tests in `tests/`, run by `pytest -q`; `.venv` via `uv venv`. The `jq` root executable is not created by the foundation story.
- Pipeline: lex -> parse (AST) -> static resolution -> compile to generator closures -> evaluate each stdin JSON value -> compact encode stdout.
- Exit codes: 0 completed; 3 compile failure (steps 1-4); 5 uncaught runtime error (step 5). Diagnostics to stderr only.
- Value model: null=`None`; boolean=`bool` (never a number); number=`float` or `jqi.values.JNum` (float subclass carrying source literal); string=`str`; array=`list`; object=`dict` with `str` keys, insertion order. Values immutable by convention.
- Evaluation: `values(value, env)` yields outputs lazily in order (backtracking = resuming); `paths(value, path, env)` yields `(output, path)` or `None` path. Yielded outputs stay valid if a later step raises. Environment immutable; new bindings create new env.
- Module ownership: `jqi/values.py` JNum; `jqi/encoder.py` `dumps`; `jqi/decoder.py` `read_values`, `JsonError`; `jqi/errors.py` `CompileError`, `JqError`, error descriptions; `jqi/lexer.py`; `jqi/parser.py`; `jqi/compiler.py`; `jqi/ops/` (access, objects, arithmetic, comparison, interpolation); `jqi/builtins` `register` + native builtins; `jqi/prelude.py` jq-source builtins; `jqi/main.py` args, input loop, output, exit codes (only module reading stdin / writing program output); `jq` delegates to `jqi/main.py`.
- Each module is created by the first story that needs it. No persistence, configuration, file-store, or external-service boundary.
- Guardrails: no third-party jq implementation/binding; never run system `jq`; never write/modify/regenerate/substitute any file under `sources/`; no network or package install at run time; preserve generator order, multiplicity, backtracking, partial output before a runtime error; keep 3 and 5 distinct.
</reusable-compact>

<blueprint-decisions>
[{"spec":"FEATURE-NumbersAndOutput.md","severity":"Low","subject":"Python int beyond double range in dumps","decision":"The spec says an int is treated as a computed number but does not cover ints too large for a double. I encode them as the largest finite double with their sign, matching the infinity rule, rather than raising. Is that acceptable?"}]
</blueprint-decisions>

RESULT: SUCCESS

FILES CHANGED:
- jqi/values.py
- jqi/encoder.py
- tests/test_values.py
- tests/test_encoder.py
- tests/test_harness_readiness.py

SUMMARY:
Block 2 (HARN-001 and JSON-002) is implemented and verified.

- **HARN-001 (staging):** `tests/test_harness_readiness.py` imports `sources/run_conformance.py` in process with `sys.dont_write_bytecode` set, and calls `parse_corpus`, `parse_exclusions` and `apply_exclusions` directly. It checks 550 cases, 13 exclusions, every exclusion matching a case, the module-grammar `%%FAIL` cases present and not excluded, and that a stale exclusion raises `HarnessError`. The harness is never launched, and `--list` is not used anywhere.
- **JSON-002 (numbers and output):**
  - `jqi/values.py` defines `JNum(float)` with a `literal` attribute, plus `HAVE_DECNUM = False`. Arithmetic returns plain floats.
  - `jqi/encoder.py` defines `dumps(value, *, literals=True)` and `format_double`. It uses an explicit stack, not recursion. Preserved literals are written only when they are valid JSON. Doubles use shortest round-trip digits, with exponent form at point ≤ -4 or point > digits + 15. NaN gives `null`, infinity gives the largest double, and negative zero gives `-0`. Depth is capped at 10000, beyond which the unquoted `<skipped: too deep>` marker is written.

Tests and checks I actually ran:
- `.venv/bin/python -m pytest -q` from the application root: **109 passed**.
- All five declared acceptance assertions (`harness-assets-consistent`, `numbers-literal-preservation`, `numbers-double-format`, `numbers-compact-structure`, `numbers-deep-encoding`) were run verbatim from the blueprint with `python -I` from the application root: **all pass**.
- `sources/` is unchanged and contains no `__pycache__`.

Not run: the whole-corpus `full_test.sh` run and any `--select` harness run. Both belong to later stories, and this block does not declare them.

Two of my own test expectations were wrong on the first run (`1.25e16` and `1.25e17` are plain form under the rule). I corrected the expectations, not the encoder. The `dumps(10**400)` path raised `OverflowError` on the first run and is now fixed in the encoder.

BLOCKERS:
- None.
