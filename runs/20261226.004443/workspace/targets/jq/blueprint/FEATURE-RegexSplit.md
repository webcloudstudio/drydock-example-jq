---
drydock_blueprint_id: 86879eae-22be-41af-bb33-d97b2c84437e
drydock_core_id: 86879eae-22be-41af-bb33-d97b2c84437e
---
# FEATURE: Regex Split

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide scan, splits, and two-argument split over the regex matcher. |
| Depends On  | FEATURE-RegexMatch.md |
| Provides    | — |
| Phase       | 2 |

## Purpose

Add `scan/1`, `scan/2`, `splits/1`, `splits/2`, and `split/2` to the bundled prelude, following `sources/builtin.jq`. All matching goes through `jqlib.regex.match`.

## Behavior

- `scan($re; $flags)` matches with `"g" + $flags`. For each match it emits the matched string, or the array of capture strings when the pattern has groups. No match gives no output.
- `scan($re)` is `scan($re; null)`.
- `splits($re; $flags)` matches with `$flags + "g"` and emits the substrings between consecutive matches, including the leading and trailing pieces. No match gives the whole input as one string.
- `splits($re)` is `splits($re; null)`.
- `split($re; $flags)` is `[splits($re; $flags)]`.
- `split/1` remains a literal string split, owned by its own feature. It is a separate arity.

## Empty Matches

Empty matches are not filtered unless the `n` flag is given. Each one bounds a piece like any other match, so `splits("")` on `abc` yields an empty string, each character, and a final empty string.

The `splits` definition slices the input string with a `{start, end}` object. A null `start` or `end` means that end of the string.

## Programmatic Acceptance

=== AC regex-split-scan ===
Intent: scan emits matched strings, or capture arrays when the pattern has groups, as in the manual.

import json
import subprocess
import sys

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value) + "\n",
                            capture_output=True, text=True, timeout=30)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]

assert run(r'scan("c")', "abcdefabc") == ["c", "c"]
got = run(r'scan("(a+)(b+)")', "abaabbaaabbb")
assert got == [["a", "b"], ["aa", "bb"], ["aaa", "bbb"]], got
assert run(r'[scan("c"; "i")]', "aCc") == [["C", "c"]]
assert run(r'[scan("z")]', "abc") == [[]]
=== END AC regex-split-scan ===

=== AC regex-split-splits ===
Intent: splits and two-argument split cut on each match, keeping the empty pieces produced by empty matches.

import json
import subprocess
import sys

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value) + "\n",
                            capture_output=True, text=True, timeout=30)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]

words = ["ab", "cd", "ef", "gh"]
assert run(r'splits(", *")', "ab,cd,   ef, gh") == words
assert run(r'splits(",? *"; "n")', "ab,cd ef,  gh") == words
assert run(r'split(", *"; null)', "ab,cd, ef") == [words[:3]]
subject = "abc"
got = run(r'[splits("")]', subject)
assert got == [["", *subject, ""]], got
assert run(r'[splits("z")]', subject) == [[subject]]
=== END AC regex-split-splits ===

## User Acceptance

- None.

## Guardrails

- Keep `split/1` literal; only `split/2` uses a regular expression.
- Matching goes through `jqlib.regex.match`; add no second regex translation.
