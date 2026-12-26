"""Tokenizer behaviour, following sources/lexer.l."""

from __future__ import annotations

import pytest

from jqlang import lexer
from jqlang.errors import CompileError
from jqlang.values import Number


def kinds(source: str) -> list[str]:
    return [token.kind for token in lexer.tokenize(source)][:-1]


def values(source: str) -> list:
    return [token.value for token in lexer.tokenize(source)][:-1]


def test_every_token_stream_ends_with_eof():
    assert lexer.tokenize("")[-1].kind == lexer.EOF
    assert kinds("") == []


@pytest.mark.parametrize("word", sorted(lexer.KEYWORDS))
def test_keyword_is_its_own_token_kind(word):
    assert kinds(word) == [word]


def test_identifier_that_begins_with_a_keyword_is_an_identifier():
    assert kinds("iffy") == [lexer.IDENT]
    assert values("iffy") == ["iffy"]


def test_namespaced_identifier_keeps_its_double_colon_segments():
    assert kinds("a::b::c") == [lexer.IDENT]
    assert values("a::b::c") == ["a::b::c"]


def test_field_token_strips_the_dot_and_accepts_keyword_names():
    assert kinds(".end") == [lexer.FIELD]
    assert values(".end") == ["end"]


def test_recurse_is_distinct_from_identity_and_field():
    assert kinds("..") == [lexer.REC]
    assert kinds(". .") == [".", "."]


def test_binding_strips_the_dollar_and_keeps_namespaces():
    assert kinds("$a::b") == [lexer.BINDING]
    assert values("$a::b") == ["a::b"]


def test_keyword_text_can_name_a_variable():
    assert kinds("$if") == [lexer.BINDING]
    assert values("$if") == ["if"]


def test_location_variable_is_its_own_token():
    assert kinds("$__loc__") == [lexer.LOC]


def test_bare_dollar_is_a_punctuation_token():
    assert kinds("$") == ["$"]


def test_format_token_strips_the_at_sign():
    assert kinds("@base64") == [lexer.FORMAT]
    assert values("@base64") == ["base64"]


@pytest.mark.parametrize(
    "source, expected",
    [
        ("//=", ["//="]),
        ("//", ["//"]),
        ("?//", ["?//"]),
        ("?", ["?"]),
        ("!=", ["!="]),
        ("==", ["=="]),
        ("|=", ["|="]),
        ("<=", ["<="]),
        ("%=", ["%="]),
    ],
)
def test_longest_operator_wins(source, expected):
    assert kinds(source) == expected


@pytest.mark.parametrize(
    "source, expected",
    [("1", 1.0), ("1.5", 1.5), (".5", 0.5), ("1e3", 1000.0), ("1.5E-1", 0.15)],
)
def test_number_literal_value(source, expected):
    (token,) = lexer.tokenize(source)[:-1]
    assert token.kind == lexer.LITERAL
    assert isinstance(token.value, Number)
    assert token.value == expected


def test_number_literal_keeps_its_text_for_printing():
    (token,) = lexer.tokenize("13911860366432393")[:-1]
    assert token.value.literal == "13911860366432393"


def test_comment_runs_to_end_of_line():
    assert kinds("1 # note\n2") == [lexer.LITERAL, lexer.LITERAL]


def test_comment_at_end_of_input_is_allowed():
    assert kinds("1 # trailing") == [lexer.LITERAL]


def test_backslash_newline_continues_a_comment_onto_the_next_line():
    # The line after the comment's first newline is still comment, so "}" is ignored.
    assert kinds(". # note \\\n}") == ["."]


def test_even_number_of_backslashes_does_not_continue_a_comment():
    assert kinds("# a \\\\\n.") == ["."]


def test_comment_inside_string_interpolation_is_a_comment():
    assert kinds('"\\(1 # c\n)"')[-1] == lexer.QQSTRING_END


def test_string_interpolation_tokens():
    assert kinds('"a\\(1)b"') == [
        lexer.QQSTRING_START,
        lexer.QQSTRING_TEXT,
        lexer.QQSTRING_INTERP_START,
        lexer.LITERAL,
        lexer.QQSTRING_INTERP_END,
        lexer.QQSTRING_TEXT,
        lexer.QQSTRING_END,
    ]


def text_of(source: str) -> str:
    return "".join(t.value for t in lexer.tokenize(source) if t.kind == lexer.QQSTRING_TEXT)


def test_string_escapes_are_decoded_with_json_rules():
    assert text_of('"\\u00e9\\n\\t\\"\\\\"') == "\u00e9\n\t\"\\"


def test_surrogate_pair_escapes_are_joined_into_one_character():
    assert text_of('"\\ud83d\\ude00"') == "\U0001F600"


@pytest.mark.parametrize("source", ['"\\x"', '"\\ "', '"\\u12"', '"\\u12G4"'])
def test_invalid_string_escape_is_a_compile_error(source):
    with pytest.raises(CompileError):
        lexer.tokenize(source)


def test_unterminated_string_is_a_compile_error():
    with pytest.raises(CompileError):
        lexer.tokenize('"abc')


@pytest.mark.parametrize("source", ["(]", "[)", "{]", "]", "}", ")", '"\\(1]'])
def test_mismatched_or_unopened_closer_is_a_compile_error(source):
    with pytest.raises(CompileError):
        lexer.tokenize(source)


@pytest.mark.parametrize("source", ["!", "@", "\x0c", "?!"])
def test_invalid_character_is_a_compile_error(source):
    with pytest.raises(CompileError):
        lexer.tokenize(source)


def test_whitespace_separates_tokens_and_is_otherwise_ignored():
    assert kinds(" .\t.\r\n.") == [".", ".", "."]
