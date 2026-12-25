---
drydock_blueprint_id: 696d344e-f77e-4484-a1b3-36dd6895ff38
drydock_core_id: 696d344e-f77e-4484-a1b3-36dd6895ff38
---
# FEATURE: JSON Input

| Field       | Value |
|-------------|-------|
| Version     | 20261225 V1 |
| Description | Lazy iterative decoding of the stream of JSON values on standard input. |
| Depends On  | ARCHITECTURE.md, FEATURE-NumbersAndOutput.md |
| Provides    | jqi.decoder.read_values |
| Phase       | 1 |

## Purpose

Decode successive JSON texts from one string. The same reader serves the main input loop, `input`, `inputs` and `fromjson`.

## Interface

`jqi.decoder.read_values(text)` returns a lazy iterator over the values in `text`. A value is decoded only when requested, so the values before a malformed part are delivered before the error. Consumers that share the iterator each take the next unread value.

`jqi.decoder.JsonError` is a subclass of `ValueError`. `str(error)` is the message.

## Behavior

- One leading U+FEFF byte order mark is skipped.
- Texts may be separated by space, tab, carriage return or newline, or may be adjacent where the boundary is unambiguous. Text that is empty or only whitespace yields nothing.
- Values use the value model in `ARCHITECTURE.md`. A repeated object key keeps its first position and takes its last value.
- Every number is a `JNum` whose `literal` is its source spelling. Numbers follow the JSON grammar.
- `NaN`, `nan`, `-NaN`, `-nan`, `Infinity` and `-Infinity` are accepted as numbers. A NaN with a payload, such as `NaN1`, is rejected.
- Strings accept the JSON escapes. A surrogate pair decodes to one code point. An unpaired high surrogate escape is malformed, and an unpaired low surrogate escape decodes as U+FFFD. An unescaped character below U+0020 is malformed.
- Parsing is iterative. At most 10000 arrays and objects may be nested. A deeper text raises an error whose message contains `Exceeds depth limit for parsing`.

## Error Messages

A message has the form `<reason> at line L, column C (while parsing '<text>')`, where `<text>` is the whole string given to `read_values`. Lines and columns start at 1.

- A bare token is a run of characters that is not whitespace, a structural character or a double quote. It is checked when the next such delimiter ends it, or at the end of the text.
- When a delimiter ends an invalid token, `C` is the column of the delimiter.
- When the end of the text ends it, `C` is the column of the last character, and ` at EOF` follows the reason.
- The reason for a token starting with `'` is `Invalid string literal; expected ", but got '`.
- The reason for another invalid token starting with `t`, `f` or `n` is `Invalid literal`, except `nan` with a payload, which is numeric.
- The reason for any other invalid token is `Invalid numeric literal`.

Examples are `Invalid numeric literal at EOF at line 1, column 4 (while parsing 'NaN1')` and, for `{'a': 123}`, `Invalid string literal; expected ", but got ' at line 1, column 5 (while parsing '{'a': 123}')`. Other malformed input uses a short reason in the same form.

## Programmatic Acceptance

=== AC input-stream-values ===
Intent: Successive values decode in order with their types, number spellings are kept and a byte order mark is skipped.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.decoder import read_values
from jqi.values import JNum

values = list(read_values('{"a":[1,true,null]} [] "x"\n{}[]'))
assert values == [{"a": [1.0, True, None]}, [], "x", {}, []], values
assert values[0]["a"][1] is True
assert isinstance(values[0]["a"][0], JNum)

spellings = ["1.000", "100e-2", "1000000000000000002", "1E+1000", "-0"]
numbers = list(read_values(" ".join(spellings)))
assert [number.literal for number in numbers] == spellings

word = "x"
assert list(read_values("\ufeff" + '"' + word + '"')) == [word]
assert list(read_values(" \n\t ")) == []
=== END AC input-stream-values ===

=== AC input-strings-and-specials ===
Intent: JSON escapes including surrogate pairs decode to the original string, and the NaN and Infinity forms are accepted.

import json
import math
import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.decoder import read_values

original = "q\"b\\s/\b\f\n\r\t\x00\u03bc\U0001F600"
assert list(read_values(json.dumps(original))) == [original]

numbers = list(read_values("NaN -NaN nan Infinity -Infinity"))
assert len(numbers) == 5
assert all(math.isnan(number) for number in numbers[:3])
assert numbers[3] == math.inf
assert numbers[4] == -math.inf
=== END AC input-strings-and-specials ===

=== AC input-errors ===
Intent: Malformed texts raise JsonError with the corpus position forms, and earlier values are delivered first.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.decoder import JsonError, read_values


def failure(text):
    try:
        list(read_values(text))
    except JsonError as error:
        return str(error)
    raise AssertionError("accepted: " + repr(text))


for bad in ["NaN1", "NaN10", "NaN100000"]:
    message = failure(bad)
    words = message.split()
    assert "numeric" in words and "EOF" in words, message
    assert words[words.index("column") + 1] == str(len(bad)), message
    assert bad in message

quoted = "{'a': 123}"
message = failure(quoted)
words = message.split()
assert "string" in words and "EOF" not in words, message
assert words[words.index("column") + 1] == str(quoted.index(":") + 1), message
assert quoted in message

for bad in ["[1,]", '{"a":1,}', "{1:2}", "[1 2]", '{"a" 1}', "01", ".5", "+1",
            "tru", "[", "]", '"abc', '"\x01"', "-NaN1"]:
    failure(bad)

stream = read_values('[1] {"a":')
assert next(stream) == [1.0]
try:
    next(stream)
except JsonError:
    pass
else:
    raise AssertionError("truncated object accepted")
=== END AC input-errors ===

=== AC input-depth-limit ===
Intent: Ten thousand nested containers decode and one more raises the depth-limit error.

import os
import sys

sys.path.insert(0, os.getcwd())
from jqi.decoder import JsonError, read_values

limit = 10000
values = list(read_values("[" * limit + "]" * limit))
assert len(values) == 1

too_deep = limit + 1
for text in ["[" * too_deep + "]" * too_deep, '{"a":' * too_deep + "1" + "}" * too_deep]:
    try:
        list(read_values(text))
    except JsonError as error:
        words = str(error).split()
        assert "depth" in words and "parsing" in words, words[:8]
    else:
        raise AssertionError("over-deep text accepted")
=== END AC input-depth-limit ===

## User Acceptance

- None.

## Guardrails

- Do not use recursion for nesting.
- Do not decode later values before they are requested.
- Do not lose a number's source spelling.
