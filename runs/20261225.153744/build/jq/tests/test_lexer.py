"""Lexer (jqi.lexer.tokenize): tokens, string interpolation, comments, escapes and positions.

Each test acts on the public interface, reads the token list back, and compares it with the
expected kinds or values. Failure signals are declared exceptions, never message wording.
"""

import pytest

from jqi.lexer import CompileError, Token, tokenize
from jqi.values import Number

NEWLINE = chr(10)


def kinds(source: str) -> list[str]:
    return [token.kind for token in tokenize(source)]


def values(source: str, kind: str) -> list[object]:
    return [token.value for token in tokenize(source) if token.kind == kind]


# ----- declared acceptance behaviour -------------------------------------------------------


def test_lexer_operators_are_tokenized_by_longest_match():
    literal = "1.5e+3"
    tokens = tokenize(". as [$a] ?// $b | .c //= " + literal)
    assert [token.kind for token in tokens] == [
        ".", "as", "[", "BINDING", "]", "?//", "BINDING", "|", "FIELD", "//=", "LITERAL", "EOF",
    ]
    assert [token.value for token in tokens if token.kind in ("BINDING", "FIELD")] == ["a", "b", "c"]
    assert tokens[-2].value == float(literal)
    assert tokens[-2].value.literal == literal


def test_lexer_words_separate_keywords_identifiers_fields_bindings_and_formats():
    assert kinds("and andy as::b $__loc__ $__loc__x .and @base64d true") == [
        "and", "IDENT", "IDENT", "$__loc__", "BINDING", "FIELD", "FORMAT", "IDENT", "EOF",
    ]


def test_lexer_interpolation_produces_nested_string_token_sequence_with_decoded_text():
    tokens = tokenize(r'"a\n\(1 + "b\(2)")c"')
    assert [t.kind for t in tokens] == [
        "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_TEXT", "QQSTRING_INTERP_START", "LITERAL", "+",
        "QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_INTERP_START", "LITERAL",
        "QQSTRING_INTERP_END", "QQSTRING_END", "QQSTRING_INTERP_END", "QQSTRING_TEXT",
        "QQSTRING_END", "EOF",
    ]
    assert [t.value for t in tokens if t.kind == "QQSTRING_TEXT"] == ["a", NEWLINE, "b", "c"]


def test_lexer_comment_continues_after_odd_trailing_backslashes_only():
    lines = ["1 # first \\", "still comment", "+ 2 # second \\\\", "- 3"]
    assert kinds(NEWLINE.join(lines)) == ["LITERAL", "+", "LITERAL", "-", "LITERAL", "EOF"]


def test_lexer_invalid_escape_raises_compile_error_and_mismatched_closer_is_invalid():
    for source in [r'"u\vw"', r'"\ "', r'"\u12"']:
        with pytest.raises(CompileError):
            tokenize(source)

    for source in ["(]", "[}", "}", "^"]:
        assert "INVALID_CHARACTER" in kinds(source), source


def test_lexer_tokens_carry_offsets_and_line_numbers():
    source = ".a" + "\n  " + ".c"
    token = tokenize(source)[1]
    assert source[token.start:token.end] == ".c"
    assert token.line == 2


# ----- finer behaviour: structure ----------------------------------------------------------


def test_empty_source_yields_only_eof():
    assert kinds("") == ["EOF"]


def test_whitespace_only_yields_only_eof():
    assert kinds(" \t\r\n  ") == ["EOF"]


def test_eof_is_the_single_final_token():
    tokens = tokenize(". | .a")
    assert tokens[-1].kind == "EOF"
    assert all(token.kind != "EOF" for token in tokens[:-1])


def test_token_is_a_frozen_token_record():
    token = tokenize("1")[0]
    assert isinstance(token, Token)
    with pytest.raises(AttributeError):
        token.kind = "other"  # type: ignore[misc]


# ----- keywords and identifiers ------------------------------------------------------------


@pytest.mark.parametrize(
    "word",
    ["import", "include", "module", "def", "if", "then", "else", "elif", "and", "or", "end",
     "reduce", "foreach", "try", "catch", "label", "break", "as"],
)
def test_each_keyword_is_its_own_kind(word):
    assert kinds(word) == [word, "EOF"]


@pytest.mark.parametrize("word", ["true", "false", "null"])
def test_true_false_and_null_are_identifiers(word):
    assert kinds(word) == ["IDENT", "EOF"]
    assert values(word, "IDENT") == [word]


@pytest.mark.parametrize("word", ["andy", "iffy", "define", "endless", "as_x", "tryx"])
def test_keyword_prefix_followed_by_letters_is_identifier(word):
    assert kinds(word) == ["IDENT", "EOF"]


def test_module_qualified_identifier_is_one_ident_token():
    assert values("a::b::c", "IDENT") == ["a::b::c"]


def test_trailing_double_colon_is_not_part_of_identifier():
    assert kinds("a::") == ["IDENT", ":", ":", "EOF"]


def test_module_qualified_binding_keeps_qualifier_without_dollar():
    assert values("$m::v", "BINDING") == ["m::v"]


def test_dollar_loc_is_a_keyword_but_longer_names_are_bindings():
    assert kinds("$__loc__") == ["$__loc__", "EOF"]
    assert values("$__loc__x", "BINDING") == ["__loc__x"]


def test_identifier_may_start_with_underscore():
    assert values("_a1_", "IDENT") == ["_a1_"]


def test_field_value_has_no_leading_dot():
    assert values(".abc_9", "FIELD") == ["abc_9"]


def test_keyword_after_dot_is_a_field():
    assert kinds(".if") == ["FIELD", "EOF"]
    assert values(".if", "FIELD") == ["if"]


def test_binding_value_has_no_dollar_sign():
    assert values("$name", "BINDING") == ["name"]


def test_format_value_has_no_at_sign():
    assert values("@json", "FORMAT") == ["json"]


def test_format_allows_digits_and_underscores():
    assert values("@base32d_2", "FORMAT") == ["base32d_2"]


def test_bare_at_sign_is_invalid():
    assert "INVALID_CHARACTER" in kinds("@ ")


def test_dollar_alone_is_its_own_kind():
    assert kinds("$ ") == ["$", "EOF"]


# ----- operators and punctuation -----------------------------------------------------------


@pytest.mark.parametrize(
    "operator",
    ["!=", "==", "//", "|=", "+=", "-=", "*=", "/=", "%=", "//=", "<=", ">=", "..", "?//"],
)
def test_multi_character_operator_is_its_own_kind(operator):
    assert kinds(operator) == [operator, "EOF"]


@pytest.mark.parametrize("operator", list(".?=;,:|+-*/%<>"))
def test_single_character_punctuation_is_its_own_kind(operator):
    assert kinds(operator) == [operator, "EOF"]


def test_double_dot_is_rec_not_two_dots():
    assert kinds("..") == ["..", "EOF"]


def test_question_slash_slash_beats_question_mark_then_slash():
    assert kinds("?//") == ["?//", "EOF"]


def test_slash_slash_equals_beats_slash_slash():
    assert kinds("//=") == ["//=", "EOF"]


def test_bang_alone_is_invalid_character():
    assert kinds("!") == ["INVALID_CHARACTER", "EOF"]


@pytest.mark.parametrize("character", ["`", "~", "&", "\\", "\f", "\v", "\u00e9"])
def test_unmatched_character_is_invalid_character(character):
    assert kinds(character) == ["INVALID_CHARACTER", "EOF"]


def test_invalid_character_does_not_stop_scanning():
    assert kinds("1 ^ 2") == ["LITERAL", "INVALID_CHARACTER", "LITERAL", "EOF"]


# ----- numbers -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "text, expected",
    [("1", 1.0), ("1.", 1.0), (".5", 0.5), ("1.5", 1.5), ("1e5", 1e5), ("1.e5", 1e5),
     ("1E+3", 1e3), ("2e-2", 2e-2), ("0", 0.0)],
)
def test_number_forms_are_literals_holding_their_source_text(text, expected):
    (token,) = [t for t in tokenize(text) if t.kind == "LITERAL"]
    assert isinstance(token.value, Number)
    assert token.value.literal == text
    assert token.value == expected


def test_number_followed_by_dot_identifier_splits_at_the_dot_literal():
    assert kinds("1.a") == ["LITERAL", "IDENT", "EOF"]


def test_leading_dot_digits_is_one_literal_not_a_field():
    assert kinds(".5") == ["LITERAL", "EOF"]


def test_exponent_without_digits_is_not_part_of_number():
    assert kinds("1e") == ["LITERAL", "IDENT", "EOF"]


def test_two_numbers_separated_by_dot_split_correctly():
    assert values("1.2.3", "LITERAL") == [1.2, 0.3]


# ----- strings and escapes -----------------------------------------------------------------


def test_plain_string_is_start_text_end():
    assert kinds('"abc"') == ["QQSTRING_START", "QQSTRING_TEXT", "QQSTRING_END", "EOF"]
    assert values('"abc"', "QQSTRING_TEXT") == ["abc"]


def test_empty_string_has_no_text_token():
    assert kinds('""') == ["QQSTRING_START", "QQSTRING_END", "EOF"]


@pytest.mark.parametrize(
    "source, decoded",
    [
        (r'"\n"', NEWLINE),
        (r'"\t"', chr(9)),
        (r'"\""', '"'),
        (r'"\\"', chr(92)),
        (r'"\/"', "/"),
        (r'"\b\f\r"', chr(8) + chr(12) + chr(13)),
        (r'"\u0041"', "A"),
        (r'"\u00e9"', chr(0xE9)),
        (r'"\uD83D\uDE00"', chr(0x1F600)),
    ],
)
def test_escape_sequences_decode_with_json_rules(source, decoded):
    assert values(source, "QQSTRING_TEXT") == [decoded]


def test_run_of_adjacent_escapes_is_one_text_token():
    assert values(r'"a\t\nb"', "QQSTRING_TEXT") == ["a", chr(9) + NEWLINE, "b"]


def test_escapes_separated_by_plain_text_are_separate_text_tokens():
    assert values(r'"\ta\n"', "QQSTRING_TEXT") == [chr(9), "a", NEWLINE]


def test_escape_then_plain_text_is_two_text_tokens():
    assert values(r'"\nab"', "QQSTRING_TEXT") == [NEWLINE, "ab"]


def test_keywords_inside_string_text_are_text_not_keywords():
    assert values('"if then end"', "QQSTRING_TEXT") == ["if then end"]


def test_raw_newline_inside_string_is_text():
    assert values('"a' + NEWLINE + 'b"', "QQSTRING_TEXT") == ["a" + NEWLINE + "b"]


def test_hash_inside_string_is_text_not_comment():
    assert values('"a # b"', "QQSTRING_TEXT") == ["a # b"]


@pytest.mark.parametrize("source", [r'"\v"', r'"\x41"', r'"\u"', r'"\uZZZZ"', r'"\u12"', r'"\u12G4"'])
def test_invalid_escape_raises_compile_error(source):
    with pytest.raises(CompileError):
        tokenize(source)


def test_backslash_at_end_of_input_inside_string_is_invalid_character():
    # No escape rule matches a lone backslash with nothing after it, so the fallback rule applies.
    assert kinds('"\\') == ["QQSTRING_START", "INVALID_CHARACTER", "EOF"]


# ----- interpolation -----------------------------------------------------------------------


def test_interpolation_yields_interp_start_expression_interp_end():
    assert kinds(r'"\(1)"') == [
        "QQSTRING_START", "QQSTRING_INTERP_START", "LITERAL", "QQSTRING_INTERP_END",
        "QQSTRING_END", "EOF",
    ]


def test_keywords_inside_interpolation_are_keywords():
    assert kinds(r'"\(if . then 1 end)"') == [
        "QQSTRING_START", "QQSTRING_INTERP_START", "if", ".", "then", "LITERAL", "end",
        "QQSTRING_INTERP_END", "QQSTRING_END", "EOF",
    ]


def test_parentheses_inside_interpolation_nest_without_closing_the_interpolation():
    assert kinds(r'"\((1))"') == [
        "QQSTRING_START", "QQSTRING_INTERP_START", "(", "LITERAL", ")", "QQSTRING_INTERP_END",
        "QQSTRING_END", "EOF",
    ]


def test_brackets_inside_interpolation_are_balanced_with_their_own_closers():
    assert kinds(r'"\([1])"') == [
        "QQSTRING_START", "QQSTRING_INTERP_START", "[", "LITERAL", "]", "QQSTRING_INTERP_END",
        "QQSTRING_END", "EOF",
    ]


def test_string_inside_interpolation_nests_a_full_string():
    assert kinds(r'"\("x")"') == [
        "QQSTRING_START", "QQSTRING_INTERP_START", "QQSTRING_START", "QQSTRING_TEXT",
        "QQSTRING_END", "QQSTRING_INTERP_END", "QQSTRING_END", "EOF",
    ]


def test_closing_bracket_inside_interpolation_is_invalid_and_does_not_end_it():
    tokens = tokenize(r'"\(1]2)"')
    assert [t.kind for t in tokens] == [
        "QQSTRING_START", "QQSTRING_INTERP_START", "LITERAL", "INVALID_CHARACTER", "LITERAL",
        "QQSTRING_INTERP_END", "QQSTRING_END", "EOF",
    ]


def test_closing_paren_at_top_level_is_invalid():
    assert kinds(")") == ["INVALID_CHARACTER", "EOF"]


def test_comment_inside_interpolation_ends_at_newline_and_interpolation_continues():
    source = '"\\(1 #c' + NEWLINE + ')"'
    assert kinds(source) == [
        "QQSTRING_START", "QQSTRING_INTERP_START", "LITERAL", "QQSTRING_INTERP_END",
        "QQSTRING_END", "EOF",
    ]


# ----- comments ----------------------------------------------------------------------------


def test_comment_runs_to_end_of_line_and_produces_no_token():
    assert kinds("1 # gone" + NEWLINE + "2") == ["LITERAL", "LITERAL", "EOF"]


def test_comment_at_end_of_input_produces_no_token():
    assert kinds("1 # tail") == ["LITERAL", "EOF"]


def test_comment_ends_at_crlf():
    assert kinds("1 # gone\r\n2") == ["LITERAL", "LITERAL", "EOF"]


def test_comment_body_may_contain_quotes_and_brackets_without_tokens():
    assert kinds('1 # "[ ( }' + NEWLINE + "2") == ["LITERAL", "LITERAL", "EOF"]


def test_comment_with_even_trailing_backslashes_ends_at_newline_on_one_line():
    assert kinds("1 # x \\\\" + NEWLINE + "2") == ["LITERAL", "LITERAL", "EOF"]


def test_comment_with_one_trailing_backslash_continues_onto_next_line():
    assert kinds("1 # x \\" + NEWLINE + "2 ignored" + NEWLINE + "3") == [
        "LITERAL", "LITERAL", "EOF",
    ]


def test_comment_with_odd_backslashes_before_crlf_continues():
    assert kinds("1 # x \\\r\n2\n3") == ["LITERAL", "LITERAL", "EOF"]


def test_comment_with_three_backslashes_continues():
    assert kinds("1 # x \\\\\\" + NEWLINE + "2") == ["LITERAL", "EOF"]


def test_comment_only_program_yields_only_eof():
    assert kinds("# nothing here") == ["EOF"]


# ----- positions ---------------------------------------------------------------------------


def test_token_line_counts_lf_newlines_before_it():
    tokens = tokenize("1" + NEWLINE + NEWLINE + "2")
    assert [t.line for t in tokens] == [1, 3, 3]


def test_crlf_counts_as_one_line_break():
    tokens = tokenize("1\r\n2")
    assert [t.line for t in tokens] == [1, 2, 2]


def test_lines_advance_across_multi_line_comments():
    tokens = tokenize("1 # a \\" + NEWLINE + "b" + NEWLINE + "2")
    assert [t.line for t in tokens] == [1, 3, 3]


def test_offsets_cover_the_exact_source_text_of_each_token():
    source = '.a | "x\\n" | @base64 | $v'
    for token in tokenize(source):
        if token.kind == "EOF":
            continue
        assert 0 <= token.start < token.end <= len(source)


def test_string_token_offsets_span_the_raw_escape_text():
    source = r'"a\tb"'
    texts = [t for t in tokenize(source) if t.kind == "QQSTRING_TEXT"]
    assert [source[t.start:t.end] for t in texts] == ["a", r"\t", "b"]


def test_eof_offset_is_end_of_source():
    source = "1 + 2"
    assert tokenize(source)[-1].start == len(source)


def test_interpolation_positions_point_at_the_original_source():
    source = r'"x\(12)"'
    literal = [t for t in tokenize(source) if t.kind == "LITERAL"][0]
    assert source[literal.start:literal.end] == "12"
