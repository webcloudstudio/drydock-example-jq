---
drydock_blueprint_id: 5bb30d21-1a02-4c42-aa3d-03d4a41fdce9
drydock_core_id: 5bb30d21-1a02-4c42-aa3d-03d4a41fdce9
---
# FEATURE: Strings

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | String splitting, joining, trimming, affix, case and codepoint builtins. |
| Depends On  | FEATURE-CollectionBuiltins.md, FEATURE-Conversion.md |
| Provides    | jq string builtins |
| Phase       | 1 |

## Purpose

Story BLT-004 adds the string builtins. All of them work on Unicode code points.

## Behavior

| Builtin | Rule |
|---------|------|
| `split(s)` | Literal separator. An empty input gives `[]`; an empty separator gives one string per code point. Non-strings raise an error. |
| `join(s)` | As in `builtin.jq`: null becomes empty, numbers and booleans are converted with `tostring`, arrays and objects fail through `+`. |
| `startswith(s)`, `endswith(s)` | Non-strings raise `startswith() requires string inputs` or `endswith() requires string inputs`. |
| `ltrimstr`, `rtrimstr`, `trimstr` | Remove one matching affix, with the errors of `startswith` and `endswith`. An empty affix changes nothing. |
| `trim`, `ltrim`, `rtrim` | Remove the White_Space set below. A non-string raises `trim input must be a string`. |
| `ascii_downcase`, `ascii_upcase` | Change only `A-Z` or `a-z`. |
| `explode` | Array of code points. |
| `implode` | Inverse of `explode`. Fractions are truncated; surrogates and out-of-range values become U+FFFD. |

The White_Space set is exactly U+0009 to U+000D, U+0020, U+0085, U+00A0, U+1680, U+2000 to U+200A, U+2028, U+2029, U+202F, U+205F and U+3000. Python's `str.strip()` also removes U+001C to U+001F and must not be used without an explicit set.

`implode` errors are `implode input must be an array` and `<type> (<value>) can't be imploded, unicode codepoint needs to be numeric`; NaN counts as non-numeric.

## Programmatic Acceptance

=== AC blt004-corpus ===
Intent: The corpus string programs, and the conversion programs that also need collection and assignment features, produce the upstream outputs.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = (
    r"^(?:"
    r'\[\.\[\]\|(?:startswith|endswith|ltrimstr|rtrimstr|trimstr)\("(?:foo)?"\)\]'
    r'|\[\.\[\] \| split\(", "\)\]'
    r'|\[\.\[\]\|split\(", ?"\)\]'
    r'|split\(""\)'
    r"|map\(trim\), map\(ltrim\), map\(rtrim\)"
    r"|trim, ltrim, rtrim"
    r"|try trim catch \., try ltrim catch \., try rtrim catch \."
    r"|ascii_upcase"
    r"|implode\|explode"
    r"|map\(try implode catch \.\)"
    r"|try 0\[implode\] catch \."
    r'|join\(",","/"\)'
    r'|\[\.\[\]\|join\("a"\)\]'
    r'|join\(","\)'
    r'|\.\[\] \| join\(","\)'
    r'|try join\(","\) catch \.'
    r'|try ltrimstr\(1\) catch "x", try rtrimstr\(1\) catch "x" \| "ok"'
    r'|try ltrimstr\("x"\) catch "x", try rtrimstr\("x"\) catch "x" \| "ok"'
    r'|\.\[\] as \[\$x, \$y\] \| try \["ok", \(\$x \| [lr]trimstr\(\$y\)\)\] catch \["ko", \.\]'
    r"|\.\[\] \|= try tonumber"
    r"|any\(keys\[\]\|tostring\?;true\)"
    r")$"
)

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": os.path.abspath("jq")},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
print(f"{tally['pass']} passed, {tally['fail']} failed, {tally['error']} errored")
assert sum(tally.values()) > 0, "selector matched no case"
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC blt004-corpus ===

=== AC blt004-codepoints ===
Intent: The control character U+001C is not White_Space so trim keeps it, split and join round-trip, and implode replaces invalid code points.

import json
import subprocess

def run(program, value):
    result = subprocess.run(["./jq", "-c", program], input=json.dumps(value), capture_output=True, text=True)
    print(program, result.returncode, result.stdout, result.stderr)
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]

guarded = "\x1c ab \x1c"
code, out = run("trim", guarded)
assert code == 0
assert out == [guarded]

joined = "a, b,c, "
code, out = run('split(", ") | join(", ")', joined)
assert code == 0
assert out == [joined]

code, out = run("implode | explode", [55296, 1114112, 65.9])
assert code == 0
assert out == [[65533, 65533, 65]]
=== END AC blt004-codepoints ===

## User Acceptance

- None.

## Guardrails

- `ascii_downcase` and `ascii_upcase` must leave non-ASCII characters unchanged.
- Do not modify any file under `sources/`.
