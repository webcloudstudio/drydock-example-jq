import pytest

from jq_interpreter.errors import CompileError
from jq_interpreter.lexer import Token, tokenize


def test_lexer_locations_ignore_comments_and_whitespace():
    tokens = list(tokenize("1 # comment\n2"))
    numbers = [token for token in tokens if token.kind == "LITERAL"]
    assert [token.value for token in numbers] == [1, 2]
    assert [(token.line, token.column) for token in numbers] == [(1, 1), (2, 1)]


def test_lexer_recognizes_keywords_operators_and_namespaced_bindings():
    tokens = list(tokenize("def f: .foo as $ns::value | .; reduce . as $x (0; .);"))
    assert [token.kind for token in tokens] == [
        "DEF", "IDENT", ":", "FIELD", "AS", "BINDING", "|", ".", ";",
        "REDUCE", ".", "AS", "BINDING", "(", "LITERAL", ";", ".", ")", ";",
    ]
    assert tokens[3].value == "foo"
    assert tokens[5].value == "ns::value"


def test_lexer_decodes_numbers_formats_and_string_escapes():
    assert list(tokenize('@csv 1.25e2 "line\\n\\u0041"')) == [
        Token("FORMAT", "csv", 1, 1),
        Token("LITERAL", 125.0, 1, 6),
        Token("QQSTRING_START", '"', 1, 13),
        Token("QQSTRING_TEXT", "line\nA", 1, 14),
        Token("QQSTRING_END", '"', 1, 26),
    ]


def test_lexer_emits_interpolation_boundaries_and_nested_delimiters():
    tokens = list(tokenize('"hello \\(.[0])!"'))
    assert [(token.kind, token.value) for token in tokens] == [
        ("QQSTRING_START", '"'), ("QQSTRING_TEXT", "hello "),
        ("QQSTRING_INTERP_START", "\\("), (".", "."), ("[", "["),
        ("LITERAL", 0), ("]", "]"), ("QQSTRING_INTERP_END", ")"),
        ("QQSTRING_TEXT", "!"), ("QQSTRING_END", '"'),
    ]


@pytest.mark.parametrize("source", [r'"\v"', "(", "]", '"bad\\u12"', '"unterminated'])
def test_lexer_rejects_invalid_escapes_strings_and_delimiters(source):
    with pytest.raises(CompileError):
        list(tokenize(source))


def test_lexer_supports_backslash_continued_comments():
    assert [token.value for token in tokenize("1 # ignored\\\ncomment\n2")] == [1, 2]
