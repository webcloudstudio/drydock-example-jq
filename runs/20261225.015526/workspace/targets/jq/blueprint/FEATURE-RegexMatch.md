---
drydock_blueprint_id: b0130bb3-3c01-4900-a556-7056c6effa98
drydock_core_id: b0130bb3-3c01-4900-a556-7056c6effa98
---
# FEATURE: Regular Expression Matching

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | The test, match, capture and scan builtins over Python's re module. |
| Depends On  | FEATURE-Conversions.md |
| Provides    | jq-regex-match |
| Phase       | 1 |

## Purpose

Match strings with the Perl-NG regular expression syntax the manual describes, translated to the standard `re` module.

## Behavior

A native `_match_impl(re; mode; testmode)` does the matching. `match`, `test` and `scan` are defined in the `jqi.prelude` source as in `sources/builtin.jq`, including the string and array argument forms of `match`, `test` and `capture`.

`capture` gives the same result as its definition in `sources/builtin.jq`: an object of the named groups. It must not depend on `reduce` or `add`, which are not part of this story's dependencies.

### Match objects

`{"offset", "length", "string", "captures"}`, with each capture `{"offset", "length", "string", "name"}` in group order. Offsets and lengths count codepoints. An unnamed group has name `null`. An unmatched group has offset `-1`, length `0` and string `null`.

### Flags

Flags are a string or `null`.

| Flag | Effect |
|------|--------|
| `g` | All matches, in order. |
| `i` | Case insensitive. |
| `m` | `.` also matches newline. |
| `n` | Empty matches are ignored. |
| `p` | Both `m` and `s`. |
| `s` | `^` and `$` anchor to the whole string. This is also the default. |
| `x` | Extended form: whitespace and `#` comments are ignored. |
| `l` | Raises a runtime error. |

Any other flag character raises a runtime error.

### Syntax translation

- `(?<name>...)` becomes `(?P<name>...)`, and `\k<name>` becomes a named back-reference.
- Inline toggles such as `(?i)te(?-i)st` apply from that point to the end of the enclosing group, across its alternatives. Translate them to scoped `re` groups.
- POSIX bracket classes such as `[[:alpha:]]` become equivalent ranges.
- `\z` is the absolute end. `\Z` also matches before a final newline.
- A construct that cannot be translated, such as `\p{...}`, raises a runtime error.

### Errors

A non-string input, a non-string pattern, an invalid pattern or a bad flag raises a catchable `jqi.errors.JqError`.

## Tests

The project test suite runs each manual example and covers every flag and translation rule.

## Programmatic Acceptance

=== AC regex-match-objects ===
Intent: match reports offsets, lengths, strings and captures for global matches, including an unmatched named group.

import json
import subprocess
import sys

subject = "foo bar foo foo  foo"
program = 'match("foo (?<bar123>bar)? foo"; "ig")'
result = subprocess.run(
    ["./jq", "-c", program], input=json.dumps(subject), capture_output=True, text=True
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
first, second = [json.loads(line) for line in result.stdout.split("\n") if line]
assert (first["offset"], first["length"]) == (0, 11)
assert (second["offset"], second["length"]) == (12, 8)
for found in (first, second):
    assert found["string"] == subject[found["offset"]:found["offset"] + found["length"]]
group = first["captures"][0]
assert (group["offset"], group["length"], group["name"]) == (4, 3, "bar123")
assert group["string"] == subject[4:7]
missing = second["captures"][0]
assert (missing["offset"], missing["length"], missing["name"]) == (-1, 0, "bar123")
assert missing["string"] is None
=== END AC regex-match-objects ===

=== AC regex-capture-scan ===
Intent: capture builds an object from named groups, and scan yields strings or capture arrays.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, program
    return [json.loads(line) for line in result.stdout.split("\n") if line]


parts = {"a": "xyzzy", "n": "14"}
assert run('capture("(?<a>[a-z]+)-(?<n>[0-9]+)")', parts["a"] + "-" + parts["n"]) == [parts]
assert run('scan("c")', "abcdefabc") == ["c", "c"]
groups = [["a", "b"], ["aa", "bb"], ["aaa", "bbb"]]
subject = "".join(left + right for left, right in groups)
assert run('scan("(a+)(b+)")', subject) == groups
assert run('[match("."; "g")] | length', "abc") == [3]
=== END AC regex-capture-scan ===

=== AC regex-flags ===
Intent: The flags and inline toggles change matching as the manual defines them.

import json
import subprocess
import sys


def run(program, value):
    result = subprocess.run(
        ["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, program
    return [json.loads(line) for line in result.stdout.split("\n") if line]


assert run('.[] | test("a b c # spaces are ignored"; "ix")', ["xabcd", "ABC"]) == [True, True]
assert run('.[] | test("(?i)te(?-i)st")', ["test", "TEst", "teST", "TEST"]) == [True, True, False, False]
dots = run('[test("a.b"), test("a.b"; "m"), test("a.b"; "p"), test("a.b"; "s"), test("^b"; "s")]', "a\nb")
assert dots == [[False, True, True, False, False]], dots
found = run('[match("a*"; "gn") | [.offset, .length]]', "baaab")
assert found == [[[1, 3]]], found
assert run('test(["FOO", "i"])', "foo") == [True]
=== END AC regex-flags ===

=== AC regex-codepoints ===
Intent: Match offsets count codepoints rather than UTF-8 bytes, as the manual states.
Encoding: utf-8

import json
import subprocess
import sys

subject = "\u03bc\u03bcab"
result = subprocess.run(
    ["./jq", "-c", 'match("ab") | [.offset, .length]'],
    input=json.dumps(subject),
    capture_output=True,
    text=True,
    encoding="utf-8",
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
assert json.loads(result.stdout) == [subject.index("ab"), len("ab")]
=== END AC regex-codepoints ===

=== AC regex-errors ===
Intent: Invalid patterns, the l flag, unknown flags and non-string input raise catchable runtime errors.

import json
import subprocess
import sys

marker = "caught"
program = f'(try test("(") catch "{marker}"), (try test("a"; "l") catch "{marker}"), (try test("a"; "q") catch "{marker}")'
result = subprocess.run(["./jq", "-c", program], input='"a"', capture_output=True, text=True)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0
assert [json.loads(line) for line in result.stdout.split("\n") if line] == [marker] * 3

for bad, stdin in (('test("(")', '"a"'), ('test("a")', "1")):
    failed = subprocess.run(["./jq", "-c", bad], input=stdin, capture_output=True, text=True)
    print(failed.stderr, file=sys.stderr)
    assert failed.returncode == 5, bad
=== END AC regex-errors ===

## User Acceptance

- None.

## Guardrails

- Use only the standard `re` module; no third-party regular expression engine.
- A `re.error` never escapes as a traceback.
