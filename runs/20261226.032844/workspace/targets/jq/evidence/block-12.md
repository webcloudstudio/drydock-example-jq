# Evidence: Block 12 · Service (block-12)

- block type: block
- date: 2026-12-26
- resulting state: closed/verified
- story points (combined assembled cost): 6638
- execution id: 20261226.055320.355Z-0e4bce43

## Stories built
- Implement deletion by path and projection with pick. (PATH-002) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Deletion.md (SP 1526)
- context: ARCHITECTURE_compact.md (SP 679)

## Build directory changes
- jqlang/paths.py
- jqlang/prelude.py
- tests/test_bindings_func001.py
- tests/test_deletion_path002.py

## Pre-build acceptance observation
- RED: e7cb33fb-8b90-584f-993f-24311218365d (FEATURE-Deletion.md)
  intent: delpaths, del and pick delete against the original value and reject the documented invalid forms.
  return code: 1
  stderr:
    jq: error: del/1 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'del(.[1])'], returncode=3, stdout='', stderr='jq: error: del/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "e7cb33fb-8b90-584f-993f-24311218365d.py", line 16, in <module>
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3
- RED: 53b20103-b0f0-51a5-bccd-9d6ecada363d (FEATURE-Deletion.md)
  intent: Deletions resolve against the original array, so duplicates and negative indices do not shift other deletions.
  return code: 1
  stderr:
    jq: error: delpaths/1 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', 'delpaths([[0],[1],[0]])'], returncode=3, stdout='', stderr='jq: error: delpaths/1 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "53b20103-b0f0-51a5-bccd-9d6ecada363d.py", line 17, in <module>
        assert run("delpaths([[0],[1],[0]])", values) == [values[2:]]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "53b20103-b0f0-51a5-bccd-9d6ecada363d.py", line 12, in run
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3

## Post-build programmatic acceptance
- PASS: e7cb33fb-8b90-584f-993f-24311218365d (FEATURE-Deletion.md)
  intent: delpaths, del and pick delete against the original value and reject the documented invalid forms.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [1,3]
    
    {"a":1}
    
    
    "Paths must be specified as an array"
  stderr:
    jq: error (at <stdin>:1): Out of bounds negative array index
    
    
    jq: error (at <stdin>:1): Cannot delete field at object index of array
- PASS: 53b20103-b0f0-51a5-bccd-9d6ecada363d (FEATURE-Deletion.md)
  intent: Deletions resolve against the original array, so duplicates and negative indices do not shift other deletions.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [30,40,50]
    
    [20,30,40]
    
    [10,40,50]
    
    null

## Build summary
Baseline is clear: the existing `paths.py` has `getpath`/`setpath` and `_slice_bounds`, and `pick`/`del` are not yet defined anywhere. I'll add an iterative `delpaths` to `paths.py`, register it as a native builtin, and define `del` and `pick` in the prelude.Now the jq-level definitions, appended to the prelude after the existing defs they rely on:The docstring at the top of `prelude.py` repeats those lines, so I'll insert at the final `"""` instead, which closes `PRELUDE`.Now the acceptance checks from the spec, plus the conformance selection for this story. I'll start with the spec's two ACs and the corpus slice.One failure in the slice. Let me see which case.That failure is `|=` (assignment), which belongs to a later story (PATH-003) and only matched my regex via `getpath`. Everything in scope passes. Next I'll run the two spec acceptance checks verbatim.Both spec acceptance checks pass. Now the scoped conformance selection for this story, then I'll check the non-mutation and edge behavior directly.All 17 in-scope cases pass. Now I'll add project tests in the existing `tests/` style, covering the public entry points, error paths, boundaries, non-mutation, and a deep path that would overflow recursion.I wrote several wrong expectations and one junk line in that file. Rather than patch them piecemeal, I'll rewrite it with the corrected values: the slice-with-descendants results, `pick(first|first)` (the corpus gives `[[10]]`), the overlap check that must call `delpaths` directly, and a deep-path test whose innermost value actually gets a deletion.One failure: `pick(first|first)` gives `[[[10]]]`, but the corpus case for the same program passed. Let me check directly with the CLI to see which is right.The CLI output `[[10]]` is correct and matches the corpus. The bug is in my test: `outputs()` returns a list of all outputs, so one output `[[10]]` is wrapped as `[[[10]]]`. I'll fix the expectation.Now the project's declared test command across the whole suite, to catch regressions, and the spec ACs again after the edit.This pre-existing test uses `delpaths([])` as its example of an unimplemented builtin, which this story now implements. It isn't a declared acceptance assertion, so I'll keep its intent (unknown names are compile errors) and switch it to a name that is genuinely undefined, then say so in the report.Deletion by path and `pick` are in place. Both spec acceptance checks pass, all 17 in-scope conformance cases pass, and the full project suite is green (1464 passed).

**What changed**

- **`jqlang/paths.py`**: added `delpaths(value, paths)`, registered as the native `delpaths/1`.
  - All paths resolve against the original value, so deletions never shift each other.
  - Negative, fractional, NaN, infinite and out-of-range indices follow the spec. Slice keys use the existing slice bounds.
  - The empty path returns `null`. An empty path list returns the input unchanged.
  - Paths longer than 10000 raise `Path too deep`.
  - The walk is iterative, not recursive: nodes are planned breadth-first and assembled bottom-up. A 5000-deep test confirms this.
  - The input is never mutated.
- **`jqlang/prelude.py`**: added `def del(f): delpaths([path(f)]);` and `pick(pathexps)` exactly as `sources/builtin.jq` defines it.
- **`tests/test_deletion_path002.py`** (new): 59 tests covering the verbs, boundaries, error paths, deep paths and non-mutation.
- **`tests/test_bindings_func001.py`**: changed one line (see below).

**Verification run**

- `.venv/bin/python -m pytest -q`: 1464 passed.
- Spec acceptance checks `deletion-corpus` and `deletion-simultaneous`: both pass against `./jq`.
- Scoped conformance `--select 'del|pick'`: 17 pass, 0 fail, 0 error, exit 0. The 17 cases include the `delpaths` cases the story guidance names, plus the 10000 and 10001 depth cases.
- I did not run `sources/full_test.sh`. This story is not the terminal one.

**Decisions to review**

- **Overlapping slices with descendants** are rejected with a runtime error (exit 5). An example is `delpaths([[{"start":0,"end":2},0],[{"start":1,"end":3},0]])`. The spec does not cover this, and jq's own result for it depends on its sequential processing. Identical ranges merge correctly. Happy to change this on replan.
- **Changed an existing test.** `test_unimplemented_builtin_is_still_a_compile_error` used `delpaths([])` as its example of an unimplemented builtin. This story implements `delpaths`, so the test broke. I switched the example to `no_such_builtin([])`, which keeps the test's intent. This is not one of the declared acceptance assertions.

I also ran a broader regex that matched `getpath`/`setpath`. It surfaced one failure, `.[] | try (getpath(...) |= 5)`, which needs assignment (`|=`). That belongs to a later story, so I did not touch it.

RESULT: SUCCESS

FILES CHANGED:
- jqlang/paths.py
- jqlang/prelude.py
- tests/test_deletion_path002.py
- tests/test_bindings_func001.py

SUMMARY:
Implemented `delpaths` as an iterative, original-value-relative deletion in `jqlang/paths.py`, registered as `delpaths/1`. Added `del(f)` and `pick(pathexps)` to the prelude. Added `tests/test_deletion_path002.py`. Both spec acceptance checks pass, the 17 in-scope conformance cases pass, and the full pytest suite passes (1464). One pre-existing test was retargeted from `delpaths` to an undefined name because this story implements `delpaths`.

<blueprint-decisions>
[{"spec":"FEATURE-Deletion.md","severity":"Low","subject":"Slice paths with descendants that overlap other deletions or slices","decision":"Options: merge overlapping pieces, or reject them. I reject with a runtime error (exit 5) when a slice carrying further path keys overlaps another deletion, another descendant slice, or an element that also has descendants. Identical slice ranges with descendants merge into one subarray. Is that acceptable, or should jq's sequential overlap behavior be reproduced on replan?"}]
</blueprint-decisions>
