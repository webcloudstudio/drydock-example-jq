# Evidence: Block 14 · Service (block-14)

- block type: block
- date: 2026-10-28
- resulting state: closed/verified
- story points (combined assembled cost): 4953
- execution id: 20261028.172048.085Z-ab4f6202

## Stories built
- Implement array and object utility builtins. (collection-builtins) [story]

## Acceptance tooling authorization
- FEATURE-CollectionBuiltins.md#collection-builtins-conformance: executable=python3; scope=test; authorization=existing Target environment

## Stacked context
- stack: python_compact.md (SP 654)
- compass: COMPASS.md (SP 3420)
- implements: FEATURE-CollectionBuiltins.md (SP 689)
- context: ARCHITECTURE_compact.md (SP 129)

## Build directory changes
- jq_interpreter/evaluator.py
- tests/test_collections.py

## Pre-build acceptance observation
- RED: collection-builtins-conformance (FEATURE-CollectionBuiltins.md)
  intent: Collection transformations, ordering, membership, and containment pass their applicable corpus cases.
  return code: 1
  stdout:
    FAIL jq.test:750  output mismatch
        program:  map(keys)
        input:    [{}, {"abcd":1,"abc":2,"abcde":3}, {"x":1, "z": 3, "y":2}]
        expected: ['[[], ["abc","abcd","abcde"], ["x","y","z"]]']
        actual:   (no output)
        stderr:   unknown function keys
    FAIL jq.test:762  output mismatch
        program:  map_values(.+1)
        input:    [0,1,2]
        expected: ['[1,2,3]']
        actual:   (no output)
        stderr:   unknown function map_values
    FAIL jq.test:1673  output mismatch
        program:  sort
        input:    [42,[2,5,3,11],10,{"a":42,"b":2},{"a":42},true,2,[2,6],"hello",null,[2,5,6],{"a":[],"b":1},"abc","ab",[3,10],{},false,"abcd",null]
        expected: ['[null,null,false,true,2,10,42,"ab","abc","abcd","hello",[2,5,3,11],[2,5,6],[2,6],[3,10],{},{"a":42},{"a":42,"b":2},{"a":[],"b":1}]']
        actual:   (no output)
        stderr:   unknown function sort
    FAIL jq.test:1685  output mismatch
        program:  unique
        input:    [1,2,5,3,5,3,1,3]
        expected: ['[1,2,3,5]']
        actual:   (no output)
        stderr:   unknown function unique
    FAIL jq.test:1689  output mismatch
        program:  unique
        input:    []
        expected: ['[]']
        actual:   (no output)
        stderr:   unknown function unique
    FAIL jq.test:1713  output mismatch
        program:  to_entries
        input:    {"a": 1, "b": 2}
        expected: ['[{"key":"a", "value":1}, {"key":"b", "value":2}]']
        actual:   (no output)
        stderr:   unknown function to_entries
    FAIL jq.test:1717  output mismatch
        program:  from_entries
        input:    [{"key":"a", "value":1}, {"Key":"b", "Value":2}, {"name":"c", "value":3}, {"Name":"d", "Value":4}]
        expected: ['{"a": 1, "b": 2, "c": 3, "d": 4}']
        actual:   (no output)
        stderr:   unknown function from_entries
    FAIL jq.test:1729  output mismatch
        program:  map(has(2))
        input:    [[0,1], ["a","b","c"]]
        expected: ['[false, true]']
        actual:   (no output)
        stderr:   unknown function has
    FAIL jq.test:1795  output mismatch
        program:  flatten
        input:    [0, [1], [[2]], [[[3]]]]
        expected: ['[0, 1, 2, 3]']
        actual:   (no output)
        stderr:   unknown function flatten
    FAIL jq.test:1799  output mismatch
        program:  flatten(0)
        input:    [0, [1], [[2]], [[[3]]]]
        expected: ['[0, [1], [[2]], [[[3]]]]']
        actual:   (no output)
        stderr:   unknown function flatten
    FAIL jq.test:1803  output mismatch
        program:  flatten(2)
        input:    [0, [1], [[2]], [[[3]]]]
        expected: ['[0, 1, 2, [3]]']
        actual:   (no output)
        stderr:   unknown function flatten
    FAIL jq.test:1807  output mismatch
        program:  flatten(2)
        input:    [0, [1, [2]], [1, [[3], 2]]]
        expected: ['[0, 1, 2, 1, [3], 2]']
        actual:   (no output)
        stderr:   unknown function flatten
    FAIL jq.test:1815  output mismatch
        program:  transpose
        input:    [[1], [2,3]]
        expected: ['[[1,2],[null,3]]']
        actual:   (no output)
        stderr:   unknown function transpose
    FAIL jq.test:1819  output mismatch
        program:  transpose
        input:    []
        expected: ['[]']
        actual:   (no output)
        stderr:   unknown function transpose
  stderr:
    --- drydock: progress ---
    cases: pass=0 fail=14 error=0 skip=0 total=14 from=tally
    --- drydock: end progress ---
    --- drydock: values at failure ---
      tally = {'pass': 0, 'fail': 14, 'error': 0, 'skip': 0}
    --- drydock: end values ---
    Traceback (most recent call last):
      File "collection-builtins-conformance.py", line 23, in <module>
        assert tally["fail"] == 0 and tally["error"] == 0, tally
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'pass': 0, 'fail': 14, 'error': 0, 'skip': 0}

## Post-build programmatic acceptance
- PASS: collection-builtins-conformance (FEATURE-CollectionBuiltins.md)
  intent: Collection transformations, ordering, membership, and containment pass their applicable corpus cases.
  target interpreter: /mnt/c/Users/barlo/projects/drydock/.venv/bin/python
  provisioning: not required
  return code: 0

## Build summary
RESULT: SUCCESS

FILES CHANGED:
- jq_interpreter/evaluator.py
- tests/test_collections.py

SUMMARY:
Implemented collection builtins including mapping, sorting, uniqueness, entries, containment, flattening, transpose, combinations, extrema, and selectors.

Checks:
- `pytest -q`: passed
- Scoped conformance: 14 passed, 0 failed, 0 errored

BLOCKERS:
- None
