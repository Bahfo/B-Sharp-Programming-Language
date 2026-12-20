"""Type rules observed through programs: annotations, arrays, tuples, casts."""

import pytest

from utilities.checks import expect_error, expect_type, expect_value

feature = pytest.mark.feature


# ------------------------------------------------------------ literal types


@feature("TYP.annotations")
@pytest.mark.parametrize(
    "src, type_name",
    [("5", "Integer"), ("1.5", "Float"), ("5.0", "Float"), ("1e5", "Float"),
     ("true", "Bool"), ("'a'", "Char"), ('"a"', "String"), ("none", "Empty"),
     ("nan", "NaN"), ("inf", "Inf"), ("[1]", "List"), ("(1, 2)", "Tuple")],
)
def test_literal_types(src, type_name):
    expect_type(src, type_name)


@feature("TYP.annotations")
@pytest.mark.parametrize(
    "decl, type_name, value",
    [
        ("var x : Integer", "Integer", "0"),
        ("var x : Float", "Float", "0.0"),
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
        ("var x : Integer = 5\nx", "Integer"),
        ("var x : Integer = -9223372036854775808\nx", "Integer"),
        ("var x : Float = 2.5\nx", "Float"),
    ],
)
def test_literal_narrowing_into_annotation(src, type_name):
    expect_type(src, type_name)


@feature("TYP.annotations")
@pytest.mark.parametrize(
    "src, code",
    [
        ("var x : Integer = 9223372036854775808", "MTH001"),  # out of range
        ("var x : Integer = -9223372036854775809", "MTH001"),
        ("var x : Float = 1", "ASN005"),      # kind-strict: int literal
        ("var x : Integer = 2.0", "ASN005"),
        ("var x : Integer = 5.5", "ASN005"),
        ("var x : Integer = \"a\"", "ASN005"),
        ("var x : Char = \"a\"", "ASN005"),
        ("var x : String = 'a'", "ASN005"),
        ("var x : Bool = 1", "ASN005"),
        ("var x : List = 1", "ASN005"),
        ("var x : Function = 1", "ASN005"),
        ("var x : Empty = 1", "ASN004"),
        ("var x : Float = inf", "ASN005"),
        ("var x : Float = nan", "ASN005"),
        ("var x : Integer = 5\nvar y : Float = x", "ASN005"),  # no implicit conversion
        ("var x : Float = 5.0\nvar y : Integer = x", "ASN005"),
        ("var x : Integer = 1\nx = x + 0.5", "ASN005"),       # Float result
    ],
)
def test_annotation_violations(src, code):
    expect_error(src, code)


@feature("TYP.annotations", "RUN.int_arith")
@pytest.mark.parametrize(
    "src, type_name",
    [
        ("var a : Integer = 1\nvar b : Integer = 2\na + b", "Integer"),
        ("var a : Float = 1.0\na + 1.0", "Float"),
        ("var a : Float = 1.0\nvar b : Integer = 1\na + b", "Float"),
        ("var a : Integer = 1\nvar b : Float = 1.0\na + b", "Float"),
        ("1 + 1.5", "Float"),
        ("5 / 2", "Float"),
    ],
)
def test_result_types_follow_promotion(src, type_name):
    expect_type(src, type_name)


# ------------------------------------------------------------ arrays


@feature("TYP.arrays")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var a : Integer[] = [1, 2]\na", "[1, 2]"),
        ("var a : Integer[] = []\na.push(3)\na", "[3]"),
        ("var a : Integer[][] = [[1], [2, 3]]\na[1][1]", "3"),
        ("var a : String[] = [\"x\"]\na[0]", '"x"'),
        ("var a : Integer[] = [1]\na[3] = 9\na", "[1, 0, 0, 9]"),
        ("var a : Integer[][] = [[1], [2, 3]]\na[1][5] = 1\na", "[[1], [2, 3, 0, 0, 0, 1]]"),
    ],
)
def test_typed_arrays(src, value):
    expect_value(src, value)


@feature("TYP.arrays")
@pytest.mark.parametrize(
    "src, code",
    [
        ('var a : Integer[] = [1, "a"]', "RUN118"),
        ("var a : Integer[] = [[1]]", "RUN118"),
        ("var a : Integer[][] = [1]", "RUN118"),
        ('var a : Integer[] = [1]\na[0] = "a"', "RUN118"),
        ('var a : Integer[] = [1]\na.push("a")', "RUN118"),
        ("var a : Integer[] = [none]", "RUN115"),
        ('var a : Integer[] = [1]\na = ["hi"]', "RUN118"),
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
        ("var t : Tuple(Integer) = (1, 2, 3)\nt", "(1, 2, 3)"),
        ("var t : Tuple(2 : Integer) = (1, 2)\nt", "(1, 2)"),
        ("var t : Tuple(Integer, String) = (1, \"a\")\nt", '(1, "a")'),
        ("var t : Tuple(2 : Integer, String) = (1, 2, \"a\")\nt", '(1, 2, "a")'),
        ("var t : Tuple() = ()\nt", "()"),
        ("var t : Tuple(0 : Integer) = ()\nt", "()"),
        ("var t : Tuple(2 : Tuple(2 : Integer)) = ((1, 2), (3, 4))\nt", "((1, 2), (3, 4))"),
        ("fn f() -> Tuple(2 : Integer) { return 1, 2 }\nf()", "(1, 2)"),
    ],
)
def test_tuple_specs_accept(src, value):
    expect_value(src, value)


@feature("TYP.tuples")
@pytest.mark.parametrize(
    "src",
    [
        "var t : Tuple(2 : Integer) = (1, 2, 3)",
        "var t : Tuple(Integer, String) = (1, 2)",
        "var t : Tuple() = (1,)",
        "var t : Tuple(Integer) = (1, \"a\")",
        "var t : Tuple(2 : Tuple(2 : Integer)) = ((1, 2), (3,))",
        "var t : Tuple(300000000 : Integer) = ()",
        "var t : Tuple(99999999999999999999 : Integer) = ()",
    ],
)
def test_tuple_specs_reject(src):
    expect_error(src, "ASN006")


@feature("TYP.tuples")
def test_non_tuple_value_is_a_type_mismatch():
    expect_error("var t : Tuple(Integer) = [1]", "ASN005")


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
        ("cast(3.9, Integer)", "3"),
        ("cast(-3.9, Integer)", "-3"),
        ("cast(3, Float)", "3.0"),
        ("cast(16777217, Float)", "16777217.0"),
        ("cast(1e300, Float)", "1e+300"),
        ('cast("12", Integer)', "12"),
        ('cast(" 12 ", Integer)', "12"),
        ('cast("1.5", Float)', "1.5"),
        ('cast("inf", Float)', "inf"),
        ("cast('a', Integer)", "97"),
        ("cast(97, Char)", "'a'"),
        ("cast(true, Integer)", "1"),
        ("cast(1, Bool)", "true"),
        ("cast(0, Bool)", "false"),
        ("cast(1, String)", '"1"'),
        ("cast([1, 2], String)", '"[1, 2]"'),
    ],
)
def test_cast_conversions(src, value):
    expect_value(src, value)


@feature("TYP.cast")
@pytest.mark.parametrize(
    "src, code",
    [
        ('cast("abc", Integer)', "RUN136"),
        ('cast("", Integer)', "RUN136"),
        ('cast("1e5", Integer)', "RUN136"),
        ('cast("99999999999999999999", Integer)', "RUN136"),
        ('cast("1e999", Float)', "MTH001"),
        ("cast(inf, Integer)", "RUN137"),
        ("cast(nan, Integer)", "RUN137"),
        ("cast(none, Integer)", "RUN137"),
        ("cast([1], Integer)", "RUN137"),
        ("cast(-1, Char)", "RUN137"),
        ("cast(99999999999, Char)", "RUN137"),
    ],
)
def test_cast_failures(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ removed in 0.2.0


@feature("TYP.removed")
@pytest.mark.parametrize(
    "src",
    [
        "var x : Short = 1",
        "var x : Single = 1",
        "var x : Long = 1",
        "var x : Double = 1.5",
        "var a : Long[] = [1]",
        "cast(1, Double)",
        "fn f(x : Long) { return x }",
    ],
)
def test_removed_type_names_are_syn107(src):
    expect_error(src, "SYN107")


@feature("TYP.removed")
@pytest.mark.parametrize("src", ["5b", "5s", "5i", "5L", "5l", "5f", "5d", "1.5f", "1.5D", "1e5f"])
def test_removed_numeric_suffixes_are_syn108(src):
    expect_error(src, "SYN108")
