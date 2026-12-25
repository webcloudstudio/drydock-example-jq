"""Conversion builtins (jqi.interp: tojson, fromjson, tostring, tonumber, toboolean).

Each test compiles and runs a program, reads the outputs back as parsed JSON, and compares them with
the expected value. Failures are observed as the jq error value, through ``try ... catch``. The
declared acceptance assertions of FEATURE-Conversion.md are mirrored first.
"""

import json
import subprocess
from pathlib import Path

from jqi.interp import compile_program
from jqi.jsonio import dumps, parse_stream

APP_ROOT = Path(__file__).resolve().parent.parent


def doc(value):
    """Parse a JSON text into a jq value through the shipped reader."""
    return next(iter(parse_stream(json.dumps(value))))


def run(program, value=None):
    """Outputs of ``program`` on ``value`` (null by default) as parsed JSON."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(doc(value))]


def run_text(program, text):
    """Outputs of ``program`` on the JSON text ``text``, read by the shipped reader."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(next(iter(parse_stream(text))))]


def cli(program, stdin_text):
    """Run the shipped ``./jq -c`` launcher; return (exit status, stdout values as parsed JSON)."""
    result = subprocess.run(
        [str(APP_ROOT / "jq"), "-c", program],
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=APP_ROOT,
    )
    return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]


# ----- declared acceptance assertions (FEATURE-Conversion.md) -------------------------------------


def test_blt006_strictness_tonumber_rejects_padded_and_partial_text():
    assert run(".[] | try tonumber catch empty", ["+5.43", ".89", " 4", "5 ", "2a"]) == [5.43, 0.89]


def test_blt006_strictness_tostring_leaves_strings_alone_and_encodes_containers():
    assert run("tostring", "plain") == ["plain"]
    nested = [1, "a", {"b": None}]
    assert [json.loads(item) for item in run("tostring", nested)] == [nested]


def test_blt006_strictness_invalid_json_text_is_a_runtime_error_through_the_cli():
    code, out = cli("fromjson", '"[1,"\n')
    assert code == 5
    assert out == []


# ----- tojson ----------------------------------------------------------------------------------


def test_tojson_writes_compact_json_text():
    assert run('tojson', [1, "a", None]) == ['[1,"a",null]']


def test_tojson_writes_an_object_with_keys_in_stored_order():
    assert run("tojson", {"b": 1, "a": 2}) == ['{"b":1,"a":2}']


def test_tojson_writes_nan_as_null():
    assert run_text("tojson", '{"a":nan}') == ['{"a":null}']


def test_tojson_writes_infinity_as_the_signed_maximum_double():
    assert run_text("tojson", "[1e1000, -1e1000]") == [
        "[1.7976931348623157e+308,-1.7976931348623157e+308]"
    ]


def test_tojson_uses_the_double_form_not_the_source_literal():
    assert run_text("tojson", "1.10") == ["1.1"]


# ----- fromjson --------------------------------------------------------------------------------


def test_fromjson_parses_one_json_text_into_a_value():
    assert run('fromjson', "[1, 2]") == [[1, 2]]


def test_fromjson_accepts_nan_text():
    assert run("fromjson | tojson", "nan") == ["null"]


def test_fromjson_rejects_more_than_one_json_value_with_the_reader_message():
    assert run("try fromjson catch .", "1 2") == [
        "Unexpected extra JSON values at line 1, column 3 (while parsing '1 2')"
    ]


def test_fromjson_rejects_a_non_string_input():
    assert run("try fromjson catch .", 1) == ["number (1) only strings can be parsed"]


def test_fromjson_reader_error_carries_the_parse_text():
    assert run("try fromjson catch .", "{'a': 123}") == [
        "Invalid string literal; expected \", but got ' at line 1, column 5 (while parsing '{'a': 123}')"
    ]


# ----- tostring --------------------------------------------------------------------------------


def test_tostring_returns_a_string_unchanged():
    assert run("tostring", "abc") == ["abc"]


def test_tostring_writes_a_number_in_double_form():
    assert run("tostring", 1.0) == ["1"]


def test_tostring_writes_null_and_booleans_as_their_json_text():
    assert run("[null, true, false] | map(tostring)") == [["null", "true", "false"]]


def test_tostring_writes_a_container_as_compact_json_text():
    assert run("tostring", {"a": [1]}) == ['{"a":[1]}']


# ----- tonumber --------------------------------------------------------------------------------


def test_tonumber_returns_a_number_unchanged():
    assert run("tonumber", 4) == [4]


def test_tonumber_accepts_a_leading_plus_and_a_leading_dot():
    assert run("[.[] | tonumber]", ["+5", ".5", "-2.5e1"]) == [[5, 0.5, -25]]


def test_tonumber_rejects_the_empty_string():
    assert run('try tonumber catch .', "") == ['string ("") cannot be parsed as a number']


def test_tonumber_rejects_surrounding_whitespace():
    assert run('try tonumber catch .', " 4") == ['string (" 4") cannot be parsed as a number']


def test_tonumber_rejects_trailing_text():
    assert run('try tonumber catch .', "2a") == ['string ("2a") cannot be parsed as a number']


def test_tonumber_rejects_embedded_nul():
    assert run('try tonumber catch .', "1\u00002") == [
        'string ("1\\u00002") cannot be parsed as a number'
    ]


def test_tonumber_rejects_a_boolean():
    assert run("try tonumber catch .", True) == ["boolean (true) cannot be parsed as a number"]


def test_tonumber_rejects_an_array_with_its_truncated_dump():
    assert run("try tonumber catch .", [1]) == ["array ([1]) cannot be parsed as a number"]


# ----- toboolean -------------------------------------------------------------------------------


def test_toboolean_returns_a_boolean_unchanged():
    assert run("[true, false] | map(toboolean)") == [[True, False]]


def test_toboolean_converts_the_exact_strings_true_and_false():
    assert run('["true", "false"] | map(toboolean)') == [[True, False]]


def test_toboolean_rejects_null_with_its_description():
    assert run("try toboolean catch .", None) == ["null (null) cannot be parsed as a boolean"]


def test_toboolean_rejects_a_string_that_only_starts_with_true():
    assert run('try toboolean catch .', "truee") == ['string ("truee") cannot be parsed as a boolean']


def test_toboolean_rejects_a_string_with_an_embedded_nul():
    assert run('try toboolean catch .', "true\u0000x") == [
        'string ("true\\u0000x") cannot be parsed as a boolean'
    ]


def test_toboolean_rejects_a_number_zero():
    assert run("try toboolean catch .", 0) == ["number (0) cannot be parsed as a boolean"]
