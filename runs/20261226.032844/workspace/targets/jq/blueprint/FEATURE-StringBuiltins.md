---
drydock_blueprint_id: a56afa5d-c68d-485f-a50c-5d2d5d969cae
drydock_core_id: a56afa5d-c68d-485f-a50c-5d2d5d969cae
---
# FEATURE: String Builtins

| Field       | Value |
|-------------|-------|
| Version     | 20261226 V1 |
| Description | String search, prefix and suffix, trimming, joining, case and codepoint builtins. |

## Purpose

Provide `jqlang.string-builtins`. All offsets and lengths are counted in Unicode codepoints.

## Behavior

### Prefix and suffix

- `startswith($s)` and `endswith($s)` return booleans. A non-string input or argument raises `startswith() requires string inputs` or `endswith() requires string inputs`.
- `ltrimstr`, `rtrimstr` and `trimstr` follow their `sources/builtin.jq` definitions. They therefore raise the `startswith()` or `endswith()` message for non-strings.
- An empty prefix or suffix leaves the string unchanged. This includes `rtrimstr("")`, which must not empty the string.

### Trimming

- `trim`, `ltrim` and `rtrim` remove exactly these codepoints:
  - U+0009 to U+000D, U+0020, U+0085, U+00A0, U+1680
  - U+2000 to U+200A, U+2028, U+2029, U+202F, U+205F, U+3000
- Other control characters, such as U+001F, are not whitespace. Python's default `str.strip()` set is therefore not suitable.
- A non-string input raises `trim input must be a string`.

### Search

- `_strindices($s)` returns every codepoint offset of `$s` in the input string, including overlapping occurrences. An empty needle yields `[]`.
  - A non-string input raises `<type> (<value>) cannot be searched, as it is not a string`.
  - A non-string argument raises `<type> (<value>) is not a string`.
- `indices($i)`, `index($i)` and `rindex($i)` follow `sources/builtin.jq`.
  - Indexing an array with an array yields every start position of the subarray. An empty subarray yields `[]`.
  - `index` and `rindex` yield `null` when nothing matches.

### Join

- `join($x)` follows the `sources/builtin.jq` reduction:
  - `null` elements become empty strings.
  - Numbers and booleans are written with the same compact JSON writer used for output. This story does not depend on the conversion builtins.
  - Arrays and objects raise the addition type error.
  - An empty input yields `""`.
  - A multi-output separator produces one result per separator.

### Case and codepoints

- `ascii_downcase` and `ascii_upcase` change only ASCII letters.
- `explode` returns the codepoints of a string.
- `implode`:
  - A non-array input raises `implode input must be an array`.
  - A non-numeric element, including NaN, raises `<type> (<value>) can't be imploded, unicode codepoint needs to be numeric`. NaN is shown as `number (null)`.
  - Fractions are truncated toward zero.
  - Values below 0, above 0x10FFFF, or from 0xD800 to 0xDFFF become U+FFFD.
- The stdin JSON reader accepts the `nan` token, which the supplied implode error case sends as input.

`map` is defined as in `sources/builtin.jq` if the prelude does not already carry it.

## Programmatic Acceptance

=== AC string-builtins-corpus ===
Intent: The supplied prefix, suffix, trim, search, join, case and implode cases pass, including their error messages.
Suite: scoped
Probe: --list
Probe Count: summary

import json
import os
import subprocess
import sys

SELECT = r'^\[\.\[\]\|(?:startswith|endswith|ltrimstr|rtrimstr|trimstr|join)\(|^trim, ltrim, rtrim$|^map\(trim\)|^ascii_upcase$|^implode\|explode$|^map\(try implode|^try 0\[implode\]|^\[\(index\(|^\[ index\(|^indices\(|^index\(|^\.\[:rindex\(|^join\(|^\.\[\] \| join\(|^try join\(|^try _strindices\(|^try trim catch|^try [lr]trimstr\(|^\.\[\] as \[\$x, \$y\] \| try \["ok", \(\$x \| [lr]trimstr'

result = subprocess.run(
    [sys.executable, "sources/run_conformance.py", "--select", SELECT, "--json"],
    capture_output=True,
    text=True,
    env={**os.environ, "JQ": f"{os.getcwd()}/jq"},
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
report = json.loads(result.stdout)
tally = report["summary"]
assert tally["pass"] > 0, tally
assert tally["fail"] == 0 and tally["error"] == 0, tally
assert result.returncode == 0, result.returncode
=== END AC string-builtins-corpus ===

=== AC string-builtins-non-whitespace ===
Intent: trim leaves U+001F in place because it lacks the Unicode whitespace property.

import json
import subprocess
import sys

text = "\x1fabc\x1f"
result = subprocess.run(
    ["./jq", "-c", "trim"], input=json.dumps(text), capture_output=True, text=True
)
print(result.stdout)
print(result.stderr, file=sys.stderr)
assert result.returncode == 0, result.returncode
assert json.loads(result.stdout) == text
=== END AC string-builtins-non-whitespace ===

## User Acceptance

- None.

## Guardrails

- Count offsets in codepoints, never UTF-8 bytes.
- Preserve generator ordering and multiplicity for multi-output arguments.
- Do not modify any file under `sources/`.
