---
drydock_blueprint_id: 7345f393-740a-47d4-9ae3-e588361272d4
drydock_core_id: 7345f393-740a-47d4-9ae3-e588361272d4
---
# FEATURE: Regex Match

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | Provide test, match, and capture over the standard-library regex engine. |
| Depends On  | FEATURE-Reduction.md, FEATURE-Interpolation.md, FEATURE-TypeBuiltins.md |
| Provides    | jqlib.regex.match |
| Phase       | 2 |

## Purpose

Deliver jq's regex matching builtins through one native function, `_match_impl`, built on the Python `re` module. `test`, `match`, and `capture` are the jq definitions from `sources/builtin.jq`, added to the bundled prelude. Nothing is read from `sources/` at run time.

## Interface

`jqlib.regex.match(subject, pattern, flags, test_only)` backs `_match_impl(re; mode; testmode)`, whose input is the subject.

- With `testmode` false it returns an array of match objects, empty when nothing matches.
- With `testmode` true it returns a boolean.
- `flags` is a string or null.

The builtins `test/1`, `test/2`, `match/1`, `match/2`, `capture/1`, and `capture/2` follow `sources/builtin.jq`, including the one-argument string and array forms. `match` emits one object per match as a stream.

## Result Shape

A match object has `offset`, `length`, `string`, and `captures`. Each capture has `offset`, `length`, `string`, and `name`.

- Offsets and lengths count codepoints.
- `name` is null for an unnamed group.
- A group that did not take part in the match has offset `-1`, length `0`, and string null.
- `capture` builds an object from the named captures only.

## Flags

| Flag | Behavior |
|---|---|
| `g` | Find all matches |
| `i` | Ignore case (`re.IGNORECASE`) |
| `m` | `.` matches newline (`re.DOTALL`) |
| `s` | `^` matches at the start of the subject, `$` at its end or before a final newline; this is also the default |
| `p` | Both `m` and `s` |
| `x` | Extended syntax (`re.VERBOSE`) |
| `n` | Ignore empty matches; a non-empty match at the same start position is still found |
| `l` | Take the longest match at the leftmost matching position |

## Matching Loop

Search from position 0. After a non-empty match, continue at its end. After an empty match, continue one codepoint past its start. Without `g`, stop after the first match. With `g`, continue while the position is not greater than the subject length.

## Pattern Translation

Translate the Perl-with-named-groups pattern before compiling, respecting escapes and character classes:

- `(?<name>...)` and `\k<name>` become the Python named forms. Lookbehind `(?<=` and `(?<!` is left unchanged. A repeated group name is renamed internally and reported under its original name.
- An inline flag group such as `(?i)` or `(?-i)` in the middle of a pattern applies to the rest of its enclosing group, including later alternatives. Express it with scoped `(?i:...)` groups.
- `\z` means absolute end. `\Z` means the end or before a final newline.
- POSIX bracket classes such as `[[:alpha:]]` become equivalent `re` classes.

For `l` and `n`, test candidate end positions without truncating the subject. One way is to append a lookbehind that fixes the end offset to a non-capturing copy of the pattern.

## Errors

Each of the following raises a jq run-time error that `try`/`catch` receives:

- the subject or pattern is not a string;
- the flags are neither a string nor null;
- a flag is unknown;
- the pattern is invalid or uses syntax that `re` cannot express.

No Python exception or warning output escapes as a traceback.

## Programmatic Acceptance

=== AC regex-match-test-examples ===
Intent: test follows the manual examples, including the x and i flags and inline flag toggling.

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

assert run(r'test("foo")', "foo") == [True]
assert run(r'.[] | test("a b c # spaces are ignored"; "ix")', ["xabcd", "ABC"]) == [True, True]
toggled = run(r'.[] | test("(?i)te(?-i)st")', ["test", "TEst", "teST", "TEST"])
assert toggled == [True, True, False, False], toggled
assert run(r'test(["FOO", "i"])', "foo") == [True]
assert run(r'test("zzz")', "foo") == [False]
=== END AC regex-match-test-examples ===

=== AC regex-match-objects ===
Intent: match reports offsets, lengths, strings, and captures, with offset -1 for an unmatched named group.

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

def capture(offset, length, string, name):
    return {"offset": offset, "length": length, "string": string, "name": name}

def found(subject, offset, length, captures):
    return {"offset": offset, "length": length,
            "string": subject[offset:offset + length], "captures": captures}

subject = "abc abc"
got = run(r'match("(abc)+"; "g")', subject)
assert got == [found(subject, 0, 3, [capture(0, 3, "abc", None)]),
               found(subject, 4, 3, [capture(4, 3, "abc", None)])], got

subject = "foo bar foo"
assert run(r'match("foo")', subject) == [found(subject, 0, 3, [])]

subject = "foo bar FOO"
assert run(r'match(["foo", "ig"])', subject) == [found(subject, 0, 3, []), found(subject, 8, 3, [])]

subject = "foo bar foo foo  foo"
got = run(r'match("foo (?<bar123>bar)? foo"; "ig")', subject)
assert got == [found(subject, 0, 11, [capture(4, 3, "bar", "bar123")]),
               found(subject, 12, 8, [capture(-1, 0, None, "bar123")])], got

assert run(r'[match("."; "g")] | length', "abc") == [3]
assert run(r'[match("z"; "g")]', "abc") == [[]]
=== END AC regex-match-objects ===

=== AC regex-match-capture-codepoints ===
Intent: capture collects named groups, offsets count codepoints, and the n flag skips empty matches.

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

got = run(r'capture("(?<a>[a-z]+)-(?<n>[0-9]+)")', "xyzzy-14")
assert got == [{"a": "xyzzy", "n": "14"}], got
assert run(r'match("b").offset', "\u00e9b") == [1]
assert run(r'[match("a*"; "gn").string]', "baaac") == [["aaa"]]
=== END AC regex-match-capture-codepoints ===

=== AC regex-match-errors ===
Intent: Invalid patterns, unknown flags, and non-string subjects raise catchable errors and exit 5 when uncaught.

import json
import subprocess
import sys

def run(program, value, status):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value) + "\n",
                            capture_output=True, text=True, timeout=30)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == status, result.returncode
    return [json.loads(line) for line in result.stdout.split("\n") if line]

marker = "caught"
for program, value in [('try test("(") catch "caught"', "a"),
                       ('try test("a"; "q") catch "caught"', "a"),
                       ('try test("a") catch "caught"', 1)]:
    assert run(program, value, 0) == [marker], program
assert run('test("(")', "a", 5) == []
=== END AC regex-match-errors ===

## User Acceptance

- None.

## Guardrails

- Use only the standard library; add no third-party regex engine.
- Offsets and lengths count codepoints, never bytes.
- Do not read `sources/builtin.jq` at run time.
- A regex failure is a run-time error (exit `5`), never exit `3` or a traceback.
