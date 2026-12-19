<!-- Snapshot generated 2026-12-19 by `python Tests/run.py coverage --slow` / `python Tests/run.py bench`. Regenerate; do not edit by hand. Live copies: Tests/reports/. -->

# Feature-to-test traceability matrix

## LEX.int — Integer literals (default Long)

Implementation: `lexer.py:numberize` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r4_5_oversized_literal`
- `unit/lexer/test_lexer.py::test_integer_literal[0-0]`
- `unit/lexer/test_lexer.py::test_integer_literal[007-7]`
- `unit/lexer/test_lexer.py::test_integer_literal[42-42]`
- `unit/lexer/test_lexer.py::test_integer_literal[7-7]`
- `unit/lexer/test_lexer.py::test_integer_literal[9223372036854775807-9223372036854775807]`
- `unit/lexer/test_lexer.py::test_integer_literal[99999999999999999999-99999999999999999999]`

## LEX.float — Float literals incl. scientific notation

Implementation: `lexer.py:numberize` · status: implemented · classification: **fully tested**

- `unit/lexer/test_lexer.py::test_float_literal[0.25-0.25]`
- `unit/lexer/test_lexer.py::test_float_literal[1.5-1.5]`
- `unit/lexer/test_lexer.py::test_float_literal[1e5-100000.0]`
- `unit/lexer/test_lexer.py::test_float_literal[1e999-inf]`
- `unit/lexer/test_lexer.py::test_float_literal[2.5E-3-0.0025]`
- `unit/lexer/test_lexer.py::test_float_literal[3.0-3.0]`
- `unit/lexer/test_lexer.py::test_float_literal[7e+10-70000000000.0]`
- `unit/lexer/test_lexer.py::test_number_boundaries[1.-expected0]`
- `unit/lexer/test_lexer.py::test_number_boundaries[1..2-expected1]`
- `unit/lexer/test_lexer.py::test_number_boundaries[1e-expected2]`
- `unit/lexer/test_lexer.py::test_number_boundaries[x.y-expected3]`
- `unit/lexer/test_lexer.py::test_two_decimal_points_is_lex002`

## LEX.suffix — Numeric type suffixes b s i L f d

Implementation: `lexer.py:numberize, typesys.SUFFIX_TO_TYPE` · status: implemented · classification: **fully tested**

- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1.5L]`
- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1.5b]`
- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1.5i]`
- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1.5s]`
- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1e5i]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[1.5D-FLOAT-Double]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[1.5F-FLOAT-Float]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[1.5f-FLOAT-Float]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[1e5f-FLOAT-Float]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5B-INT-Short]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5I-INT-Integer]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5L-INT-Long]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5S-INT-Single]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5b-INT-Short]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5d-INT-Double]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5f-INT-Float]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5i-INT-Integer]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5l-INT-Long]`
- `unit/lexer/test_lexer.py::test_numeric_suffix[5s-INT-Single]`
- `unit/lexer/test_lexer.py::test_suffix_boundaries[0x1F-expected3]`
- `unit/lexer/test_lexer.py::test_suffix_boundaries[5for-expected1]`
- `unit/lexer/test_lexer.py::test_suffix_boundaries[5if-expected0]`
- `unit/lexer/test_lexer.py::test_suffix_boundaries[5x-expected2]`
- `unit/types/test_annotations_runtime.py::test_literal_types["a"-String]`
- `unit/types/test_annotations_runtime.py::test_literal_types['a'-Char]`
- `unit/types/test_annotations_runtime.py::test_literal_types[(1, 2)-Tuple]`
- `unit/types/test_annotations_runtime.py::test_literal_types[1.5-Double]`
- `unit/types/test_annotations_runtime.py::test_literal_types[1.5f-Float]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5-Long]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5L-Long]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5b-Short]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5d-Double]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5f-Float]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5i-Integer]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5s-Single]`
- `unit/types/test_annotations_runtime.py::test_literal_types[[1]-List]`
- `unit/types/test_annotations_runtime.py::test_literal_types[inf-Inf]`
- `unit/types/test_annotations_runtime.py::test_literal_types[nan-NaN]`
- `unit/types/test_annotations_runtime.py::test_literal_types[none-Empty]`
- `unit/types/test_annotations_runtime.py::test_literal_types[true-Bool]`

## LEX.string — Double-quoted strings and escapes

Implementation: `lexer.py:stringnize` · status: implemented · classification: **fully tested**

- `unit/lexer/test_lexer.py::test_string_errors["-SYN003]`
- `unit/lexer/test_lexer.py::test_string_errors["\\-SYN003]`
- `unit/lexer/test_lexer.py::test_string_errors["\\0"-SYN002]`
- `unit/lexer/test_lexer.py::test_string_errors["\\x41"-SYN002]`
- `unit/lexer/test_lexer.py::test_string_errors["abc-SYN003]`
- `unit/lexer/test_lexer.py::test_string_errors["bad\\q"-SYN002]`
- `unit/lexer/test_lexer.py::test_string_literal[""-]`
- `unit/lexer/test_lexer.py::test_string_literal["\xe9moji \u2713"-\xe9moji \u2713]`
- `unit/lexer/test_lexer.py::test_string_literal["a b  c"-a b  c]`
- `unit/lexer/test_lexer.py::test_string_literal["a\\nb"-a\nb]`
- `unit/lexer/test_lexer.py::test_string_literal["back\\\\slash"-back\\slash]`
- `unit/lexer/test_lexer.py::test_string_literal["cr\\r"-cr\r]`
- `unit/lexer/test_lexer.py::test_string_literal["hello"-hello]`
- `unit/lexer/test_lexer.py::test_string_literal["it's"-it's]`
- `unit/lexer/test_lexer.py::test_string_literal["q\\"q"-q"q]`
- `unit/lexer/test_lexer.py::test_string_literal["q\\'q"-q'q]`
- `unit/lexer/test_lexer.py::test_string_literal["tab\\there"-tab\there]`
- `unit/lexer/test_lexer.py::test_string_literal["x // not a comment"-x // not a comment]`
- `unit/lexer/test_lexer.py::test_string_may_span_lines`

## LEX.char — Single-quoted character literals

Implementation: `lexer.py:charnize` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[strings]`
- `unit/lexer/test_lexer.py::test_char_errors[''-SYN082]`
- `unit/lexer/test_lexer.py::test_char_errors['-SYN003]`
- `unit/lexer/test_lexer.py::test_char_errors['\\q'-SYN002]`
- `unit/lexer/test_lexer.py::test_char_errors['a-SYN003]`
- `unit/lexer/test_lexer.py::test_char_errors['ab'-SYN082]`
- `unit/lexer/test_lexer.py::test_char_literal[' '- ]`
- `unit/lexer/test_lexer.py::test_char_literal['"'-"]`
- `unit/lexer/test_lexer.py::test_char_literal['Z'-Z]`
- `unit/lexer/test_lexer.py::test_char_literal['\\''-']`
- `unit/lexer/test_lexer.py::test_char_literal['\\\\'-\\]`
- `unit/lexer/test_lexer.py::test_char_literal['\\n'-\n]`
- `unit/lexer/test_lexer.py::test_char_literal['\xe9'-\xe9]`
- `unit/lexer/test_lexer.py::test_char_literal['a'-a]`

## LEX.ident — Identifiers, keywords, type keywords

Implementation: `lexer.py:identifiers, tokens.py` · status: implemented · classification: **fully tested**

- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Bool]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Char]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Double]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Empty]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Float]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Function]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Inf]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Integer]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[List]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Long]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[NaN]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Short]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Single]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[String]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[Tuple]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[and]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[break]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[catch]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[const]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[container]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[continue]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[do]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[elif]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[else]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[false]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[fn]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[for]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[function]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[if]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[inf]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[is]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[nan]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[none]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[not]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[or]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[pass]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[pragma]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[return]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[self]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[struct]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[then]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[true]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[try]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[using]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[var]`
- `unit/lexer/test_lexer.py::test_every_keyword_lexes_as_keyword[while]`
- `unit/lexer/test_lexer.py::test_identifiers[A1b2]`
- `unit/lexer/test_lexer.py::test_identifiers[Array]`
- `unit/lexer/test_lexer.py::test_identifiers[Struct]`
- `unit/lexer/test_lexer.py::test_identifiers[Var]`
- `unit/lexer/test_lexer.py::test_identifiers[_]`
- `unit/lexer/test_lexer.py::test_identifiers[__writeln]`
- `unit/lexer/test_lexer.py::test_identifiers[_x1]`
- `unit/lexer/test_lexer.py::test_identifiers[camelCase]`
- `unit/lexer/test_lexer.py::test_identifiers[cast]`
- `unit/lexer/test_lexer.py::test_identifiers[iff]`
- `unit/lexer/test_lexer.py::test_identifiers[main]`
- `unit/lexer/test_lexer.py::test_identifiers[module]`
- `unit/lexer/test_lexer.py::test_identifiers[snake_case]`
- `unit/lexer/test_lexer.py::test_identifiers[x]`
- `unit/lexer/test_lexer.py::test_keywords_are_case_sensitive`
- `unit/lexer/test_lexer.py::test_os_macro_names_are_predefined_tokens[__DARWIN]`
- `unit/lexer/test_lexer.py::test_os_macro_names_are_predefined_tokens[__GNU_LINUX]`
- `unit/lexer/test_lexer.py::test_os_macro_names_are_predefined_tokens[__NT_KERNEL]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Bool]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Char]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Double]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Empty]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Float]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Function]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Inf]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Integer]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[List]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Long]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[NaN]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Short]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Single]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[String]`
- `unit/lexer/test_lexer.py::test_type_keywords_are_keywords[Tuple]`

## LEX.operators — Operators and punctuation

Implementation: `lexer.py:tokenize` · status: implemented · classification: **fully tested**

- `unit/lexer/test_lexer.py::test_double_star_is_syn005[**]`
- `unit/lexer/test_lexer.py::test_double_star_is_syn005[2 ** 3]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[-1-kinds8]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[1-1-kinds7]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[A:::b-kinds6]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[a+++b-kinds0]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[a- >b-kinds3]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[a---b-kinds1]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[a->b-kinds2]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[a<==b-kinds5]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[a===b-kinds4]`
- `unit/lexer/test_lexer.py::test_maximal_munch_boundaries[x[1..2]-kinds9]`
- `unit/lexer/test_lexer.py::test_operator_token[ARROW]`
- `unit/lexer/test_lexer.py::test_operator_token[COLON]`
- `unit/lexer/test_lexer.py::test_operator_token[COMMA]`
- `unit/lexer/test_lexer.py::test_operator_token[DCOLON]`
- `unit/lexer/test_lexer.py::test_operator_token[DEC]`
- `unit/lexer/test_lexer.py::test_operator_token[DIV]`
- `unit/lexer/test_lexer.py::test_operator_token[EQUAL_EQUAL]`
- `unit/lexer/test_lexer.py::test_operator_token[EQ]`
- `unit/lexer/test_lexer.py::test_operator_token[GREATER_THAN]`
- `unit/lexer/test_lexer.py::test_operator_token[GREATER_THAN_EQUAL]`
- `unit/lexer/test_lexer.py::test_operator_token[IDIV]`
- `unit/lexer/test_lexer.py::test_operator_token[INC]`
- `unit/lexer/test_lexer.py::test_operator_token[LBRACKET]`
- `unit/lexer/test_lexer.py::test_operator_token[LCURLY]`
- `unit/lexer/test_lexer.py::test_operator_token[LESS_THAN]`
- `unit/lexer/test_lexer.py::test_operator_token[LESS_THAN_EQUAL]`
- `unit/lexer/test_lexer.py::test_operator_token[LPAREN]`
- `unit/lexer/test_lexer.py::test_operator_token[MINUS]`
- `unit/lexer/test_lexer.py::test_operator_token[MODULO]`
- `unit/lexer/test_lexer.py::test_operator_token[MUL]`
- `unit/lexer/test_lexer.py::test_operator_token[NEWLINE]`
- `unit/lexer/test_lexer.py::test_operator_token[NOT_EQUAL]`
- `unit/lexer/test_lexer.py::test_operator_token[PLUS]`
- `unit/lexer/test_lexer.py::test_operator_token[POWER]`
- `unit/lexer/test_lexer.py::test_operator_token[RBRACKET]`
- `unit/lexer/test_lexer.py::test_operator_token[RCURLY]`
- `unit/lexer/test_lexer.py::test_operator_token[RPAREN]`
- `unit/lexer/test_lexer.py::test_operator_token[SEMICOLON]`
- `unit/lexer/test_lexer.py::test_operator_token[TOKEN_DOTDOT]`
- `unit/lexer/test_lexer.py::test_operator_token[TOKEN_DOT]`

## LEX.comments — Line and block comments

Implementation: `lexer.py:commentize` · status: implemented · classification: **fully tested**

- `unit/lexer/test_lexer.py::test_block_comments_do_not_nest`
- `unit/lexer/test_lexer.py::test_comments[/* ** // */ 4-expected4]`
- `unit/lexer/test_lexer.py::test_comments[/* a\nb\nc */ 3-expected3]`
- `unit/lexer/test_lexer.py::test_comments[// only a comment-expected1]`
- `unit/lexer/test_lexer.py::test_comments[1 /* inner */ 2-expected2]`
- `unit/lexer/test_lexer.py::test_comments[1 // c\n2-expected5]`
- `unit/lexer/test_lexer.py::test_comments[1 // two-expected0]`
- `unit/lexer/test_lexer.py::test_comments[1/2-expected6]`
- `unit/lexer/test_lexer.py::test_unterminated_block_comment[/* never closed]`
- `unit/lexer/test_lexer.py::test_unterminated_block_comment[/*/]`
- `unit/lexer/test_lexer.py::test_unterminated_block_comment[1 /* x *]`

## LEX.layout — Whitespace, newlines, semicolons, CR

Implementation: `lexer.py:tokenize` · status: implemented · classification: **fully tested**

- `unit/lexer/test_lexer.py::test_eof_token_always_last`
- `unit/lexer/test_lexer.py::test_layout[   \t -expected5]`
- `unit/lexer/test_lexer.py::test_layout[-expected4]`
- `unit/lexer/test_lexer.py::test_layout[1;2-expected0]`
- `unit/lexer/test_lexer.py::test_layout[1\n2-expected1]`
- `unit/lexer/test_lexer.py::test_layout[1\r\n2-expected2]`
- `unit/lexer/test_lexer.py::test_layout[\n\n-expected6]`
- `unit/lexer/test_lexer.py::test_layout[\t1 \x0b\x0c 2-expected3]`

## LEX.positions — Token source positions

Implementation: `position.py, lexer.py:Token` · status: implemented · classification: **fully tested**

- `unit/lexer/test_lexer.py::test_position_carries_file_name_and_text`
- `unit/lexer/test_lexer.py::test_positions_after_multiline_constructs`
- `unit/lexer/test_lexer.py::test_token_positions_are_zero_based_line_and_column`
- `unit/runtime/test_arrays_and_more.py::test_crlf_sources_count_lines_like_lf`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[\n\n   y-3-4]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[fn f() {\n  return 1 / 0\n}\nf()-2-10]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[for (var i = 0; i < 1; i++) {\n\tx\n}-2-2]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[if true {\n\n    undefined_x\n}-3-5]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[var s = "abc"\ns[9]-2-1]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[var t = 'ab'-1-9]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[var x = 1 / 0-1-9]`
- `unit/runtime/test_arrays_and_more.py::test_imported_module_errors_carry_the_module_position`

## LEX.errors — Lexical errors (illegal char, unterminated)

Implementation: `lexer.py, error_catalog LEX/SYN` · status: implemented · classification: **fully tested**

- `integration/test_pipeline.py::test_lexer_errors_win_over_parser_errors`
- `unit/lexer/test_lexer.py::test_bad_caller_macro[! x-SYN068]`
- `unit/lexer/test_lexer.py::test_bad_caller_macro[!-SYN068]`
- `unit/lexer/test_lexer.py::test_bad_caller_macro[!x-SYN074]`
- `unit/lexer/test_lexer.py::test_bad_preprocessor_directive[[#-SYN096]`
- `unit/lexer/test_lexer.py::test_bad_preprocessor_directive[[#]-SYN096]`
- `unit/lexer/test_lexer.py::test_bad_preprocessor_directive[[#bogus]-SYN097]`
- `unit/lexer/test_lexer.py::test_char_errors[''-SYN082]`
- `unit/lexer/test_lexer.py::test_char_errors['-SYN003]`
- `unit/lexer/test_lexer.py::test_char_errors['\\q'-SYN002]`
- `unit/lexer/test_lexer.py::test_char_errors['a-SYN003]`
- `unit/lexer/test_lexer.py::test_char_errors['ab'-SYN082]`
- `unit/lexer/test_lexer.py::test_double_star_is_syn005[**]`
- `unit/lexer/test_lexer.py::test_double_star_is_syn005[2 ** 3]`
- `unit/lexer/test_lexer.py::test_illegal_characters[#]`
- `unit/lexer/test_lexer.py::test_illegal_characters[$]`
- `unit/lexer/test_lexer.py::test_illegal_characters[&]`
- `unit/lexer/test_lexer.py::test_illegal_characters[?]`
- `unit/lexer/test_lexer.py::test_illegal_characters[@]`
- `unit/lexer/test_lexer.py::test_illegal_characters[\\]`
- `unit/lexer/test_lexer.py::test_illegal_characters[\u03c0]`
- `unit/lexer/test_lexer.py::test_illegal_characters[\x00]`
- `unit/lexer/test_lexer.py::test_illegal_characters[\xe9]`
- `unit/lexer/test_lexer.py::test_illegal_characters[`]`
- `unit/lexer/test_lexer.py::test_illegal_characters[|]`
- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1.5L]`
- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1.5b]`
- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1.5i]`
- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1.5s]`
- `unit/lexer/test_lexer.py::test_integer_suffix_on_float_is_syn083[1e5i]`
- `unit/lexer/test_lexer.py::test_lexing_stops_at_first_error`
- `unit/lexer/test_lexer.py::test_string_errors["-SYN003]`
- `unit/lexer/test_lexer.py::test_string_errors["\\-SYN003]`
- `unit/lexer/test_lexer.py::test_string_errors["\\0"-SYN002]`
- `unit/lexer/test_lexer.py::test_string_errors["\\x41"-SYN002]`
- `unit/lexer/test_lexer.py::test_string_errors["abc-SYN003]`
- `unit/lexer/test_lexer.py::test_string_errors["bad\\q"-SYN002]`
- `unit/lexer/test_lexer.py::test_two_decimal_points_is_lex002`
- `unit/lexer/test_lexer.py::test_unterminated_block_comment[/* never closed]`
- `unit/lexer/test_lexer.py::test_unterminated_block_comment[/*/]`
- `unit/lexer/test_lexer.py::test_unterminated_block_comment[1 /* x *]`
- `unit/runtime/test_pragmas_preprocessor.py::test_skipped_block_must_still_lex`

## LEX.macros — Caller macro and preprocessor tokens

Implementation: `lexer.py:check_pragma/check_predefined_macros` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r023_macro_errors_said_caller_macro_after_exclamation[!panic-SYN095]`
- `regression/test_fixed_defects.py::test_r023_macro_errors_said_caller_macro_after_exclamation[!pragma-SYN094]`
- `regression/test_fixed_defects.py::test_r023_macro_errors_said_caller_macro_after_exclamation[[#-SYN096]`
- `regression/test_fixed_defects.py::test_r023_macro_errors_said_caller_macro_after_exclamation[[#bogus]-SYN097]`
- `unit/lexer/test_lexer.py::test_bad_caller_macro[! x-SYN068]`
- `unit/lexer/test_lexer.py::test_bad_caller_macro[!-SYN068]`
- `unit/lexer/test_lexer.py::test_bad_caller_macro[!x-SYN074]`
- `unit/lexer/test_lexer.py::test_bad_preprocessor_directive[[#-SYN096]`
- `unit/lexer/test_lexer.py::test_bad_preprocessor_directive[[#]-SYN096]`
- `unit/lexer/test_lexer.py::test_bad_preprocessor_directive[[#bogus]-SYN097]`
- `unit/lexer/test_lexer.py::test_bracket_without_hash_is_list_bracket`
- `unit/lexer/test_lexer.py::test_caller_macro_names_lex[allow]`
- `unit/lexer/test_lexer.py::test_caller_macro_names_lex[panic]`
- `unit/lexer/test_lexer.py::test_caller_macro_names_lex[pragma]`
- `unit/lexer/test_lexer.py::test_caller_macro_names_lex[remember]`
- `unit/lexer/test_lexer.py::test_os_macro_names_are_predefined_tokens[__DARWIN]`
- `unit/lexer/test_lexer.py::test_os_macro_names_are_predefined_tokens[__GNU_LINUX]`
- `unit/lexer/test_lexer.py::test_os_macro_names_are_predefined_tokens[__NT_KERNEL]`
- `unit/lexer/test_lexer.py::test_pragma_macro_token`
- `unit/lexer/test_lexer.py::test_preprocessor_closing_bracket_is_optional`
- `unit/lexer/test_lexer.py::test_preprocessor_tokens[define]`
- `unit/lexer/test_lexer.py::test_preprocessor_tokens[endif]`
- `unit/lexer/test_lexer.py::test_preprocessor_tokens[ifdef]`
- `unit/lexer/test_lexer.py::test_preprocessor_tokens[ifver]`

## LEX.ellipsis — '...' ellipsis token

Implementation: `lexer.py:tokenize ('.' branch)` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r034_ellipsis_never_lexed[fn f(xs...) { return xs }\nf(1, 2)-[1, 2]]`
- `regression/test_fixed_defects.py::test_r034_ellipsis_never_lexed[var x = [1, 2, 3, 4]\nx[1..3]-[2, 3]]`
- `unit/lexer/test_lexer.py::test_dot_runs_tokenize_longest_first[.-kinds2]`
- `unit/lexer/test_lexer.py::test_dot_runs_tokenize_longest_first[..-kinds1]`
- `unit/lexer/test_lexer.py::test_dot_runs_tokenize_longest_first[....-kinds3]`
- `unit/lexer/test_lexer.py::test_dot_runs_tokenize_longest_first[1..3-kinds4]`
- `unit/lexer/test_lexer.py::test_dot_runs_tokenize_longest_first[xs...-kinds0]`
- `unit/lexer/test_lexer.py::test_ellipsis_produces_ellipsis_token`

## PAR.precedence — Operator precedence and associativity

Implementation: `parser.py:expression..power` · status: implemented · classification: **fully tested**

- `unit/parser/test_expressions_ast.py::test_chained_comparison_rejected[1 < 2 < 3]`
- `unit/parser/test_expressions_ast.py::test_chained_comparison_rejected[1 == 1 == 1]`
- `unit/parser/test_expressions_ast.py::test_chained_comparison_rejected[a != b <= c]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[(1 + 2) * 3-(* (+ 1 2) 3)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[+1-(+u 1)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[- - 1-(-u (-u 1))]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[-2 ^ 2-(-u (^ 2 2))]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[1 * 2 + 3-(+ (* 1 2) 3)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[1 + 2 * 3-(+ 1 (* 2 3))]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[1 + 2 < 4-(< (+ 1 2) 4)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[1 - 2 - 3-(- (- 1 2) 3)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[1 < 2 and 3 > 2-(and (< 1 2) (> 3 2))]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[1 == 1 is true-(is (== 1 1) true)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[2 * 3 ^ 2-(* 2 (^ 3 2))]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[2 ^ -1-(^ 2 (-u 1))]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[2 ^ 3 ^ 2-(^ 2 (^ 3 2))]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[7 % 2 ~ 3-(~ (% 7 2) 3)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[8 / 4 / 2-(/ (/ 8 4) 2)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[a and b and c-(and (and a b) c)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[a is b is c-(is (is a b) c)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[a or b or c-(or (or a b) c)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[not a == b-(== (notu a) b)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[not a and b-(and (notu a) b)]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[true or false and false-(or true (and false false))]`
- `unit/parser/test_expressions_ast.py::test_precedence_and_associativity[x + y * z - w / v-(- (+ x (* y z)) (/ w v))]`

## PAR.unary — Unary +, -, not

Implementation: `parser.py:_unary` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r031_unary_plus_accepted_non_numbers[+"a"]`
- `regression/test_fixed_defects.py::test_r031_unary_plus_accepted_non_numbers[+none]`
- `regression/test_fixed_defects.py::test_r031_unary_plus_accepted_non_numbers[+true]`
- `regression/test_fixed_defects.py::test_r031_unary_plus_still_accepts_numbers_and_lists[+2.5-2.5]`
- `regression/test_fixed_defects.py::test_r031_unary_plus_still_accepts_numbers_and_lists[+5-5]`
- `regression/test_fixed_defects.py::test_r031_unary_plus_still_accepts_numbers_and_lists[+[1, 2]-[1, 2]]`
- `regression/test_fixed_defects.py::test_r031_unary_plus_still_accepts_numbers_and_lists[+inf-inf]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_on_valid_elements_unchanged[-[1, [2, 3]]-[-1, [-2, -3]]]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_on_valid_elements_unchanged[-[inf, 2]-[-inf, -2]]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_on_valid_elements_unchanged[[1, 2] * ["a", "b"]-["a", "bb"]]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_on_valid_elements_unchanged[var a : Double[] = [1.5, 2.0]\n(-a).type-"Array"]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_minus_rejects_non_numbers[-"a"]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_minus_rejects_non_numbers[-__writeln]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_minus_rejects_non_numbers[-nan]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_minus_rejects_non_numbers[-none]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_minus_rejects_non_numbers[-true]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_operators[+5-5]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_operators[- - 5-5]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_operators[-(2 + 3)--5]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_operators[-1.5--1.5]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_operators[-5--5]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_operators[-inf--inf]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_operators[not true-false]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_operators[var x : Short = 5\n(-x).type-"Short"]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_plus_rejects_non_numbers[+"a"]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_plus_rejects_non_numbers[+__writeln]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_plus_rejects_non_numbers[+nan]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_plus_rejects_non_numbers[+none]`
- `unit/runtime/test_pragmas_preprocessor.py::test_unary_plus_rejects_non_numbers[+true]`

## PAR.literals — Literal atoms, lists, tuples, grouping

Implementation: `parser.py:_atom, make_list` · status: implemented · classification: **fully tested**

- `unit/parser/test_expressions_ast.py::test_atoms["s"-'s']`
- `unit/parser/test_expressions_ast.py::test_atoms['c'-'c']`
- `unit/parser/test_expressions_ast.py::test_atoms[((x))-x]`
- `unit/parser/test_expressions_ast.py::test_atoms[()-(tuple )]`
- `unit/parser/test_expressions_ast.py::test_atoms[(1)-1]`
- `unit/parser/test_expressions_ast.py::test_atoms[(1, (2, 3))-(tuple 1 (tuple 2 3))]`
- `unit/parser/test_expressions_ast.py::test_atoms[(1, 2)-(tuple 1 2)]`
- `unit/parser/test_expressions_ast.py::test_atoms[(1,)-(tuple 1)]`
- `unit/parser/test_expressions_ast.py::test_atoms[1.5-1.5]`
- `unit/parser/test_expressions_ast.py::test_atoms[42-42]`
- `unit/parser/test_expressions_ast.py::test_atoms[[1, 2, 3]-(list 1 2 3)]`
- `unit/parser/test_expressions_ast.py::test_atoms[[1, 2,]-(list 1 2)]`
- `unit/parser/test_expressions_ast.py::test_atoms[[[1], []]-(list (list 1) (list ))]`
- `unit/parser/test_expressions_ast.py::test_atoms[[]-(list )]`
- `unit/parser/test_expressions_ast.py::test_atoms[false-false]`
- `unit/parser/test_expressions_ast.py::test_atoms[none-none]`
- `unit/parser/test_expressions_ast.py::test_atoms[true-true]`
- `unit/parser/test_expressions_ast.py::test_if_is_an_expression[if x then 1 elif y then 2 else 3-(if (x 1) (y 2) (else 3))]`
- `unit/parser/test_expressions_ast.py::test_if_is_an_expression[if x then 1 else 2-(if (x 1) (else 2))]`
- `unit/parser/test_expressions_ast.py::test_if_is_an_expression[if x { 1 }-(if (x (block 1)))]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[(,)-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[(1-SYN006]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[* 1-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[1 +-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[1 2-SYN034]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[5++-SYN034]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[[,]-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[[1, 2-SYN023]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[[1,,2]-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[cast(1)-SYN084]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[cast(1, List)-SYN085]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[cast(1, Long, 2)-SYN084]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[cast(1, Nope)-SYN018]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[f(1, )-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[x[..]-SYN007]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[(1, 2]`

## PAR.decl — var/const declarations, multi-declare, chains

Implementation: `parser.py:var_decl` · status: implemented · classification: **fully tested**

- `unit/parser/test_statements.py::test_declaration_errors[const x-SYN020]`
- `unit/parser/test_statements.py::test_declaration_errors[var 1 = 2-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var Long = 1-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var a, b : Long = 1, 2-SYN019]`
- `unit/parser/test_statements.py::test_declaration_errors[var none = 1-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var self = 1-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var true = 1-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var x += 1-None]`
- `unit/parser/test_statements.py::test_declaration_errors[var x : = 1-None]`
- `unit/parser/test_statements.py::test_declaration_errors[var-SYN015]`
- `unit/parser/test_statements.py::test_declaration_trees[const k = 2-(const k 2)]`
- `unit/parser/test_statements.py::test_declaration_trees[var x : Integer-(var x:Integer nil)]`
- `unit/parser/test_statements.py::test_declaration_trees[var x : Long = 1-(var x:Long 1)]`
- `unit/parser/test_statements.py::test_declaration_trees[var x = 1-(var x 1)]`
- `unit/parser/test_statements.py::test_declaration_trees[var x = var y = 3-(var x (var y 3))]`
- `unit/parser/test_statements.py::test_declaration_trees[var x-(var x nil)]`
- `unit/parser/test_statements.py::test_declaration_trees[x = 3-(set x 3)]`
- `unit/parser/test_statements.py::test_multi_declaration_node`
- `unit/runtime/test_arrays_and_more.py::test_multi_declaration_errors[const a, b = 2\na = 1-MOD002]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declaration_errors[var a, b : Short = 300-ASN005]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declaration_errors[var a, b = (1, 2, 3)-ASN007]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[const a, b = 2\na * b-4]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[var a, b : Long = 5\na + b-10]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[var a, b : Long\na + b-0]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[var a, b = (1, "x")\nb-"x"]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[var a, b, c = (1, 2, 3)\na + b + c-6]`

## PAR.types — Type annotations incl. arrays and tuple specs

Implementation: `parser.py:_parse_type_after_base` · status: implemented · classification: **fully tested**

- `unit/parser/test_parser_errors.py::test_syntax_error_code[var x : Long[]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[var x : Tuple(2 :]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Foo-SYN018]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Tuple(-1 : Long)-SYN081]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Tuple(-SYN081]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Tuple(Foo)-SYN081]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Tuple(Long-SYN081]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Bool]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Char]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Double]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Empty]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Float]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Function]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Inf]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Integer]`
- `unit/parser/test_statements.py::test_valid_type_annotations[List]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Long[][]]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Long[]]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Long]`
- `unit/parser/test_statements.py::test_valid_type_annotations[NaN]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Short]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Single]`
- `unit/parser/test_statements.py::test_valid_type_annotations[String[]]`
- `unit/parser/test_statements.py::test_valid_type_annotations[String]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Tuple()]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Tuple(2 : Long)]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Tuple(2 : Long, 3 : String)]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Tuple(3 : Tuple(2 : Long))]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Tuple(Long)]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Tuple(Long, String)]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Tuple(Long[])]`
- `unit/parser/test_statements.py::test_valid_type_annotations[Tuple]`

## PAR.fn — Function definitions (fn/function, defaults, return type)

Implementation: `parser.py:fn_def` · status: implemented · classification: **fully tested**

- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() -> Long]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() -> Tuple(]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() -> { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() return 1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(1) { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(a : ) { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(a : Foo) { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(a = ) { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn (x) { }-SYN058]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn f() -> Foo { }-SYN064]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn f(a, a) { }-SYN062]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn f(x,) { }-SYN063]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn foo(foo : Long) { }-SHD001]`
- `unit/parser/test_statements.py::test_function_definitions_parse[fn f() -> Long[] { return [1] }]`
- `unit/parser/test_statements.py::test_function_definitions_parse[fn f() -> Tuple(2 : Long) { return 1, 2 }]`
- `unit/parser/test_statements.py::test_function_definitions_parse[fn f() { fn g() { return 1 }\nreturn g }]`
- `unit/parser/test_statements.py::test_function_definitions_parse[fn f() { return }]`
- `unit/parser/test_statements.py::test_function_definitions_parse[fn f() { }]`
- `unit/parser/test_statements.py::test_function_definitions_parse[fn f(a : Long, b : String) -> Long { return a }]`
- `unit/parser/test_statements.py::test_function_definitions_parse[fn f(a = 1, b : Long = 2) { return a }]`
- `unit/parser/test_statements.py::test_function_definitions_parse[fn f(a) { return a }]`
- `unit/parser/test_statements.py::test_function_definitions_parse[function f() { }]`
- `unit/parser/test_statements.py::test_incomplete_function_definitions[fn f() -> { }]`
- `unit/parser/test_statements.py::test_incomplete_function_definitions[fn f() return 1]`
- `unit/parser/test_statements.py::test_incomplete_function_definitions[fn f() {]`
- `unit/parser/test_statements.py::test_incomplete_function_definitions[fn f(]`

## PAR.variadic — Variadic parameters (name... / name... : T), name-only params, call spread xs...

Implementation: `parser.py:_parse_param, fn_def, _call_argument` · status: implemented · classification: **fully tested**

- `unit/runtime/test_variadic.py::test_variadic_declaration_errors[!pragma enforce\nfn f(a, xs...) -> Empty { }-SYN076]`
- `unit/runtime/test_variadic.py::test_variadic_declaration_errors[fn f(a, a...) {}-SYN062]`
- `unit/runtime/test_variadic.py::test_variadic_declaration_errors[fn f(a... : Bogus) {}-SYN018]`
- `unit/runtime/test_variadic.py::test_variadic_declaration_errors[fn f(a... = 1) {}-SYN099]`
- `unit/runtime/test_variadic.py::test_variadic_declaration_errors[fn f(a..., b, b) {}-SYN062]`
- `unit/runtime/test_variadic.py::test_variadic_declaration_errors[fn f(a..., b, c...) {}-SYN098]`
- `unit/runtime/test_variadic.py::test_variadic_declaration_errors[fn f(a..., b...) {}-SYN098]`
- `unit/runtime/test_variadic.py::test_variadic_declaration_errors[fn f(f...) {}-SHD001]`
- `unit/runtime/test_variadic.py::test_variadic_declaration_errors[fn f(xs...) {}\nf(xs = [1]...)-SYN100]`

## PAR.call — Calls, named arguments

Implementation: `parser.py:call, finish_call` · status: implemented · classification: **fully tested**

- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[-x[0]-(-u (index x 0))]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[A::B::c-(:: A B c)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[A::b-(:: A b)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[A::f(1)-(call (:: A f) 1)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[cast(1.5, Long)-(cast 1.5 Long)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[cast(x + 1, String)-(cast (+ x 1) String)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f()()-(call (call f))]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f()-(call f)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(1).type-(prop (call f 1) type)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(1, 2)-(call f 1 2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(1, b = 2)-(call f 1 b=2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(a = 1, b = 2)-(call f a=1 b=2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(g(1))-(call f (call g 1))]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[s.length-(prop s length)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[..2]-(slice x nil 2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[0] ^ 2-(^ (index x 0) 2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[0]-(index x 0)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[0][1]-(index (index x 0) 1)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[1..2]-(slice x 1 2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[1..]-(slice x 1 nil)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[i + 1]-(index x (+ i 1))]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[f(]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[f(a =]`

## PAR.postfix — Index, slice, property, method suffixes

Implementation: `parser.py:call, parse_index_or_slice` · status: implemented · classification: **fully tested**

- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[-x[0]-(-u (index x 0))]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[A::B::c-(:: A B c)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[A::b-(:: A b)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[A::f(1)-(call (:: A f) 1)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[cast(1.5, Long)-(cast 1.5 Long)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[cast(x + 1, String)-(cast (+ x 1) String)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f()()-(call (call f))]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f()-(call f)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(1).type-(prop (call f 1) type)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(1, 2)-(call f 1 2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(1, b = 2)-(call f 1 b=2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(a = 1, b = 2)-(call f a=1 b=2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[f(g(1))-(call f (call g 1))]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[s.length-(prop s length)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[..2]-(slice x nil 2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[0] ^ 2-(^ (index x 0) 2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[0]-(index x 0)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[0][1]-(index (index x 0) 1)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[1..2]-(slice x 1 2)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[1..]-(slice x 1 nil)]`
- `unit/parser/test_expressions_ast.py::test_postfix_and_calls[x[i + 1]-(index x (+ i 1))]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[A::1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[A::]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[self.]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[x.1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[x.]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[x[1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[x[]`

## PAR.control — if/elif/else, while, do-while, for, jumps

Implementation: `parser.py` · status: implemented · classification: **fully tested**

- `unit/parser/test_parser_errors.py::test_syntax_error_code[do { } while (1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[do { } while]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[do { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[do {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[do]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (var i = 0; i < 1; i++)]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (var i = 0; i < 1; i++]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (var i = 0; i < 1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (var i = 0]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[if true then]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[if true { 1 } elif false]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[while true {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[while true]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[while]`
- `unit/parser/test_statements.py::test_control_errors[++5-SYN037]`
- `unit/parser/test_statements.py::test_control_errors[do { } while true-SYN044]`
- `unit/parser/test_statements.py::test_control_errors[for (;;) { }-SYN007]`
- `unit/parser/test_statements.py::test_control_errors[if 1 then-SYN007]`
- `unit/parser/test_statements.py::test_control_errors[if 1-SYN011]`
- `unit/parser/test_statements.py::test_control_errors[if-SYN007]`
- `unit/parser/test_statements.py::test_control_statement_nodes[++i-IncrementNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[--i-IncrementNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[break-BreakNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[continue-ContinueNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[do { 1 } while (x)-DoNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[for (i = 0; i < 3; i = i + 1) { }-ForNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[for (var i = 0; i < 3; i++) then x = 1-ForNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[for (var i = 0; i < 3; i++) { }-ForNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[i++-IncrementNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[if (x) { 1 }-IfNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[if x then 1 else 2-IfNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[if x then 1-IfNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[if x { 1 } elif y { 2 } else { 3 }-IfNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[if x { 1 }-IfNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[pass-PassNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[return 1, 2-ReturnNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[return 1-ReturnNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[return-ReturnNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[while x then x = 1-WhileNode]`
- `unit/parser/test_statements.py::test_control_statement_nodes[while x { 1 }-WhileNode]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[do { }]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[for (var i = 0) { }]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[for (var i = 0; i < 1; i++)]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[if x { 1 } else]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[if x { 1]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[while x]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[while]`

## PAR.try — try/catch syntax

Implementation: `parser.py:try_statement` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r033_unterminated_try_was_called_empty[try { }-SYN025]`
- `regression/test_fixed_defects.py::test_r033_unterminated_try_was_called_empty[try {-SYN026]`
- `regression/test_fixed_defects.py::test_r033_unterminated_try_was_called_empty[try {\n-SYN026]`
- `regression/test_fixed_defects.py::test_r033_unterminated_try_was_called_empty[try {\n}-SYN025]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (Error e) {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (Error e)]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (Error e]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (Error]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try]`
- `unit/parser/test_parser_errors.py::test_unterminated_try_block_is_not_called_empty`
- `unit/parser/test_statements.py::test_try_catch_errors[try { 1 } catch (Nope e) { 2 }-SYN029]`
- `unit/parser/test_statements.py::test_try_catch_errors[try { 1 }-SYN032]`
- `unit/parser/test_statements.py::test_try_catch_errors[try { } catch (Error e) { 1 }-SYN025]`
- `unit/parser/test_statements.py::test_try_catch_parses[try { 1 } catch (AssignmentError e) { 2 } catch (Error e) { 3 }]`
- `unit/parser/test_statements.py::test_try_catch_parses[try { 1 } catch (Error e) { 2 }]`
- `unit/parser/test_statements.py::test_try_catch_parses[try { 1 } catch (RunTimeError) { 2 }]`

## PAR.using — using statement and path resolution

Implementation: `parser.py:import_module` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[modules]`
- `integration/test_imports.py::test_import_error_reports_the_module_location`
- `integration/test_imports.py::test_import_errors[using "bad.bsharp"-RUN100]`
- `integration/test_imports.py::test_import_errors[using "circ1.bsharp"-IMP001]`
- `integration/test_imports.py::test_import_errors[using "dA.bsharp"\na-ASN003]`
- `integration/test_imports.py::test_import_errors[using "dA.bsharp:a"-RUN020]`
- `integration/test_imports.py::test_import_errors[using "enf.bsharp"-SYN075]`
- `integration/test_imports.py::test_import_errors[using "lib.bsharp"\nK = 11-MOD002]`
- `integration/test_imports.py::test_import_errors[using "lib.bsharp"\ng = 5-ASN005]`
- `integration/test_imports.py::test_import_errors[using "lib.bsharp:a:b"-RUN020]`
- `integration/test_imports.py::test_import_errors[using "lib.bsharp:zz"-RUN020]`
- `integration/test_imports.py::test_import_errors[using "missing.bsharp"-RUN026]`
- `integration/test_imports.py::test_import_errors[using "self.bsharp"-IMP001]`
- `integration/test_imports.py::test_import_errors[using "syn.bsharp"-SYN007]`
- `integration/test_imports.py::test_import_errors[var a = 5\nusing "lib.bsharp"-ASN001]`
- `integration/test_imports.py::test_imported_values_are_copies`
- `integration/test_imports.py::test_importer_pragmas_do_not_leak_into_module`
- `integration/test_imports.py::test_module_body_runs_once`
- `integration/test_imports.py::test_module_precision_applies_to_its_own_code`
- `integration/test_imports.py::test_successful_imports[fn f() { using "lib.bsharp"\nreturn a }\nf()-1]`
- `integration/test_imports.py::test_successful_imports[using "cont.bsharp"\nK2::v-1]`
- `integration/test_imports.py::test_successful_imports[using "dA.bsharp"\nusing "dB.bsharp"\nda + db-2]`
- `integration/test_imports.py::test_successful_imports[using "dA.bsharp"\nusing "lib.bsharp"\nda + a-2]`
- `integration/test_imports.py::test_successful_imports[using "lib"\na-1]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp"\na + g() + K-13]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp"\na = 7\nusing "lib.bsharp"\na-7]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp"\nusing "lib.bsharp"\na-1]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp:"\n1-1]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp:a"\na-1]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp:a"\nusing "lib.bsharp:g"\na + g()-3]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp:a,g"\na + g()-3]`
- `integration/test_imports.py::test_successful_imports[using "notbs.txt"\ntxt-3]`
- `integration/test_imports.py::test_successful_imports[using "st.bsharp"\nS().a-1]`
- `integration/test_imports.py::test_successful_imports[using "sub/rel.bsharp"\nrel-6]`
- `integration/test_imports.py::test_using_requires_a_resolvable_path_at_parse_time`
- `unit/parser/test_statements.py::test_using_missing_module_is_reported_at_parse_time`
- `unit/parser/test_statements.py::test_using_requires_a_string[using 123-SYN009]`
- `unit/parser/test_statements.py::test_using_requires_a_string[using-SYN009]`

## PAR.struct — struct definitions

Implementation: `parser.py:struct_def` · status: implemented · classification: **fully tested**

- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct 1 { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct P { 1 }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct P { var x = 0]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct P {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct P]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct]`
- `unit/parser/test_statements.py::test_struct_body_only_allows_declarations`
- `unit/parser/test_statements.py::test_struct_definitions[struct P { const k = 1 }]`
- `unit/parser/test_statements.py::test_struct_definitions[struct P { var x : Long\nvar y = 1 }]`
- `unit/parser/test_statements.py::test_struct_definitions[struct P { var x = 0 }]`
- `unit/parser/test_statements.py::test_struct_definitions[struct P { }]`

## PAR.container — container definitions and placement rule

Implementation: `parser.py:container_def` · status: implemented · classification: **fully tested**

- `unit/parser/test_parser_errors.py::test_syntax_error_code[container 1 { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[container A {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[container A]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[container]`
- `unit/parser/test_statements.py::test_container_definitions[container A { container B { var v = 1 } }]`
- `unit/parser/test_statements.py::test_container_definitions[container A { fn m() { return self.v }\nvar v = 1 }]`
- `unit/parser/test_statements.py::test_container_definitions[container A { var v = 1 }]`
- `unit/parser/test_statements.py::test_container_definitions[container A { }]`
- `unit/parser/test_statements.py::test_container_placement_rule[fn f() { container A { } }]`
- `unit/parser/test_statements.py::test_container_placement_rule[for (var i = 0; i < 1; i++) { container A { } }]`
- `unit/parser/test_statements.py::test_container_placement_rule[if true { container A { } }]`
- `unit/parser/test_statements.py::test_container_placement_rule[while false { container A { } }]`
- `unit/parser/test_statements.py::test_container_syntax_errors[1::b-SYN090]`
- `unit/parser/test_statements.py::test_container_syntax_errors[container P { var x = 1\nself = 5 }-SYN092]`
- `unit/parser/test_statements.py::test_container_syntax_errors[container P { var x = 1\nself::x }-SYN091]`

## PAR.cast — Contextual cast(value, Type)

Implementation: `parser.py:_cast_expression` · status: implemented · classification: **fully tested**

- `unit/parser/test_expressions_ast.py::test_cast_is_contextual`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[cast(1,]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[cast(]`
- `unit/runtime/test_arrays_and_more.py::test_cast_parsing_contexts[[cast(1, Bool), cast(0, Bool)]-[true, false]]`
- `unit/runtime/test_arrays_and_more.py::test_cast_parsing_contexts[cast(1, Double) + cast(2, Double)-3.0]`
- `unit/runtime/test_arrays_and_more.py::test_cast_parsing_contexts[cast(cast(3.7, Long), String)-"3"]`
- `unit/runtime/test_arrays_and_more.py::test_cast_parsing_contexts[fn f(x) { return cast(x, String) }\nf(9)-"9"]`
- `unit/runtime/test_arrays_and_more.py::test_cast_parsing_contexts[var cast = 5\ncast + 1-6]`

## PAR.separators — Statement separators and edge rules

Implementation: `parser.py:statements` · status: implemented · classification: **fully tested**

- `stress/test_stress.py::test_five_thousand_declarations`
- `unit/parser/test_parser_errors.py::test_trailing_comma_after_return_values_is_allowed`
- `unit/parser/test_statements.py::test_reassignment_does_not_chain`
- `unit/parser/test_statements.py::test_return_tuple_is_single_line`
- `unit/parser/test_statements.py::test_statement_separation[-0]`
- `unit/parser/test_statements.py::test_statement_separation[// only comments\n/* here */-0]`
- `unit/parser/test_statements.py::test_statement_separation[1; 2; 3-3]`
- `unit/parser/test_statements.py::test_statement_separation[1;;;2-2]`
- `unit/parser/test_statements.py::test_statement_separation[1\n2\n3-3]`
- `unit/parser/test_statements.py::test_statement_separation[\n\n1\n\n-1]`
- `unit/parser/test_statements.py::test_statement_separation[fn f() { } f()-2]`
- `unit/parser/test_statements.py::test_statement_separation[if x { 1 } 2-2]`

## PAR.errors — Syntax errors, EOF, malformed input

Implementation: `parser.py` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[syntax_error]`
- `integration/test_pipeline.py::test_lexer_errors_win_over_parser_errors`
- `integration/test_pipeline.py::test_pragma_errors_win_over_parse_errors`
- `unit/parser/test_expressions_ast.py::test_chained_comparison_rejected[1 < 2 < 3]`
- `unit/parser/test_expressions_ast.py::test_chained_comparison_rejected[1 == 1 == 1]`
- `unit/parser/test_expressions_ast.py::test_chained_comparison_rejected[a != b <= c]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[(,)-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[(1-SYN006]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[* 1-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[1 +-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[1 2-SYN034]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[5++-SYN034]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[[,]-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[[1, 2-SYN023]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[[1,,2]-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[cast(1)-SYN084]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[cast(1, List)-SYN085]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[cast(1, Long, 2)-SYN084]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[cast(1, Nope)-SYN018]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[f(1, )-SYN007]`
- `unit/parser/test_expressions_ast.py::test_malformed_expressions[x[..]-SYN007]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[(1, 2]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[A::1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[A::]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[cast(1,]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[cast(]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[container 1 { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[container A {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[container A]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[container]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[do { } while (1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[do { } while]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[do { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[do {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[do]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[f(]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[f(a =]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() -> Long]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() -> Tuple(]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() -> { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() return 1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f() {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(1) { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(a : ) { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(a : Foo) { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f(a = ) { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn f]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[fn]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (var i = 0; i < 1; i++)]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (var i = 0; i < 1; i++]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (var i = 0; i < 1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for (var i = 0]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[for]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[if true then]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[if true { 1 } elif false]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[self.]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct 1 { }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct P { 1 }]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct P { var x = 0]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct P {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct P]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[struct]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (Error e) {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (Error e)]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (Error e]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (Error]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch (]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1 } catch]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try { 1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[try]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[var x : Long[]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[var x : Tuple(2 :]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[while true {]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[while true]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[while]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[x.1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[x.]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[x[1]`
- `unit/parser/test_parser_errors.py::test_syntax_error_code[x[]`
- `unit/parser/test_statements.py::test_container_placement_rule[fn f() { container A { } }]`
- `unit/parser/test_statements.py::test_container_placement_rule[for (var i = 0; i < 1; i++) { container A { } }]`
- `unit/parser/test_statements.py::test_container_placement_rule[if true { container A { } }]`
- `unit/parser/test_statements.py::test_container_placement_rule[while false { container A { } }]`
- `unit/parser/test_statements.py::test_container_syntax_errors[1::b-SYN090]`
- `unit/parser/test_statements.py::test_container_syntax_errors[container P { var x = 1\nself = 5 }-SYN092]`
- `unit/parser/test_statements.py::test_container_syntax_errors[container P { var x = 1\nself::x }-SYN091]`
- `unit/parser/test_statements.py::test_control_errors[++5-SYN037]`
- `unit/parser/test_statements.py::test_control_errors[do { } while true-SYN044]`
- `unit/parser/test_statements.py::test_control_errors[for (;;) { }-SYN007]`
- `unit/parser/test_statements.py::test_control_errors[if 1 then-SYN007]`
- `unit/parser/test_statements.py::test_control_errors[if 1-SYN011]`
- `unit/parser/test_statements.py::test_control_errors[if-SYN007]`
- `unit/parser/test_statements.py::test_declaration_errors[const x-SYN020]`
- `unit/parser/test_statements.py::test_declaration_errors[var 1 = 2-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var Long = 1-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var a, b : Long = 1, 2-SYN019]`
- `unit/parser/test_statements.py::test_declaration_errors[var none = 1-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var self = 1-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var true = 1-SYN015]`
- `unit/parser/test_statements.py::test_declaration_errors[var x += 1-None]`
- `unit/parser/test_statements.py::test_declaration_errors[var x : = 1-None]`
- `unit/parser/test_statements.py::test_declaration_errors[var-SYN015]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn (x) { }-SYN058]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn f() -> Foo { }-SYN064]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn f(a, a) { }-SYN062]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn f(x,) { }-SYN063]`
- `unit/parser/test_statements.py::test_function_definition_errors[fn foo(foo : Long) { }-SHD001]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[do { }]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[for (var i = 0) { }]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[for (var i = 0; i < 1; i++)]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[if x { 1 } else]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[if x { 1]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[while x]`
- `unit/parser/test_statements.py::test_incomplete_control_flow_is_rejected[while]`
- `unit/parser/test_statements.py::test_incomplete_function_definitions[fn f() -> { }]`
- `unit/parser/test_statements.py::test_incomplete_function_definitions[fn f() return 1]`
- `unit/parser/test_statements.py::test_incomplete_function_definitions[fn f() {]`
- `unit/parser/test_statements.py::test_incomplete_function_definitions[fn f(]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Foo-SYN018]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Tuple(-1 : Long)-SYN081]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Tuple(-SYN081]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Tuple(Foo)-SYN081]`
- `unit/parser/test_statements.py::test_invalid_type_annotations[Tuple(Long-SYN081]`
- `unit/parser/test_statements.py::test_return_tuple_is_single_line`
- `unit/parser/test_statements.py::test_stray_tokens_are_rejected[)]`
- `unit/parser/test_statements.py::test_stray_tokens_are_rejected[,]`
- `unit/parser/test_statements.py::test_stray_tokens_are_rejected[=]`
- `unit/parser/test_statements.py::test_stray_tokens_are_rejected[]]`
- `unit/parser/test_statements.py::test_stray_tokens_are_rejected[catch (Error e) { }]`
- `unit/parser/test_statements.py::test_stray_tokens_are_rejected[elif x]`
- `unit/parser/test_statements.py::test_stray_tokens_are_rejected[else]`
- `unit/parser/test_statements.py::test_stray_tokens_are_rejected[}]`
- `unit/parser/test_statements.py::test_struct_body_only_allows_declarations`
- `unit/parser/test_statements.py::test_try_catch_errors[try { 1 } catch (Nope e) { 2 }-SYN029]`
- `unit/parser/test_statements.py::test_try_catch_errors[try { 1 }-SYN032]`
- `unit/parser/test_statements.py::test_try_catch_errors[try { } catch (Error e) { 1 }-SYN025]`
- `unit/parser/test_statements.py::test_using_requires_a_string[using 123-SYN009]`
- `unit/parser/test_statements.py::test_using_requires_a_string[using-SYN009]`

## PAR.depth — Nesting depth limit (SYN033)

Implementation: `parser.py:MAX_PARSE_DEPTH` · status: implemented · classification: **fully tested**

- `stress/test_stress.py::test_deepest_legal_nesting_evaluates`
- `stress/test_stress.py::test_nesting_limit_boundaries[fn-blocks]`
- `stress/test_stress.py::test_nesting_limit_boundaries[if-blocks]`
- `stress/test_stress.py::test_nesting_limit_boundaries[lists]`
- `stress/test_stress.py::test_nesting_limit_boundaries[parens]`
- `unit/parser/test_statements.py::test_moderate_nesting_is_accepted`
- `unit/parser/test_statements.py::test_nesting_limit_is_a_diagnostic[((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((((1))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))))]`
- `unit/parser/test_statements.py::test_nesting_limit_is_a_diagnostic[2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^2^1]`
- `unit/parser/test_statements.py::test_nesting_limit_is_a_diagnostic[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]]`
- `unit/parser/test_statements.py::test_nesting_limit_is_a_diagnostic[if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { if true { 1 } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } } }]`
- `unit/parser/test_statements.py::test_nesting_limit_is_a_diagnostic[not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not not true]`

## PAR.ifver — [#ifver] OS-conditional blocks

Implementation: `parser.py:_check_version` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_sem13_unterminated_ifver`
- `regression/test_fixed_defects.py::test_r011_nested_ifver_in_skipped_block`
- `unit/parser/test_statements.py::test_nested_blocks_inside_skipped_block`
- `unit/parser/test_statements.py::test_preprocessor_errors[[#endif]-SYN034]`
- `unit/parser/test_statements.py::test_preprocessor_errors[[#ifver] FOO\n[#endif]-SYN007]`
- `unit/parser/test_statements.py::test_preprocessor_errors[[#ifver] __GNU_LINUX-SYN093]`
- `unit/parser/test_statements.py::test_preprocessor_errors[[#ifver] __NT_KERNEL\n1-SYN093]`
- `unit/runtime/test_pragmas_preprocessor.py::test_ifver_selects_the_host_os`
- `unit/runtime/test_pragmas_preprocessor.py::test_nested_ifver_inside_skipped_block`
- `unit/runtime/test_pragmas_preprocessor.py::test_skipped_block_is_not_parsed_or_run`
- `unit/runtime/test_pragmas_preprocessor.py::test_skipped_block_must_still_lex`

## PAR.ifdef — [#ifdef]/[#define] preprocessor directives

Implementation: `parser.py:_pass (stub)` · status: not_implemented · classification: **not implemented**
Known defects: D001

- `unit/parser/test_statements.py::test_define_directive_is_rejected`
- `unit/parser/test_statements.py::test_ifdef_does_not_crash_the_parser[[#ifdef] X\n1\n[#endif]]`
- `unit/parser/test_statements.py::test_ifdef_does_not_crash_the_parser[[#ifdef]]`

## TYP.table — Type table: i8 i16 i32 i64 float double i1 ptr

Implementation: `typesys.TYPES` · status: implemented · classification: **fully tested**

- `unit/types/test_typesys.py::test_abi_tags_are_unique_and_nonzero`
- `unit/types/test_typesys.py::test_defaults_and_suffix_table`
- `unit/types/test_typesys.py::test_numeric_rank_order`
- `unit/types/test_typesys.py::test_reference_types_are_ptr[Array]`
- `unit/types/test_typesys.py::test_reference_types_are_ptr[Error]`
- `unit/types/test_typesys.py::test_reference_types_are_ptr[Function]`
- `unit/types/test_typesys.py::test_reference_types_are_ptr[Inf]`
- `unit/types/test_typesys.py::test_reference_types_are_ptr[List]`
- `unit/types/test_typesys.py::test_reference_types_are_ptr[NaN]`
- `unit/types/test_typesys.py::test_reference_types_are_ptr[String]`
- `unit/types/test_typesys.py::test_reference_types_are_ptr[Struct]`
- `unit/types/test_typesys.py::test_reference_types_are_ptr[Tuple]`
- `unit/types/test_typesys.py::test_scalar_types_map_to_llvm_types[Bool-bool-1-i1]`
- `unit/types/test_typesys.py::test_scalar_types_map_to_llvm_types[Char-char-32-i32]`
- `unit/types/test_typesys.py::test_scalar_types_map_to_llvm_types[Double-float-64-double]`
- `unit/types/test_typesys.py::test_scalar_types_map_to_llvm_types[Empty-empty-0-i8]`
- `unit/types/test_typesys.py::test_scalar_types_map_to_llvm_types[Float-float-32-float]`
- `unit/types/test_typesys.py::test_scalar_types_map_to_llvm_types[Integer-int-32-i32]`
- `unit/types/test_typesys.py::test_scalar_types_map_to_llvm_types[Long-int-64-i64]`
- `unit/types/test_typesys.py::test_scalar_types_map_to_llvm_types[Short-int-8-i8]`
- `unit/types/test_typesys.py::test_scalar_types_map_to_llvm_types[Single-int-16-i16]`
- `unit/types/test_typesys.py::test_signedness`

## TYP.promotion — Numeric promotion rules

Implementation: `typesys.promote` · status: implemented · classification: **fully tested**

- `unit/types/test_typesys.py::test_promotion_is_symmetric[Float-Double-Double]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Float-Float-Float]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Integer-Float-Float]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Integer-Long-Long]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Long-Double-Double]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Long-Float-Double]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Short-Double-Double]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Short-Float-Float]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Short-Long-Long]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Short-Short-Short]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Short-Single-Single]`
- `unit/types/test_typesys.py::test_promotion_is_symmetric[Single-Integer-Integer]`

## TYP.ranges — Integer ranges, wrap/fit helpers

Implementation: `typesys.wrap_signed/fits_signed` · status: implemented · classification: **fully tested**

- `unit/types/test_typesys.py::test_fits_signed_edges[16]`
- `unit/types/test_typesys.py::test_fits_signed_edges[32]`
- `unit/types/test_typesys.py::test_fits_signed_edges[64]`
- `unit/types/test_typesys.py::test_fits_signed_edges[8]`
- `unit/types/test_typesys.py::test_integer_ranges[Integer--2147483648-2147483647]`
- `unit/types/test_typesys.py::test_integer_ranges[Long--9223372036854775808-9223372036854775807]`
- `unit/types/test_typesys.py::test_integer_ranges[Short--128-127]`
- `unit/types/test_typesys.py::test_integer_ranges[Single--32768-32767]`
- `unit/types/test_typesys.py::test_wrap_signed[-129-8-127]`
- `unit/types/test_typesys.py::test_wrap_signed[-9223372036854775809-64-9223372036854775807]`
- `unit/types/test_typesys.py::test_wrap_signed[0-16-0]`
- `unit/types/test_typesys.py::test_wrap_signed[127-8-127]`
- `unit/types/test_typesys.py::test_wrap_signed[128-8--128]`
- `unit/types/test_typesys.py::test_wrap_signed[255-8--1]`
- `unit/types/test_typesys.py::test_wrap_signed[256-8-0]`
- `unit/types/test_typesys.py::test_wrap_signed[65535-16--1]`
- `unit/types/test_typesys.py::test_wrap_signed[9223372036854775808-64--9223372036854775808]`

## TYP.f32 — binary32 rounding and display

Implementation: `typesys.to_f32/f32_repr` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r016_float_printed_like_an_integer[5f-5.0]`
- `regression/test_fixed_defects.py::test_r016_float_printed_like_an_integer[var x : Float\nx-0.0]`
- `unit/types/test_typesys.py::test_f32_repr_is_shortest_round_trip[-2.5--2.5]`
- `unit/types/test_typesys.py::test_f32_repr_is_shortest_round_trip[-inf--inf]`
- `unit/types/test_typesys.py::test_f32_repr_is_shortest_round_trip[0.0-0.0]`
- `unit/types/test_typesys.py::test_f32_repr_is_shortest_round_trip[0.1-0.1]`
- `unit/types/test_typesys.py::test_f32_repr_is_shortest_round_trip[16777216.0-16777216.0]`
- `unit/types/test_typesys.py::test_f32_repr_is_shortest_round_trip[1e+20-1e+20]`
- `unit/types/test_typesys.py::test_f32_repr_is_shortest_round_trip[5.0-5.0]`
- `unit/types/test_typesys.py::test_f32_repr_is_shortest_round_trip[inf-inf]`
- `unit/types/test_typesys.py::test_f32_repr_is_shortest_round_trip[nan-nan]`
- `unit/types/test_typesys.py::test_f32_repr_round_trips`
- `unit/types/test_typesys.py::test_to_f32_matches_ieee_binary32[-2.5]`
- `unit/types/test_typesys.py::test_to_f32_matches_ieee_binary32[0.1]`
- `unit/types/test_typesys.py::test_to_f32_matches_ieee_binary32[0.3333333333333333]`
- `unit/types/test_typesys.py::test_to_f32_matches_ieee_binary32[16777217.0]`
- `unit/types/test_typesys.py::test_to_f32_matches_ieee_binary32[1e-40]`
- `unit/types/test_typesys.py::test_to_f32_matches_ieee_binary32[3.4e+38]`
- `unit/types/test_typesys.py::test_to_f32_overflow_is_infinite`

## TYP.annotations — Strict annotations and literal narrowing

Implementation: `instances.EnvironmentVariable, typesys.context_literal` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[fibonacci]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Bool = 1-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Char = "a"-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Double = 1-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Double = inf-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Double = nan-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Empty = 1-ASN004]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Function = 1-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Integer = 5.5-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Integer = 5\nvar y : Long = x-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : List = 1-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Long = "a"-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Long = 2.0-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Long = 5\nvar y : Integer = x-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Short = -129-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Short = 100\nx = x + 100-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Short = 128-ASN005]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : Short = 200b-MTH001]`
- `unit/types/test_annotations_runtime.py::test_annotation_violations[var x : String = 'a'-ASN005]`
- `unit/types/test_annotations_runtime.py::test_declared_defaults[var x : Bool-Bool-false]`
- `unit/types/test_annotations_runtime.py::test_declared_defaults[var x : Double-Double-0.0]`
- `unit/types/test_annotations_runtime.py::test_declared_defaults[var x : Empty-Empty-none]`
- `unit/types/test_annotations_runtime.py::test_declared_defaults[var x : Float-Float-0.0]`
- `unit/types/test_annotations_runtime.py::test_declared_defaults[var x : Integer-Integer-0]`
- `unit/types/test_annotations_runtime.py::test_declared_defaults[var x : Long-Long-0]`
- `unit/types/test_annotations_runtime.py::test_declared_defaults[var x : Short-Short-0]`
- `unit/types/test_annotations_runtime.py::test_declared_defaults[var x : Single-Single-0]`
- `unit/types/test_annotations_runtime.py::test_declared_defaults[var x : String-String-""]`
- `unit/types/test_annotations_runtime.py::test_literal_narrowing_into_annotation[var x : Double = 2.5\nx-Double]`
- `unit/types/test_annotations_runtime.py::test_literal_narrowing_into_annotation[var x : Float = 2.5\nx-Float]`
- `unit/types/test_annotations_runtime.py::test_literal_narrowing_into_annotation[var x : Integer = 5\nx-Integer]`
- `unit/types/test_annotations_runtime.py::test_literal_narrowing_into_annotation[var x : Short = -128\nx-Short]`
- `unit/types/test_annotations_runtime.py::test_literal_narrowing_into_annotation[var x : Short = 100b\nx-Short]`
- `unit/types/test_annotations_runtime.py::test_literal_narrowing_into_annotation[var x : Short = 127\nx-Short]`
- `unit/types/test_annotations_runtime.py::test_literal_types["a"-String]`
- `unit/types/test_annotations_runtime.py::test_literal_types['a'-Char]`
- `unit/types/test_annotations_runtime.py::test_literal_types[(1, 2)-Tuple]`
- `unit/types/test_annotations_runtime.py::test_literal_types[1.5-Double]`
- `unit/types/test_annotations_runtime.py::test_literal_types[1.5f-Float]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5-Long]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5L-Long]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5b-Short]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5d-Double]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5f-Float]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5i-Integer]`
- `unit/types/test_annotations_runtime.py::test_literal_types[5s-Single]`
- `unit/types/test_annotations_runtime.py::test_literal_types[[1]-List]`
- `unit/types/test_annotations_runtime.py::test_literal_types[inf-Inf]`
- `unit/types/test_annotations_runtime.py::test_literal_types[nan-NaN]`
- `unit/types/test_annotations_runtime.py::test_literal_types[none-Empty]`
- `unit/types/test_annotations_runtime.py::test_literal_types[true-Bool]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[1 + 1.5-Double]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[5 / 2-Double]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Float = 1.0f\na + 1.0f-Float]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Float = 1.0f\nvar b : Integer = 1\na + b-Float]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Float = 1.0f\nvar b : Long = 1\na + b-Double]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Short = 1\na + 1-Long]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Short = 1\nvar b : Integer = 2\na + b-Integer]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Short = 1\nvar b : Short = 2\na + b-Short]`
- `unit/types/test_typesys.py::test_context_literal_is_kind_strict[2.5-True-Double-result4]`
- `unit/types/test_typesys.py::test_context_literal_is_kind_strict[200-False-Short-result1]`
- `unit/types/test_typesys.py::test_context_literal_is_kind_strict[5-False-Double-result2]`
- `unit/types/test_typesys.py::test_context_literal_is_kind_strict[5-False-Short-result0]`
- `unit/types/test_typesys.py::test_context_literal_is_kind_strict[5.0-True-Long-result3]`

## TYP.arrays — Typed arrays (T[], T[][])

Implementation: `instances.Array` · status: implemented · classification: **known defective**
Known defects: D006

- `conformance/test_approved_rules.py::test_r1_6_array_and_list_share_a_domain`
- `end_to_end/test_programs.py::test_program[bubble_sort]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[const a = [1, 2]\na.delete(0)-MOD001]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[const a = [1, 2]\na.drop(0, 1)-MOD001]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var a : Long[] = [1]\na[0] = 1.5-RUN118]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var a = [1, 2, 3]\na.delete("x")-RUN021]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var a = [1, 2, 3]\na.delete(5)-RUN110]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var a = [1, 2, 3]\na.swap(1, 7)-RUN110]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var t : Tuple(2 : Long[]) = ([1], ["a"])-RUN118]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : Bool[] = [true]\na[2] = true\na-[true, false, true]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : Char[] = ['a']\na[2] = 'b'\na[1] == cast(0, Char)-true]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : Double[] = [1.0]\na[3] = 2.0\na-[1.0, 0.0, 0.0, 2.0]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : Float[] = [1.5f]\na[0].type-"Float"]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : Integer[] = [1i]\na[0] = 2i\na-[2]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : Long[] = [1, 2, 3]\na.drop(0, 10)-[1, 2, 3]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : Long[] = [1, 2, 3]\na.drop(2, 1)-[]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : Short[] = [1b, 2b]\na-[1, 2]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : Short[] = []\na.push(5b)\na[0].type-"Short"]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a : String[] = ["x"]\na[2] = "y"\na-["x", "", "y"]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var a = [1, 2, 3]\na.drop(-1, 2)-[]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_behaviour[var t : Tuple(Long[]) = ([1], [2])\nt[0].type-"Array"]`
- `unit/runtime/test_arrays_and_more.py::test_typed_arrays_narrow_literals_like_scalars[fn f(a : Short[]) { return a }\nf([1, 2])-[1, 2]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_arrays_narrow_literals_like_scalars[var a : Float[] = [1.5]\na-[1.5]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_arrays_narrow_literals_like_scalars[var a : Integer[] = []\na.push(2)\na-[2]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_arrays_narrow_literals_like_scalars[var a : Short[] = [1, 2]\na-[1, 2]]`
- `unit/runtime/test_arrays_and_more.py::test_typed_arrays_narrow_literals_like_scalars[var a : Short[] = [1b]\na[0] = 5\na-[5]]`
- `unit/types/test_annotations_runtime.py::test_typed_array_violations[var a : Long[] = [1, "a"]-RUN118]`
- `unit/types/test_annotations_runtime.py::test_typed_array_violations[var a : Long[] = [1]\na = ["hi"]-RUN118]`
- `unit/types/test_annotations_runtime.py::test_typed_array_violations[var a : Long[] = [1]\na.push("a")-RUN118]`
- `unit/types/test_annotations_runtime.py::test_typed_array_violations[var a : Long[] = [1]\na[0] = "a"-RUN118]`
- `unit/types/test_annotations_runtime.py::test_typed_array_violations[var a : Long[] = [[1]]-RUN118]`
- `unit/types/test_annotations_runtime.py::test_typed_array_violations[var a : Long[] = [none]-RUN115]`
- `unit/types/test_annotations_runtime.py::test_typed_array_violations[var a : Long[][] = [1]-RUN118]`
- `unit/types/test_annotations_runtime.py::test_typed_arrays[var a : Long[] = [1, 2]\na-[1, 2]]`
- `unit/types/test_annotations_runtime.py::test_typed_arrays[var a : Long[] = [1]\na[3] = 9\na-[1, 0, 0, 9]]`
- `unit/types/test_annotations_runtime.py::test_typed_arrays[var a : Long[] = []\na.push(3)\na-[3]]`
- `unit/types/test_annotations_runtime.py::test_typed_arrays[var a : Long[][] = [[1], [2, 3]]\na[1][1]-3]`
- `unit/types/test_annotations_runtime.py::test_typed_arrays[var a : Long[][] = [[1], [2, 3]]\na[1][5] = 1\na-[[1], [2, 3, 0, 0, 0, 1]]]`
- `unit/types/test_annotations_runtime.py::test_typed_arrays[var a : String[] = ["x"]\na[0]-"x"]`

## TYP.tuples — Tuple type specs

Implementation: `instances.TupleTypeSpec` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[tuples]`
- `regression/test_fixed_defects.py::test_r006_huge_tuple_slot_count_overflow_error`
- `regression/test_fixed_defects.py::test_r007_large_tuple_slot_count_allocated_gigabytes`
- `unit/types/test_annotations_runtime.py::test_non_tuple_value_is_a_type_mismatch`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_accept[fn f() -> Tuple(2 : Long) { return 1, 2 }\nf()-(1, 2)]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_accept[var t : Tuple = (1, "a", true)\nt-(1, "a", true)]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_accept[var t : Tuple() = ()\nt-()]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_accept[var t : Tuple(0 : Long) = ()\nt-()]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_accept[var t : Tuple(2 : Long) = (1, 2)\nt-(1, 2)]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_accept[var t : Tuple(2 : Long, String) = (1, 2, "a")\nt-(1, 2, "a")]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_accept[var t : Tuple(2 : Tuple(2 : Long)) = ((1, 2), (3, 4))\nt-((1, 2), (3, 4))]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_accept[var t : Tuple(Long) = (1, 2, 3)\nt-(1, 2, 3)]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_accept[var t : Tuple(Long, String) = (1, "a")\nt-(1, "a")]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_reject[var t : Tuple() = (1,)]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_reject[var t : Tuple(2 : Long) = (1, 2, 3)]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_reject[var t : Tuple(2 : Tuple(2 : Long)) = ((1, 2), (3,))]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_reject[var t : Tuple(300000000 : Long) = ()]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_reject[var t : Tuple(99999999999999999999 : Long) = ()]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_reject[var t : Tuple(Long) = (1, "a")]`
- `unit/types/test_annotations_runtime.py::test_tuple_specs_reject[var t : Tuple(Long, String) = (1, 2)]`

## TYP.special — Empty, NaN, Inf, Bool, Char, String, Function

Implementation: `instances.py` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r012_function_annotation_rejected_builtins[fn f() -> Function { return __to_String }\nf()(1)]`
- `regression/test_fixed_defects.py::test_r012_function_annotation_rejected_builtins[fn f(g : Function) { return g(1) }\nf(__to_String)]`
- `regression/test_fixed_defects.py::test_r012_function_annotation_rejected_builtins[var h : Function = __to_String\nh(1)]`
- `unit/types/test_annotations_runtime.py::test_special_type_annotations[fn g() { return 1 }\nvar f : Function = g\nf()-1]`
- `unit/types/test_annotations_runtime.py::test_special_type_annotations[var b : Bool = true\nb-true]`
- `unit/types/test_annotations_runtime.py::test_special_type_annotations[var c : Char = 'z'\nc-'z']`
- `unit/types/test_annotations_runtime.py::test_special_type_annotations[var e : Empty = none\ne-none]`
- `unit/types/test_annotations_runtime.py::test_special_type_annotations[var f : Function = __writeln\nf == __writeln-true]`
- `unit/types/test_annotations_runtime.py::test_special_type_annotations[var i : Inf = inf\ni-inf]`
- `unit/types/test_annotations_runtime.py::test_special_type_annotations[var n : NaN = nan\nn-nan]`
- `unit/types/test_annotations_runtime.py::test_special_type_violations[struct P { var x = 0 }\nvar p : P = P()-SYN018]`
- `unit/types/test_annotations_runtime.py::test_special_type_violations[var e : Empty = none\ne = 1-ASN004]`
- `unit/types/test_annotations_runtime.py::test_special_type_violations[var i : Inf = 1-ASN005]`

## TYP.cast — Explicit conversions (cast)

Implementation: `instances.convert_scalar, typesys.convert_numeric` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r4_6_cast_keeps_wrapping`
- `end_to_end/test_programs.py::test_program[error_handling]`
- `regression/test_fixed_defects.py::test_r024_float_overflow_silently_became_inf[1e999]`
- `regression/test_fixed_defects.py::test_r024_float_overflow_silently_became_inf[cast(1e300, Float)]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversion_errors['a' * 3-RUN099]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversion_errors[cast("ab", Char)-RUN137]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast("a", Char)-'a']`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast('a', String)-"a"]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(1.5, Bool)-true]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(65, Char)-'A']`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(inf, Double)-inf]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(nan, Double)-nan]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(nan, Float).type-"Float"]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(true, Double)-1.0]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[var c : Char = 'a'\nc + 'b'-"ab"]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(" 12 ", Long)-12]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast("1.5", Double)-1.5]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast("12", Long)-12]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast("inf", Double)-inf]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast('a', Long)-97]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(-3.9, Long)--3]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(0, Bool)-false]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(1, Bool)-true]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(1, String)-"1"]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(1.5, Short)-1]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(1000, Short)--24]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(16777217, Float)-16777216.0]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(3, Double)-3.0]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(3, Float)-3.0]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(3.9, Long)-3]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(97, Char)-'a']`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast([1, 2], String)-"[1, 2]"]`
- `unit/types/test_annotations_runtime.py::test_cast_conversions[cast(true, Long)-1]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast("", Long)-RUN136]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast("1e5", Long)-RUN136]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast("1e999", Double)-MTH001]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast("99999999999999999999", Long)-RUN136]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast("abc", Long)-RUN136]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast(-1, Char)-RUN137]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast(1e300, Float)-MTH001]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast(99999999999, Char)-RUN137]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast([1], Long)-RUN137]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast(inf, Long)-RUN137]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast(nan, Long)-RUN137]`
- `unit/types/test_annotations_runtime.py::test_cast_failures[cast(none, Long)-RUN137]`
- `unit/types/test_typesys.py::test_convert_numeric[-3.9-float-Long--3]`
- `unit/types/test_typesys.py::test_convert_numeric[-inf-float-Short--128]`
- `unit/types/test_typesys.py::test_convert_numeric[1000-int-Short--24]`
- `unit/types/test_typesys.py::test_convert_numeric[16777217-int-Float-16777216.0]`
- `unit/types/test_typesys.py::test_convert_numeric[3.9-float-Long-3]`
- `unit/types/test_typesys.py::test_convert_numeric[5-int-Double-5.0]`
- `unit/types/test_typesys.py::test_convert_numeric[inf-float-Short-127]`
- `unit/types/test_typesys.py::test_convert_numeric[nan-float-Integer-0]`

## SEM.scope — Scope rules (if leaks; loops/functions don't)

Implementation: `interpreter.py` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_o1_if_declarations_leak`
- `conformance/test_approved_rules.py::test_o2_loop_declarations_do_not_leak[for (var k = 0; k < 1; k++) { var z = 1 }\nz]`
- `conformance/test_approved_rules.py::test_o2_loop_declarations_do_not_leak[var i = 0\nwhile i < 1 { var w = 1\ni++ }\nw]`
- `conformance/test_approved_rules.py::test_o3_function_declarations_do_not_leak`
- `unit/semantic/test_semantics.py::test_function_parameters_are_local_copies`
- `unit/semantic/test_semantics.py::test_loop_body_can_update_outer_variables`
- `unit/semantic/test_semantics.py::test_names_that_do_not_escape[fn f() { var z = 1 }\nf()\nz]`
- `unit/semantic/test_semantics.py::test_names_that_do_not_escape[for (var i = 0; i < 3; i++) { if i == 1 { var leak = i } }\nleak]`
- `unit/semantic/test_semantics.py::test_names_that_do_not_escape[for (var k = 0; k < 3; k++) { var z = k }\nz]`
- `unit/semantic/test_semantics.py::test_names_that_do_not_escape[for (var k = 0; k < 3; k++) { }\nk]`
- `unit/semantic/test_semantics.py::test_names_that_do_not_escape[if false { var a = 1 }\na]`
- `unit/semantic/test_semantics.py::test_names_that_do_not_escape[try { 1 / 0 } catch (Error e) { }\ne]`
- `unit/semantic/test_semantics.py::test_names_that_do_not_escape[var i = 0\ndo { var d = 1\ni++ } while (i < 1)\nd]`
- `unit/semantic/test_semantics.py::test_names_that_do_not_escape[var i = 0\nwhile i < 1 { var w = 7\ni++ }\nw]`
- `unit/semantic/test_semantics.py::test_scope_visibility[fn f() { if true { var a = 3 }\nreturn a }\nf()-3]`
- `unit/semantic/test_semantics.py::test_scope_visibility[fn f() { return y }\nvar y = 3\nf()-3]`
- `unit/semantic/test_semantics.py::test_scope_visibility[if 1 { var a = 1 } elif 2 { var a = 2 }\na-1]`
- `unit/semantic/test_semantics.py::test_scope_visibility[if false { var a = 1 } else { var a = 2 }\na-2]`
- `unit/semantic/test_semantics.py::test_scope_visibility[if true { var a = 1 }\na-1]`
- `unit/semantic/test_semantics.py::test_scope_visibility[try { var q = 1 } catch (Error e) { }\nq-1]`
- `unit/semantic/test_semantics.py::test_scope_visibility[var i = 5\nfor (var i = 0; i < 1; i++) { }\ni-5]`
- `unit/semantic/test_semantics.py::test_scope_visibility[var x = 1\nfn f() { return x }\nf()-1]`

## SEM.names — Undefined names, redefinition, shadowing

Implementation: `instances.EnvironmentVariable` · status: implemented · classification: **fully tested**

- `integration/test_pipeline.py::test_failed_line_keeps_earlier_session_state`
- `stress/test_stress.py::test_repeated_runs_are_isolated_and_do_not_leak`
- `unit/semantic/test_semantics.py::test_error_points_at_the_offending_line`
- `unit/semantic/test_semantics.py::test_inner_scope_may_shadow_outer_name`
- `unit/semantic/test_semantics.py::test_name_errors[const c = 1\nconst c = 2-ASN001]`
- `unit/semantic/test_semantics.py::test_name_errors[fn f() { }\nfn f() { }-ASN001]`
- `unit/semantic/test_semantics.py::test_name_errors[fn f(a) { var a = 1 }\nf(1)-ASN001]`
- `unit/semantic/test_semantics.py::test_name_errors[fn foo(foo : Long) { return foo }-SHD001]`
- `unit/semantic/test_semantics.py::test_name_errors[struct P { var x = 0 }\nstruct P { var y = 0 }-ASN001]`
- `unit/semantic/test_semantics.py::test_name_errors[var __writeln = 1-ASN001]`
- `unit/semantic/test_semantics.py::test_name_errors[var a, a = 1-ASN001]`
- `unit/semantic/test_semantics.py::test_name_errors[var x = 1\nvar x = 2-ASN001]`
- `unit/semantic/test_semantics.py::test_name_errors[var x = 1\nx = y-ASN003]`
- `unit/semantic/test_semantics.py::test_name_errors[var x = x-ASN003]`
- `unit/semantic/test_semantics.py::test_name_errors[x = 1-ASN003]`
- `unit/semantic/test_semantics.py::test_name_errors[x-ASN003]`

## SEM.const — const restrictions

Implementation: `instances.py` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[game_container]`
- `unit/semantic/test_semantics.py::test_const_reads_and_copies[const k : Integer\nk-0]`
- `unit/semantic/test_semantics.py::test_const_reads_and_copies[const x : Long = 3\nx * 2-6]`
- `unit/semantic/test_semantics.py::test_const_reads_and_copies[const x = [1, 2]\nvar y = x\ny.push(3)\ny-[1, 2, 3]]`
- `unit/semantic/test_semantics.py::test_const_reads_and_copies[const x = [[1]]\nvar y = x[0]\ny[0] = 9\nx-[[1]]]`
- `unit/semantic/test_semantics.py::test_const_violations[const x = 1\nx = 2-MOD002]`
- `unit/semantic/test_semantics.py::test_const_violations[const x = [1]\nx.push(2)-MOD001]`
- `unit/semantic/test_semantics.py::test_const_violations[const x = [1]\nx[0] = 2-MOD001]`
- `unit/semantic/test_semantics.py::test_const_violations[const x = [[1]]\nx[0][0] = 2-MOD001]`
- `unit/semantic/test_semantics.py::test_const_violations[const x-SYN020]`
- `unit/semantic/test_semantics.py::test_const_violations[container A { const v = 1 }\nA::v = 2-MOD002]`
- `unit/semantic/test_semantics.py::test_const_violations[struct P { const k = 0 }\nvar p = P()\np.k = 1-MOD002]`
- `unit/semantic/test_semantics.py::test_const_violations[struct S { var a : Long\nconst b : Long = 99 }\nvar s = S(b = 5)-MOD002]`

## SEM.functions — First-class functions, closures

Implementation: `instances.Function` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_o4_function_name_is_a_value`
- `conformance/test_approved_rules.py::test_o5_function_annotation`
- `conformance/test_approved_rules.py::test_o6_functions_passed_and_invoked_indirectly`
- `end_to_end/test_programs.py::test_program[closures]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn a() { }\nfn b() { }\na == b-false]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn f() -> Function { return __to_String }\nf()(3)-"3"]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn f() { fn g() { return 1 }\nreturn g }\nf()()-1]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn f() { return 1 }\nvar g : Function = f\ng()-1]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn f() { return 1 }\nvar g = f\ng()-1]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn f() { return f }\nf()()() == f-true]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn f() { var x = 1\nfn g() { return x }\nreturn g }\nvar h = f()\nh()-1]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn f() { var x = 1\nfn g() { x = x + 1\nreturn x }\nreturn g }\nvar h = f()\nh()\nh()-3]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn f(g : Function) { return g(1) }\nf(__to_String)-"1"]`
- `unit/semantic/test_semantics.py::test_first_class_functions[fn twice(h, x) { return h(h(x)) }\nfn inc(n) { return n + 1 }\ntwice(inc, 5)-7]`
- `unit/semantic/test_semantics.py::test_first_class_functions[var w = __writeln\nw == __writeln-true]`

## SEM.enforce — !pragma enforce mandatory annotations

Implementation: `parser.py, caller_macros.py` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[gcd_enforced]`
- `integration/test_pipeline.py::test_pragma_config_is_registered_per_file`
- `integration/test_pipeline.py::test_pragma_errors_win_over_parse_errors`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!allow-SYN095]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!enforce-SYN074]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!panic foo-SYN095]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!panic-SYN095]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma frobnicate-SYN080]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma optimize-SYN080]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma precision -1-SYN078]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma precision 13-SYN078]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma precision banana-SYN078]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma precision-SYN078]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma-SYN094]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!remember-SYN095]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[__writeln(1)\n!pragma enforce-SYN069]`
- `unit/runtime/test_variadic.py::test_enforce_mode_does_not_require_a_type_on_the_variadic`
- `unit/semantic/test_semantics.py::test_enforce_accepts_annotated_code[!pragma enforce\n!pragma enforce\n1-1]`
- `unit/semantic/test_semantics.py::test_enforce_accepts_annotated_code[!pragma enforce\nfn f(a : Long) -> Long { return a + 1 }\nf(1)-2]`
- `unit/semantic/test_semantics.py::test_enforce_accepts_annotated_code[!pragma enforce\nfor (var i : Long = 0; i < 2; i++) { }\n5-5]`
- `unit/semantic/test_semantics.py::test_enforce_accepts_annotated_code[!pragma enforce\nvar x : Long = 1\nx-1]`
- `unit/semantic/test_semantics.py::test_enforce_accepts_annotated_code[var x = 1\nx-1]`
- `unit/semantic/test_semantics.py::test_enforce_requires_annotations[!pragma enforce everything-SYN079]`
- `unit/semantic/test_semantics.py::test_enforce_requires_annotations[!pragma enforce\nconst x = 1-SYN075]`
- `unit/semantic/test_semantics.py::test_enforce_requires_annotations[!pragma enforce\nfn f(a : Long) { return a }-SYN077]`
- `unit/semantic/test_semantics.py::test_enforce_requires_annotations[!pragma enforce\nfn f(a) -> Long { return a }-SYN076]`
- `unit/semantic/test_semantics.py::test_enforce_requires_annotations[!pragma enforce\nfor (var i = 0; i < 1; i++) { }-SYN075]`
- `unit/semantic/test_semantics.py::test_enforce_requires_annotations[!pragma enforce\nvar x = 1-SYN075]`

## RUN.int_arith — Checked integer arithmetic

Implementation: `instances.NumericValue` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r4_1_add_sub_mul_overflow[(-9223372036854775807 - 1) - 1]`
- `conformance/test_approved_rules.py::test_r4_1_add_sub_mul_overflow[9223372036854775807 * 2]`
- `conformance/test_approved_rules.py::test_r4_1_add_sub_mul_overflow[9223372036854775807 + 1]`
- `stress/test_stress.py::test_five_thousand_declarations`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[((1 + 2) * (3 + 4)) - (5 * (6 - 7))-26]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[(-9223372036854775807 - 1) + 1--9223372036854775807]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[(2 + 3) * 4-20]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[+7-7]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[- -5-5]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[-5 + 2--3]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[-9223372036854775808--9223372036854775808]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10-55]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[1 + 2-3]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[10 - 4 - 3-3]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[2 * -3--6]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[2 + 3 * 4-14]`
- `unit/runtime/test_arithmetic.py::test_integer_arithmetic[9223372036854775807 - 1-9223372036854775806]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[(-9223372036854775807 - 1) - 1]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[-(-9223372036854775807 - 1)]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[128b]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[9223372036854775807 * 2]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[9223372036854775807 + 1]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[9223372036854775808]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[99999999999999999999]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[var x : Integer = 2147483647\nx + 1i]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[var x : Short = -128\n-x]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[var x : Short = 127\nx + 1b]`
- `unit/runtime/test_arithmetic.py::test_integer_overflow_is_mth001[var x : Single = 32767\nx + 1s]`
- `unit/runtime/test_arithmetic.py::test_list_scalar_operations[-[1, -2]-[-1, 2]]`
- `unit/runtime/test_arithmetic.py::test_list_scalar_operations[[1, 2] * 3-[3, 6]]`
- `unit/runtime/test_arithmetic.py::test_list_times_list_is_run111`
- `unit/runtime/test_arithmetic.py::test_mixed_width_promotes_before_checking`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099["a" - "b"]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099['a' + 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[(1, 2) + (3,)]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[1 + "a"]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[1 / inf]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[[1] + [2]]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[[1] - 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[__writeln + 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[inf - inf]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[nan + 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[none + 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[true * 3]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[true + 1]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[1 + 1.5-Double]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[5 / 2-Double]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Float = 1.0f\na + 1.0f-Float]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Float = 1.0f\nvar b : Integer = 1\na + b-Float]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Float = 1.0f\nvar b : Long = 1\na + b-Double]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Short = 1\na + 1-Long]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Short = 1\nvar b : Integer = 2\na + b-Integer]`
- `unit/types/test_annotations_runtime.py::test_result_types_follow_promotion[var a : Short = 1\nvar b : Short = 2\na + b-Short]`

## RUN.float_arith — Float arithmetic and overflow

Implementation: `instances.NumericValue` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r024_float_overflow_silently_became_inf[1e999]`
- `regression/test_fixed_defects.py::test_r024_float_overflow_silently_became_inf[cast(1e300, Float)]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[-0.0--0.0]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[0.1 + 0.2-0.30000000000000004]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[0.1f + 0.2f-0.3]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[1 + 0.5-1.5]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[1.0 - 3.0--2.0]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[1.0 / 3.0 * 3.0-1.0]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[1.5 + 2.25-3.75]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[1.5f + 1.5f-3.0]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[1e308 * 1-1e+308]`
- `unit/runtime/test_arithmetic.py::test_float_arithmetic[2.5 * 4-10.0]`
- `unit/runtime/test_arithmetic.py::test_float_overflow_is_mth001[-1e999]`
- `unit/runtime/test_arithmetic.py::test_float_overflow_is_mth001[1.7976931348623157e308 * 2]`
- `unit/runtime/test_arithmetic.py::test_float_overflow_is_mth001[1e308 + 1e308]`
- `unit/runtime/test_arithmetic.py::test_float_overflow_is_mth001[1e39f]`
- `unit/runtime/test_arithmetic.py::test_float_overflow_is_mth001[1e999]`
- `unit/runtime/test_arithmetic.py::test_float_overflow_is_mth001[var x : Double = 1e999]`
- `unit/runtime/test_arithmetic.py::test_float_overflow_is_mth001[var x : Float = 1e39]`
- `unit/runtime/test_arithmetic.py::test_float_overflow_is_mth001[var x = 1e308 * 10]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099["a" - "b"]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099['a' + 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[(1, 2) + (3,)]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[1 + "a"]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[1 / inf]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[[1] + [2]]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[[1] - 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[__writeln + 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[inf - inf]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[nan + 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[none + 1]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[true * 3]`
- `unit/runtime/test_arithmetic.py::test_unsupported_operand_types_are_run099[true + 1]`

## RUN.div — / (true), % (int div), ~ (remainder), zero checks

Implementation: `instances.NumericValue` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r4_3_min_div_minus_one`
- `end_to_end/test_programs.py::test_program[gcd_enforced]`
- `end_to_end/test_programs.py::test_program[tuples]`
- `unit/runtime/test_arithmetic.py::test_division_errors[(-9223372036854775807 - 1) % -1-MTH001]`
- `unit/runtime/test_arithmetic.py::test_division_errors[1 % 0-RUN100]`
- `unit/runtime/test_arithmetic.py::test_division_errors[1 / 0-RUN100]`
- `unit/runtime/test_arithmetic.py::test_division_errors[1 / 0.0-RUN100]`
- `unit/runtime/test_arithmetic.py::test_division_errors[1 ~ 0-RUN104]`
- `unit/runtime/test_arithmetic.py::test_division_errors[1.0 % 2-RUN101]`
- `unit/runtime/test_arithmetic.py::test_division_errors[1.0 / 0-RUN100]`
- `unit/runtime/test_arithmetic.py::test_division_errors[1.0 ~ 2-RUN103]`
- `unit/runtime/test_arithmetic.py::test_division_errors[5 % 2.0-RUN101]`
- `unit/runtime/test_arithmetic.py::test_division_family[(-9223372036854775807 - 1) / -1-9.223372036854776e+18]`
- `unit/runtime/test_arithmetic.py::test_division_family[(-9223372036854775807 - 1) ~ -1-0]`
- `unit/runtime/test_arithmetic.py::test_division_family[-7 % 2--3]`
- `unit/runtime/test_arithmetic.py::test_division_family[-7 / 2--3.5]`
- `unit/runtime/test_arithmetic.py::test_division_family[-7 ~ 2--1]`
- `unit/runtime/test_arithmetic.py::test_division_family[0 ~ 5-0]`
- `unit/runtime/test_arithmetic.py::test_division_family[4 / 2-2.0]`
- `unit/runtime/test_arithmetic.py::test_division_family[7 % -2--3]`
- `unit/runtime/test_arithmetic.py::test_division_family[7 % 2-3]`
- `unit/runtime/test_arithmetic.py::test_division_family[7 / 2-3.5]`
- `unit/runtime/test_arithmetic.py::test_division_family[7 ~ -2-1]`
- `unit/runtime/test_arithmetic.py::test_division_family[7 ~ 3-1]`

## RUN.power — ^ exponentiation

Implementation: `instances.NumericValue.power` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r4_2_power_overflow[10 ^ 400]`
- `conformance/test_approved_rules.py::test_r4_2_power_overflow[2 ^ 63]`
- `regression/test_fixed_defects.py::test_r021_complex_power_said_too_large`
- `unit/runtime/test_arithmetic.py::test_power[(-1) ^ 1000001--1]`
- `unit/runtime/test_arithmetic.py::test_power[(-2) ^ 3--8]`
- `unit/runtime/test_arithmetic.py::test_power[(-2) ^ 63--9223372036854775808]`
- `unit/runtime/test_arithmetic.py::test_power[(2 ^ 3) ^ 2-64]`
- `unit/runtime/test_arithmetic.py::test_power[-2 ^ 2--4]`
- `unit/runtime/test_arithmetic.py::test_power[0 ^ 0-1]`
- `unit/runtime/test_arithmetic.py::test_power[1 ^ 1000000-1]`
- `unit/runtime/test_arithmetic.py::test_power[2 ^ -1-0.5]`
- `unit/runtime/test_arithmetic.py::test_power[2 ^ 10-1024]`
- `unit/runtime/test_arithmetic.py::test_power[2 ^ 3 ^ 2-512]`
- `unit/runtime/test_arithmetic.py::test_power[2.0 ^ 3-8.0]`
- `unit/runtime/test_arithmetic.py::test_power[4 ^ -0.5-0.5]`
- `unit/runtime/test_arithmetic.py::test_power[4 ^ 0.5-2.0]`
- `unit/runtime/test_arithmetic.py::test_power_errors[(-1) ^ 0.5-MTH002]`
- `unit/runtime/test_arithmetic.py::test_power_errors[(-2) ^ 64-MTH001]`
- `unit/runtime/test_arithmetic.py::test_power_errors[(-8) ^ (1 / 3)-MTH002]`
- `unit/runtime/test_arithmetic.py::test_power_errors[0 ^ -1-RUN105]`
- `unit/runtime/test_arithmetic.py::test_power_errors[0.0 ^ -1-RUN105]`
- `unit/runtime/test_arithmetic.py::test_power_errors[10 ^ 400-MTH001]`
- `unit/runtime/test_arithmetic.py::test_power_errors[2 ^ 1000-MTH001]`
- `unit/runtime/test_arithmetic.py::test_power_errors[2 ^ 63-MTH001]`
- `unit/runtime/test_arithmetic.py::test_power_errors[2.0 ^ 10000-MTH001]`

## RUN.compare — Comparison domains

Implementation: `instances.Value._domain_mismatch` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r1_10_char_and_string_differ`
- `conformance/test_approved_rules.py::test_r1_1_cross_domain_comparison_raises['a' == "a"]`
- `conformance/test_approved_rules.py::test_r1_1_cross_domain_comparison_raises[1 < "a"]`
- `conformance/test_approved_rules.py::test_r1_1_cross_domain_comparison_raises[[1] == 1]`
- `conformance/test_approved_rules.py::test_r1_1_cross_domain_comparison_raises[none == 1]`
- `conformance/test_approved_rules.py::test_r1_2_ordering_only_for_numeric_text_char[(1,) > (0,)]`
- `conformance/test_approved_rules.py::test_r1_2_ordering_only_for_numeric_text_char[[1] < [2]]`
- `conformance/test_approved_rules.py::test_r1_2_ordering_only_for_numeric_text_char[none <= none]`
- `conformance/test_approved_rules.py::test_r1_3_bool_is_numeric[1 == true]`
- `conformance/test_approved_rules.py::test_r1_3_bool_is_numeric[2 > true]`
- `conformance/test_approved_rules.py::test_r1_3_bool_is_numeric[false < 1]`
- `conformance/test_approved_rules.py::test_r1_4_nan_poison[nan != nan-true]`
- `conformance/test_approved_rules.py::test_r1_4_nan_poison[nan < 5-false]`
- `conformance/test_approved_rules.py::test_r1_4_nan_poison[nan == nan-false]`
- `conformance/test_approved_rules.py::test_r1_5_inf[inf <= inf-true]`
- `conformance/test_approved_rules.py::test_r1_5_inf[inf == -inf-false]`
- `conformance/test_approved_rules.py::test_r1_6_array_and_list_share_a_domain`
- `conformance/test_approved_rules.py::test_r1_7_structural_cycle_safe_struct_equality`
- `conformance/test_approved_rules.py::test_r1_8_identity_for_callables_and_errors`
- `conformance/test_approved_rules.py::test_r1_9_is_aliases_equality`
- `end_to_end/test_programs.py::test_program[error_handling]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors['a' == "a"-CMP004]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[(1,) < (2,)-CMP005]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[1 < "a"-CMP004]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[[1] < [2]-CMP005]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[[1] == (1,)-CMP004]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[[1] == 1-CMP004]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[__writeln < __writeln-CMP005]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[__writeln == 1-CMP004]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[fn f() { }\nf == 1-CMP004]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[none < 1-CMP004]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[none < none-CMP005]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[none == 1-CMP004]`
- `unit/runtime/test_comparisons_logic.py::test_comparison_errors[struct P { var x = 0 }\nP() < P()-CMP005]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons["B" < "a"-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons["a" < "b"-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons["a" == "a"-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons["a" is "b"-false]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons['a' < 'b'-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons['a' == 'a'-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[(1, 2) == (1, 2)-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[(1,) != (2,)-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[-inf < -1e308-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[0.1f == 0.1-false]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[1 != 1-false]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[1 < 2-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[1 == 1-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[1 == 1.0-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[1 == true-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[1 is 1-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[1.0f == 1.0D-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[1.5 > 1-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[2 <= 2-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[2 > true-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[3 > 4-false]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[4 >= 5-false]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[[1, 2] == [1, 2]-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[[1] == [2]-false]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[false < 1-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[inf <= inf-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[inf == -inf-false]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[inf == inf-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[inf > 1e308-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[nan != nan-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[nan < 5-false]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[nan == nan-false]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[none == none-true]`
- `unit/runtime/test_comparisons_logic.py::test_comparisons[var a : Long[] = [1]\na == [1]-true]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[__writeln == __write-false]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[__writeln == __writeln-true]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[fn f() { }\nf == __writeln-false]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[fn f() { }\nf == f-true]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[fn f() { }\nfn g() { }\nf == g-false]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[struct P { var x = 0 }\nP() == P()-true]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[struct P { var x = 0 }\nP(x = 1) == P(x = 2)-false]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[struct P { var x = 0 }\nstruct Q { var x = 0 }\nP() == Q()-false]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[struct P { var x = 0 }\nvar p = P()\np.x = p\np == p-true]`
- `unit/runtime/test_comparisons_logic.py::test_structural_and_identity_equality[var r = false\ntry { 1 / 0 } catch (Error e) { r = e == e }\nr-true]`

## RUN.truthiness — Truthiness and not

Implementation: `instances.*.true_` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r2_1_to_r2_3_collection_truthiness[if () then 1 else 2-2]`
- `conformance/test_approved_rules.py::test_r2_1_to_r2_3_collection_truthiness[if (1, 2) then 1 else 2-1]`
- `conformance/test_approved_rules.py::test_r2_1_to_r2_3_collection_truthiness[if [1] then 1 else 2-1]`
- `conformance/test_approved_rules.py::test_r2_1_to_r2_3_collection_truthiness[if [] then 1 else 2-2]`
- `conformance/test_approved_rules.py::test_r2_1_to_r2_3_collection_truthiness[struct P { var x = 0 }\nif P() then 1 else 2-1]`
- `conformance/test_approved_rules.py::test_r2_4_not_negates_truthiness[not "a"-false]`
- `conformance/test_approved_rules.py::test_r2_4_not_negates_truthiness[not 0-true]`
- `conformance/test_approved_rules.py::test_r2_4_not_negates_truthiness[not 1-false]`
- `conformance/test_approved_rules.py::test_r2_4_not_negates_truthiness[not [1]-false]`
- `conformance/test_approved_rules.py::test_r2_4_not_negates_truthiness[not []-true]`
- `conformance/test_approved_rules.py::test_r2_4_not_negates_truthiness[not none-true]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not ""-true]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not "a"-false]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not ()-true]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not 0-true]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not 1-false]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not [1]-false]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not []-true]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not __writeln-false]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not none-true]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not not 5-true]`
- `unit/runtime/test_comparisons_logic.py::test_not_follows_truthiness[not true-false]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[""-False]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if["a"-True]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[()-False]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[(1, 2)-True]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[-1-True]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[0-False]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[0.0-False]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[1-True]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[[1]-True]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[[]-False]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[__writeln-True]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[false-False]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[inf-True]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[none-False]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[struct E { }\nE()-False]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[struct P { var x = 0 }\nP()-True]`
- `unit/runtime/test_comparisons_logic.py::test_truthiness_in_if[true-True]`

## RUN.logic — and/or short-circuit (Bool operands)

Implementation: `interpreter.visit_short_circuit` · status: implemented · classification: **fully tested**

- `unit/runtime/test_comparisons_logic.py::test_and_or[1 < 2 and 2 < 3-true]`
- `unit/runtime/test_comparisons_logic.py::test_and_or[false and (1 / 0 == 1)-false]`
- `unit/runtime/test_comparisons_logic.py::test_and_or[false or false-false]`
- `unit/runtime/test_comparisons_logic.py::test_and_or[false or true-true]`
- `unit/runtime/test_comparisons_logic.py::test_and_or[true and false-false]`
- `unit/runtime/test_comparisons_logic.py::test_and_or[true and true-true]`
- `unit/runtime/test_comparisons_logic.py::test_and_or[true or (1 / 0 == 1)-true]`
- `unit/runtime/test_comparisons_logic.py::test_and_or[true or false and false-true]`
- `unit/runtime/test_comparisons_logic.py::test_and_or_require_bool_operands[0 or true-CMP003]`
- `unit/runtime/test_comparisons_logic.py::test_and_or_require_bool_operands[1 and 2-CMP002]`
- `unit/runtime/test_comparisons_logic.py::test_and_or_require_bool_operands[[] or 1-CMP003]`
- `unit/runtime/test_comparisons_logic.py::test_and_or_require_bool_operands[false or 1-CMP003]`
- `unit/runtime/test_comparisons_logic.py::test_and_or_require_bool_operands[true and 1-CMP002]`
- `unit/runtime/test_comparisons_logic.py::test_short_circuit_skips_side_effects`

## RUN.strings — String/Char operations

Implementation: `instances.String/Char` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[strings]`
- `stress/test_stress.py::test_megabyte_string`
- `unit/runtime/test_arrays_and_more.py::test_more_conversion_errors['a' * 3-RUN099]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversion_errors[cast("ab", Char)-RUN137]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast("a", Char)-'a']`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast('a', String)-"a"]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(1.5, Bool)-true]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(65, Char)-'A']`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(inf, Double)-inf]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(nan, Double)-nan]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(nan, Float).type-"Float"]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[cast(true, Double)-1.0]`
- `unit/runtime/test_arrays_and_more.py::test_more_conversions[var c : Char = 'a'\nc + 'b'-"ab"]`
- `unit/runtime/test_collections_strings.py::test_string_errors["a" * -1-RUN107]`
- `unit/runtime/test_collections_strings.py::test_string_errors["a" * 1000000000000-MTH001]`
- `unit/runtime/test_collections_strings.py::test_string_errors["a" * 2.5-RUN108]`
- `unit/runtime/test_collections_strings.py::test_string_errors["a" * true-RUN108]`
- `unit/runtime/test_collections_strings.py::test_string_errors["abc"["a"..]-RUN021]`
- `unit/runtime/test_collections_strings.py::test_string_errors["abc"[-10]-RUN011]`
- `unit/runtime/test_collections_strings.py::test_string_errors["abc"[10]-RUN011]`
- `unit/runtime/test_collections_strings.py::test_string_errors["x".foo()-RUN022]`
- `unit/runtime/test_collections_strings.py::test_string_errors["x".foo-RUN010]`
- `unit/runtime/test_collections_strings.py::test_string_errors["x".length()-RUN022]`
- `unit/runtime/test_collections_strings.py::test_string_errors[-"a"-RUN003]`
- `unit/runtime/test_collections_strings.py::test_string_errors[var s = "abc"\ns[0] = 'z'-RUN013]`
- `unit/runtime/test_collections_strings.py::test_string_operations["".size-0]`
- `unit/runtime/test_collections_strings.py::test_string_operations["ab" * 0-""]`
- `unit/runtime/test_collections_strings.py::test_string_operations["ab" * 3-"ababab"]`
- `unit/runtime/test_collections_strings.py::test_string_operations["ab" + "cd"-"abcd"]`
- `unit/runtime/test_collections_strings.py::test_string_operations["abc".length-3]`
- `unit/runtime/test_collections_strings.py::test_string_operations["abc"[-1]-'c']`
- `unit/runtime/test_collections_strings.py::test_string_operations["abc"[..1]-"a"]`
- `unit/runtime/test_collections_strings.py::test_string_operations["abc"[0..2]-"ab"]`
- `unit/runtime/test_collections_strings.py::test_string_operations["abc"[0]-'a']`
- `unit/runtime/test_collections_strings.py::test_string_operations["abc"[1..]-"bc"]`
- `unit/runtime/test_collections_strings.py::test_string_operations["abc"[2..0]-""]`
- `unit/runtime/test_collections_strings.py::test_string_operations["h\xe9llo".length-5]`
- `unit/runtime/test_collections_strings.py::test_string_operations["n=" + 5-"n=5"]`
- `unit/runtime/test_collections_strings.py::test_string_operations["x" + 1.5-"x1.5"]`
- `unit/runtime/test_collections_strings.py::test_string_operations["x" + true-"xtrue"]`
- `unit/runtime/test_collections_strings.py::test_string_operations['a' + 'b'-"ab"]`
- `unit/runtime/test_collections_strings.py::test_string_operations[3 * "ab"-"ababab"]`

## RUN.lists — Lists: index, slice, methods, auto-grow

Implementation: `instances.List, interpreter` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[bubble_sort]`
- `end_to_end/test_programs.py::test_program[sieve]`
- `integration/test_pipeline.py::test_features_compose`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_kept_unsupported_elements[-[1, "a"]-RUN003]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_kept_unsupported_elements[[1, "a"] / 2-RUN099]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_kept_unsupported_elements[[1, 2] * [3, true]-RUN099]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_kept_unsupported_elements[[none] / 2-RUN099]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_kept_unsupported_elements[[true] * 2-RUN099]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_on_valid_elements_unchanged[-[1, [2, 3]]-[-1, [-2, -3]]]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_on_valid_elements_unchanged[-[inf, 2]-[-inf, -2]]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_on_valid_elements_unchanged[[1, 2] * ["a", "b"]-["a", "bb"]]`
- `regression/test_fixed_defects.py::test_r032_elementwise_ops_on_valid_elements_unchanged[var a : Double[] = [1.5, 2.0]\n(-a).type-"Array"]`
- `stress/test_stress.py::test_auto_grow_to_the_limit`
- `stress/test_stress.py::test_twenty_thousand_element_list`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_errors[[1, 2] * [1, 2, 3]-RUN111]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_errors[[1, 2] / [1, 2]-RUN113]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_errors[[4, 6] / 0-RUN100]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_operations[[1, "a"] * 2-[2, "aa"]]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_operations[[1, 2] * 2.5-[2.5, 5.0]]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_operations[[1, 2] * [3, 4]-[3, 8]]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_operations[[1, [2, 4]] / 2-[0.5, [1.0, 2.0]]]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_operations[[4, 6] / 2-[2.0, 3.0]]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_operations[var a : Long[] = [4, 6]\na * 2-[8, 12]]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_operations[var a : Long[] = [4, 6]\na / 2-[2.0, 3.0]]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_reports_unsupported_elements[-[1, "a"]-RUN003]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_reports_unsupported_elements[-[1, [2, true]]-RUN003]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_reports_unsupported_elements[[1, "a"] / 2-RUN099]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_reports_unsupported_elements[[none] / 2-RUN099]`
- `unit/runtime/test_arrays_and_more.py::test_elementwise_reports_unsupported_elements[[true] * 2-RUN099]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[const a = [1, 2]\na.delete(0)-MOD001]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[const a = [1, 2]\na.drop(0, 1)-MOD001]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var a : Long[] = [1]\na[0] = 1.5-RUN118]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var a = [1, 2, 3]\na.delete("x")-RUN021]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var a = [1, 2, 3]\na.delete(5)-RUN110]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var a = [1, 2, 3]\na.swap(1, 7)-RUN110]`
- `unit/runtime/test_arrays_and_more.py::test_typed_array_and_method_errors[var t : Tuple(2 : Long[]) = ([1], ["a"])-RUN118]`
- `unit/runtime/test_collections_strings.py::test_auto_grow_limit_is_exclusive_of_one_million_and_one`
- `unit/runtime/test_collections_strings.py::test_list_errors[[1].foo-RUN010]`
- `unit/runtime/test_collections_strings.py::test_list_errors[[1]["a"]-RUN021]`
- `unit/runtime/test_collections_strings.py::test_list_errors[[1][-5]-RUN011]`
- `unit/runtime/test_collections_strings.py::test_list_errors[[1][0][0]-RUN012]`
- `unit/runtime/test_collections_strings.py::test_list_errors[[1][1.5]-RUN021]`
- `unit/runtime/test_collections_strings.py::test_list_errors[[1][5]-RUN011]`
- `unit/runtime/test_collections_strings.py::test_list_errors[[1][none]-RUN021]`
- `unit/runtime/test_collections_strings.py::test_list_errors[[1][true]-RUN021]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var l = [1, 2, 3]\nl.push(9, 5)-RUN109]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var l = [1]\nl.append()-RUN023]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var l = [1]\nl.pop()-RUN022]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var l = [1]\nl.push()-RUN023]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var l = [1]\nl.push(1, 2, 3)-RUN023]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var l = [1]\nl.sort()-RUN022]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var x = 5\nx.push(1)-RUN022]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var x = [1, 2, 3]\nx[-10] = 1-RUN110]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var x = [1, 2, 3]\nx[2000000] = 1-RUN110]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var x = [1]\nx.length = 5-RUN153]`
- `unit/runtime/test_collections_strings.py::test_list_errors[var x = [1]\nx[0][0] = 1-RUN014]`
- `unit/runtime/test_collections_strings.py::test_list_operations[[1, "a", true, none, [2]]-[1, "a", true, none, [2]]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[[]-[]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3, 4]\nl.drop(1, 3)\nl-[1, 4]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3, 4]\nvar d = l.drop(1, 3)\nd-[2, 3]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3]\nl.delete(0)\nl-[2, 3]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3]\nl.length-3]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3]\nl[-100..100]-[1, 2, 3]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3]\nl[-1]-3]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3]\nl[0] + l[2]-4]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3]\nl[1..]-[2, 3]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3]\nl[10] = 1\nl.length-11]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3]\nl[1] = 9\nl-[1, 9, 3]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 2, 3]\nl[5] = 1\nl-[1, 2, 3, none, none, 1]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1, 3]\nl.push(2, 1)\nl-[1, 2, 3]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1]\nl.append(2)\nl-[1, 2]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1]\nl.push(2)\nl-[1, 2]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [1]\nvar r = l.push(2)\nr-none]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = [[1, 2], [3]]\nl[0][1]-2]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var l = []\nl[0][0][0] = 1\nl-[[[1]]]]`
- `unit/runtime/test_collections_strings.py::test_list_operations[var x = [1]\nx.push(x)\nx-[1, [1]]]`
- `unit/runtime/test_collections_strings.py::test_swap`

## RUN.tuples — Tuples: index, slice, immutability

Implementation: `instances.Tuple` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[tuples]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[const a, b = 2\na * b-4]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[var a, b : Long = 5\na + b-10]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[var a, b : Long\na + b-0]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[var a, b = (1, "x")\nb-"x"]`
- `unit/runtime/test_arrays_and_more.py::test_multi_declarations[var a, b, c = (1, 2, 3)\na + b + c-6]`
- `unit/runtime/test_collections_strings.py::test_tuple_errors[(1, 2) * 2-RUN099]`
- `unit/runtime/test_collections_strings.py::test_tuple_errors[(1, 2, 3)[5]-RUN011]`
- `unit/runtime/test_collections_strings.py::test_tuple_errors[var a, b = (1, 2, 3)-ASN007]`
- `unit/runtime/test_collections_strings.py::test_tuple_errors[var a, b, c = (1, 2)-ASN007]`
- `unit/runtime/test_collections_strings.py::test_tuple_errors[var t = (1, 2)\nt.push(3)-RUN139]`
- `unit/runtime/test_collections_strings.py::test_tuple_errors[var t = (1, 2)\nt[0] = 5-RUN139]`
- `unit/runtime/test_collections_strings.py::test_tuple_operations[()-()]`
- `unit/runtime/test_collections_strings.py::test_tuple_operations[(1, 2).length-2]`
- `unit/runtime/test_collections_strings.py::test_tuple_operations[(1, 2).type-"Tuple"]`
- `unit/runtime/test_collections_strings.py::test_tuple_operations[(1, 2, 3)[-1]-3]`
- `unit/runtime/test_collections_strings.py::test_tuple_operations[(1, 2, 3)[0..2]-(1, 2)]`
- `unit/runtime/test_collections_strings.py::test_tuple_operations[(1, 2, 3)[1]-2]`
- `unit/runtime/test_collections_strings.py::test_tuple_operations[(1,)-(1)]`
- `unit/runtime/test_collections_strings.py::test_tuple_operations[fn f() { return 1, 2 }\nvar t = f()\nt[1]-2]`
- `unit/runtime/test_collections_strings.py::test_tuple_operations[var a, b = (1, 2)\na + b-3]`

## RUN.props — .length/.size/.type properties

Implementation: `interpreter.visit_PropertyAccessNode` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r022_property_assignment_said_not_indexable`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties["s".type-"String"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties['c'.type-"Char"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[(1, 2, 3).size-3]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[1.5f.type-"Float"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[5.type-"Long"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[5b.type-"Short"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[[1, 2].size-2]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[[1].type-"List"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[__writeln.type-"Function"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[fn f() { }\nf.type-"Function"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[inf.type-"Inf"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[nan.type-"NaN"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[none.type-"Empty"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[struct Pt { var x : Long }\nPt.type-"StructDefinition"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[true.type-"Bool"]`
- `unit/runtime/test_collections_strings.py::test_type_and_size_properties[var a : Long[] = [1]\na.type-"Array"]`
- `unit/runtime/test_collections_strings.py::test_unknown_property_is_run010['a'.x]`
- `unit/runtime/test_collections_strings.py::test_unknown_property_is_run010[1.b]`
- `unit/runtime/test_collections_strings.py::test_unknown_property_is_run010[__writeln.x]`
- `unit/runtime/test_collections_strings.py::test_unknown_property_is_run010[nan.x]`
- `unit/runtime/test_collections_strings.py::test_unknown_property_is_run010[none.x]`
- `unit/runtime/test_collections_strings.py::test_unknown_property_is_run010[true.x]`

## RUN.increment — ++ / -- (prefix and postfix)

Implementation: `interpreter.visit_IncrementNode` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r4_4_increment_overflow`
- `unit/runtime/test_collections_strings.py::test_increment[var i = 0\nwhile i < 5 { i++ }\ni-5]`
- `unit/runtime/test_collections_strings.py::test_increment[var x : Short = 126\nx++\nx-127]`
- `unit/runtime/test_collections_strings.py::test_increment[var x = 1\n++x\nx-2]`
- `unit/runtime/test_collections_strings.py::test_increment[var x = 1\n--x\nx-0]`
- `unit/runtime/test_collections_strings.py::test_increment[var x = 1\nx++\nx++\n++x\n--x\nx-3]`
- `unit/runtime/test_collections_strings.py::test_increment[var x = 1\nx++\nx-2]`
- `unit/runtime/test_collections_strings.py::test_increment[var x = 1\nx--\nx-0]`
- `unit/runtime/test_collections_strings.py::test_increment_errors[const c = 1\nc++-MOD002]`
- `unit/runtime/test_collections_strings.py::test_increment_errors[var f = 1.5\nf++-RUN005]`
- `unit/runtime/test_collections_strings.py::test_increment_errors[var l = [1]\nl++-RUN005]`
- `unit/runtime/test_collections_strings.py::test_increment_errors[var n = none\nn++-RUN005]`
- `unit/runtime/test_collections_strings.py::test_increment_errors[var s = "a"\ns++-RUN005]`
- `unit/runtime/test_collections_strings.py::test_increment_errors[var x : Short = -128\nx---MTH001]`
- `unit/runtime/test_collections_strings.py::test_increment_errors[var x : Short = 127\nx++-MTH001]`
- `unit/runtime/test_collections_strings.py::test_increment_errors[var x = 9223372036854775807\nx++-MTH001]`
- `unit/runtime/test_collections_strings.py::test_increment_errors[y++-ASN003]`

## RUN.control — Executing if/while/do/for, break/continue

Implementation: `interpreter.py` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[fibonacci]`
- `end_to_end/test_programs.py::test_program[sieve]`
- `stress/test_stress.py::test_quarter_million_loop_iterations`
- `unit/runtime/test_collections_strings.py::test_control_flow[fn f() { for (var i = 0; i < 5; i++) { if i == 2 then return i } }\nf()-2]`
- `unit/runtime/test_collections_strings.py::test_control_flow[if false then 1 else 2-2]`
- `unit/runtime/test_collections_strings.py::test_control_flow[if true then 1 else 2-1]`
- `unit/runtime/test_collections_strings.py::test_control_flow[pass-none]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var i = 0\ndo { i++ } while (i < 3)\ni-3]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var i = 0\nfor (i = 0; i < 3; i++) { }\ni-3]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var i = 0\nvar s = 0\nwhile i < 5 { i++\nif i == 2 { continue }\ns = s + i }\ns-13]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var i = 10\ndo { i++ } while (i < 3)\ni-11]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var n = 0\nwhile n < 10 { n++ }\nn-10]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var n = 0\nwhile true { n++\nif n == 3 { break } }\nn-3]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var s = ""\nfor (var r = 0; r < 2; r++) { for (var c = 0; c < 3; c++) { s = s + c } }\ns-"012012"]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var s = 0\nfor (var i = 0; i < 10; i++) { if i == 5 { break }\ns = s + i }\ns-10]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var s = 0\nfor (var i = 1; i <= 4; i++) { s = s + i }\ns-10]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var s = 85\nvar g = ""\nif (s >= 90) { g = "A" } elif (s >= 80) { g = "B" } else { g = "C" }\ng-"B"]`
- `unit/runtime/test_collections_strings.py::test_control_flow[var x = if false then 1\nx-none]`
- `unit/runtime/test_collections_strings.py::test_control_flow[while false { }-none]`
- `unit/runtime/test_collections_strings.py::test_control_flow_errors[break-RUN024]`
- `unit/runtime/test_collections_strings.py::test_control_flow_errors[continue-RUN025]`
- `unit/runtime/test_collections_strings.py::test_control_flow_errors[fn f() { break }\nf()-RUN024]`
- `unit/runtime/test_collections_strings.py::test_control_flow_errors[for (var i : Short = 0; i < 200; i++) { }-MTH001]`
- `unit/runtime/test_collections_strings.py::test_control_flow_errors[for (var i = 0; 1 / 0; i++) { }-RUN100]`
- `unit/runtime/test_collections_strings.py::test_control_flow_errors[for (var i = 0; i < 1; 1 / 0) { }-RUN100]`
- `unit/runtime/test_collections_strings.py::test_control_flow_errors[if true { break }-RUN024]`
- `unit/runtime/test_collections_strings.py::test_control_flow_errors[return 1-RUN008]`
- `unit/runtime/test_collections_strings.py::test_control_flow_errors[while true { fn g() { break }\ng() }-RUN024]`
- `unit/runtime/test_collections_strings.py::test_for_loop_side_effects_and_order`

## RUN.functions — Calls, defaults, named args, returns, recursion

Implementation: `instances.Function` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[bank_structs]`
- `end_to_end/test_programs.py::test_program[closures]`
- `end_to_end/test_programs.py::test_program[fibonacci]`
- `integration/test_pipeline.py::test_features_compose`
- `integration/test_pipeline.py::test_session_context_persists_definitions`
- `regression/test_fixed_defects.py::test_r020_not_a_function_leaked_ast_text`
- `stress/test_stress.py::test_long_session`
- `stress/test_stress.py::test_recursion_up_to_the_call_limit`
- `stress/test_stress.py::test_two_thousand_functions`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn even(n) { if n == 0 then return true\nreturn odd(n - 1) }\nfn odd(n) { if n == 0 then return false\nreturn even(n - 1) }\neven(10)-true]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f() -> Long { return 1 }\nf()-1]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f() { return 1, 2 }\nf()-(1, 2)]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f() { return }\nf()-none]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f() { }\nf()-none]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f(a : Short) { return a }\nf(10)-10]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f(a = 1, b) { return b }\nf(b = 2)-2]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f(a, b = 10) { return a + b }\nf(1)-11]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f(a, b) { return a - b }\nf(5, 3)-2]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f(a, b) { return a - b }\nf(b = 3, a = 5)-2]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f(n) { if n == 0 then return 0\nreturn f(n - 1) }\nf(499)-0]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn f(x : Long[]) { x.push(1)\nreturn x }\nvar a = [0]\nf(a)-[0, 1]]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn fact(n) { if n <= 1 then return 1\nreturn n * fact(n - 1) }\nfact(20)-2432902008176640000]`
- `unit/runtime/test_functions_structs.py::test_function_calls[fn fib(n) { if n < 2 then return n\nreturn fib(n - 1) + fib(n - 2) }\nfib(15)-610]`
- `unit/runtime/test_functions_structs.py::test_function_calls[function f(x) { return x * 2 }\nf(21)-42]`
- `unit/runtime/test_functions_structs.py::test_function_errors[1(2)-RUN152]`
- `unit/runtime/test_functions_structs.py::test_function_errors[__writeln(1)(2)-RUN152]`
- `unit/runtime/test_functions_structs.py::test_function_errors[__writeln(x = 1)-RUN142]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn base2() -> Long { return 1 }\nbase2 = 5-ASN005]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f() -> Long { return }\nf()-RUN028]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f() -> Long { }\nf()-RUN028]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f() -> Long[] { return [1, "a"] }\nf()-RUN118]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(a : Long) -> String { return a }\nf(1)-RUN123]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(a = f()) { return a }\nf()-RUN007]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(a = g()) { return a }\nf()-ASN003]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(a) { return a }\nf()-RUN122]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(a) { return a }\nf(1, 2)-RUN122]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(a) { return a }\nf(a = 1, a = 2)-RUN143]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(a) { return a }\nf(b = 1)-RUN142]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(a, b) { return a }\nf(a = 1, 2)-RUN141]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(n : Double) { return n }\nf(10)-ASN005]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(n : Short) { return n }\nf(1000)-ASN005]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(n) { return f(n) }\nf(1)-RUN007]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn f(x, y) { return x }\nf(10, x = 20)-RUN143]`
- `unit/runtime/test_functions_structs.py::test_function_errors[fn g(x : Long) -> Long { if (x > 0) { return 1 } }-RUN028]`
- `unit/runtime/test_functions_structs.py::test_function_errors[var x = 1\nx(2)-RUN006]`
- `unit/runtime/test_variadic.py::test_non_variadic_functions_still_reject_surplus_arguments[fn f() {}\nf(1)-RUN122]`
- `unit/runtime/test_variadic.py::test_non_variadic_functions_still_reject_surplus_arguments[fn f(a) {}\nf(1, 2)-RUN122]`

## RUN.variadic — Variadic binding (List / T[]), name-only params, spread expansion

Implementation: `instances.Function._bind_arguments, _build_variadic, interpreter._expand_spread` · status: implemented · classification: **fully tested**

- `unit/runtime/test_variadic.py::test_container_methods_can_be_variadic`
- `unit/runtime/test_variadic.py::test_enforce_mode_does_not_require_a_type_on_the_variadic`
- `unit/runtime/test_variadic.py::test_fixed_parameters_bind_before_the_variadic[log("INFO", "a", 1)-INFO ["a", 1]\n]`
- `unit/runtime/test_variadic.py::test_fixed_parameters_bind_before_the_variadic[log("WARN")-WARN []\n]`
- `unit/runtime/test_variadic.py::test_fixed_parameters_bind_before_the_variadic[log(level = "X")-X []\n]`
- `unit/runtime/test_variadic.py::test_fixed_variadic_and_name_only_parameters_together`
- `unit/runtime/test_variadic.py::test_name_only_parameter_errors[!pragma enforce\nfn f(xs..., sep) -> Empty {}-SYN076]`
- `unit/runtime/test_variadic.py::test_name_only_parameter_errors[fn f(xs..., sep = " ") {}\nf(1, bogus = 2)-RUN142]`
- `unit/runtime/test_variadic.py::test_name_only_parameter_errors[fn f(xs..., sep = " ") {}\nf(1, sep = ",", 2)-RUN141]`
- `unit/runtime/test_variadic.py::test_name_only_parameter_errors[fn f(xs..., sep = " ") {}\nf(sep = 1, sep = 2)-RUN143]`
- `unit/runtime/test_variadic.py::test_name_only_parameter_errors[fn tag(parts..., label : String) {}\ntag(1, 2)-RUN155]`
- `unit/runtime/test_variadic.py::test_parameters_after_the_variadic_are_name_only[show(1, 2)-[1, 2]| \n]`
- `unit/runtime/test_variadic.py::test_parameters_after_the_variadic_are_name_only[show(1, 2, sep = ", ")-[1, 2]|, \n]`
- `unit/runtime/test_variadic.py::test_parameters_after_the_variadic_are_name_only[show(1, tag = "x", sep = ";")-x[1]|;\n]`
- `unit/runtime/test_variadic.py::test_parameters_after_the_variadic_are_name_only[show(sep = "/", tag = "T")-T[]|/\n]`
- `unit/runtime/test_variadic.py::test_required_name_only_parameter_binds_by_name`
- `unit/runtime/test_variadic.py::test_spread_elements_are_copied_into_the_callee`
- `unit/runtime/test_variadic.py::test_spread_errors[fn add(a, b) {}\nadd([1, 2, 3]...)-RUN122]`
- `unit/runtime/test_variadic.py::test_spread_errors[fn f(a, xs...) {}\nf(a = 1, [2]...)-RUN141]`
- `unit/runtime/test_variadic.py::test_spread_errors[fn f(ns... : Short) {}\nvar ls = [1, 2]\nf(ls...)-ASN005]`
- `unit/runtime/test_variadic.py::test_spread_errors[fn f(xs...) {}\nf("abc"...)-RUN156]`
- `unit/runtime/test_variadic.py::test_spread_errors[fn f(xs...) {}\nf(5...)-RUN156]`
- `unit/runtime/test_variadic.py::test_spread_errors[var xs = [1]\nvar y = xs...-SYN034]`
- `unit/runtime/test_variadic.py::test_spread_expands_into_positional_arguments[show((7, 8)...)-[7, 8]]`
- `unit/runtime/test_variadic.py::test_spread_expands_into_positional_arguments[show(1, xs..., 4)-[1, 2, 3, 4]]`
- `unit/runtime/test_variadic.py::test_spread_expands_into_positional_arguments[show([]...)-[]]`
- `unit/runtime/test_variadic.py::test_spread_expands_into_positional_arguments[show(cast_arr...)-[5, 6]]`
- `unit/runtime/test_variadic.py::test_spread_expands_into_positional_arguments[show(xs..., xs...)-[2, 3, 2, 3]]`
- `unit/runtime/test_variadic.py::test_spread_forwards_a_variadic_and_its_name_only_settings`
- `unit/runtime/test_variadic.py::test_spread_works_for_every_kind_of_call[fn add(a, b) { return a + b }\nvar p = [2, 3]\nadd(p...)-5]`
- `unit/runtime/test_variadic.py::test_spread_works_for_every_kind_of_call[struct P { var x = 0\nvar y = 0 }\nvar a = [4, 5]\nP(a...).y-5]`
- `unit/runtime/test_variadic.py::test_spread_works_for_every_kind_of_call[var l = [1]\nvar args = [9, 0]\nl.push(args...)\nl-[9, 1]]`
- `unit/runtime/test_variadic.py::test_spread_works_for_every_kind_of_call[var xs = [1, 2]\n__format("{}-{}", xs...)-"1-2"]`
- `unit/runtime/test_variadic.py::test_typed_variadic_collects_into_a_typed_array[sum()-0]`
- `unit/runtime/test_variadic.py::test_typed_variadic_collects_into_a_typed_array[sum(1, 2, 3)-6]`
- `unit/runtime/test_variadic.py::test_typed_variadic_element_rules[fn f(fs... : Function) { return fs.type }\nf(__writeln)-"List"]`
- `unit/runtime/test_variadic.py::test_typed_variadic_element_rules[fn f(xs... : Double) { return xs }\nf(1.5, 2.0)-[1.5, 2.0]]`
- `unit/runtime/test_variadic.py::test_typed_variadic_element_rules[fn f(xs... : Long) { return xs.type }\nf(1)-"Array"]`
- `unit/runtime/test_variadic.py::test_typed_variadic_element_rules[fn f(xs... : Long[]) { return xs }\nf([1], [2, 3])-[[1], [2, 3]]]`
- `unit/runtime/test_variadic.py::test_typed_variadic_element_rules[fn f(xs... : Short) { return xs[0].type }\nf(1, 2)-"Short"]`
- `unit/runtime/test_variadic.py::test_typed_variadic_element_rules[fn f(xs... : String) { return xs }\nf("a", "b")-["a", "b"]]`
- `unit/runtime/test_variadic.py::test_untyped_variadic_can_be_reassigned_like_an_untyped_parameter`
- `unit/runtime/test_variadic.py::test_untyped_variadic_collects_arguments_into_a_list[show()-[]]`
- `unit/runtime/test_variadic.py::test_untyped_variadic_collects_arguments_into_a_list[show().type-"List"]`
- `unit/runtime/test_variadic.py::test_untyped_variadic_collects_arguments_into_a_list[show(1)-[1]]`
- `unit/runtime/test_variadic.py::test_untyped_variadic_collects_arguments_into_a_list[show(1, "two", 3.0, [4], none)-[1, "two", 3.0, [4], none]]`
- `unit/runtime/test_variadic.py::test_untyped_variadic_collects_arguments_into_a_list[show(1, 2).length-2]`
- `unit/runtime/test_variadic.py::test_variadic_arguments_are_copies`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(a, xs...) {}\nf(1, a = 2)-RUN143]`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(a, xs...) {}\nf(a = 1, 2)-RUN141]`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(n : Long, xs...) {}\nf()-RUN122]`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(xs... : Long) { xs = 5 }\nf(1)-ASN005]`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(xs... : Long) {}\nf(1, xs = 2)-RUN154]`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(xs... : Short) {}\nf(1, 100000)-ASN005]`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(xs... : Short) {}\nvar y = 5\nf(y)-ASN005]`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(xs... : String) {}\nf("a", 1)-ASN005]`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(xs...) {}\nf(xs = 1, 2)-RUN154]`
- `unit/runtime/test_variadic.py::test_variadic_call_errors[fn f(xs...) {}\nf(xs = [1])-RUN154]`

## RUN.structs — Struct definition, construction, fields

Implementation: `instances.StructDefinition` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r1_7_structural_cycle_safe_struct_equality`
- `end_to_end/test_programs.py::test_program[bank_structs]`
- `integration/test_pipeline.py::test_features_compose`
- `regression/test_fixed_defects.py::test_r003_self_constructing_struct_default_crashed`
- `regression/test_fixed_defects.py::test_r004_cyclic_struct_rendering_crashed[__to_String(p)]`
- `regression/test_fixed_defects.py::test_r004_cyclic_struct_rendering_crashed[__writeln(p)]`
- `regression/test_fixed_defects.py::test_r004_cyclic_struct_rendering_crashed[cast(p, String)]`
- `regression/test_fixed_defects.py::test_r004_cyclic_struct_rendering_crashed[p]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[container C { var v = [0]\nfn set(a) { self.v = a } }\nvar x = [1]\nC::set(x)\nx[0] = 9\nC::v]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\ncontainer C { var v = [0] }\nC::v = x\nx[0] = 9\nC::v]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\nstruct S { var l = [0] }\nvar s = S()\ns.l = x\ns.l[0] = 9\nx]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\nstruct S { var l = [0] }\nvar s = S()\ns.l = x\nx[0] = 9\ns.l]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\nstruct S { var l = [0] }\nvar s = S(l = x)\nx[0] = 9\ns.l]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\nstruct S { var l = [0] }\nvar s = S(x)\nx[0] = 9\ns.l]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x : Long = 0 }\nP(x = "a")-ASN005]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x : Long = 0 }\nvar p = P()\np.x = "a"-ASN005]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = 0 }\nP()()-RUN152]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = 0 }\nP(1, 2)-RUN140]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = 0 }\nP(z = 1)-RUN144]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = 0 }\nP.x-RUN010]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = 0 }\ncast(P(), Long)-RUN137]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = 0 }\nvar p = P()\np.x.y = 1-RUN153]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = 0 }\nvar p = P()\np.z = 1-RUN097]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = 0 }\nvar p = P()\np.z-RUN097]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = 0\nvar x = 1 }\nP()-ASN001]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct P { var x = P() }\nP()-RUN007]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct Pt { var x : Long }\nPt().x = 5-MOD004]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct Pt { var x : Long }\nPt.x = 5-MOD003]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct S { var a : Long }\nS(a = 1, a = 2)-RUN143]`
- `unit/runtime/test_functions_structs.py::test_struct_errors[struct S { var a : Long\nvar b : Long }\nS(a = 1, 2)-RUN141]`
- `unit/runtime/test_functions_structs.py::test_structs[fn f() { struct P { var x = 1 }\nreturn P() }\nf().x-1]`
- `unit/runtime/test_functions_structs.py::test_structs[struct P { var x : Integer = 0 }\nvar p = P()\np.x = 5\np.x.type-"Integer"]`
- `unit/runtime/test_functions_structs.py::test_structs[struct P { var x = 0 }\nP(5).x-5]`
- `unit/runtime/test_functions_structs.py::test_structs[struct P { var x = 0 }\nvar p = P()\np.x = 3\np.x-3]`
- `unit/runtime/test_functions_structs.py::test_structs[struct P { var x = 0 }\nvar p = P()\np.x = p\np-P { x: P { ... } }]`
- `unit/runtime/test_functions_structs.py::test_structs[struct P { var x = 0\nvar y = 0 }\nP(y = 2, x = 1)-P { x: 1, y: 2 }]`
- `unit/runtime/test_functions_structs.py::test_structs[struct P { var x = 0\nvar y }\nP()-P { x: 0, y: none }]`
- `unit/runtime/test_functions_structs.py::test_structs[struct P { var x = [1] }\nvar a = P()\nvar b = P()\na.x[0] = 9\nb.x-[1]]`
- `unit/runtime/test_functions_structs.py::test_structs[struct P { var x = [1] }\nvar p = P()\np.x[0] = 5\np.x-[5]]`
- `unit/runtime/test_functions_structs.py::test_structs[struct P { }\nP()-P {  }]`

## RUN.containers — Containers, ::, self

Implementation: `interpreter.visit_ContainerDefNode` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[game_container]`
- `integration/test_pipeline.py::test_containers_live_in_the_session_registry`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { container B { var v = 1 } }\nA::B-RUN145]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { fn m() { fn n() { return self.v }\nreturn n() }\nvar v = 1 }\nA::m()-RUN149]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { fn m() { return self }\n}\nA::m()-RUN150]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { fn m() { self.m = 1 } }\nA::m()-MOD005]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { fn m() { self.w = 1 } }\nA::m()-RUN147]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { return 1 }-RUN008]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var a = 1 }\nA + 1-RUN145]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var a = 1 }\nA()-RUN148]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var f = 1 }\nA::f()-RUN006]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var v = 1 }\nA-RUN145]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var v = 1 }\nA::v::w-RUN146]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var v = 1 }\nA::w-RUN147]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var v = 1 }\ncontainer A { var v = 1 }-ASN001]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var v = 1 }\nfn f(x) { return x }\nf(A)-RUN145]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var v = 1 }\nvar x = A-RUN145]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container A { var x = 1 / 0 }-RUN100]`
- `unit/runtime/test_functions_structs.py::test_container_errors[container P { var x = nosuchvar }\nP::x-ASN003]`
- `unit/runtime/test_functions_structs.py::test_container_errors[self-RUN150]`
- `unit/runtime/test_functions_structs.py::test_container_errors[self.x = 1-RUN149]`
- `unit/runtime/test_functions_structs.py::test_container_errors[self.x-RUN149]`
- `unit/runtime/test_functions_structs.py::test_container_errors[var x = 1\nx::y-RUN146]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { container B { fn m() { return self.v }\nvar v = 2 } }\nA::B::m()-2]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { container B { var v = 1 } }\nA::B::v-1]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { fn m() { return self.v }\nvar v = 1 }\nA::m()-1]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { fn m(x = self.v) { return x }\nvar v = 5 }\nA::m()-5]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { struct S { var a = 1 } }\nA::S().a-1]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { var h : Double = 100.0\nfn hit(d : Double) { self.h = self.h - d } }\nA::hit(12.5)\nA::h-87.5]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { var v = 1 }\nA::v = 2\nA::v-2]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { var v = 1 }\nA::v == A::v-true]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { var v = 1 }\nA::v-1]`
- `unit/runtime/test_functions_structs.py::test_containers[container A { var v = [1] }\nA::v[0] = 5\nA::v-[5]]`
- `unit/runtime/test_functions_structs.py::test_containers[container E { }-none]`

## RUN.try — try/catch, error classes, error properties

Implementation: `interpreter.visit_TryCatchNode` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[error_handling]`
- `end_to_end/test_programs.py::test_program[game_container]`
- `integration/test_pipeline.py::test_features_compose`
- `unit/runtime/test_functions_structs.py::test_catch_by_class[AssignmentError-var x = 1\nvar x = 2]`
- `unit/runtime/test_functions_structs.py::test_catch_by_class[BSharpMathError-(-1) ^ 0.5]`
- `unit/runtime/test_functions_structs.py::test_catch_by_class[BSharpMathError-2 ^ 63]`
- `unit/runtime/test_functions_structs.py::test_catch_by_class[ComparisonError-[1] == 1]`
- `unit/runtime/test_functions_structs.py::test_catch_by_class[Error-1 / 0]`
- `unit/runtime/test_functions_structs.py::test_catch_by_class[Error-undefined_name]`
- `unit/runtime/test_functions_structs.py::test_catch_by_class[ModificationError-const c = 1\nc = 2]`
- `unit/runtime/test_functions_structs.py::test_catch_by_class[RunTimeError-1 / 0]`
- `unit/runtime/test_functions_structs.py::test_catch_by_class[RunTimeError-fn f(n) { return f(n) }\nf(1)]`
- `unit/runtime/test_functions_structs.py::test_caught_error_prints_its_diagnostic`
- `unit/runtime/test_functions_structs.py::test_error_properties[details-"Unallowed division by zero"]`
- `unit/runtime/test_functions_structs.py::test_error_properties[line-2]`
- `unit/runtime/test_functions_structs.py::test_error_properties[name-"RunTime Error"]`
- `unit/runtime/test_functions_structs.py::test_error_properties[type-"RunTimeError"]`
- `unit/runtime/test_functions_structs.py::test_try_control_flow[fn f() { try { 1 / 0 } catch (Error e) { return 2 } }\nf()-2]`
- `unit/runtime/test_functions_structs.py::test_try_control_flow[fn f() { try { return 1 } catch (Error e) { return 2 } }\nf()-1]`
- `unit/runtime/test_functions_structs.py::test_try_control_flow[var n = 0\ntry { n = 1\n1 / 0\nn = 2 } catch (Error e) { }\nn-1]`
- `unit/runtime/test_functions_structs.py::test_try_control_flow[var r = ""\nfor (var i = 0; i < 3; i++) { try { break } catch (Error e) { r = "c" } }\nr + "done"-"done"]`
- `unit/runtime/test_functions_structs.py::test_try_control_flow[var r = ""\ntry { 1 / 0 } catch (AssignmentError e) { r = "a" } catch (Error e) { r = "b" }\nr-"b"]`
- `unit/runtime/test_functions_structs.py::test_try_control_flow[var r = ""\ntry { var x = 1 } catch (Error e) { r = "x" }\nr + "after"-"after"]`
- `unit/runtime/test_functions_structs.py::test_uncaught_or_failing_handlers[try { 1 / 0 } catch (AssignmentError e) { 1 }-RUN100]`
- `unit/runtime/test_functions_structs.py::test_uncaught_or_failing_handlers[try { 1 / 0 } catch (B_SharpSyntaxError e) { 1 }-RUN100]`
- `unit/runtime/test_functions_structs.py::test_uncaught_or_failing_handlers[try { 1 / 0 } catch (Error e) { 1 / 0 }-RUN100]`
- `unit/runtime/test_functions_structs.py::test_uncaught_or_failing_handlers[try { 1 / 0 } catch (Error e) { e + 1 }-RUN099]`
- `unit/runtime/test_functions_structs.py::test_uncaught_or_failing_handlers[try { 1 / 0 } catch (Error e) { var e = 1 }-ASN001]`
- `unit/runtime/test_functions_structs.py::test_uncaught_or_failing_handlers[try { 1 / 0 } catch (RunTimeError e) { e.message }-RUN009]`
- `unit/runtime/test_functions_structs.py::test_uncaught_or_failing_handlers[try { 1 / 0 } catch (ShadowingError e) { 1 }-RUN100]`

## RUN.copy — Copy semantics of collections and structs

Implementation: `interpreter.py, instances.py` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[bank_structs]`
- `end_to_end/test_programs.py::test_program[bubble_sort]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[container C { var v = [0]\nfn set(a) { self.v = a } }\nvar x = [1]\nC::set(x)\nx[0] = 9\nC::v]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\ncontainer C { var v = [0] }\nC::v = x\nx[0] = 9\nC::v]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\nstruct S { var l = [0] }\nvar s = S()\ns.l = x\ns.l[0] = 9\nx]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\nstruct S { var l = [0] }\nvar s = S()\ns.l = x\nx[0] = 9\ns.l]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\nstruct S { var l = [0] }\nvar s = S(l = x)\nx[0] = 9\ns.l]`
- `regression/test_fixed_defects.py::test_r030_lists_stored_in_fields_aliased_the_source[var x = [1]\nstruct S { var l = [0] }\nvar s = S(x)\nx[0] = 9\ns.l]`
- `stress/test_stress.py::test_deep_nested_list_building`
- `unit/runtime/test_functions_structs.py::test_copy_semantics[fn f(x) { x.push(9) }\nvar a = [1]\nf(a)\na-[1]]`
- `unit/runtime/test_functions_structs.py::test_copy_semantics[struct P { var x = 0 }\nvar p = P()\nvar q = p\nq.x = 5\np.x-5]`
- `unit/runtime/test_functions_structs.py::test_copy_semantics[struct S { var l = [0] }\nvar s = S()\nvar x = s.l\nx[0] = 9\ns.l-[0]]`
- `unit/runtime/test_functions_structs.py::test_copy_semantics[var x = [1]\nfn f() { return x }\nvar y = f()\nx[0] = 9\ny-[1]]`
- `unit/runtime/test_functions_structs.py::test_copy_semantics[var x = [1]\nvar t = (x, 2)\nx[0] = 9\nt-([1], 2)]`
- `unit/runtime/test_functions_structs.py::test_copy_semantics[var x = [1]\nvar y = [[0]]\ny[0] = x\nx[0] = 9\ny-[[1]]]`
- `unit/runtime/test_functions_structs.py::test_copy_semantics[var x = [1]\nvar y = x\nx[0] = 9\ny-[1]]`
- `unit/runtime/test_functions_structs.py::test_copy_semantics[var x = [1]\nx = [x, x]\nx[0][0] = 9\nx-[[9], [1]]]`
- `unit/runtime/test_functions_structs.py::test_copy_semantics[var x = [[1]]\nvar y = x[0]\nx[0][0] = 9\ny-[1]]`
- `unit/runtime/test_functions_structs.py::test_lists_stored_in_fields_are_copies[var x = [1]\ncontainer C { var v = [0] }\nC::v = x\nx[0] = 9\nC::v]`
- `unit/runtime/test_functions_structs.py::test_lists_stored_in_fields_are_copies[var x = [1]\nstruct S { var l = [0] }\nvar s = S()\ns.l = x\nx[0] = 9\ns.l]`
- `unit/runtime/test_functions_structs.py::test_lists_stored_in_fields_are_copies[var x = [1]\nstruct S { var l = [0] }\nvar s = S(l = x)\nx[0] = 9\ns.l]`
- `unit/runtime/test_variadic.py::test_spread_elements_are_copied_into_the_callee`
- `unit/runtime/test_variadic.py::test_variadic_arguments_are_copies`

## RUN.imports — Module loading, selective/circular/idempotent imports

Implementation: `interpreter._load_module` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[modules]`
- `integration/test_imports.py::test_import_error_reports_the_module_location`
- `integration/test_imports.py::test_import_errors[using "bad.bsharp"-RUN100]`
- `integration/test_imports.py::test_import_errors[using "circ1.bsharp"-IMP001]`
- `integration/test_imports.py::test_import_errors[using "dA.bsharp"\na-ASN003]`
- `integration/test_imports.py::test_import_errors[using "dA.bsharp:a"-RUN020]`
- `integration/test_imports.py::test_import_errors[using "enf.bsharp"-SYN075]`
- `integration/test_imports.py::test_import_errors[using "lib.bsharp"\nK = 11-MOD002]`
- `integration/test_imports.py::test_import_errors[using "lib.bsharp"\ng = 5-ASN005]`
- `integration/test_imports.py::test_import_errors[using "lib.bsharp:a:b"-RUN020]`
- `integration/test_imports.py::test_import_errors[using "lib.bsharp:zz"-RUN020]`
- `integration/test_imports.py::test_import_errors[using "missing.bsharp"-RUN026]`
- `integration/test_imports.py::test_import_errors[using "self.bsharp"-IMP001]`
- `integration/test_imports.py::test_import_errors[using "syn.bsharp"-SYN007]`
- `integration/test_imports.py::test_import_errors[var a = 5\nusing "lib.bsharp"-ASN001]`
- `integration/test_imports.py::test_imported_values_are_copies`
- `integration/test_imports.py::test_importer_pragmas_do_not_leak_into_module`
- `integration/test_imports.py::test_module_body_runs_once`
- `integration/test_imports.py::test_module_precision_applies_to_its_own_code`
- `integration/test_imports.py::test_successful_imports[fn f() { using "lib.bsharp"\nreturn a }\nf()-1]`
- `integration/test_imports.py::test_successful_imports[using "cont.bsharp"\nK2::v-1]`
- `integration/test_imports.py::test_successful_imports[using "dA.bsharp"\nusing "dB.bsharp"\nda + db-2]`
- `integration/test_imports.py::test_successful_imports[using "dA.bsharp"\nusing "lib.bsharp"\nda + a-2]`
- `integration/test_imports.py::test_successful_imports[using "lib"\na-1]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp"\na + g() + K-13]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp"\na = 7\nusing "lib.bsharp"\na-7]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp"\nusing "lib.bsharp"\na-1]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp:"\n1-1]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp:a"\na-1]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp:a"\nusing "lib.bsharp:g"\na + g()-3]`
- `integration/test_imports.py::test_successful_imports[using "lib.bsharp:a,g"\na + g()-3]`
- `integration/test_imports.py::test_successful_imports[using "notbs.txt"\ntxt-3]`
- `integration/test_imports.py::test_successful_imports[using "st.bsharp"\nS().a-1]`
- `integration/test_imports.py::test_successful_imports[using "sub/rel.bsharp"\nrel-6]`
- `integration/test_imports.py::test_using_requires_a_resolvable_path_at_parse_time`
- `regression/test_fixed_defects.py::test_r010_diamond_imports_failed`
- `regression/test_fixed_defects.py::test_r010_importing_a_module_twice_failed`

## RUN.precision — !pragma precision

Implementation: `caller_macros.py` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[precision]`
- `integration/test_pipeline.py::test_pragma_config_is_registered_per_file`
- `integration/test_pipeline.py::test_reparsing_a_file_rebuilds_its_config`
- `integration/test_pipeline.py::test_unknown_file_gets_default_config`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!allow-SYN095]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!enforce-SYN074]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!panic foo-SYN095]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!panic-SYN095]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma frobnicate-SYN080]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma optimize-SYN080]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma precision -1-SYN078]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma precision 13-SYN078]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma precision banana-SYN078]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma precision-SYN078]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!pragma-SYN094]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[!remember-SYN095]`
- `unit/runtime/test_pragmas_preprocessor.py::test_caller_macro_errors[__writeln(1)\n!pragma enforce-SYN069]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_rendering[!pragma precision 0\n__writeln(2.6)-3\n]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_rendering[!pragma precision 12\n__writeln(0.1 + 0.2)-0.300000000000\n]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_rendering[!pragma precision 2\n!pragma precision default\n__writeln(0.1234)-0.1234\n]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_rendering[!pragma precision 2\n__writeln("a" + 0.3)-a0.30\n]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_rendering[!pragma precision 2\n__writeln(1.0 / 3.0)-0.33\n]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_rendering[!pragma precision 2\n__writeln([1.5, (2.25, "a")])-[1.50, (2.25, "a")]\n]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_rendering[!pragma precision 2\n__writeln(nan, inf)-naninf\n]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_rendering[!pragma precision 4\n__writeln(3)-3.0000\n]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_values[!pragma precision 2\n0.1 + 0.2 == 0.3-true]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_values[!pragma precision 2\n1.0 / 3.0 * 3.0-1.0]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_values[!pragma precision 2\nif (0.1 + 0.2 - 0.3) then 1 else 2-2]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_values[!pragma precision 2\nvar x = 1.0 / 3.0\nx * 3-0.99]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_values[!pragma precision 3\nvar x : Float = 1.0f\nx / 3.0f-0.333]`
- `unit/runtime/test_pragmas_preprocessor.py::test_precision_values[0.1 + 0.2 == 0.3-false]`

## RUN.limits — Call-depth and nesting guards (RUN007, RUN151)

Implementation: `interpreter.py` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r002_long_flat_expression_crashed_with_recursion_error`
- `regression/test_fixed_defects.py::test_r002_long_postfix_chain_is_a_diagnostic`
- `regression/test_fixed_defects.py::test_r003_self_constructing_struct_default_crashed`
- `regression/test_fixed_defects.py::test_r005_deep_final_value_through_cli`
- `regression/test_fixed_defects.py::test_r005_deep_values_overflowed_the_stack[struct N { var n = none }\nvar h = N()\nvar i = 0\nwhile i < 5000 { var t = N()\nt.n = h\nh = t\ni++ }\ncast(h, String)]`
- `regression/test_fixed_defects.py::test_r005_deep_values_overflowed_the_stack[var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\ncast(x, String)]`
- `regression/test_fixed_defects.py::test_r026_deep_recursion_depth_not_reduced_by_guard`
- `stress/test_stress.py::test_long_boolean_chain`
- `stress/test_stress.py::test_long_flat_expressions[10000]`
- `stress/test_stress.py::test_long_flat_expressions[50000]`
- `stress/test_stress.py::test_recursion_up_to_the_call_limit`
- `unit/runtime/test_functions_structs.py::test_depth_limits[fn f() { return f }\nf()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()()-RUN151]`
- `unit/runtime/test_functions_structs.py::test_depth_limits[fn f(n) { return f(n + 1) }\nf(0)-RUN007]`
- `unit/runtime/test_functions_structs.py::test_depth_limits[fn loop() { return loop() }\nloop()-RUN007]`
- `unit/runtime/test_functions_structs.py::test_depth_limits[var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\ncast(x, String)-RUN151]`
- `unit/runtime/test_functions_structs.py::test_long_flat_expression_is_iterative`
- `unit/runtime/test_functions_structs.py::test_nesting_error_is_catchable`
- `unit/runtime/test_functions_structs.py::test_nesting_error_points_at_the_statement`

## RUN.warnings — Unreachable-code warning (WRN001)

Implementation: `interpreter.visit_FunctionDefNode` · status: implemented · classification: **fully tested**

- `unit/diagnostics/test_errors.py::test_warning_rendering`
- `unit/runtime/test_arrays_and_more.py::test_unreachable_code_warnings[fn f() { if true { return 1 }\n2 }-0]`
- `unit/runtime/test_arrays_and_more.py::test_unreachable_code_warnings[fn f() { if true { return 1\n2 } }-1]`
- `unit/runtime/test_arrays_and_more.py::test_unreachable_code_warnings[fn f() { return 1 }-0]`
- `unit/runtime/test_arrays_and_more.py::test_unreachable_code_warnings[fn f() { return 1\n2 }-1]`
- `unit/runtime/test_arrays_and_more.py::test_unreachable_code_warnings[fn f() { return 1\n2\n3 }-2]`
- `unit/runtime/test_arrays_and_more.py::test_unreachable_code_warnings[fn f() { try { return 1\n2 } catch (Error e) { } }-1]`
- `unit/runtime/test_arrays_and_more.py::test_unreachable_code_warnings[fn f() { while true { return 1\n2 } }-1]`
- `unit/runtime/test_arrays_and_more.py::test_unreachable_code_warnings[var x = 1\nx-0]`
- `unit/runtime/test_arrays_and_more.py::test_warning_is_emitted_at_definition_not_call`
- `unit/runtime/test_functions_structs.py::test_unreachable_code_warning_goes_to_stderr`

## BI.write — __write / __writeln

Implementation: `builtins.py` · status: implemented · classification: **fully tested**

- `unit/builtins/test_builtins.py::test_write_and_writeln[!pragma precision 2\n__writeln(1.23456, [1.5, 2])-1.23[1.50, 2.00]\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__write("a", "b")-ab]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__write("a\\n")\n__write("b")-a\nb]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__write()-]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__write(1)-1]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__writeln("hi", 1, true)-hi1true\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__writeln((1, 2))-(1, 2)\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__writeln()-\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__writeln(1.5, 'c', none)-1.5cnone\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__writeln(42)-42\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__writeln(5f)-5.0\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__writeln([1, "a"])-[1, "a"]\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[__writeln(__writeln)-<builtin function __writeln>\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[fn f() { }\n__writeln(f)-<function f>\n]`
- `unit/builtins/test_builtins.py::test_write_and_writeln[struct P { var x }\n__writeln(P(5))-P { x: 5 }\n]`
- `unit/builtins/test_builtins.py::test_write_returns_none`
- `unit/builtins/test_builtins.py::test_writeln_rejects_named_arguments`

## BI.format — __format

Implementation: `builtins.py` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[strings]`
- `regression/test_fixed_defects.py::test_r025_auto_numbered_placeholders_were_ignored`
- `unit/builtins/test_builtins.py::test_format[!pragma precision 2\n__format("{0}", 1.239)-"1.24"]`
- `unit/builtins/test_builtins.py::test_format[__format("a={0} b={1}", 1, "x")-"a=1 b="x""]`
- `unit/builtins/test_builtins.py::test_format[__format("no placeholders")-"no placeholders"]`
- `unit/builtins/test_builtins.py::test_format[__format("{", 1)-"{"]`
- `unit/builtins/test_builtins.py::test_format[__format("{0.__class__}", 1)-"{0.__class__}"]`
- `unit/builtins/test_builtins.py::test_format[__format("{0}{0}", 7)-"77"]`
- `unit/builtins/test_builtins.py::test_format[__format("{1} {0}", 1, 2)-"2 1"]`
- `unit/builtins/test_builtins.py::test_format[__format("{5}", 1)-"{5}"]`
- `unit/builtins/test_builtins.py::test_format[__format("{:>10000000000}", 1)-"{:>10000000000}"]`
- `unit/builtins/test_builtins.py::test_format[__format("{x}", 1)-"{x}"]`
- `unit/builtins/test_builtins.py::test_format[__format("{} and {}", 1, 2)-"1 and 2"]`
- `unit/builtins/test_builtins.py::test_format[__format("{} {} {}", 1)-"1 {} {}"]`
- `unit/builtins/test_builtins.py::test_format_errors[__format()-RUN131]`
- `unit/builtins/test_builtins.py::test_format_errors[__format(123)-RUN132]`

## BI.read — __read / __readln

Implementation: `builtins.py` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r008_readln_swallowed_ctrl_c`
- `unit/builtins/test_builtins.py::test_read[__read()--""]`
- `unit/builtins/test_builtins.py::test_read[__read()-hello\n-"hello"]`
- `unit/builtins/test_builtins.py::test_read[__read()\n__read()-a\nb\n-"b"]`
- `unit/builtins/test_builtins.py::test_read[__readln()--""]`
- `unit/builtins/test_builtins.py::test_read[__readln()-line one\nline two\n-"line one"]`
- `unit/builtins/test_builtins.py::test_read[cast(__readln(), Long) + 1-41\n-42]`
- `unit/builtins/test_builtins.py::test_readln_non_string_prompt_is_rendered`
- `unit/builtins/test_builtins.py::test_readln_prompt_is_written`

## BI.is — __is_<Type> predicates

Implementation: `builtins.py` · status: implemented · classification: **fully tested**

- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates["a"-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates['a'-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[(1,)-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[1.5-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[1.5f-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[5-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[5b-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[5i-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[5s-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[[1]-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[__writeln-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[inf-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[nan-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[none-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates[true-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[-__is_String]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Bool]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Char]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Double]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Empty]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Float]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Integer]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Long]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Numeric]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Short]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_Single]`
- `unit/builtins/test_builtins.py::test_predicates_take_exactly_one_argument[1, 2-__is_String]`

## BI.to — __to_Long / __to_Double / __to_String

Implementation: `builtins.py` · status: implemented · classification: **fully tested**

- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Double("abc")-RUN136]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Double()-RUN135]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Double([1])-RUN137]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Long("")-RUN136]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Long("1e400")-RUN136]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Long("abc")-RUN136]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Long()-RUN135]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Long(1, 2)-RUN135]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Long([1])-RUN137]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Long(inf)-RUN137]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_Long(nan)-RUN137]`
- `unit/builtins/test_builtins.py::test_conversion_errors[__to_String()-RUN135]`
- `unit/builtins/test_builtins.py::test_conversions[!pragma precision 0\n__to_String(3.7)-"4"-String]`
- `unit/builtins/test_builtins.py::test_conversions[!pragma precision 2\n__to_String(1.23456)-"1.23"-String]`
- `unit/builtins/test_builtins.py::test_conversions[__to_Double("-infinity")--inf-Double]`
- `unit/builtins/test_builtins.py::test_conversions[__to_Double("1.5")-1.5-Double]`
- `unit/builtins/test_builtins.py::test_conversions[__to_Double("inf")-inf-Double]`
- `unit/builtins/test_builtins.py::test_conversions[__to_Double("nan")-nan-Double]`
- `unit/builtins/test_builtins.py::test_conversions[__to_Double(2)-2.0-Double]`
- `unit/builtins/test_builtins.py::test_conversions[__to_Long("42")-42-Long]`
- `unit/builtins/test_builtins.py::test_conversions[__to_Long('a')-97-Long]`
- `unit/builtins/test_builtins.py::test_conversions[__to_Long(3.9)-3-Long]`
- `unit/builtins/test_builtins.py::test_conversions[__to_Long(true)-1-Long]`
- `unit/builtins/test_builtins.py::test_conversions[__to_String("s")-"s"-String]`
- `unit/builtins/test_builtins.py::test_conversions[__to_String(42)-"42"-String]`
- `unit/builtins/test_builtins.py::test_conversions[__to_String([1.234, 2])-"[1.234, 2]"-String]`
- `unit/builtins/test_builtins.py::test_conversions[__to_String(__writeln)-"<builtin function __writeln>"-String]`
- `unit/builtins/test_builtins.py::test_conversions[__to_String(none)-"none"-String]`
- `unit/builtins/test_builtins.py::test_conversions[fn f() { return 1 }\n__to_String(f)-"<function f>"-String]`
- `unit/builtins/test_builtins.py::test_conversions[struct P { var x }\n__to_String(P(5))-"P { x: 5 }"-String]`
- `unit/builtins/test_builtins.py::test_to_string_of_caught_error_is_its_diagnostic`

## BI.time — __time__

Implementation: `builtins.py` · status: implemented · classification: **fully tested**

- `unit/builtins/test_builtins.py::test_time_is_a_monotonic_double`
- `unit/builtins/test_builtins.py::test_time_takes_no_arguments`
- `unit/runtime/test_arrays_and_more.py::test_time_is_close_to_the_host_clock`
- `unit/runtime/test_arrays_and_more.py::test_time_measures_elapsed_work`
- `unit/runtime/test_arrays_and_more.py::test_time_rejects_any_argument["x"]`
- `unit/runtime/test_arrays_and_more.py::test_time_rejects_any_argument[1]`
- `unit/runtime/test_arrays_and_more.py::test_time_rejects_any_argument[none]`

## BI.protocol — Builtins as values (==, operators, Function)

Implementation: `builtins.BuiltinFunction` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_r3_builtin_operator_protocol`
- `end_to_end/test_programs.py::test_program[closures]`
- `regression/test_fixed_defects.py::test_r012_function_annotation_rejected_builtins[fn f() -> Function { return __to_String }\nf()(1)]`
- `regression/test_fixed_defects.py::test_r012_function_annotation_rejected_builtins[fn f(g : Function) { return g(1) }\nf(__to_String)]`
- `regression/test_fixed_defects.py::test_r012_function_annotation_rejected_builtins[var h : Function = __to_String\nh(1)]`
- `unit/builtins/test_builtins.py::test_builtin_operator_protocol[-__writeln-RUN003]`
- `unit/builtins/test_builtins.py::test_builtin_operator_protocol[__writeln + 1-RUN099]`
- `unit/builtins/test_builtins.py::test_builtin_operator_protocol[__writeln < __write-CMP005]`
- `unit/builtins/test_builtins.py::test_builtin_operator_protocol[__writeln == 1-CMP004]`
- `unit/builtins/test_builtins.py::test_builtin_operator_protocol[__writeln.x()-RUN022]`
- `unit/builtins/test_builtins.py::test_builtin_operator_protocol[__writeln[0]-RUN012]`
- `unit/builtins/test_builtins.py::test_builtins_are_values[__writeln != __write-true]`
- `unit/builtins/test_builtins.py::test_builtins_are_values[__writeln == __writeln-true]`
- `unit/builtins/test_builtins.py::test_builtins_are_values[__writeln.type-"Function"]`
- `unit/builtins/test_builtins.py::test_builtins_are_values[fn call(g) { return g("x") }\ncall(__to_String)-"x"]`
- `unit/builtins/test_builtins.py::test_builtins_are_values[not __writeln-false]`
- `unit/builtins/test_builtins.py::test_builtins_are_values[var f = __writeln\nf(1)-none]`
- `unit/builtins/test_builtins.py::test_registered_builtins_are_exactly_the_tested_set`

## ERR.catalog — Error catalog integrity

Implementation: `Errors/error_catalog.py` · status: implemented · classification: **fully tested**

- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[ASN001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[ASN002]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[ASN003]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[ASN004]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[ASN005]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[ASN006]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[ASN007]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[CMP001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[CMP002]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[CMP003]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[CMP004]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[CMP005]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[IMP001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[LEX001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[LEX002]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[MOD001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[MOD002]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[MOD003]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[MOD004]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[MOD005]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[MTH001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[MTH002]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN002]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN003]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN004]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN005]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN006]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN007]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN008]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN009]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN010]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN011]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN012]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN013]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN014]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN015]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN016]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN017]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN018]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN019]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN020]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN021]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN022]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN023]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN024]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN025]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN026]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN027]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN028]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN097]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN098]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN099]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN100]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN101]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN102]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN103]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN104]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN105]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN106]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN107]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN108]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN109]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN110]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN111]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN112]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN113]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN114]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN115]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN116]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN117]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN118]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN119]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN120]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN121]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN122]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN123]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN130]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN131]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN132]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN133]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN134]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN135]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN136]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN137]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN138]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN139]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN140]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN141]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN142]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN143]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN144]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN145]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN146]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN147]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN148]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN149]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN150]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN151]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN152]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN153]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN154]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN155]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[RUN156]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SHD001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN002]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN003]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN004]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN005]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN006]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN007]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN008]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN009]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN010]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN011]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN012]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN013]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN014]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN015]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN016]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN017]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN018]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN019]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN020]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN021]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN022]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN023]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN024]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN025]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN026]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN027]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN028]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN029]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN030]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN031]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN032]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN033]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN034]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN035]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN036]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN037]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN038]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN039]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN040]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN041]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN042]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN043]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN044]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN045]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN046]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN047]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN048]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN049]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN050]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN051]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN052]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN053]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN054]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN055]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN056]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN057]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN058]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN059]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN060]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN061]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN062]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN063]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN064]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN065]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN066]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN067]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN068]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN069]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN070]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN071]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN072]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN073]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN074]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN075]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN076]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN077]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN078]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN079]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN080]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN081]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN082]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN083]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN084]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN085]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN086]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN087]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN088]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN089]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN090]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN091]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN092]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN093]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN094]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN095]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN096]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN097]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN098]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN099]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[SYN100]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[WRN001]`
- `unit/diagnostics/test_errors.py::test_catalog_entry_is_complete[WRN002]`
- `unit/diagnostics/test_errors.py::test_every_raised_code_is_in_the_catalog`
- `unit/diagnostics/test_errors.py::test_message_template_formats[ASN001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[ASN002]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[ASN003]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[ASN004]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[ASN005]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[ASN006]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[ASN007]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[CMP001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[CMP002]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[CMP003]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[CMP004]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[CMP005]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[IMP001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[LEX001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[LEX002]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[MOD001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[MOD002]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[MOD003]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[MOD004]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[MOD005]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[MTH001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[MTH002]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN002]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN003]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN004]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN005]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN006]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN007]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN008]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN009]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN010]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN011]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN012]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN013]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN014]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN015]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN016]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN017]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN018]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN019]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN020]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN021]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN022]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN023]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN024]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN025]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN026]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN027]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN028]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN097]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN098]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN099]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN100]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN101]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN102]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN103]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN104]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN105]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN106]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN107]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN108]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN109]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN110]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN111]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN112]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN113]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN114]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN115]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN116]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN117]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN118]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN119]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN120]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN121]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN122]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN123]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN130]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN131]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN132]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN133]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN134]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN135]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN136]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN137]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN138]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN139]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN140]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN141]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN142]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN143]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN144]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN145]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN146]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN147]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN148]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN149]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN150]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN151]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN152]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN153]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN154]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN155]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[RUN156]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SHD001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN002]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN003]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN004]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN005]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN006]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN007]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN008]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN009]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN010]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN011]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN012]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN013]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN014]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN015]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN016]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN017]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN018]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN019]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN020]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN021]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN022]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN023]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN024]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN025]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN026]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN027]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN028]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN029]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN030]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN031]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN032]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN033]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN034]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN035]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN036]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN037]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN038]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN039]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN040]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN041]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN042]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN043]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN044]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN045]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN046]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN047]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN048]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN049]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN050]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN051]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN052]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN053]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN054]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN055]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN056]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN057]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN058]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN059]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN060]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN061]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN062]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN063]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN064]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN065]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN066]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN067]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN068]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN069]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN070]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN071]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN072]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN073]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN074]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN075]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN076]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN077]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN078]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN079]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN080]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN081]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN082]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN083]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN084]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN085]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN086]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN087]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN088]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN089]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN090]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN091]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN092]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN093]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN094]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN095]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN096]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN097]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN098]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN099]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[SYN100]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[WRN001]`
- `unit/diagnostics/test_errors.py::test_message_template_formats[WRN002]`
- `unit/diagnostics/test_errors.py::test_missing_context_falls_back_to_raw_template`
- `unit/diagnostics/test_errors.py::test_unknown_code_is_still_renderable`

## ERR.render — Diagnostic rendering

Implementation: `Errors/errors.py, Errors/format.py` · status: implemented · classification: **fully tested**

- `end_to_end/test_programs.py::test_program[runtime_error]`
- `integration/test_pipeline.py::test_separate_runs_are_isolated`
- `stress/test_stress.py::test_repeated_runs_are_isolated_and_do_not_leak`
- `unit/diagnostics/test_errors.py::test_diagnostic_without_position_is_plain`
- `unit/diagnostics/test_errors.py::test_error_positions["open-1-1]`
- `unit/diagnostics/test_errors.py::test_error_positions[1 +-1-None]`
- `unit/diagnostics/test_errors.py::test_error_positions[var x = 1\n\n  y-3-3]`
- `unit/diagnostics/test_errors.py::test_error_positions[x = @-1-5]`
- `unit/diagnostics/test_errors.py::test_phase_attribution`
- `unit/diagnostics/test_errors.py::test_rendered_diagnostic_layout`
- `unit/diagnostics/test_errors.py::test_warning_rendering`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[\n\n   y-3-4]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[fn f() {\n  return 1 / 0\n}\nf()-2-10]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[for (var i = 0; i < 1; i++) {\n\tx\n}-2-2]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[if true {\n\n    undefined_x\n}-3-5]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[var s = "abc"\ns[9]-2-1]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[var t = 'ab'-1-9]`
- `unit/runtime/test_arrays_and_more.py::test_error_line_and_column[var x = 1 / 0-1-9]`

## STD.stdio — StdIO/stdi.bsharp print

Implementation: `StdLib/StdIO` · status: implemented · classification: **fully tested**

- `integration/test_stdlib.py::test_stdio_print[print("a", "b", sep = "-", end = "!\\n")-a-b!\n]`
- `integration/test_stdlib.py::test_stdio_print[print("a", 1, true)-a1true\n]`
- `integration/test_stdlib.py::test_stdio_print[print("a", end = "")-a]`
- `integration/test_stdlib.py::test_stdio_print[print("x")-x\n]`
- `integration/test_stdlib.py::test_stdio_print[print()-]`
- `integration/test_stdlib.py::test_stdio_print[print(1, 2, 3)-123\n]`
- `integration/test_stdlib.py::test_stdio_print[print(1, 2, 3, sep = ", ")-1, 2, 3\n]`
- `integration/test_stdlib.py::test_stdio_print[print(5)-5\n]`
- `integration/test_stdlib.py::test_stdio_print[print([1, 2])-[1, 2]\n]`
- `integration/test_stdlib.py::test_stdio_print[var xs = [1, 2]\nprint(xs..., sep = "+")-1+2\n]`
- `regression/test_fixed_defects.py::test_r013_stdlib_modules_did_not_load_or_misprinted`

## STD.math — StdMath/math.bsharp constants

Implementation: `StdLib/StdMath` · status: implemented · classification: **fully tested**

- `integration/test_stdlib.py::test_math_constants[M_Euler-2.718281828459045]`
- `integration/test_stdlib.py::test_math_constants[M_LN2l-0.6931471805599453]`
- `integration/test_stdlib.py::test_math_constants[M_PHIl-1.618033988749895]`
- `integration/test_stdlib.py::test_math_constants[M_PIl-3.141592653589793]`
- `integration/test_stdlib.py::test_math_constants[M_SQRT2l-1.4142135623730951]`
- `integration/test_stdlib.py::test_math_constants[M_TAU-6.283185307179586]`
- `integration/test_stdlib.py::test_math_constants_are_const`
- `integration/test_stdlib.py::test_math_module_is_type_enforced`
- `regression/test_fixed_defects.py::test_r013_stdlib_modules_did_not_load_or_misprinted`

## STD.f90 — StdFortran/f90.bsharp (declarations only)

Implementation: `StdLib/StdFortran` · status: implemented · classification: **partially tested**

- `integration/test_stdlib.py::test_f90_module_loads_and_exports_nothing`
- `regression/test_fixed_defects.py::test_r013_stdlib_modules_did_not_load_or_misprinted`

## STD.empty_modules — istream/ostream/stdo, CPP_Core, StdNet (empty)

Implementation: `StdLib/` · status: not_implemented · classification: **not implemented**

- `integration/test_stdlib.py::test_empty_modules_load_but_provide_nothing[StdIO/istream.bsharp]`
- `integration/test_stdlib.py::test_empty_modules_load_but_provide_nothing[StdIO/ostream.bsharp]`
- `integration/test_stdlib.py::test_empty_modules_load_but_provide_nothing[StdIO/stdo.bsharp]`
- `integration/test_stdlib.py::test_non_bsharp_stdlib_parts_are_placeholders`

## CLI.run — bsharp [run] <file>

Implementation: `bsharp.py:main/run_file` · status: implemented · classification: **fully tested**

- `differential/test_execution_routes.py::test_routes_agree["ab" * 3]`
- `differential/test_execution_routes.py::test_routes_agree["n=" + 42]`
- `differential/test_execution_routes.py::test_routes_agree[(-1) ^ 0.5]`
- `differential/test_execution_routes.py::test_routes_agree[(1, "a")]`
- `differential/test_execution_routes.py::test_routes_agree[-7 % 2]`
- `differential/test_execution_routes.py::test_routes_agree[1 + 2 * 3]`
- `differential/test_execution_routes.py::test_routes_agree[1 +]`
- `differential/test_execution_routes.py::test_routes_agree[1 / 0]`
- `differential/test_execution_routes.py::test_routes_agree[2 ^ 10]`
- `differential/test_execution_routes.py::test_routes_agree[2 ^ 63]`
- `differential/test_execution_routes.py::test_routes_agree[5f]`
- `differential/test_execution_routes.py::test_routes_agree[[1, 2, 3][1..]]`
- `differential/test_execution_routes.py::test_routes_agree[[1] == 1]`
- `differential/test_execution_routes.py::test_routes_agree[__format("{} {}", 1, 2)]`
- `differential/test_execution_routes.py::test_routes_agree[__writeln(1, 2); __write("x"); 3]`
- `differential/test_execution_routes.py::test_routes_agree[cast(3.9, Long)]`
- `differential/test_execution_routes.py::test_routes_agree[container C { var v = 3 }; C::v * 2]`
- `differential/test_execution_routes.py::test_routes_agree[fn f(n) { if n < 2 then return n; return f(n - 1) + f(n - 2) }; f(12)]`
- `differential/test_execution_routes.py::test_routes_agree[fn f(n) { return f(n) }; f(1)]`
- `differential/test_execution_routes.py::test_routes_agree[nan == nan]`
- `differential/test_execution_routes.py::test_routes_agree[struct P { var x = 1 }; P(x = 5)]`
- `differential/test_execution_routes.py::test_routes_agree[try { 1 / 0 } catch (RunTimeError e) { __writeln(e.type) }]`
- `differential/test_execution_routes.py::test_routes_agree[undefined_name]`
- `differential/test_execution_routes.py::test_routes_agree[var a = 1; var a = 2]`
- `differential/test_execution_routes.py::test_routes_agree[var l = [3]; l.push(4); l]`
- `differential/test_execution_routes.py::test_routes_agree[var t = 0; for (var i = 0; i < 5; i++) { t = t + i }; t]`
- `differential/test_execution_routes.py::test_routes_agree[var x = 10; x / 4]`
- `unit/cli/test_cli.py::test_final_value_is_echoed`
- `unit/cli/test_cli.py::test_none_result_is_not_echoed[]`
- `unit/cli/test_cli.py::test_none_result_is_not_echoed[__writeln(1)]`
- `unit/cli/test_cli.py::test_none_result_is_not_echoed[fn f() { }\nf()]`
- `unit/cli/test_cli.py::test_none_result_is_not_echoed[none]`
- `unit/cli/test_cli.py::test_none_result_is_not_echoed[var x = 1]`
- `unit/cli/test_cli.py::test_program_reads_stdin`
- `unit/cli/test_cli.py::test_relative_path_and_cwd`
- `unit/cli/test_cli.py::test_run_file[prefix0]`
- `unit/cli/test_cli.py::test_run_file[prefix1]`
- `unit/cli/test_cli.py::test_running_leaves_no_artifacts`
- `unit/cli/test_cli.py::test_utf8_bom_is_accepted`
- `unit/cli/test_cli_inprocess.py::test_main_runs_a_file`
- `unit/cli/test_cli_inprocess.py::test_run_source_returns_triple`

## CLI.options — -m/--measure, -h/--help, argument errors

Implementation: `bsharp.py:main` · status: implemented · classification: **fully tested**

- `regression/test_fixed_defects.py::test_r015_run_subcommand_was_treated_as_a_file`
- `unit/cli/test_cli.py::test_argument_errors[args0-No file specified]`
- `unit/cli/test_cli.py::test_argument_errors[args1-No file specified]`
- `unit/cli/test_cli.py::test_argument_errors[args2-Expected one file, got 2]`
- `unit/cli/test_cli.py::test_argument_errors[args3-Unknown option '--bogus']`
- `unit/cli/test_cli.py::test_help[--help]`
- `unit/cli/test_cli.py::test_help[-h]`
- `unit/cli/test_cli.py::test_measure_flag[--measure]`
- `unit/cli/test_cli.py::test_measure_flag[-m]`
- `unit/cli/test_cli_inprocess.py::test_main_argument_errors[args0-No file specified]`
- `unit/cli/test_cli_inprocess.py::test_main_argument_errors[args1-Unknown option]`
- `unit/cli/test_cli_inprocess.py::test_main_argument_errors[args2-Expected one file]`
- `unit/cli/test_cli_inprocess.py::test_main_measure_and_help`

## CLI.errors — File errors, exit codes, stderr diagnostics

Implementation: `bsharp.py:run_file` · status: implemented · classification: **fully tested**

- `conformance/test_approved_rules.py::test_cli1_diagnostics_on_stderr`
- `end_to_end/test_programs.py::test_program[runtime_error]`
- `end_to_end/test_programs.py::test_program[syntax_error]`
- `regression/test_fixed_defects.py::test_r005_deep_final_value_through_cli`
- `unit/cli/test_cli.py::test_deep_value_does_not_leak_a_traceback`
- `unit/cli/test_cli.py::test_diagnostic_names_the_file_and_line`
- `unit/cli/test_cli.py::test_diagnostics_go_to_stderr_with_phase_exit_code[!pragma nope-SYN080-2]`
- `unit/cli/test_cli.py::test_diagnostics_go_to_stderr_with_phase_exit_code[1 +-SYN007-2]`
- `unit/cli/test_cli.py::test_diagnostics_go_to_stderr_with_phase_exit_code[1 / 0-RUN100-1]`
- `unit/cli/test_cli.py::test_diagnostics_go_to_stderr_with_phase_exit_code[2 ^ 63-MTH001-1]`
- `unit/cli/test_cli.py::test_diagnostics_go_to_stderr_with_phase_exit_code[@-LEX001-2]`
- `unit/cli/test_cli.py::test_diagnostics_go_to_stderr_with_phase_exit_code[x-ASN003-1]`
- `unit/cli/test_cli.py::test_file_errors[directory-Error reading file-1]`
- `unit/cli/test_cli.py::test_file_errors[missing-does not exist-1]`
- `unit/cli/test_cli.py::test_file_errors[not_utf8-not valid UTF-8-2]`
- `unit/cli/test_cli.py::test_file_errors[wrong_ext-Invalid file extension-1]`
- `unit/cli/test_cli.py::test_output_before_an_error_is_kept`
- `unit/cli/test_cli.py::test_sigint_exits_130`
- `unit/cli/test_cli.py::test_warnings_go_to_stderr_and_do_not_fail`
- `unit/cli/test_cli_inprocess.py::test_main_exit_codes[1 +-2]`
- `unit/cli/test_cli_inprocess.py::test_main_exit_codes[1 / 0-1]`
- `unit/cli/test_cli_inprocess.py::test_main_exit_codes[var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\nx-1]`
- `unit/cli/test_cli_inprocess.py::test_run_file_validation[binary]`
- `unit/cli/test_cli_inprocess.py::test_run_file_validation[directory]`
- `unit/cli/test_cli_inprocess.py::test_run_file_validation[ext]`
- `unit/cli/test_cli_inprocess.py::test_run_file_validation[missing]`

## CLI.repl — Interactive REPL

Implementation: `bsharp.py:run_repl` · status: implemented · classification: **fully tested**

- `differential/test_execution_routes.py::test_routes_agree["ab" * 3]`
- `differential/test_execution_routes.py::test_routes_agree["n=" + 42]`
- `differential/test_execution_routes.py::test_routes_agree[(-1) ^ 0.5]`
- `differential/test_execution_routes.py::test_routes_agree[(1, "a")]`
- `differential/test_execution_routes.py::test_routes_agree[-7 % 2]`
- `differential/test_execution_routes.py::test_routes_agree[1 + 2 * 3]`
- `differential/test_execution_routes.py::test_routes_agree[1 +]`
- `differential/test_execution_routes.py::test_routes_agree[1 / 0]`
- `differential/test_execution_routes.py::test_routes_agree[2 ^ 10]`
- `differential/test_execution_routes.py::test_routes_agree[2 ^ 63]`
- `differential/test_execution_routes.py::test_routes_agree[5f]`
- `differential/test_execution_routes.py::test_routes_agree[[1, 2, 3][1..]]`
- `differential/test_execution_routes.py::test_routes_agree[[1] == 1]`
- `differential/test_execution_routes.py::test_routes_agree[__format("{} {}", 1, 2)]`
- `differential/test_execution_routes.py::test_routes_agree[__writeln(1, 2); __write("x"); 3]`
- `differential/test_execution_routes.py::test_routes_agree[cast(3.9, Long)]`
- `differential/test_execution_routes.py::test_routes_agree[container C { var v = 3 }; C::v * 2]`
- `differential/test_execution_routes.py::test_routes_agree[fn f(n) { if n < 2 then return n; return f(n - 1) + f(n - 2) }; f(12)]`
- `differential/test_execution_routes.py::test_routes_agree[fn f(n) { return f(n) }; f(1)]`
- `differential/test_execution_routes.py::test_routes_agree[nan == nan]`
- `differential/test_execution_routes.py::test_routes_agree[struct P { var x = 1 }; P(x = 5)]`
- `differential/test_execution_routes.py::test_routes_agree[try { 1 / 0 } catch (RunTimeError e) { __writeln(e.type) }]`
- `differential/test_execution_routes.py::test_routes_agree[undefined_name]`
- `differential/test_execution_routes.py::test_routes_agree[var a = 1; var a = 2]`
- `differential/test_execution_routes.py::test_routes_agree[var l = [3]; l.push(4); l]`
- `differential/test_execution_routes.py::test_routes_agree[var t = 0; for (var i = 0; i < 5; i++) { t = t + i }; t]`
- `differential/test_execution_routes.py::test_routes_agree[var x = 10; x / 4]`
- `integration/test_pipeline.py::test_failed_line_keeps_earlier_session_state`
- `integration/test_pipeline.py::test_session_context_persists_definitions`
- `stress/test_stress.py::test_long_session`
- `unit/cli/test_cli.py::test_repl_exits_cleanly[]`
- `unit/cli/test_cli.py::test_repl_exits_cleanly[exit()\n]`
- `unit/cli/test_cli.py::test_repl_exits_cleanly[quit()\n]`
- `unit/cli/test_cli.py::test_repl_keeps_pragmas_between_lines`
- `unit/cli/test_cli.py::test_repl_reports_errors_and_continues`
- `unit/cli/test_cli.py::test_repl_session_keeps_state`
- `unit/cli/test_cli_inprocess.py::test_repl_deep_value_reports_instead_of_crashing`
- `unit/cli/test_cli_inprocess.py::test_repl_eof_exits`
- `unit/cli/test_cli_inprocess.py::test_repl_in_process`

## CLI.build — bsharp build (compilation command)

Implementation: `not present` · status: not_implemented · classification: **not implemented**

- `unit/compiler/test_backend_status.py::test_build_commands_are_not_available[args0]`
- `unit/compiler/test_backend_status.py::test_build_commands_are_not_available[args1]`
- `unit/compiler/test_backend_status.py::test_build_commands_are_not_available[args2]`

## COMP.backend — Compiler / code-generation backend (LLVM, D, C++)

Implementation: `not present in tree` · status: not_implemented · classification: **not implemented**

- `differential/test_execution_routes.py::test_interpreter_vs_compiler_is_not_applicable`
- `unit/compiler/test_backend_status.py::test_build_commands_are_not_available[args0]`
- `unit/compiler/test_backend_status.py::test_build_commands_are_not_available[args1]`
- `unit/compiler/test_backend_status.py::test_build_commands_are_not_available[args2]`
- `unit/compiler/test_backend_status.py::test_foreign_call_module_is_an_empty_placeholder`
- `unit/compiler/test_backend_status.py::test_no_backend_code_in_the_implementation`

## SDK.templates — bsharp init project templates

Implementation: `SDK/Utils/scan.d` · status: implemented · classification: **fully tested**

- `integration/test_tooling.py::test_main_template_prints_hello`
- `integration/test_tooling.py::test_project_init_template_is_valid`
- `integration/test_tooling.py::test_sdk_config_template_is_json`
- `integration/test_tooling.py::test_sdk_has_two_bsharp_templates`
- `integration/test_tooling.py::test_sdk_templates_are_valid_bsharp[0]`
- `integration/test_tooling.py::test_sdk_templates_are_valid_bsharp[1]`
- `regression/test_fixed_defects.py::test_r014_sdk_templates_were_invalid_bsharp`

## SDK.build — Building and running the D SDK shell

Implementation: `SDK/ (dub)` · status: env_limited · classification: **not applicable**

- `integration/test_tooling.py::test_sdk_builds_with_dub`

## PLG.vscode — VSCode TextMate grammar and snippets

Implementation: `Plugins/VSCode` · status: implemented · classification: **fully tested**

- `integration/test_tooling.py::test_vscode_files_are_valid_json[language-configuration.json]`
- `integration/test_tooling.py::test_vscode_files_are_valid_json[snippets/bsharp.json]`
- `integration/test_tooling.py::test_vscode_files_are_valid_json[syntaxes/bsharp.tmLanguage.json]`
- `integration/test_tooling.py::test_vscode_grammar_knows_every_keyword`
- `integration/test_tooling.py::test_vscode_manifest`
- `integration/test_tooling.py::test_vscode_snippet_bodies_lex`
