"""Type rules observed through programs: annotations, arrays, tuples, casts."""

import pytest

from utilities.checks import expect_error, expect_type, expect_value

feature = pytest.mark.feature


# ------------------------------------------------------------ literal types


@feature("TYP.annotations", "LEX.suffix")
@pytest.mark.parametrize(
    "src, type_name",
    [("5", "Long"), ("5b", "Short"), ("5s", "Single"), ("5i", "Integer"), ("5L", "Long"),
     ("1.5", "Double"), ("1.5f", "Float"), ("5f", "Float"), ("5d", "Double"),
     ("true", "Bool"), ("'a'", "Char"), ('"a"', "String"), ("none", "Empty"),
     ("nan", "NaN"), ("inf", "Inf"), ("[1]", "List"), ("(1, 2)", "Tuple")],
)
def test_literal_types(src, type_name):
    expect_type(src, type_name)


@feature("TYP.annotations")
@pytest.mark.parametrize(
    "decl, type_name, value",
    [
        ("var x : Short", "Short", "0"),
        ("var x : Single", "Single", "0"),
        ("var x : Integer", "Integer", "0"),
        ("var x : Long", "Long", "0"),
        ("var x : Float", "Float", "0.0"),
        ("var x : Double", "Double", "0.0"),
        ("var x : Bool", "Bool", "false"),
        ("var x : String", "String", '""'),
        ("var x : Empty", "Empty", "none"),
    ],
)
def test_declared_defaults(decl, type_name, value):
    expect_value(f"{decl}\nx", value)
    expect_type(f"{decl}\nx", type_name)


@feature("TYP.annotations")
@pytest.mark.parametrize(
    "src, type_name",
    [
        ("var x : Short = 127\nx", "Short"),
        ("var x : Short = -128\nx", "Short"),
        ("var x : Integer = 5\nx", "Integer"),
        ("var x : Float = 2.5\nx", "Float"),
        ("var x : Double = 2.5\nx", "Double"),
        ("var x : Short = 100b\nx", "Short"),
    ],
)
def test_literal_narrowing_into_annotation(src, type_name):
    expect_type(src, type_name)


@feature("TYP.annotations")
@pytest.mark.parametrize(
    "src, code",
    [
        ("var x : Short = 128", "ASN005"),     # out of range literal
        ("var x : Short = -129", "ASN005"),
        ("var x : Double = 1", "ASN005"),      # kind-strict: int literal
        ("var x : Long = 2.0", "ASN005"),
        ("var x : Integer = 5.5", "ASN005"),
        ("var x : Long = \"a\"", "ASN005"),
        ("var x : Char = \"a\"", "ASN005"),
        ("var x : String = 'a'", "ASN005"),
        ("var x : Bool = 1", "ASN005"),
        ("var x : List = 1", "ASN005"),
        ("var x : Function = 1", "ASN005"),
        ("var x : Empty = 1", "ASN004"),
        ("var x : Double = inf", "ASN005"),
        ("var x : Double = nan", "ASN005"),
        ("var x : Integer = 5\nvar y : Long = x", "ASN005"),  # no implicit widening
        ("var x : Long = 5\nvar y : Integer = x", "ASN005"),
        ("var x : Short = 100\nx = x + 100", "ASN005"),      # Long result
        ("var x : Short = 200b", "MTH001"),
    ],
)
def test_annotation_violations(src, code):
    expect_error(src, code)


@feature("TYP.annotations", "RUN.int_arith")
@pytest.mark.parametrize(
    "src, type_name",
    [
        ("var a : Short = 1\nvar b : Short = 2\na + b", "Short"),
        ("var a : Short = 1\nvar b : Integer = 2\na + b", "Integer"),
        ("var a : Short = 1\na + 1", "Long"),          # literal 1 is Long
        ("var a : Float = 1.0f\na + 1.0f", "Float"),
        ("var a : Float = 1.0f\nvar b : Long = 1\na + b", "Double"),
        ("var a : Float = 1.0f\nvar b : Integer = 1\na + b", "Float"),
        ("1 + 1.5", "Double"),
        ("5 / 2", "Double"),
    ],
)
def test_result_types_follow_promotion(src, type_name):
    expect_type(src, type_name)


# ------------------------------------------------------------ arrays


@feature("TYP.arrays")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var a : Long[] = [1, 2]\na", "[1, 2]"),
        ("var a : Long[] = []\na.push(3)\na", "[3]"),
        ("var a : Long[][] = [[1], [2, 3]]\na[1][1]", "3"),
        ("var a : String[] = [\"x\"]\na[0]", '"x"'),
        ("var a : Long[] = [1]\na[3] = 9\na", "[1, 0, 0, 9]"),
        ("var a : Long[][] = [[1], [2, 3]]\na[1][5] = 1\na", "[[1], [2, 3, 0, 0, 0, 1]]"),
    ],
)
def test_typed_arrays(src, value):
    expect_value(src, value)


@feature("TYP.arrays")
@pytest.mark.parametrize(
    "src, code",
    [
        ('var a : Long[] = [1, "a"]', "RUN118"),
        ("var a : Long[] = [[1]]", "RUN118"),
        ("var a : Long[][] = [1]", "RUN118"),
        ('var a : Long[] = [1]\na[0] = "a"', "RUN118"),
        ('var a : Long[] = [1]\na.push("a")', "RUN118"),
        ("var a : Long[] = [none]", "RUN115"),
        ('var a : Long[] = [1]\na = ["hi"]', "RUN118"),
    ],
)
def test_typed_array_violations(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ tuples


@feature("TYP.tuples")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var t : Tuple = (1, \"a\", true)\nt", '(1, "a", true)'),
        ("var t : Tuple(Long) = (1, 2, 3)\nt", "(1, 2, 3)"),
        ("var t : Tuple(2 : Long) = (1, 2)\nt", "(1, 2)"),
        ("var t : Tuple(Long, String) = (1, \"a\")\nt", '(1, "a")'),
        ("var t : Tuple(2 : Long, String) = (1, 2, \"a\")\nt", '(1, 2, "a")'),
        ("var t : Tuple() = ()\nt", "()"),
        ("var t : Tuple(0 : Long) = ()\nt", "()"),
        ("var t : Tuple(2 : Tuple(2 : Long)) = ((1, 2), (3, 4))\nt", "((1, 2), (3, 4))"),
        ("fn f() -> Tuple(2 : Long) { return 1, 2 }\nf()", "(1, 2)"),
    ],
)
def test_tuple_specs_accept(src, value):
    expect_value(src, value)


@feature("TYP.tuples")
@pytest.mark.parametrize(
    "src",
    [
        "var t : Tuple(2 : Long) = (1, 2, 3)",
        "var t : Tuple(Long, String) = (1, 2)",
        "var t : Tuple() = (1,)",
        "var t : Tuple(Long) = (1, \"a\")",
        "var t : Tuple(2 : Tuple(2 : Long)) = ((1, 2), (3,))",
        "var t : Tuple(300000000 : Long) = ()",
        "var t : Tuple(99999999999999999999 : Long) = ()",
    ],
)
def test_tuple_specs_reject(src):
    expect_error(src, "ASN006")


@feature("TYP.tuples")
def test_non_tuple_value_is_a_type_mismatch():
    expect_error("var t : Tuple(Long) = [1]", "ASN005")


# ------------------------------------------------------------ special types


@feature("TYP.special")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var f : Function = __writeln\nf == __writeln", "true"),
        ("fn g() { return 1 }\nvar f : Function = g\nf()", "1"),
        ("var e : Empty = none\ne", "none"),
        ("var n : NaN = nan\nn", "nan"),
        ("var i : Inf = inf\ni", "inf"),
        ("var c : Char = 'z'\nc", "'z'"),
        ("var b : Bool = true\nb", "true"),
    ],
)
def test_special_type_annotations(src, value):
    expect_value(src, value)


@feature("TYP.special")
@pytest.mark.parametrize(
    "src, code",
    [("var e : Empty = none\ne = 1", "ASN004"), ("var i : Inf = 1", "ASN005"),
     ("struct P { var x = 0 }\nvar p : P = P()", "SYN018")],
)
def test_special_type_violations(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ cast


@feature("TYP.cast")
@pytest.mark.parametrize(
    "src, value",
    [
        ("cast(3.9, Long)", "3"),
        ("cast(-3.9, Long)", "-3"),
        ("cast(1000, Short)", "-24"),          # explicit casts wrap (spec R4.6)
        ("cast(3, Double)", "3.0"),
        ("cast(3, Float)", "3.0"),
        ("cast(16777217, Float)", "16777216.0"),
        ('cast("12", Long)', "12"),
        ('cast(" 12 ", Long)', "12"),
        ('cast("1.5", Double)', "1.5"),
        ('cast("inf", Double)', "inf"),
        ("cast('a', Long)", "97"),
        ("cast(97, Char)", "'a'"),
        ("cast(true, Long)", "1"),
        ("cast(1, Bool)", "true"),
        ("cast(0, Bool)", "false"),
        ("cast(1, String)", '"1"'),
        ("cast([1, 2], String)", '"[1, 2]"'),
        ("cast(1.5, Short)", "1"),
    ],
)
def test_cast_conversions(src, value):
    expect_value(src, value)


@feature("TYP.cast")
@pytest.mark.parametrize(
    "src, code",
    [
        ('cast("abc", Long)', "RUN136"),
        ('cast("", Long)', "RUN136"),
        ('cast("1e5", Long)', "RUN136"),
        ('cast("99999999999999999999", Long)', "RUN136"),
        ('cast("1e999", Double)', "MTH001"),
        ("cast(1e300, Float)", "MTH001"),
        ("cast(inf, Long)", "RUN137"),
        ("cast(nan, Long)", "RUN137"),
        ("cast(none, Long)", "RUN137"),
        ("cast([1], Long)", "RUN137"),
        ("cast(-1, Char)", "RUN137"),
        ("cast(99999999999, Char)", "RUN137"),
    ],
)
def test_cast_failures(src, code):
    expect_error(src, code)
