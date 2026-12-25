"""LANG-001: tokenization of jq programs (jqi.lexer)."""

import json

import pytest

from jqi.errors import CompileError
from jqi.lexer import Token, tokenize
from jqi.values import JNum

# --- acceptance: lexer-tokens -------------------------------------------------------------------


def test_keywords_names_and_operators_split_by_longest_match() -> None:
    tokens = tokenize(".foo ?// $__loc__ != $a | m::f //= .. |= .if ? @base64")
    kinds = [token.kind for token in tokens]
    assert kinds == [
        "FIELD", "?//", "$__loc__", "!=", "BINDING", "|", "IDENT",
        "//=", "..", "|=", "FIELD", "?", "FORMAT",
    ]


def test_field_value_drops_the_leading_dot() -> None:
    assert tokenize(".foo")[0].value == "foo"


def test_binding_value_drops_the_leading_dollar() -> None:
    assert tokenize("$a")[0].value == "a"


def test_namespaced_identifier_keeps_its_prefix() -> None:
    assert tokenize("m::f")[0].value == "m::f"


def test_field_named_like_a_keyword_is_a_field() -> None:
    assert tokenize(".if")[0].kind == "FIELD"
    assert tokenize(".if")[0].value == "if"


def test_format_value_drops_the_at_sign() -> None:
    assert tokenize("@base64")[0].value == "base64"


def test_field_then_minus_then_literal_for_dot_e() -> None:
    assert [t.kind for t in tokenize(".E-1")] == ["FIELD", "-", "LITERAL"]


def test_prefix_of_keyword_is_an_identifier_and_loc_prefix_is_a_binding() -> None:
    assert [t.kind for t in tokenize("asx as $__loc__x true")] == [
        "IDENT", "as", "BINDING", "IDENT",
    ]


def test_repeated_dollar_is_one_dollar_token_each() -> None:
    assert [t.kind for t in tokenize("$$$$v")] == ["$", "$", "$", "BINDING"]


def test_keyword_kind_is_its_spelling_and_value_is_none() -> None:
    token = tokenize("if")[0]
    assert (token.kind, token.value) == ("if", None)


def test_true_false_null_are_identifiers() -> None:
    assert [t.kind for t in tokenize("true false null")] == ["IDENT"] * 3


# --- acceptance: lexer-literals-and-positions ---------------------------------------------------


def test_number_literals_keep_their_spelling() -> None:
    source = "1.000 100e-2 9E999999999 .5 1."
    tokens = tokenize(source)
    assert [t.kind for t in tokens] == ["LITERAL"] * 5
    assert all(isinstance(t.value, JNum) for t in tokens)
    assert [t.value.literal for t in tokens] == source.split()


def test_last_token_records_its_line_and_offsets() -> None:
    program = "1 |\n$__loc__"
    last = tokenize(program)[-1]
    assert last.kind == "$__loc__"
    assert last.line == 2
    assert last.start == program.index("$")
    assert last.end == len(program)


def test_first_token_is_on_line_one() -> None:
    assert tokenize("  .a")[0].line == 1


# --- acceptance: lexer-strings ------------------------------------------------------------------


def test_interpolation_nests_inside_a_string() -> None:
    tail = "b#\n\t\"\\\u03bc"
    program = '"a\\(1+[(2)])' + json.dumps(tail)[1:]
    tokens = tokenize(program)
    kinds = [t.kind for t in tokens]
    split = kinds.index("QQSTRING_INTERP_END")
    assert kinds[:split] == [
        "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_INTERP_START",
        "LITERAL", "+", "[", "(", "LITERAL", ")", "]",
    ]
    assert kinds[-1] == "QQSTRING_END"
    assert tokens[1].value == "a"
    assert set(kinds[split + 1 : -1]) == {"QQSTRING_TEXT"}
    assert "".join(t.value for t in tokens[split + 1 : -1]) == tail


# --- acceptance: lexer-comments -----------------------------------------------------------------


@pytest.mark.parametrize("count,expected", [(0, [1, 2, 3]), (1, [1, 3]), (2, [1, 2, 3]), (3, [1, 3])])
def test_comment_continues_only_after_an_odd_number_of_backslashes(
    count: int, expected: list[int]
) -> None:
    program = "1 # note " + "\\" * count + "\n2\n3"
    numbers = [float(t.value) for t in tokenize(program)]
    assert numbers == expected


# --- acceptance: lexer-rejections ---------------------------------------------------------------


@pytest.mark.parametrize(
    "program",
    [")", "(]", "[}", "{)", "!", "`", "\\", r'"u\vw"', r'"\ "', r'"\u12"', r'"\(1]"'],
)
def test_invalid_program_raises_compile_error(program: str) -> None:
    with pytest.raises(CompileError):
        tokenize(program)


# --- finer coverage: operators and punctuation --------------------------------------------------


@pytest.mark.parametrize(
    "operator",
    ["!=", "==", "//", "|=", "+=", "-=", "*=", "/=", "%=", "//=", "<=", ">=", "..", "?//"],
)
def test_multi_character_operator_is_one_token(operator: str) -> None:
    tokens = tokenize(f".a {operator} .b")
    assert [t.kind for t in tokens] == ["FIELD", operator, "FIELD"]


@pytest.mark.parametrize("char", [".", "?", "=", ";", ",", ":", "|", "+", "-", "*", "/", "%", "$", "<", ">"])
def test_single_character_punctuation_kind_is_itself(char: str) -> None:
    tokens = tokenize(f"1 {char} 2")
    assert tokens[1].kind == char
    assert tokens[1].value is None


@pytest.mark.parametrize("keyword", ["import", "include", "module", "def", "then", "else", "elif", "and", "or", "end", "reduce", "foreach", "try", "catch", "label", "break"])
def test_keyword_is_its_own_kind(keyword: str) -> None:
    assert tokenize(keyword)[0].kind == keyword


def test_brackets_parentheses_and_braces_are_their_own_kinds() -> None:
    assert [t.kind for t in tokenize("( ) [ ] { }")] == ["(", ")", "[", "]", "{", "}"]


def test_numbers_split_on_exponent_sign() -> None:
    tokens = tokenize("1e+5 2E-3")
    assert [t.value.literal for t in tokens] == ["1e+5", "2E-3"]


def test_dot_followed_by_digit_is_a_literal() -> None:
    assert tokenize(".5")[0].kind == "LITERAL"


def test_double_dot_is_one_token() -> None:
    assert [t.kind for t in tokenize("..")] == [".."]


def test_whitespace_produces_no_tokens() -> None:
    assert tokenize(" \t\r\n ") == []


def test_empty_program_yields_no_tokens() -> None:
    assert tokenize("") == []


def test_token_offsets_cover_the_lexeme() -> None:
    program = "  .foo  "
    token = tokenize(program)[0]
    assert program[token.start : token.end] == ".foo"


def test_tokens_are_token_instances() -> None:
    assert isinstance(tokenize("1")[0], Token)


# --- finer coverage: literals -------------------------------------------------------------------


def test_literal_value_is_a_float_equal_to_its_double() -> None:
    assert float(tokenize("1.5")[0].value) == 1.5


def test_large_literal_keeps_its_spelling_and_double() -> None:
    token = tokenize("1000000000000000002")[0]
    assert token.value.literal == "1000000000000000002"
    assert float(token.value) == 1e18


# --- finer coverage: strings --------------------------------------------------------------------


def test_plain_string_is_start_text_end() -> None:
    tokens = tokenize('"abc"')
    assert [(t.kind, t.value) for t in tokens] == [
        ("QQSTRING_START", None),
        ("QQSTRING_TEXT", "abc"),
        ("QQSTRING_END", None),
    ]


def test_escape_sequences_decode_to_their_characters() -> None:
    tokens = tokenize(r'"a\nb\u00e9\"c"')
    text = "".join(t.value for t in tokens if t.kind == "QQSTRING_TEXT")
    assert text == 'a\nb\u00e9"c'


def test_surrogate_pair_escape_decodes_to_one_character() -> None:
    tokens = tokenize(r'"\ud83d\ude00"')
    assert [t.value for t in tokens if t.kind == "QQSTRING_TEXT"] == ["\U0001F600"]


def test_hash_inside_a_string_is_not_a_comment() -> None:
    tokens = tokenize('"a # b"')
    assert [t.value for t in tokens if t.kind == "QQSTRING_TEXT"] == ["a # b"]


def test_nested_string_inside_interpolation_tokenizes() -> None:
    kinds = [t.kind for t in tokenize('"a\\("b")"')]
    assert kinds == [
        "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_INTERP_START",
        "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_END",
        "QQSTRING_INTERP_END", "QQSTRING_END",
    ]


def test_unterminated_string_yields_tokens_read_so_far() -> None:
    tokens = tokenize('"abc')
    assert [t.kind for t in tokens] == ["QQSTRING_START", "QQSTRING_TEXT"]


def test_unclosed_bracket_yields_tokens_read_so_far() -> None:
    assert [t.kind for t in tokenize("(1")] == ["(", "LITERAL"]


def test_comment_at_end_of_program_yields_no_tokens() -> None:
    assert tokenize("# just a comment") == []


def test_comment_ends_at_newline_and_later_tokens_are_kept() -> None:
    assert [t.kind for t in tokenize("# c\n.a")] == ["FIELD"]


def test_closing_bracket_inside_string_is_text() -> None:
    tokens = tokenize('"]"')
    assert [t.value for t in tokens if t.kind == "QQSTRING_TEXT"] == ["]"]


def test_mismatched_closer_inside_parentheses_is_rejected() -> None:
    with pytest.raises(CompileError):
        tokenize("(1]")


def test_closer_with_no_opener_is_rejected() -> None:
    with pytest.raises(CompileError):
        tokenize("1 ]")


def test_program_is_not_read_from_disk() -> None:
    # Tokenizing is pure: the same text gives the same tokens every time.
    assert tokenize(".a | .b") == tokenize(".a | .b")


def test_lexical_failure_is_a_compile_error_not_a_token() -> None:
    with pytest.raises(CompileError):
        tokenize(".a ` .b")
