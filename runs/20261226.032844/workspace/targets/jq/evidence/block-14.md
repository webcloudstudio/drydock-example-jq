# Evidence: Block 14 · Service (block-14)

- block type: block
- date: 2026-12-26
- resulting state: closed/verified
- story points (combined assembled cost): 6442
- execution id: 20261226.060615.754Z-604e4c0c

## Stories built
- Implement mapping, entry conversion, add and type selector builtins. (BLT-002) [story]

## Stacked context
- stack: python_compact.md (SP 1490)
- compass: COMPASS.md (SP 2787)
- implements: FEATURE-Collections.md (SP 1357)
- context: ARCHITECTURE_compact.md (SP 679)

## Build directory changes
- jqlang/prelude.py
- tests/test_collections_blt002.py

## Pre-build acceptance observation
- RED: bca8465c-4130-5117-855a-c08bf9b59891 (FEATURE-Collections.md)
  intent: The interpreter evaluates the map_values, entry conversion, add and type selector programs of this story.
  return code: 1
  stdout:
    to_entries 3  jq: error: to_entries/0 is not defined
  stderr:
    --- drydock: values at failure ---
      program = 'to_entries'
      result = CompletedProcess(args=['./jq', '-c', 'to_entries'], returncode=3, stdout='', stderr='jq: error: to_entries/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "bca8465c-4130-5117-855a-c08bf9b59891.py", line 17, in <module>
        assert result.returncode == 0, program
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: to_entries
- RED: 791dec4a-34ba-5e75-bd4e-d95905653ecf (FEATURE-Collections.md)
  intent: map_values uses only the first output and drops empty ones, and the number and string selectors filter by type.
  return code: 1
  stderr:
    jq: error: numbers/0 is not defined
    
    --- drydock: values at failure ---
      result = CompletedProcess(args=['./jq', '-c', '[.[] | numbers]'], returncode=3, stdout='', stderr='jq: error: numbers/0 is not defined\n')
    --- drydock: end values ---
    Traceback (most recent call last):
      File "791dec4a-34ba-5e75-bd4e-d95905653ecf.py", line 17, in <module>
        assert run("[.[] | numbers]", mixed) == [[mixed[0], mixed[6]]]
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "791dec4a-34ba-5e75-bd4e-d95905653ecf.py", line 12, in run
        assert result.returncode == 0, result.returncode
               ^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 3

## Post-build programmatic acceptance
- PASS: bca8465c-4130-5117-855a-c08bf9b59891 (FEATURE-Collections.md)
  intent: The interpreter evaluates the map_values, entry conversion, add and type selector programs of this story.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    to_entries 0 [{"key":"a","value":1}]
     
    from_entries 0 {"a":1}
     
    from_entries 0 {}
     
    with_entries(.) 0 {"a":1}
     
    add 0 6
     
    add 0 null
     
    map_values(. + 1) 0 [2,3]
     
    [.[] | objects] 0 [{"a":2}]
- PASS: 791dec4a-34ba-5e75-bd4e-d95905653ecf (FEATURE-Collections.md)
  intent: map_values uses only the first output and drops empty ones, and the number and string selectors filter by type.
  target interpreter: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/build/.drydock-candidates/8192411a-0277-4f36-b0ce-40d1942d3ee5/885de6a2-a620-49a8-980b-9a0a3c97b274/application/.venv/bin/python
  provisioning: not required
  return code: 0
  stdout:
    [1,2]
    
    ["a"]
    
    [1]
    
    []
    
    {"b":true}
    
    null

## Build summary
Baseline is green (1518 passed). Now I'll add the collection definitions to the prelude, copied from `sources/builtin.jq` in dependency order.Now let me exercise the acceptance programs and the story's conformance selector directly.Outputs match the jq semantics I expected (the first few errors were my own mismatched sample inputs, not bugs). Now the conformance selector for the story's programs, plus the acceptance-style check:Six failures in the broad selector. Let me see which cases they are and whether they belong to this story.All six failures are `sqrt`, `have_decnum`, `abs`, and `fabs`, which are not defined in this block's scope (math and other story blocks). None of the failing cases exercise the collection builtins. Next I'll write the project tests for this story's behavior, in the existing in-process style.I left two bad tests in that file: a placeholder with `or True` that asserts nothing, and a mislabeled empty-array selector test. Also `add(.)` on `1` returns `1`, not an error, so that expectation was wrong. Fixing them now.That last test I just added is weak too (name claims something it doesn't check). Removing it, and fixing the mislabeled selector test.Now the new tests plus the full project suite, and the declared acceptance programs.All 1565 pass. Now I'll run the two declared acceptance criteria verbatim from the spec, from a script kept outside the application directory.Both declared criteria pass, and the spot checks look right. Last, the conformance selector scoped to this story's programs, excluding the out-of-scope `map(abs)`-style cases:Mapping, entry conversion, `add`, and the type selectors are implemented in the jq prelude, and both declared acceptance criteria pass. The full project suite is green at 1565 tests.

Two selector cases still fail, `sqrt` and `have_decnum`. They contain `add` but belong to other blocks. The other four story-related failures from the broader selector (`abs`, `fabs`) are also out of scope.

RESULT: SUCCESS

FILES CHANGED:
- jqlang/prelude.py
- tests/test_collections_blt002.py

SUMMARY:
- **Builtins added to `PRELUDE`** (copied from `sources/builtin.jq`, in dependency order after `pick`): `add/1`, `add/0`, `map_values/1` (`.[] |= f`), `to_entries`, `from_entries`, `with_entries/1`, and the selectors `arrays`, `objects`, `iterables`, `booleans`, `numbers`, `strings`, `nulls`, `values`, `scalars`. `map/1` is unchanged, and `sources/` is untouched.
- **Declared acceptance criteria** (`collections-corpus` and `collections-selectors`), run verbatim from `/tmp` with `python3 -I`: both pass.
- **Project tests:** `tests/test_collections_blt002.py` adds 47 in-process tests covering each builtin, the empty, single, and many boundaries, `from_entries` key and value fallbacks, and selector ordering. `pytest -q` reports 1565 passed (baseline before this change was 1518).
- **Conformance selector** for the story's programs (`to_entries|from_entries|with_entries|map_values|add`): 8 pass, 2 fail. Both failures are out-of-scope builtins: `sqrt/0` (line 838) and `have_decnum/0` (line 2014). I did not add either.
- **Broader selector** including `map(abs)`/`map(fabs)` cases: those fail with `abs`/`fabs` undefined. `abs` is in `builtin.jq` but not in this block's spec, so I left it for its own block.

Choices I made:
- `from_entries` and `with_entries` follow `builtin.jq` exactly, including `.key // .Key // .name // .Name` and `add // {}`. The spec's wording alone was ambiguous on that.
- `map_values` uses the existing `|=` from the assignment block, as the spec's `.[] |= f` form implies.

No git operations were performed.
