---
drydock_blueprint_id: 31a6a169-7907-40af-a29b-12ef9d9b765c
drydock_core_id: 31a6a169-7907-40af-a29b-12ef9d9b765c
---
# FEATURE: Regular Expressions

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | The jq regular expression builtins over the Python re module. |
| Depends On  | FEATURE-Strings.md, FEATURE-GeneratorControl.md |
| Provides    | jq regex builtins |
| Phase       | 1 |

## Purpose

Implement the native `_match_impl(re; flags; testonly)`. Define `test`, `match`, `capture`, `scan`, `splits`, two-argument `split`, `sub` and `gsub` over it in the prelude, exactly as `sources/builtin.jq` does. One-argument `split` stays a plain string split.

## _match_impl

- With `testonly` true it yields one boolean. Otherwise it yields one array of match objects.
- A match object is `{offset, length, string, captures}`. A capture is `{offset, length, string, name}`, with `name` `null` for an unnamed group.
- Offsets and lengths count code points.
- An unmatched group reports offset `-1`, length `0` and string `null`.

## Flags

| Flag | Meaning |
|---|---|
| `g` | All non-overlapping matches |
| `i` | Ignore case |
| `x` | Extended syntax |
| `n` | Skip empty matches |
| `s` | `^` and `$` anchor the whole string, which is already the default behavior |
| `m` | `.` also matches newline |
| `p` | Both `s` and `m` |
| `l` | Longest match at each start position |

Flags may be `null`. For `l`, find the longest end at a given start without truncating the subject, so that anchors and lookarounds still see the whole string.

## Syntax translation

Translate these before compiling with `re`:

- `(?<name>...)` to `(?P<name>...)`, leaving `(?<=` and `(?<!` unchanged.
- `\k<name>` to `(?P=name)`.
- `\z` to the absolute end, and `\Z` to the end or the position before a final newline.
- POSIX bracket classes such as `[[:alpha:]]` and `[[:digit:]]` to equivalent character sets.
- `\h` to a hexadecimal digit class.
- Inline toggles in mid-pattern, such as `(?i)` and `(?-i)`, to scoped groups that run to the end of the enclosing group.

Translation must respect escapes and character classes.

## Errors

All are catchable:

- The input or the expression is not a string.
- The flags contain an unsupported character or are neither a string nor `null`.
- The expression does not compile.
- `test`, `match` or `capture` receives a value that is neither a string nor an array.

## Programmatic Acceptance

=== AC regex-test-and-match ===
Intent: The manual examples for test and match give the documented booleans and match objects, including an unmatched named group.

import json
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run('test("foo")', "foo") == [True]
assert run('.[] | test("a b c # spaces are ignored"; "ix")', ["xabcd", "ABC"]) == [True, True]
assert run('.[] | test("(?i)te(?-i)st")', ["test", "TEst", "teST", "TEST"]) == [True, True, False, False]

subject = "foo bar foo foo  foo"
found = run('match("foo (?<bar123>bar)? foo"; "ig")', subject)
assert found == [
    {"offset": 0, "length": 11, "string": subject[0:11],
     "captures": [{"offset": 4, "length": 3, "string": subject[4:7], "name": "bar123"}]},
    {"offset": 12, "length": 8, "string": subject[12:20],
     "captures": [{"offset": -1, "length": 0, "string": None, "name": "bar123"}]},
]

mixed = "foo bar FOO"
assert [item["offset"] for item in run('match(["foo", "ig"])', mixed)] == [0, 8]
assert run('[match("."; "g")] | length', "abc") == [3]
=== END AC regex-test-and-match ===

=== AC regex-capture-scan-split ===
Intent: capture, scan, splits and two-argument split produce the named groups, group arrays and pieces of the manual examples.

import json
import re
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return [json.loads(line) for line in result.stdout.split("\n") if line]


word, number = "xyzzy", "14"
assert run('capture("(?<a>[a-z]+)-(?<n>[0-9]+)")', "-".join([word, number])) == [{"a": word, "n": number}]

letters = "abcdefabc"
assert run('scan("c")', letters) == re.findall("c", letters)
runs = "abaabbaaabbb"
assert run('scan("(a+)(b+)")', runs) == [list(groups) for groups in re.findall("(a+)(b+)", runs)]

listing = "ab,cd,   ef, gh"
pieces = re.split(", *", listing)
assert run('splits(", *")', listing) == pieces
assert run('split(", *"; null)', listing) == [pieces]
=== END AC regex-capture-scan-split ===

=== AC regex-substitution ===
Intent: sub and gsub replace matches, expose named captures to the replacement and emit one string per replacement output.

import json
import re
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


subject = "123abc456def"
marker = "Z"
replaced = run(r'sub("[^a-z]*(?<x>[a-z]+)"; "Z\(.x)"; "g")', subject)
assert replaced.split(marker) == [""] + re.findall("[a-z]+", subject)

assert run('[gsub("p"; "a", "b")]', "p") == ["a", "b"]
pair = "aB"
assert run(r'[sub("(?<a>.)"; "\(.a|ascii_upcase)", "\(.a|ascii_downcase)")]', pair) == [pair.upper(), pair]
=== END AC regex-substitution ===

=== AC regex-flags-and-offsets ===
Intent: The m, l and n flags change matching as specified, and offsets count code points rather than bytes.

import json
import subprocess
import sys


def run(program, payload):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(payload), capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, (program, result.returncode)
    return json.loads(result.stdout)


lines = "a\nb"
assert run('[test("a.b"), test("a.b"; "m"), test("a.b"; "p")]', lines) == [False, True, True]
subject = "xab"
assert run('match("a|ab").length', subject) == 1
assert run('match("a|ab"; "l").length', subject) == 2
assert run('[match("b*"; "gn")] | length', "abc") == 1
accented = "\u00e9b"
assert run('match("b").offset', accented) == accented.index("b")
=== END AC regex-flags-and-offsets ===

=== AC regex-errors ===
Intent: An invalid expression or unsupported flag is a runtime error that try can catch.

import json
import subprocess
import sys

payload = json.dumps("abc")
for call in ['test("(")', 'test("a"; "q")', 'match(1)']:
    uncaught = subprocess.run(["./jq", "-c", call], input=payload, capture_output=True, text=True)
    print(uncaught.stdout)
    print(uncaught.stderr, file=sys.stderr)
    assert uncaught.returncode == 5, (call, uncaught.returncode)
    caught = subprocess.run(["./jq", "-c", f"try {call} catch 0"], input=payload, capture_output=True, text=True)
    print(caught.stdout)
    print(caught.stderr, file=sys.stderr)
    assert caught.returncode == 0, (call, caught.returncode)
    assert json.loads(caught.stdout) == 0, call
=== END AC regex-errors ===

## User Acceptance

- None.

## Guardrails

- Use only the standard library `re` module; add no third-party regex engine.
- Preserve generator ordering for multiple replacement outputs.
- Do not modify any file under `sources/`.
