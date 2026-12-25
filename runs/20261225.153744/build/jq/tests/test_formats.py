"""Format filters (jqi.interp: @name, format/1 and formatted string interpolation).

Each test compiles and runs a program, reads the outputs back as parsed JSON, and compares them with
the expected value. Errors are observed as JqError carrying the jq value, or as an in-program
``try ... catch``. The declared acceptance assertions of FEATURE-Formats.md are mirrored first.
"""

import base64
import csv
import io
import json
import shlex
import subprocess
import urllib.parse
from pathlib import Path

import pytest

from jqi.interp import JqError, compile_program
from jqi.jsonio import dumps, parse_stream

APP_ROOT = Path(__file__).resolve().parent.parent


def doc(text):
    """Parse a JSON text into a jq value through the shipped reader."""
    return next(iter(parse_stream(text)))


def run_text(program, text="null"):
    """Outputs of ``program`` on the JSON text ``text`` as parsed JSON."""
    return [json.loads(dumps(out)) for out in compile_program(program).run(doc(text))]


def run(program, value=None):
    """Outputs of ``program`` on ``value`` (null by default) as parsed JSON."""
    return run_text(program, json.dumps(value))


def error_of(program, value=None):
    """The jq value of the error ``program`` raises on ``value``, consuming all outputs."""
    with pytest.raises(JqError) as caught:
        list(compile_program(program).run(doc(json.dumps(value))))
    return caught.value.value


def cli(program, payload):
    """Run the shipped ``./jq -c`` launcher on ``payload`` (a value); return (status, stdout text)."""
    result = subprocess.run(
        [str(APP_ROOT / "jq"), "-c", program],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=APP_ROOT,
    )
    return result.returncode, result.stdout


# ----- declared acceptance assertions (FEATURE-Formats.md) ----------------------------------------


def test_fmt_round_trip_shell_csv_tsv_uri_and_base64_read_back_to_the_original_values():
    text = "it's a \"b\", c & d\\e"
    words = [text, "x y"]
    assert shlex.split(run("@sh", words)[0]) == words

    row = [text, 7, True, None]
    assert next(csv.reader(io.StringIO(run("@csv", row)[0]))) == [text, str(row[1]), "true", ""]

    cells = ["a\tb", "c\nd", "e\\f", "g\rh"]
    fields = run("@tsv", cells)[0].split("\t")
    assert [field.encode("ascii").decode("unicode_escape") for field in fields] == cells

    assert run("@uri", text) == [urllib.parse.quote(text, safe="")]
    assert run("@uri | @urid", text) == [text]
    assert run("@base64", text) == [base64.b64encode(text.encode("ascii")).decode("ascii")]
    assert run('format("base64") | format("base64d")', text) == [text]
    assert run(r'@uri "q=\(.)"', text)[0].split("=", 1) == [
        "q",
        urllib.parse.quote(text, safe=""),
    ]


def test_fmt_errors_are_runtime_errors_that_try_catches():
    cases = [("@nope", "a"), ("@csv", "a"), ("@tsv", [[1]]), ("@sh", {"a": 1}), ("@base64d", "!!!!")]
    for program, value in cases:
        code, _ = cli(program, value)
        assert code == 5, program
        assert run(f"try {program} catch 0", value) == [0], program


# ----- the text, json and html formats -----------------------------------------------------------


def test_text_format_of_a_string_is_the_string_itself():
    assert run('@text', 'a"b') == ['a"b']


def test_text_format_of_other_values_is_their_compact_json_text():
    assert run("@text", [1, "x"]) == ["[1,\"x\"]"]
    assert run("@text", 1) == ["1"]
    assert run("@text", None) == ["null"]


def test_json_format_is_the_compact_json_text_of_any_value():
    assert run("@json", {"a": "x"}) == ['{"a":"x"}']
    assert run("@json", "x") == ['"x"']


def test_html_format_escapes_the_five_markup_characters_and_nothing_else():
    assert run("@html", "<&>'\"\t") == ["&lt;&amp;&gt;&apos;&quot;\t"]


def test_html_format_of_a_non_string_uses_its_text():
    assert run("@html", 1) == ["1"]


# ----- uri and urid ---------------------------------------------------------------------------------


def test_uri_format_encodes_every_byte_outside_the_unreserved_set_in_uppercase_hex():
    assert run("@uri", "μ") == ["%CE%BC"]
    assert run("@uri", "!()<>&'\"\t") == ["%21%28%29%3C%3E%26%27%22%09"]


def test_uri_format_keeps_the_unreserved_characters():
    unreserved = "AZaz09-_.~"
    assert run("@uri", unreserved) == [unreserved]


def test_urid_format_decodes_percent_escapes_and_keeps_plus():
    assert run("@urid", "%CE%BC") == ["μ"]
    assert run("@urid", "a+b%20c") == ["a+b c"]


def test_urid_format_rejects_a_malformed_escape():
    assert error_of("@urid", "%zz") == "%zz is not a valid uri encoding"
    assert error_of("@urid", "100%") == "100% is not a valid uri encoding"


def test_urid_format_rejects_bytes_that_are_not_utf8():
    assert error_of("@urid", "%FF") == "%FF is not a valid uri encoding"


# ----- csv and tsv -----------------------------------------------------------------------------------


def test_csv_format_joins_fields_with_quotes_doubled_and_scalars_bare():
    assert run("@csv", [1, "a\"b", True, False, None]) == ['1,"a""b",true,false,']


def test_csv_format_writes_a_nan_field_as_empty():
    assert run_text("@csv", "[1,\"x\",nan]") == ['1,"x",']


def test_csv_format_of_an_empty_array_is_an_empty_line():
    assert run("@csv", []) == [""]


def test_csv_format_rejects_a_non_array_input():
    assert error_of("@csv", "a") == "string (\"a\") cannot be csv-formatted, only an array can be"


def test_csv_format_rejects_a_nested_array_or_object_field():
    assert error_of("@csv", [[1]]) == "array ([1]) is not valid in a csv row"
    assert error_of("@csv", [{"a": 1}]) == 'object ({"a":1}) is not valid in a csv row'


def test_tsv_format_escapes_tab_newline_carriage_return_and_backslash():
    assert run("@tsv", ["a\tb", "c\nd", "e\\f", "g\rh"]) == ["a\\tb\tc\\nd\te\\\\f\tg\\rh"]


def test_tsv_format_does_not_quote_strings():
    assert run("@tsv", ["x\"y", 2]) == ['x"y\t2']


def test_tsv_format_rejects_a_nested_array_field_and_a_non_array_input():
    assert error_of("@tsv", [[1]]) == "array ([1]) is not valid in a tsv row"
    assert error_of("@tsv", "a") == "string (\"a\") cannot be tsv-formatted, only an array can be"


# ----- sh ----------------------------------------------------------------------------------------------


def test_sh_format_single_quotes_a_string_and_writes_a_quote_as_an_escaped_quote():
    assert run("@sh", "it's") == ["'it'\\''s'"]


def test_sh_format_space_joins_an_array_of_scalars():
    assert run("@sh", ["a b", 1, None, True]) == ["'a b' 1 null true"]


def test_sh_format_of_a_bare_scalar_is_bare_for_numbers_and_quoted_for_strings():
    assert run("@sh", 3) == ["3"]
    assert run("@sh", "x") == ["'x'"]


def test_sh_format_rejects_an_object_or_a_nested_container():
    assert error_of("@sh", {"a": 1}) == 'object ({"a":1}) can not be escaped for shell'
    assert error_of("@sh", [[1]]) == "array ([1]) can not be escaped for shell"


# ----- base64 and base64d -----------------------------------------------------------------------------


def test_base64_format_encodes_the_utf8_text_with_padding():
    assert run("@base64", "foóbar\n") == ["Zm/Ds2Jhcgo="]


def test_base64d_format_decodes_text_with_padding():
    assert run("@base64d", "Zm/Ds2Jhcgo=") == ["foóbar\n"]


def test_base64d_format_accepts_missing_padding():
    assert run("@base64d", "Zm8") == ["fo"]
    assert run("@base64d", "Zm9v") == ["foo"]


def test_base64d_format_of_the_empty_string_is_the_empty_string():
    assert run("@base64d", "") == [""]


def test_base64d_format_rejects_a_character_outside_the_alphabet():
    assert error_of("@base64d", "!!!!") == "!!!! is not valid base64 data"


def test_base64d_format_rejects_a_single_leftover_character():
    assert error_of("@base64d", "abcde") == "abcde trailing base64 byte found"


def test_base64d_format_replaces_invalid_utf8_with_the_replacement_character():
    assert run("@base64d", "/w==") == ["\ufffd"]


# ----- unknown formats and format/1 ----------------------------------------------------------------------


def test_unknown_format_name_is_a_catchable_runtime_error():
    assert error_of("@nope", "a") == "nope is not a valid format"
    assert run('try @nope catch .', "a") == ["nope is not a valid format"]


def test_format_builtin_applies_the_named_format_to_the_input():
    assert run('format("json")', {"a": 1}) == ['{"a":1}']


def test_format_builtin_with_several_names_yields_one_output_per_name_in_order():
    assert run('[format("text", "json")]', 1) == [["1", "1"]]


def test_format_builtin_with_an_unknown_name_is_a_runtime_error():
    assert error_of('format("nope")', 1) == "nope is not a valid format"


def test_format_builtin_with_a_non_string_name_is_a_runtime_error():
    assert error_of("format(1)", "x") == "1 is not a valid format"


# ----- formatted string interpolation ----------------------------------------------------------------------


def test_format_applies_to_the_interpolated_result_and_never_to_the_literal_text():
    assert run(r'@base64 "x\(.a)y"', {"a": "hi"}) == ["xaGk=y"]


def test_html_format_string_escapes_only_the_interpolated_value():
    assert run(r'@html "<b>\(.)</b>"', "<script>hax</script>") == [
        "<b>&lt;script&gt;hax&lt;/script&gt;</b>"
    ]


def test_plain_interpolation_uses_the_text_format():
    assert run(r'"x\(1)y"') == ["x1y"]
    assert run(r'"a\([1,2])"') == ["a[1,2]"]


def test_interpolation_with_several_outputs_keeps_the_plain_order():
    assert run(r'"\(1,2)-\(3,4)"') == ["1-3", "2-3", "1-4", "2-4"]


def test_interpolation_of_a_format_error_is_a_runtime_error():
    assert error_of(r'@csv "\(.)"', "a") == 'string ("a") cannot be csv-formatted, only an array can be'
