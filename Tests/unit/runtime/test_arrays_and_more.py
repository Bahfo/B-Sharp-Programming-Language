"""Typed arrays, element-wise list arithmetic, multi-declarations, and the
smaller features: positions, cast parsing, warnings, __time__."""

import pytest

from utilities.checks import expect_error, expect_value
from utilities.harness import parse, run, strip_ansi

feature = pytest.mark.feature


# ------------------------------------------------------------ element-wise


@feature("RUN.lists")
@pytest.mark.parametrize(
    "src, value",
    [
        ("[4, 6] / 2", "[2.0, 3.0]"),
        ("[1, 2] * 2.5", "[2.5, 5.0]"),
        ("[1, [2, 4]] / 2", "[0.5, [1.0, 2.0]]"),       # recurses into nested lists
        ('[1, "a"] * 2', '[2, "aa"]'),                    # each element's own `*`
        ("[1, 2] * [3, 4]", "[3, 8]"),                    # equal lengths pair up
        ("var a : Integer[] = [4, 6]\na / 2", "[2.0, 3.0]"),
        ("var a : Integer[] = [4, 6]\na * 2", "[8, 12]"),
    ],
)
def test_elementwise_operations(src, value):
    expect_value(src, value)


@feature("RUN.lists")
@pytest.mark.parametrize(
    "src, code",
    [("[4, 6] / 0", "RUN100"), ("[1, 2] / [1, 2]", "RUN113"), ("[1, 2] * [1, 2, 3]", "RUN111")],
)
def test_elementwise_errors(src, code):
    expect_error(src, code)


@feature("RUN.lists")
@pytest.mark.parametrize(
    "src, code",
    [
        ("[true] * 2", "RUN099"),
        ("[none] / 2", "RUN099"),
        ('[1, "a"] / 2', "RUN099"),
        # Negation reports what negating the bare element reports (-"a").
        ('-[1, "a"]', "RUN003"),
        ("-[1, [2, true]]", "RUN003"),
    ],
)
def test_elementwise_reports_unsupported_elements(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ typed arrays


@feature("TYP.arrays")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var a : Float[] = [1.0]\na[3] = 2.0\na", "[1.0, 0.0, 0.0, 2.0]"),
        ('var a : String[] = ["x"]\na[2] = "y"\na', '["x", "", "y"]'),
        ("var a : Bool[] = [true]\na[2] = true\na", "[true, false, true]"),
        ("var a : Char[] = ['a']\na[2] = 'b'\na[1] == cast(0, Char)", "true"),
        ("var a : Integer[] = []\na.push(5)\na[0].type", '"Integer"'),
        ("var a : Integer[] = [1]\na[0] = 2\na", "[2]"),
        ("var a : Float[] = [1.5]\na[0].type", '"Float"'),
        ("var a : Integer[] = [1, 2, 3]\na.drop(2, 1)", "[]"),       # empty range
        ("var a : Integer[] = [1, 2, 3]\na.drop(0, 10)", "[1, 2, 3]"),  # clamped like slices
        ("var a = [1, 2, 3]\na.drop(-1, 2)", "[]"),
        ("var t : Tuple(Integer[]) = ([1], [2])\nt[0].type", '"Array"'),
    ],
)
def test_typed_array_behaviour(src, value):
    expect_value(src, value)


@feature("TYP.arrays", "RUN.lists")
@pytest.mark.parametrize(
    "src, code",
    [
        ("var a : Integer[] = [1]\na[0] = 1.5", "RUN118"),
        ('var t : Tuple(2 : Integer[]) = ([1], ["a"])', "RUN118"),
        ("var a = [1, 2, 3]\na.delete(5)", "RUN110"),
        ("var a = [1, 2, 3]\na.swap(1, 7)", "RUN110"),
        ('var a = [1, 2, 3]\na.delete("x")', "RUN021"),
        ("const a = [1, 2]\na.drop(0, 1)", "MOD001"),
        ("const a = [1, 2]\na.delete(0)", "MOD001"),
    ],
)
def test_typed_array_and_method_errors(src, code):
    expect_error(src, code)


@feature("TYP.arrays")
@pytest.mark.parametrize(
    "src, value",
    [
        # Formerly D006 (Short[] etc. rejected plain literals); with only
        # Integer and Float, every literal context agrees with the scalar rule.
        ("var a : Integer[] = [1, 2]\na", "[1, 2]"),
        ("var a : Integer[] = [1]\na[0] = 5\na", "[5]"),
        ("var a : Integer[] = []\na.push(2)\na", "[2]"),
        ("var a : Float[] = [1.5]\na", "[1.5]"),
        ("fn f(a : Integer[]) { return a }\nf([1, 2])", "[1, 2]"),
    ],
)
def test_typed_arrays_accept_literals_like_scalars(src, value):
    expect_value(src, value)


# ------------------------------------------------------------ multi-declarations


@feature("PAR.decl", "RUN.tuples")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var a, b : Integer\na + b", "0"),
        ("var a, b : Integer = 5\na + b", "10"),           # one value initializes all
        ("const a, b = 2\na * b", "4"),
        ('var a, b = (1, "x")\nb', '"x"'),              # a tuple destructures
        ("var a, b, c = (1, 2, 3)\na + b + c", "6"),
    ],
)
def test_multi_declarations(src, value):
    expect_value(src, value)


@feature("PAR.decl")
@pytest.mark.parametrize(
    "src, code",
    [("var a, b : Float = 300", "ASN005"), ("const a, b = 2\na = 1", "MOD002"),
     ("var a, b = (1, 2, 3)", "ASN007")],
)
def test_multi_declaration_errors(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ chars and casts


@feature("RUN.strings", "TYP.cast")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var c : Char = 'a'\nc + 'b'", '"ab"'),
        ("cast('a', String)", '"a"'),
        ('cast("a", Char)', "'a'"),
        ("cast(65, Char)", "'A'"),
        ("cast(true, Float)", "1.0"),
        ("cast(1.5, Bool)", "true"),
        ("cast(nan, Float)", "nan"),
        ("cast(inf, Float)", "inf"),
        ("cast(nan, Float).type", '"Float"'),
    ],
)
def test_more_conversions(src, value):
    expect_value(src, value)


@feature("RUN.strings", "TYP.cast")
@pytest.mark.parametrize("src, code", [("'a' * 3", "RUN099"), ('cast("ab", Char)', "RUN137")])
def test_more_conversion_errors(src, code):
    expect_error(src, code)


@feature("PAR.cast")
@pytest.mark.parametrize(
    "src, value",
    [
        ("cast(cast(3.7, Integer), String)", '"3"'),           # nested
        ("cast(1, Float) + cast(2, Float)", "3.0"),       # in expressions
        ("var cast = 5\ncast + 1", "6"),                    # plain identifier otherwise
        ("fn f(x) { return cast(x, String) }\nf(9)", '"9"'),
        ("[cast(1, Bool), cast(0, Bool)]", "[true, false]"),
    ],
)
def test_cast_parsing_contexts(src, value):
    expect_value(src, value)


# ------------------------------------------------------------ positions


@feature("LEX.positions", "ERR.render")
@pytest.mark.parametrize(
    "src, line, col",
    [
        ("var x = 1 / 0", 1, 9),
        ("\n\n   y", 3, 4),
        ("fn f() {\n  return 1 / 0\n}\nf()", 2, 10),
        ("var s = \"abc\"\ns[9]", 2, 1),
        ("if true {\n\n    undefined_x\n}", 3, 5),
        ("var t = 'ab'", 1, 9),
        ("for (var i = 0; i < 1; i++) {\n\tx\n}", 2, 2),
    ],
)
def test_error_line_and_column(src, line, col):
    outcome = run(src)
    assert outcome.error is not None and outcome.internal_error is None
    assert (outcome.error.pos_start.line + 1, outcome.error.pos_start.col + 1) == (line, col)


@feature("LEX.positions")
def test_crlf_sources_count_lines_like_lf():
    outcome = run("var a = 1\r\nvar b = 2\r\nzz")
    assert outcome.error_line == 3


@feature("LEX.positions")
def test_imported_module_errors_carry_the_module_position(tmp_path):
    (tmp_path / "m.bsharp").write_text("var ok = 1\n\nvar bad = 1 / 0\n")
    outcome = run('using "m.bsharp"', file_name=str(tmp_path / "main.bsharp"))
    assert outcome.error.pos_start.file_name.endswith("m.bsharp") and outcome.error_line == 3


# ------------------------------------------------------------ warnings


@feature("RUN.warnings")
@pytest.mark.parametrize(
    "src, warns",
    [
        ("fn f() { return 1\n2 }", 1),
        ("fn f() { return 1\n2\n3 }", 2),
        ("fn f() { if true { return 1\n2 } }", 1),
        ("fn f() { while true { return 1\n2 } }", 1),
        ("fn f() { try { return 1\n2 } catch (Error e) { } }", 1),
        ("fn f() { if true { return 1 }\n2 }", 0),     # branch return does not end f
        ("fn f() { return 1 }", 0),
        ("var x = 1\nx", 0),
    ],
)
def test_unreachable_code_warnings(src, warns):
    outcome = run(src)
    assert outcome.ok, outcome.describe()
    assert strip_ansi(outcome.stderr).count("(WRN001)") == warns


@feature("RUN.warnings")
def test_warning_is_emitted_at_definition_not_call():
    outcome = run("fn f() { return 1\n2 }")
    assert "WRN001" in outcome.stderr  # f is never called


# ------------------------------------------------------------ time


@feature("BI.time")
def test_time_is_close_to_the_host_clock():
    import time

    before = time.time()
    value = float(run("__time__()").value_repr)
    after = time.time()
    assert before - 1 <= value <= after + 1


@feature("BI.time")
def test_time_measures_elapsed_work():
    expect_value("var a = __time__()\nvar s = 0\nfor (var i = 0; i < 2000; i++) { s = s + i }\n"
                 "var b = __time__()\nb - a > 0", "true")


@feature("BI.time")
@pytest.mark.parametrize("args", ["1", '"x"', "none"])
def test_time_rejects_any_argument(args):
    expect_error(f"__time__({args})", "RUN138")
