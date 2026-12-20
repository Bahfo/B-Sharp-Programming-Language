"""Strings, chars, lists, tuples, properties, ++/--."""

import pytest

from utilities.checks import expect_error, expect_value

feature = pytest.mark.feature


@feature("RUN.strings")
@pytest.mark.parametrize(
    "src, value",
    [
        ('"ab" + "cd"', '"abcd"'),
        ('"n=" + 5', '"n=5"'),
        ('"x" + 1.5', '"x1.5"'),
        ('"x" + true', '"xtrue"'),
        ("'a' + 'b'", '"ab"'),
        ('"ab" * 3', '"ababab"'),
        ('3 * "ab"', '"ababab"'),
        ('"ab" * 0', '""'),
        ('"abc"[0]', "'a'"),
        ('"abc"[-1]', "'c'"),
        ('"abc"[0..2]', '"ab"'),
        ('"abc"[1..]', '"bc"'),
        ('"abc"[..1]', '"a"'),
        ('"abc"[2..0]', '""'),
        ('"abc".length', "3"),
        ('"".size', "0"),
        ('"héllo".length', "5"),
    ],
)
def test_string_operations(src, value):
    expect_value(src, value)


@feature("RUN.strings")
@pytest.mark.parametrize(
    "src, code",
    [
        ('"a" * -1', "RUN107"),
        ('"a" * 2.5', "RUN108"),
        ('"a" * true', "RUN108"),
        ('"a" * 1000000000000', "MTH001"),
        ('"abc"[10]', "RUN011"),
        ('"abc"[-10]', "RUN011"),
        ('var s = "abc"\ns[0] = \'z\'', "RUN013"),
        ('"abc"["a"..]', "RUN021"),
        ('-"a"', "RUN003"),
        ('"x".foo', "RUN010"),
        ('"x".foo()', "RUN022"),
        ('"x".length()', "RUN022"),
    ],
)
def test_string_errors(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ lists


@feature("RUN.lists")
@pytest.mark.parametrize(
    "src, value",
    [
        ("[]", "[]"),
        ("[1, \"a\", true, none, [2]]", '[1, "a", true, none, [2]]'),
        ("var l = [1, 2, 3]\nl[0] + l[2]", "4"),
        ("var l = [1, 2, 3]\nl[-1]", "3"),
        ("var l = [[1, 2], [3]]\nl[0][1]", "2"),
        ("var l = [1, 2, 3]\nl[1] = 9\nl", "[1, 9, 3]"),
        ("var l = [1, 2, 3]\nl[1..]", "[2, 3]"),
        ("var l = [1, 2, 3]\nl[-100..100]", "[1, 2, 3]"),
        ("var l = [1, 2, 3]\nl.length", "3"),
        ("var l = [1]\nl.push(2)\nl", "[1, 2]"),
        ("var l = [1, 3]\nl.push(2, 1)\nl", "[1, 2, 3]"),
        ("var l = [1]\nl.append(2)\nl", "[1, 2]"),
        ("var l = [1, 2, 3]\nl.delete(0)\nl", "[2, 3]"),
        ("var l = [1, 2, 3, 4]\nvar d = l.drop(1, 3)\nd", "[2, 3]"),
        ("var l = [1, 2, 3, 4]\nl.drop(1, 3)\nl", "[1, 4]"),
        ("var l = [1]\nvar r = l.push(2)\nr", "none"),
        ("var l = [1, 2, 3]\nl[10] = 1\nl.length", "11"),
        ("var l = [1, 2, 3]\nl[5] = 1\nl", "[1, 2, 3, none, none, 1]"),
        ("var l = []\nl[0][0][0] = 1\nl", "[[[1]]]"),
        ("var x = [1]\nx.push(x)\nx", "[1, [1]]"),
    ],
)
def test_list_operations(src, value):
    expect_value(src, value)


@feature("RUN.lists")
def test_swap():
    expect_value("var l = [1, 2, 3]\nl.swap(9, 0)\nl", "[9, 2, 3]")


@feature("RUN.lists")
@pytest.mark.parametrize(
    "src, code",
    [
        ("[1][5]", "RUN011"),
        ("[1][-5]", "RUN011"),
        ("[1][1.5]", "RUN021"),
        ('[1]["a"]', "RUN021"),
        ("[1][true]", "RUN021"),
        ("[1][none]", "RUN021"),
        ("[1][0][0]", "RUN012"),
        ("var x = [1]\nx[0][0] = 1", "RUN014"),
        ("var x = [1, 2, 3]\nx[2000000] = 1", "RUN110"),
        ("var x = [1, 2, 3]\nx[-10] = 1", "RUN110"),
        ("var l = [1]\nl.push()", "RUN023"),
        ("var l = [1]\nl.push(1, 2, 3)", "RUN023"),
        ("var l = [1]\nl.append()", "RUN023"),
        ("var l = [1, 2, 3]\nl.push(9, 5)", "RUN109"),
        ("var l = [1]\nl.pop()", "RUN022"),
        ("var l = [1]\nl.sort()", "RUN022"),
        ("var x = 5\nx.push(1)", "RUN022"),
        ("var x = [1]\nx.length = 5", "RUN153"),
        ("[1].foo", "RUN010"),
    ],
)
def test_list_errors(src, code):
    expect_error(src, code)


@feature("RUN.lists")
def test_auto_grow_limit_is_exclusive_of_one_million_and_one():
    expect_value("var l = []\nl[999999] = 1\nl.length", "1000000")
    expect_error("var l = [1]\nl[1000001] = 9", "RUN110")


# ------------------------------------------------------------ tuples


@feature("RUN.tuples")
@pytest.mark.parametrize(
    "src, value",
    [
        ("(1, 2, 3)[1]", "2"),
        ("(1, 2, 3)[-1]", "3"),
        ("(1, 2, 3)[0..2]", "(1, 2)"),
        ("(1, 2).length", "2"),
        ("(1, 2).type", '"Tuple"'),
        ("(1,)", "(1)"),
        ("()", "()"),
        ("var a, b = (1, 2)\na + b", "3"),
        ("fn f() { return 1, 2 }\nvar t = f()\nt[1]", "2"),
    ],
)
def test_tuple_operations(src, value):
    expect_value(src, value)


@feature("RUN.tuples")
@pytest.mark.parametrize(
    "src, code",
    [
        ("(1, 2, 3)[5]", "RUN011"),
        ("var t = (1, 2)\nt[0] = 5", "RUN139"),
        ("var t = (1, 2)\nt.push(3)", "RUN139"),
        ("(1, 2) * 2", "RUN099"),
        ("var a, b = (1, 2, 3)", "ASN007"),
        ("var a, b, c = (1, 2)", "ASN007"),
    ],
)
def test_tuple_errors(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ properties


@feature("RUN.props")
@pytest.mark.parametrize(
    "src, value",
    [
        ("5.type", '"Integer"'), ("(1.5).type", '"Float"'),
        ('"s".type', '"String"'), ("'c'.type", '"Char"'), ("true.type", '"Bool"'),
        ("none.type", '"Empty"'), ("nan.type", '"NaN"'), ("inf.type", '"Inf"'),
        ("[1].type", '"List"'), ("var a : Integer[] = [1]\na.type", '"Array"'),
        ("__writeln.type", '"Function"'), ("fn f() { }\nf.type", '"Function"'),
        ("struct Pt { var x : Integer }\nPt.type", '"StructDefinition"'),
        ("[1, 2].size", "2"), ("(1, 2, 3).size", "3"),
    ],
)
def test_type_and_size_properties(src, value):
    expect_value(src, value)


@feature("RUN.props")
@pytest.mark.parametrize("src", ["1.b", "none.x", "true.x", "nan.x", "'a'.x", "__writeln.x"])
def test_unknown_property_is_run010(src):
    expect_error(src, "RUN010")


# ------------------------------------------------------------ ++ / --


@feature("RUN.increment")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var x = 1\nx++\nx", "2"),
        ("var x = 1\nx--\nx", "0"),
        ("var x = 1\n++x\nx", "2"),
        ("var x = 1\n--x\nx", "0"),
        ("var x = 1\nx++\nx++\n++x\n--x\nx", "3"),
        ("var x : Integer = 126\nx++\nx", "127"),
        ("var i = 0\nwhile i < 5 { i++ }\ni", "5"),
    ],
)
def test_increment(src, value):
    expect_value(src, value)


@feature("RUN.increment")
@pytest.mark.parametrize(
    "src, code",
    [
        ("var x : Integer = 9223372036854775807\nx++", "MTH001"),
        ("var x : Integer = -9223372036854775807 - 1\nx--", "MTH001"),
        ("var x = 9223372036854775807\nx++", "MTH001"),
        ('var s = "a"\ns++', "RUN005"),
        ("var f = 1.5\nf++", "RUN005"),
        ("var n = none\nn++", "RUN005"),
        ("var l = [1]\nl++", "RUN005"),
        ("const c = 1\nc++", "MOD002"),
        ("y++", "ASN003"),
    ],
)
def test_increment_errors(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ control flow


@feature("RUN.control")
@pytest.mark.parametrize(
    "src, value",
    [
        ("if true then 1 else 2", "1"),
        ("if false then 1 else 2", "2"),
        ("var x = if false then 1\nx", "none"),
        ("var s = 85\nvar g = \"\"\nif (s >= 90) { g = \"A\" } elif (s >= 80) { g = \"B\" } else { g = \"C\" }\ng", '"B"'),
        ("var n = 0\nwhile n < 10 { n++ }\nn", "10"),
        ("var n = 0\nwhile true { n++\nif n == 3 { break } }\nn", "3"),
        ("var i = 0\nvar s = 0\nwhile i < 5 { i++\nif i == 2 { continue }\ns = s + i }\ns", "13"),
        ("var i = 0\ndo { i++ } while (i < 3)\ni", "3"),
        ("var i = 10\ndo { i++ } while (i < 3)\ni", "11"),   # body runs once
        ("var s = 0\nfor (var i = 1; i <= 4; i++) { s = s + i }\ns", "10"),
        ("var s = 0\nfor (var i = 0; i < 10; i++) { if i == 5 { break }\ns = s + i }\ns", "10"),
        ("var s = \"\"\nfor (var r = 0; r < 2; r++) { for (var c = 0; c < 3; c++) { s = s + c } }\ns", '"012012"'),
        ("var i = 0\nfor (i = 0; i < 3; i++) { }\ni", "3"),
        ("fn f() { for (var i = 0; i < 5; i++) { if i == 2 then return i } }\nf()", "2"),
        ("while false { }", "none"),
        ("pass", "none"),
    ],
)
def test_control_flow(src, value):
    expect_value(src, value)


@feature("RUN.control")
@pytest.mark.parametrize(
    "src, code",
    [
        ("break", "RUN024"),
        ("continue", "RUN025"),
        ("if true { break }", "RUN024"),
        ("fn f() { break }\nf()", "RUN024"),
        ("while true { fn g() { break }\ng() }", "RUN024"),
        ("return 1", "RUN008"),
        ("for (var i = 0; 1 / 0; i++) { }", "RUN100"),
        ("for (var i = 0; i < 1; 1 / 0) { }", "RUN100"),
        ("for (var i = 9223372036854775806; i > 0; i++) { }", "MTH001"),
    ],
)
def test_control_flow_errors(src, code):
    expect_error(src, code)


@feature("RUN.control")
def test_for_loop_side_effects_and_order():
    from utilities.checks import expect_stdout

    expect_stdout(
        "for (var i = 0; i < 3; i++) { __write(i) }\n__writeln()", "012\n")
