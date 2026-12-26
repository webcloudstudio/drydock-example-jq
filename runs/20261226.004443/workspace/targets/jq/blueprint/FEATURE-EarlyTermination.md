---
drydock_blueprint_id: 3707094f-ffd1-4ba7-88f9-c96812311ddf
drydock_core_id: 3707094f-ffd1-4ba7-88f9-c96812311ddf
---
# FEATURE: Early Termination

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide label and break, limit, skip, first, last, nth, and isempty so generators stop exactly when required. |

## Purpose

Let a filter stop a generator early. `sources/builtin.jq` defines the builtins, and `sources/jq-manual.txt` describes `label` and `break`.

## Behavior

### label and break

- `label $name | body` produces the outputs of `body`. `break $name` ends that `label` as if it produced nothing more.
- Each evaluation of a `label` is a distinct instance. A `break` unwinds only to the instance that is lexically visible to it, including across recursive calls.
- `break` is not an error. `try`, `catch`, `?`, and `?//` never intercept it.
- Outputs produced before the `break` are kept.

### Builtins

- `limit($n; expr)` produces at most `$n` outputs of `expr`. It produces nothing for `$n == 0`. For a negative `$n` it raises `limit doesn't support negative count`.
- `skip($n; expr)` drops the first `$n` outputs. It passes all of `expr` for `$n == 0`. For a negative `$n` it raises `skip doesn't support negative count`.
- `first(g)` produces the first output of `g`, or nothing.
- `last(g)` produces the last output of `g`, or nothing when `g` is empty.
- `nth($n; g)` is `first(skip($n; g))`. For a negative `$n` it raises `nth doesn't support negative indices`.
- `first`, `last`, and `nth($n)` are `.[0]`, `.[-1]`, and `.[$n]`.
- `isempty(g)` is `first((g|false), true)`.
- A count argument that produces several values is applied once per value, in order.

### Laziness

The source generator is not pulled past the last value needed. `first(1, error("x"))` and `limit(1; 1, error("x"))` never raise.

## Programmatic Acceptance

=== AC early-termination-corpus-slice ===
Intent: The corpus cases for label, limit, skip, first, last, nth, and isempty all pass.
Suite: scoped
Probe: in-process selection count over sources/jq.test before the selected cases run
Probe Count: json

import json
import os
import re
import sys

SELECT = r"label \$|^\[limit\(|^\[skip\(|^try (limit|skip)\(|^nth\(1|^first\((1|\.)|^\[first\(range|^\[nth\(|isempty|^(try )?pick\((first|last)"

sys.dont_write_bytecode = True
sys.path.insert(0, "sources")
import run_conformance as harness

cases = harness.parse_corpus(harness.CORPUS.read_text(encoding="utf-8"))
excluded = harness.apply_exclusions(cases, harness.parse_exclusions(harness.EXCLUSIONS))
probe = [case for case in cases if re.search(SELECT, case.program)]
print(json.dumps({"selector": SELECT, "matched": len(probe)}))
assert len(probe) > 0, f"probe: selector matched no case: {SELECT}"

selected = [case for case in probe if case.line not in excluded]
jq_argv = [os.path.abspath("jq")]
results = [harness.run_case(case, jq_argv, harness.DEFAULT_TIMEOUT) for case in selected]
tally = {
    status: sum(1 for r in results if r.status == status)
    for status in (harness.PASS, harness.FAIL, harness.ERROR, harness.SKIP)
}
print(json.dumps(tally))
for r in results:
    if r.status != harness.PASS:
        print(r.status, r.case.line, r.case.program, r.detail, file=sys.stderr)
assert len(results) > 0, f"selector matched no runnable case: {SELECT}"
assert tally[harness.FAIL] == 0 and tally[harness.ERROR] == 0, tally
=== END AC early-termination-corpus-slice ===

=== AC early-termination-label-scope ===
Intent: break passes through try and ends only its own label instance across recursive calls.

import json
import subprocess
import sys

cases = [
    ('[label $out | try (1, break $out, 2) catch "caught", 3]', [1]),
    ("def f($n): label $out | if $n > 0 then (f($n - 1), $n, break $out, 99) else 0 end; [f(2)]", [0, 1, 2]),
]
for program, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input="null\n",
        capture_output=True, text=True, timeout=30,
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    assert json.loads(result.stdout) == expected, (program, result.stdout)
=== END AC early-termination-label-scope ===

=== AC early-termination-laziness ===
Intent: Generators stop at the last needed value, including an endless repeat, and the array forms of first, last, and nth work.

import json
import subprocess
import sys

count = 100000
cases = [
    ('[limit(2; 1, 2, error("boom"))]', None, [1, 2]),
    ("[limit(%d; 1 | repeat(.))] | length" % count, None, count),
    ("[range(.)] | [first, last, nth(5)]", 10, [0, 9, 5]),
    ("[first(empty), last(empty), nth(5; empty)]", None, []),
    ("[skip(0; 1, 2)]", None, [1, 2]),
]
for program, value, expected in cases:
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value) + "\n",
        capture_output=True, text=True, timeout=60,
    )
    print(program, result.stdout, result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    assert json.loads(result.stdout) == expected, (program, result.stdout)
=== END AC early-termination-laziness ===

## User Acceptance

- None.

## Guardrails

- Never pull a source generator past the last value needed.
- Never let `try` or `?//` catch a `break`.
- Preserve outputs produced before an early exit.
