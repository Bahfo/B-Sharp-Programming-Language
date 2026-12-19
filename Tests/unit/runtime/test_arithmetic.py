"""Runtime arithmetic: integers, floats, division family, power, overflow."""

import pytest

from utilities.checks import expect_error, expect_type, expect_value

feature = pytest.mark.feature

LONG_MAX = "9223372036854775807"
LONG_MIN_EXPR = "(-9223372036854775807 - 1)"


@feature("RUN.int_arith")
@pytest.mark.parametrize(
    "src, value",
    [
        ("1 + 2", "3"),
        ("2 + 3 * 4", "14"),
        ("(2 + 3) * 4", "20"),
        ("10 - 4 - 3", "3"),
        ("-5 + 2", "-3"),
        ("- -5", "5"),
        ("2 * -3", "-6"),
        ("+7", "7"),
        ("1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10", "55"),
        ("((1 + 2) * (3 + 4)) - (5 * (6 - 7))", "26"),
        (f"{LONG_MAX} - 1", "9223372036854775806"),
        ("-9223372036854775808", "-9223372036854775808"),
        (f"{LONG_MIN_EXPR} + 1", "-9223372036854775807"),
    ],
)
def test_integer_arithmetic(src, value):
    expect_value(src, value)
    expect_type(src, "Long")


@feature("RUN.int_arith")
@pytest.mark.parametrize(
    "src",
    [
        f"{LONG_MAX} + 1",
        f"{LONG_MIN_EXPR} - 1",
        f"{LONG_MAX} * 2",
        f"-{LONG_MIN_EXPR}",
        "9223372036854775808",
        "99999999999999999999",
        "var x : Short = 127\nx + 1b",
        "var x : Short = -128\n-x",
        "var x : Integer = 2147483647\nx + 1i",
        "var x : Single = 32767\nx + 1s",
        "128b",
    ],
)
def test_integer_overflow_is_mth001(src):
    expect_error(src, "MTH001")


@feature("RUN.int_arith")
def test_mixed_width_promotes_before_checking():
    # Short + Long promotes to Long, so 127b + 1 does not overflow
    expect_value("var x : Short = 127\nx + 1", "128")
    expect_type("var x : Short = 127\nx + 1", "Long")


@feature("RUN.float_arith")
@pytest.mark.parametrize(
    "src, value",
    [
        ("1.5 + 2.25", "3.75"),
        ("0.1 + 0.2", "0.30000000000000004"),
        ("1.0 - 3.0", "-2.0"),
        ("2.5 * 4", "10.0"),
        ("1 + 0.5", "1.5"),
        ("1.0 / 3.0 * 3.0", "1.0"),
        ("1.5f + 1.5f", "3.0"),
        ("0.1f + 0.2f", "0.3"),
        ("-0.0", "-0.0"),
        ("1e308 * 1", "1e+308"),
    ],
)
def test_float_arithmetic(src, value):
    expect_value(src, value)


@feature("RUN.float_arith")
@pytest.mark.parametrize(
    "src",
    ["1e308 + 1e308", "1.7976931348623157e308 * 2", "1e999", "-1e999", "1e39f",
     "var x : Float = 1e39", "var x : Double = 1e999", "var x = 1e308 * 10"],
)
def test_float_overflow_is_mth001(src):
    expect_error(src, "MTH001")


@feature("RUN.div")
@pytest.mark.parametrize(
    "src, value",
    [
        ("7 / 2", "3.5"),
        ("4 / 2", "2.0"),
        ("-7 / 2", "-3.5"),
        ("7 % 2", "3"),
        ("-7 % 2", "-3"),          # integer division truncates toward zero
        ("7 % -2", "-3"),
        ("7 ~ 3", "1"),
        ("-7 ~ 2", "-1"),          # remainder takes the dividend's sign
        ("7 ~ -2", "1"),
        ("0 ~ 5", "0"),
        (f"{LONG_MIN_EXPR} ~ -1", "0"),
        (f"{LONG_MIN_EXPR} / -1", "9.223372036854776e+18"),
    ],
)
def test_division_family(src, value):
    expect_value(src, value)


@feature("RUN.div")
@pytest.mark.parametrize(
    "src, code",
    [
        ("1 / 0", "RUN100"),
        ("1.0 / 0", "RUN100"),
        ("1 / 0.0", "RUN100"),
        ("1 % 0", "RUN100"),
        ("1 ~ 0", "RUN104"),
        ("1.0 % 2", "RUN101"),
        ("5 % 2.0", "RUN101"),
        ("1.0 ~ 2", "RUN103"),
        (f"{LONG_MIN_EXPR} % -1", "MTH001"),
    ],
)
def test_division_errors(src, code):
    expect_error(src, code)


@feature("RUN.power")
@pytest.mark.parametrize(
    "src, value",
    [
        ("2 ^ 10", "1024"),
        ("2 ^ 3 ^ 2", "512"),       # right-associative
        ("(2 ^ 3) ^ 2", "64"),
        ("-2 ^ 2", "-4"),           # unary minus applies to the power
        ("(-2) ^ 3", "-8"),
        ("(-2) ^ 63", "-9223372036854775808"),
        ("0 ^ 0", "1"),
        ("1 ^ 1000000", "1"),
        ("(-1) ^ 1000001", "-1"),
        ("2 ^ -1", "0.5"),
        ("4 ^ 0.5", "2.0"),
        ("4 ^ -0.5", "0.5"),
        ("2.0 ^ 3", "8.0"),
    ],
)
def test_power(src, value):
    expect_value(src, value)


@feature("RUN.power")
@pytest.mark.parametrize(
    "src, code",
    [
        ("2 ^ 63", "MTH001"),
        ("2 ^ 1000", "MTH001"),
        ("10 ^ 400", "MTH001"),
        ("(-2) ^ 64", "MTH001"),
        ("2.0 ^ 10000", "MTH001"),
        ("0 ^ -1", "RUN105"),
        ("0.0 ^ -1", "RUN105"),
        ("(-1) ^ 0.5", "MTH002"),
        ("(-8) ^ (1 / 3)", "MTH002"),
    ],
)
def test_power_errors(src, code):
    expect_error(src, code)


@feature("RUN.int_arith", "RUN.float_arith")
@pytest.mark.parametrize(
    "src",
    ['1 + "a"', "true + 1", "true * 3", "none + 1", "[1] + [2]", "[1] - 1",
     "(1, 2) + (3,)", "'a' + 1", '"a" - "b"', "nan + 1", "inf - inf", "1 / inf",
     "__writeln + 1"],
)
def test_unsupported_operand_types_are_run099(src):
    expect_error(src, "RUN099")


@feature("RUN.int_arith")
@pytest.mark.parametrize(
    "src, value",
    [("[1, 2] * 3", "[3, 6]"), ("-[1, -2]", "[-1, 2]")],
)
def test_list_scalar_operations(src, value):
    # characterization: `*` by a number and unary `-` apply element-wise
    expect_value(src, value)


@feature("RUN.int_arith")
def test_list_times_list_is_run111():
    expect_error("var l = [1, 2]\nl * [1, 2, 3]", "RUN111")
