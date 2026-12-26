---
drydock_blueprint_id: b9f71ba9-9692-4b38-9d3f-743bb2a18c1f
drydock_core_id: b9f71ba9-9692-4b38-9d3f-743bb2a18c1f
---
# FEATURE: Array Combination Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide add, flatten, transpose, combinations, and reverse. |

## Purpose

Combine and rearrange arrays, following `sources/builtin.jq` and the examples in `sources/jq-manual.txt`.

## Behavior

- `add(f)` is `reduce f as $x (null; . + $x)`. `add` is `add(.[])`. An empty stream gives `null`.
- `flatten` removes all array nesting. `flatten($depth)` removes at most `$depth` levels. A negative depth raises `flatten depth must not be negative`. A depth that produces several values is applied once per value, in order.
- `flatten` flattens arrays only. Objects are kept as elements. Element order is preserved.
- `flatten` must handle arrays nested 10000 deep without exhausting the Python stack.
- `transpose` is `[range(0; map(length)|max // 0) as $i | [.[][$i]]]`, so short rows are padded with `null`. An empty array gives `[]`.
- `combinations` produces each way of taking one element from each inner array, with the last position changing fastest. An empty outer array produces one `[]`.
- `combinations(n)` is `. as $dot | [range(n) | $dot] | combinations`.
- `reverse` is `[.[length - 1 - range(0;length)]]`.

`transpose` needs a maximum of the row lengths. This story does not depend on the ordering builtins, so it computes that maximum itself.

## Programmatic Acceptance

=== AC array-corpus-slice-probe ===
Intent: The array corpus selector matches at least one staged case, proven in process without running any case.
Suite: scoped

import re
import sys

sys.path.insert(0, "sources")
import run_conformance as harness

SELECT = r"^transpose|^(try )?flatten\(|^flatten$|^map\(add\)$|^\[add\(|^add\(|^\.sum = add|^try \(def x: reverse"

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
selected = [case for case in cases if re.search(SELECT, case.program)]
print(f"{len(selected)} of {len(cases)} cases selected")
assert len(selected) > 0, f"selector matched no case: {SELECT}"
=== END AC array-corpus-slice-probe ===

=== AC array-combinations-and-reverse ===
Intent: combinations in both arities and reverse produce values in the order the manual shows.

import itertools
import json
import subprocess
import sys

rows = [[1, 2], [3, 4]]
base = [0, 1]
items = [1, 2, 3, 4]
cases = [
    ("[combinations]", rows, [list(c) for c in itertools.product(*rows)]),
    ("[combinations(2)]", base, [list(c) for c in itertools.product(base, repeat=2)]),
    ("[combinations]", [], [[]]),
    ("reverse", items, items[::-1]),
    ("reverse", [], []),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value) + "\n",
        capture_output=True, text=True, timeout=30,
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    assert json.loads(result.stdout) == expected, (program, result.stdout)
=== END AC array-combinations-and-reverse ===

=== AC array-deep-flatten ===
Intent: flatten handles an array nested 10000 deep around one number and returns just that number.

import json
import subprocess
import sys

leaf = 1
program = "reduce range(10000) as $i (%d; [.]) | flatten" % leaf
result = subprocess.run(
    ["./jq", "-c", program], input="null\n",
    capture_output=True, text=True, timeout=60,
)
print(result.stdout, result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == [leaf], result.stdout
=== END AC array-deep-flatten ===

## User Acceptance

- None.

## Guardrails

- Follow `sources/builtin.jq` for results and ordering.
- Deep input must never end in a Python traceback.
