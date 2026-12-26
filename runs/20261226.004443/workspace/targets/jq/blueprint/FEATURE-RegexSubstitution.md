---
drydock_blueprint_id: 768c222f-384b-40cc-b952-5b218811b856
drydock_core_id: 768c222f-384b-40cc-b952-5b218811b856
---
# FEATURE: Regex Substitution

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide sub and gsub with named captures and replacement streams. |
| Depends On  | FEATURE-RegexMatch.md |
| Provides    | — |
| Phase       | 2 |

## Purpose

Deliver `sub/2`, `sub/3`, `gsub/2`, and `gsub/3` following the `sub` algorithm in `sources/builtin.jq`, over `jqlib.regex.match`.

## Behavior

- `sub($re; s)` is `sub($re; s; "")`.
- `gsub($re; s; flags)` is `sub($re; s; flags + "g")`.
- `gsub($re; s)` is `sub($re; s; "g")`.

`sub($re; s; $flags)` works as follows:

1. Start with an empty list of result strings and a previous offset of 0.
2. For each match, take the gap from the previous offset to the match offset.
3. Build an object from the named captures, mapping each name to its captured string.
4. Evaluate `s` with that object as input and collect every output. `s` keeps access to the caller's variables and functions.
5. For the k-th output, append the gap and then that output to the k-th result string. A result string that does not exist yet starts as null.
6. Set the previous offset to the end of the match.
7. Emit each result string followed by the input after the previous offset.
8. If there is nothing to emit (no match, or `s` produced nothing), emit the input unchanged.

Concatenation follows jq `+`: a null output adds nothing, and an output that cannot be added to a string raises.

## Implementation Note

The source definition uses `range`, `=`, and `+=`, which this story's dependencies do not include. Implement the algorithm natively, or as a prelude definition that uses only constructs from this story's dependencies.

## Programmatic Acceptance

=== AC regex-sub-examples ===
Intent: sub and gsub substitute named captures and build one result string per replacement output.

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

got = run(r'sub("[^a-z]*(?<x>[a-z]+)"; "Z\(.x)"; "g")', "123abc456def")
assert got == ["ZabcZdef"], got
got = run(r'gsub("(?<x>.)[^a]*"; "+\(.x)-")', "Abcabc")
assert got == ["+A-+a-"], got
assert run(r'[gsub("p"; "a", "b")]', "p") == [["a", "b"]]
got = run(r'[sub("(?<a>.)"; "\(.a)1", "\(.a)2")]', "aB")
assert got == [["a1B", "a2B"]], got
got = run(r'[gsub("p"; "a", "b")]', "pqp")
assert got == [["aqa", "bqb"]], got
=== END AC regex-sub-examples ===

=== AC regex-sub-unchanged ===
Intent: Input with no match, or with a replacement that produces nothing, is returned unchanged, and flags reach the matcher.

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

subject = "abc"
assert run(r'sub("z"; "y")', subject) == [subject]
assert run(r'gsub("z"; "y")', subject) == [subject]
assert run(r'[sub("a"; empty)]', subject) == [[subject]]
assert run(r'gsub("A"; "x"; "i")', "aAb") == ["xxb"]
=== END AC regex-sub-unchanged ===

## User Acceptance

- None.

## Guardrails

- Preserve the order and number of replacement outputs.
- Matching goes through `jqlib.regex.match`.
- Replacement text is the output of the jq filter `s`; never interpret Python backreference escapes in it.
