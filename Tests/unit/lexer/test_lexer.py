"""Lexer: every token family, positions, boundaries and lexical errors."""

import pytest

from B_Sharp import tokens as T
from utilities.harness import lex, token_kinds

feature = pytest.mark.feature


# ------------------------------------------------------------ numbers


@feature("LEX.int")
@pytest.mark.parametrize(
    "src, value",
    [("0", 0), ("7", 7), ("42", 42), ("007", 7), ("9223372036854775807", 9223372036854775807),
     ("99999999999999999999", 99999999999999999999)],
)
def test_integer_literal(src, value):
    tokens, err = lex(src)
    assert err is None
    assert tokens[0].type == T.TOKEN_INT and tokens[0].value == value
    assert tokens[0].literal_type == "Long"
    assert tokens[1].type == T.TOKEN_EOF


@feature("LEX.float")
@pytest.mark.parametrize(
    "src, value",
    [("1.5", 1.5), ("0.25", 0.25), ("3.0", 3.0), ("1e5", 1e5), ("2.5E-3", 2.5e-3),
     ("7e+10", 7e10), ("1e999", float("inf"))],
)
def test_float_literal(src, value):
    tokens, err = lex(src)
    assert err is None
    assert tokens[0].type == T.TOKEN_FLOAT and tokens[0].value == value
    assert tokens[0].literal_type == "Double"


@feature("LEX.float")
@pytest.mark.parametrize(
    "src, expected",
    [
        # a dot not followed by a digit ends the number
        ("1.", [(T.TOKEN_INT, 1), (T.TOKEN_DOT, None)]),
        ("1..2", [(T.TOKEN_INT, 1), (T.TOKEN_DOTDOT, None), (T.TOKEN_INT, 2)]),
        # an exponent marker without digits is not part of the number
        ("1e", [(T.TOKEN_INT, 1), (T.TOKEN_IDENTIFIER, "e")]),
        ("x.y", [(T.TOKEN_IDENTIFIER, "x"), (T.TOKEN_DOT, None), (T.TOKEN_IDENTIFIER, "y")]),
    ],
)
def test_number_boundaries(src, expected):
    assert token_kinds(src) == expected


@feature("LEX.float", "LEX.errors")
def test_two_decimal_points_is_lex002():
    tokens, err = lex("1.2.3")
    assert tokens == [] and err.error_code == "LEX002"


@feature("LEX.suffix")
@pytest.mark.parametrize(
    "src, kind, literal_type",
    [
        ("5b", T.TOKEN_INT, "Short"), ("5B", T.TOKEN_INT, "Short"),
        ("5s", T.TOKEN_INT, "Single"), ("5S", T.TOKEN_INT, "Single"),
        ("5i", T.TOKEN_INT, "Integer"), ("5I", T.TOKEN_INT, "Integer"),
        ("5L", T.TOKEN_INT, "Long"), ("5l", T.TOKEN_INT, "Long"),
        ("5f", T.TOKEN_INT, "Float"), ("5d", T.TOKEN_INT, "Double"),
        ("1.5f", T.TOKEN_FLOAT, "Float"), ("1.5F", T.TOKEN_FLOAT, "Float"),
        ("1.5D", T.TOKEN_FLOAT, "Double"), ("1e5f", T.TOKEN_FLOAT, "Float"),
    ],
)
def test_numeric_suffix(src, kind, literal_type):
    tokens, err = lex(src)
    assert err is None
    assert tokens[0].type == kind and tokens[0].literal_type == literal_type
    assert tokens[1].type == T.TOKEN_EOF  # the suffix is consumed


@feature("LEX.suffix", "LEX.errors")
@pytest.mark.parametrize("src", ["1.5b", "1.5s", "1.5i", "1.5L", "1e5i"])
def test_integer_suffix_on_float_is_syn083(src):
    _, err = lex(src)
    assert err.error_code == "SYN083"


@feature("LEX.suffix")
@pytest.mark.parametrize(
    "src, expected",
    [
        # a suffix letter glued to a longer word is not a suffix
        ("5if", [(T.TOKEN_INT, 5), (T.TOKEN_KEYWORD, "if")]),
        ("5for", [(T.TOKEN_INT, 5), (T.TOKEN_KEYWORD, "for")]),
        ("5x", [(T.TOKEN_INT, 5), (T.TOKEN_IDENTIFIER, "x")]),
        ("0x1F", [(T.TOKEN_INT, 0), (T.TOKEN_IDENTIFIER, "x1F")]),
    ],
)
def test_suffix_boundaries(src, expected):
    assert token_kinds(src) == expected


# ------------------------------------------------------------ strings / chars


@feature("LEX.string")
@pytest.mark.parametrize(
    "src, value",
    [
        ('""', ""),
        ('"hello"', "hello"),
        ('"a b  c"', "a b  c"),
        (r'"a\nb"', "a\nb"),
        (r'"tab\there"', "tab\there"),
        (r'"cr\r"', "cr\r"),
        (r'"back\\slash"', "back\\slash"),
        (r'"q\"q"', 'q"q'),
        (r'"q\'q"', "q'q"),
        ('"it\'s"', "it's"),
        ('"x // not a comment"', "x // not a comment"),
        ('"émoji ✓"', "émoji ✓"),
    ],
)
def test_string_literal(src, value):
    tokens, err = lex(src)
    assert err is None
    assert tokens[0].type == T.TOKEN_STRING and tokens[0].value == value


@feature("LEX.string")
def test_string_may_span_lines():
    tokens, err = lex('"a\nb"')
    assert err is None and tokens[0].value == "a\nb"


@feature("LEX.string", "LEX.errors")
@pytest.mark.parametrize(
    "src, code",
    [('"abc', "SYN003"), ('"', "SYN003"), ('"\\', "SYN003"), (r'"bad\q"', "SYN002"),
     (r'"\x41"', "SYN002"), (r'"\0"', "SYN002")],
)
def test_string_errors(src, code):
    tokens, err = lex(src)
    assert tokens == [] and err.error_code == code


@feature("LEX.char")
@pytest.mark.parametrize(
    "src, value",
    [("'a'", "a"), ("'Z'", "Z"), ("' '", " "), (r"'\n'", "\n"), (r"'\''", "'"),
     (r"'\\'", "\\"), ("'\"'", '"'), ("'é'", "é")],
)
def test_char_literal(src, value):
    tokens, err = lex(src)
    assert err is None
    assert tokens[0].type == T.TOKEN_CHAR and tokens[0].value == value


@feature("LEX.char", "LEX.errors")
@pytest.mark.parametrize(
    "src, code",
    [("''", "SYN082"), ("'ab'", "SYN082"), ("'", "SYN003"), ("'a", "SYN003"),
     (r"'\q'", "SYN002")],
)
def test_char_errors(src, code):
    _, err = lex(src)
    assert err.error_code == code


# ------------------------------------------------------------ identifiers


@feature("LEX.ident")
@pytest.mark.parametrize("word", T.KEYWORDS)
def test_every_keyword_lexes_as_keyword(word):
    assert token_kinds(word) == [(T.TOKEN_KEYWORD, word)]


@feature("LEX.ident")
@pytest.mark.parametrize("word", T.TYPE_KEYWORDS)
def test_type_keywords_are_keywords(word):
    assert token_kinds(word) == [(T.TOKEN_KEYWORD, word)]


@feature("LEX.ident")
@pytest.mark.parametrize(
    "word",
    ["x", "_", "_x1", "camelCase", "snake_case", "A1b2", "iff", "Var", "cast",
     "__writeln", "Array", "Struct", "module", "main"],
)
def test_identifiers(word):
    assert token_kinds(word) == [(T.TOKEN_IDENTIFIER, word)]


@feature("LEX.ident")
def test_keywords_are_case_sensitive():
    assert token_kinds("VAR If TRUE") == [
        (T.TOKEN_IDENTIFIER, "VAR"), (T.TOKEN_IDENTIFIER, "If"), (T.TOKEN_IDENTIFIER, "TRUE")]


@feature("LEX.ident", "LEX.macros")
@pytest.mark.parametrize("name", T.SPECIAL_MACRO_KEYWORDS)
def test_os_macro_names_are_predefined_tokens(name):
    assert token_kinds(name) == [(T.TOKEN_PREDEFINED, name)]


# ------------------------------------------------------------ operators


OPERATORS = [
    ("+", T.TOKEN_PLUS), ("-", T.TOKEN_MINUS), ("*", T.TOKEN_MUL), ("/", T.TOKEN_DIV),
    ("%", T.TOKEN_IDIV), ("~", T.TOKEN_MODULO), ("^", T.TOKEN_POWER),
    ("++", T.TOKEN_INC), ("--", T.TOKEN_DEC), ("->", T.TOKEN_ARROW),
    ("=", T.TOKEN_EQUAL), ("==", T.TOKEN_EE), ("!=", T.TOKEN_NOT_E),
    ("<", T.TOKEN_LT), (">", T.TOKEN_GT), ("<=", T.TOKEN_LTE), (">=", T.TOKEN_GTE),
    (":", T.TOKEN_COLON), ("::", T.TOKEN_DCOLON), (",", T.TOKEN_COMMA),
    ("(", T.TOKEN_LPAREN), (")", T.TOKEN_RPAREN), ("[", T.TOKEN_LBRACKET),
    ("]", T.TOKEN_RBRACKET), ("{", T.TOKEN_LCURLY), ("}", T.TOKEN_RCURLY),
    (".", T.TOKEN_DOT), ("..", T.TOKEN_DOTDOT), (";", T.TOKEN_SEMICOLON),
    ("\n", T.TOKEN_NEWLINE),
]


@feature("LEX.operators")
@pytest.mark.parametrize("src, kind", OPERATORS, ids=[o[1] for o in OPERATORS])
def test_operator_token(src, kind):
    assert [k for k, _ in token_kinds(src)] == [kind]


@feature("LEX.operators")
@pytest.mark.parametrize(
    "src, kinds",
    [
        ("a+++b", [T.TOKEN_IDENTIFIER, T.TOKEN_INC, T.TOKEN_PLUS, T.TOKEN_IDENTIFIER]),
        ("a---b", [T.TOKEN_IDENTIFIER, T.TOKEN_DEC, T.TOKEN_MINUS, T.TOKEN_IDENTIFIER]),
        ("a->b", [T.TOKEN_IDENTIFIER, T.TOKEN_ARROW, T.TOKEN_IDENTIFIER]),
        ("a- >b", [T.TOKEN_IDENTIFIER, T.TOKEN_MINUS, T.TOKEN_GT, T.TOKEN_IDENTIFIER]),
        ("a===b", [T.TOKEN_IDENTIFIER, T.TOKEN_EE, T.TOKEN_EQUAL, T.TOKEN_IDENTIFIER]),
        ("a<==b", [T.TOKEN_IDENTIFIER, T.TOKEN_LTE, T.TOKEN_EQUAL, T.TOKEN_IDENTIFIER]),
        ("A:::b", [T.TOKEN_IDENTIFIER, T.TOKEN_DCOLON, T.TOKEN_COLON, T.TOKEN_IDENTIFIER]),
        ("1-1", [T.TOKEN_INT, T.TOKEN_MINUS, T.TOKEN_INT]),
        ("-1", [T.TOKEN_MINUS, T.TOKEN_INT]),
        ("x[1..2]", [T.TOKEN_IDENTIFIER, T.TOKEN_LBRACKET, T.TOKEN_INT, T.TOKEN_DOTDOT,
                     T.TOKEN_INT, T.TOKEN_RBRACKET]),
    ],
)
def test_maximal_munch_boundaries(src, kinds):
    assert [k for k, _ in token_kinds(src)] == kinds


@feature("LEX.operators", "LEX.errors")
@pytest.mark.parametrize("src", ["**", "2 ** 3"])
def test_double_star_is_syn005(src):
    _, err = lex(src)
    assert err.error_code == "SYN005"


# ------------------------------------------------------------ comments / layout


@feature("LEX.comments")
@pytest.mark.parametrize(
    "src, expected",
    [
        ("1 // two", [(T.TOKEN_INT, 1)]),
        ("// only a comment", []),
        ("1 /* inner */ 2", [(T.TOKEN_INT, 1), (T.TOKEN_INT, 2)]),
        ("/* a\nb\nc */ 3", [(T.TOKEN_INT, 3)]),
        ("/* ** // */ 4", [(T.TOKEN_INT, 4)]),
        ("1 // c\n2", [(T.TOKEN_INT, 1), (T.TOKEN_NEWLINE, None), (T.TOKEN_INT, 2)]),
        ("1/2", [(T.TOKEN_INT, 1), (T.TOKEN_DIV, None), (T.TOKEN_INT, 2)]),
    ],
)
def test_comments(src, expected):
    assert token_kinds(src) == expected


@feature("LEX.comments", "LEX.errors")
@pytest.mark.parametrize("src", ["/* never closed", "1 /* x *", "/*/"])
def test_unterminated_block_comment(src):
    tokens, err = lex(src)
    assert tokens == [] and err.error_code == "SYN004"


@feature("LEX.comments")
def test_block_comments_do_not_nest():
    # the first */ closes the comment; the remaining */ is lexed as code
    assert [k for k, _ in token_kinds("/* /* */ 1")] == [T.TOKEN_INT]
    assert [k for k, _ in token_kinds("/* /* */ */")] == [T.TOKEN_MUL, T.TOKEN_DIV]


@feature("LEX.layout")
@pytest.mark.parametrize(
    "src, expected",
    [
        ("1;2", [(T.TOKEN_INT, 1), (T.TOKEN_SEMICOLON, None), (T.TOKEN_INT, 2)]),
        ("1\n2", [(T.TOKEN_INT, 1), (T.TOKEN_NEWLINE, None), (T.TOKEN_INT, 2)]),
        ("1\r\n2", [(T.TOKEN_INT, 1), (T.TOKEN_NEWLINE, None), (T.TOKEN_INT, 2)]),
        ("\t1 \x0b\x0c 2", [(T.TOKEN_INT, 1), (T.TOKEN_INT, 2)]),
        ("", []),
        ("   \t ", []),
        ("\n\n", [(T.TOKEN_NEWLINE, None), (T.TOKEN_NEWLINE, None)]),
    ],
)
def test_layout(src, expected):
    assert token_kinds(src) == expected


@feature("LEX.layout")
def test_eof_token_always_last():
    for src in ["", "1", "x = 2\n", "// c"]:
        tokens, err = lex(src)
        assert err is None and tokens[-1].type == T.TOKEN_EOF
        assert sum(t.type == T.TOKEN_EOF for t in tokens) == 1


# ------------------------------------------------------------ positions


@feature("LEX.positions")
def test_token_positions_are_zero_based_line_and_column():
    tokens, _ = lex("var x = 10\n  y")
    var, x, eq, ten, nl, y, eof = tokens
    assert (var.pos_start.line, var.pos_start.col) == (0, 0)
    assert (var.pos_end.line, var.pos_end.col) == (0, 3)
    assert (x.pos_start.col, eq.pos_start.col, ten.pos_start.col) == (4, 6, 8)
    assert ten.pos_end.col == 10
    assert (y.pos_start.line, y.pos_start.col) == (1, 2)
    assert eof.pos_start.line == 1


@feature("LEX.positions")
def test_positions_after_multiline_constructs():
    tokens, _ = lex('"a\nb" /* x\ny */ z')
    z = [t for t in tokens if t.type == T.TOKEN_IDENTIFIER][0]
    assert z.pos_start.line == 2


@feature("LEX.positions")
def test_position_carries_file_name_and_text():
    tokens, _ = lex("abc", file_name="where.bsharp")
    assert tokens[0].pos_start.file_name == "where.bsharp"
    assert tokens[0].pos_start.file_text == "abc"


# ------------------------------------------------------------ errors


@feature("LEX.errors")
@pytest.mark.parametrize("char", ["@", "$", "`", "\\", "?", "&", "|", "#", "\x00", "é", "π"])
def test_illegal_characters(char):
    tokens, err = lex(f"x {char} y")
    assert tokens == [] and err.error_code == "LEX001"
    assert char in err.details
    assert err.pos_start.col == 2


@feature("LEX.errors")
def test_lexing_stops_at_first_error():
    _, err = lex("@ $")
    assert err.error_code == "LEX001" and "@" in err.details


# ------------------------------------------------------------ macros


@feature("LEX.macros")
def test_pragma_macro_token():
    assert token_kinds("!pragma enforce") == [(T.TOKEN_MACRO, "pragma"),
                                             (T.TOKEN_IDENTIFIER, "enforce")]


@feature("LEX.macros")
@pytest.mark.parametrize("name", ["pragma", "panic", "allow", "remember"])
def test_caller_macro_names_lex(name):
    assert token_kinds(f"!{name}") == [(T.TOKEN_MACRO, name)]


@feature("LEX.macros", "LEX.errors")
@pytest.mark.parametrize("src, code", [("!", "SYN068"), ("! x", "SYN068"), ("!x", "SYN074")])
def test_bad_caller_macro(src, code):
    _, err = lex(src)
    assert err.error_code == code


@feature("LEX.macros")
@pytest.mark.parametrize("name", ["ifver", "endif", "ifdef", "ifndef", "else", "define"])
def test_preprocessor_tokens(name):
    assert token_kinds(f"[#{name}]") == [(T.TOKEN_PREPROC, name)]


@feature("LEX.macros")
def test_preprocessor_closing_bracket_is_optional():
    assert token_kinds("[#ifver __GNU_LINUX") == [
        (T.TOKEN_PREPROC, "ifver"), (T.TOKEN_PREDEFINED, "__GNU_LINUX")]


@feature("LEX.macros", "LEX.errors")
@pytest.mark.parametrize("src, code", [("[#", "SYN096"), ("[#]", "SYN096"), ("[#bogus]", "SYN097")])
def test_bad_preprocessor_directive(src, code):
    _, err = lex(src)
    assert err.error_code == code


@feature("LEX.macros")
def test_bracket_without_hash_is_list_bracket():
    _, err = lex("[ #")  # '#' only means a directive directly after '['
    assert err.error_code == "LEX001"
    assert [k for k, _ in token_kinds("[1]")] == [T.TOKEN_LBRACKET, T.TOKEN_INT, T.TOKEN_RBRACKET]


# ------------------------------------------------------------ ellipsis


@feature("LEX.ellipsis")
def test_ellipsis_produces_ellipsis_token():
    assert [k for k, _ in token_kinds("...")] == [T.TOKEN_ELLIPSIS]


@feature("LEX.ellipsis")
@pytest.mark.parametrize(
    "src, kinds",
    [
        ("xs...", [T.TOKEN_IDENTIFIER, T.TOKEN_ELLIPSIS]),
        ("..", [T.TOKEN_DOTDOT]),
        (".", [T.TOKEN_DOT]),
        ("....", [T.TOKEN_ELLIPSIS, T.TOKEN_DOT]),
        ("1..3", [T.TOKEN_INT, T.TOKEN_DOTDOT, T.TOKEN_INT]),
    ],
)
def test_dot_runs_tokenize_longest_first(src, kinds):
    assert [k for k, _ in token_kinds(src)] == kinds
