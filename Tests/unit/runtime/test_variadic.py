"""
Variadic parameters: `fn f(values...)` and `fn f(values... : T)`.

Spec: .agents/docs/SPEC_variadic_functions.md. The variadic collects every
surplus positional argument into a List (untyped) or a `T[]` (typed, `T`
naming each argument). Parameters after it are name-only (Phase 2), and
`xs...` in a call spreads a List/Array/Tuple into positional arguments.
"""

import pytest

from utilities.checks import expect_error, expect_stdout, expect_value

feature = pytest.mark.feature

SHOW = "fn show(values...) { return values }\n"
SUM = (
    "fn sum(nums... : Integer) -> Integer {\n"
    "    var total : Integer = 0\n"
    "    for (var i = 0; i < nums.length; i++) { total = total + nums[i] }\n"
    "    return total\n"
    "}\n"
)


# ------------------------------------------------------------ binding


@feature("RUN.variadic")
@pytest.mark.parametrize(
    "call, value",
    [
        ("show()", "[]"),
        ("show(1)", "[1]"),
        ('show(1, "two", 3.0, [4], none)', '[1, "two", 3.0, [4], none]'),
        ("show().type", '"List"'),
        ("show(1, 2).length", "2"),
    ],
)
def test_untyped_variadic_collects_arguments_into_a_list(call, value):
    expect_value(SHOW + call, value)


@feature("RUN.variadic")
@pytest.mark.parametrize("call, value", [("sum()", "0"), ("sum(1, 2, 3)", "6")])
def test_typed_variadic_collects_into_a_typed_array(call, value):
    expect_value(SUM + call, value)


@feature("RUN.variadic")
@pytest.mark.parametrize(
    "src, value",
    [
        ("fn f(xs... : Integer) { return xs.type }\nf(1)", '"Array"'),
        # each argument is checked like a scalar `x : Integer` parameter
        ("fn f(xs... : Integer) { return xs[0].type }\nf(1, 2)", '"Integer"'),
        ("fn f(xs... : Float) { return xs }\nf(1.5, 2.0)", "[1.5, 2.0]"),
        ('fn f(xs... : String) { return xs }\nf("a", "b")', '["a", "b"]'),
        # element types without a typed array still collect into a List
        ("fn f(fs... : Function) { return fs.type }\nf(__writeln)", '"List"'),
        ("fn f(xs... : Integer[]) { return xs }\nf([1], [2, 3])", "[[1], [2, 3]]"),
    ],
)
def test_typed_variadic_element_rules(src, value):
    expect_value(src, value)


@feature("RUN.variadic")
@pytest.mark.parametrize(
    "call, out",
    [
        ('log("INFO", "a", 1)', 'INFO ["a", 1]\n'),
        ('log("WARN")', "WARN []\n"),
        ('log(level = "X")', "X []\n"),
    ],
)
def test_fixed_parameters_bind_before_the_variadic(call, out):
    src = 'fn log(level : String, parts...) { __writeln(level, " ", parts) }\n'
    expect_stdout(src + call, out)


@feature("RUN.variadic", "RUN.copy")
def test_variadic_arguments_are_copies():
    # mutating the collected list (or a list inside it) never reaches the caller
    src = (
        "var src = [1, 2]\n"
        "fn mut(xs...) {\n    xs[0][0] = 99\n    xs.push(5)\n    return xs\n}\n"
        "var r = mut(src)\n"
        "__writeln(r)\n__writeln(src)"
    )
    expect_stdout(src, "[[99, 2], 5]\n[1, 2]\n")


@feature("RUN.variadic")
def test_untyped_variadic_can_be_reassigned_like_an_untyped_parameter():
    expect_value("fn f(xs...) { xs = 5\nreturn xs }\nf(1)", "5")


@feature("RUN.variadic")
def test_container_methods_can_be_variadic():
    expect_value("container C { fn m(xs...) { return xs } }\nC::m(1, 2)", "[1, 2]")


@feature("RUN.variadic", "SEM.enforce")
def test_enforce_mode_does_not_require_a_type_on_the_variadic():
    src = '!pragma enforce\nfn f(xs...) -> Integer { return xs.length }\nf(1, "a")'
    expect_value(src, "2")


# ------------------------------------------------------------ errors


@feature("PAR.variadic")
@pytest.mark.parametrize(
    "src, code",
    [
        ("fn f(a..., b...) {}", "SYN098"),
        ("fn f(a..., b, c...) {}", "SYN098"),
        ("fn f(a..., b, b) {}", "SYN062"),
        ("fn f(xs...) {}\nf(xs = [1]...)", "SYN100"),
        ("fn f(a... = 1) {}", "SYN099"),
        ("fn f(a, a...) {}", "SYN062"),
        ("fn f(f...) {}", "SHD001"),
        ("fn f(a... : Bogus) {}", "SYN018"),
        # enforce still demands types on the fixed parameters
        ("!pragma enforce\nfn f(a, xs...) -> Empty { }", "SYN076"),
    ],
)
def test_variadic_declaration_errors(src, code):
    expect_error(src, code)


@feature("RUN.variadic")
@pytest.mark.parametrize(
    "src, code",
    [
        ("fn f(xs...) {}\nf(xs = [1])", "RUN154"),
        ("fn f(xs... : Integer) {}\nf(1, xs = 2)", "RUN154"),
        ("fn f(n : Integer, xs...) {}\nf()", "RUN122"),
        ("fn f(a, xs...) {}\nf(1, a = 2)", "RUN143"),
        ("fn f(xs...) {}\nf(xs = 1, 2)", "RUN154"),
        ("fn f(a, xs...) {}\nf(a = 1, 2)", "RUN141"),
        ("fn f(xs... : Integer) {}\nf(1, 2.5)", "ASN005"),
        ("fn f(xs... : Float) {}\nvar y = 5\nf(y)", "ASN005"),
        ('fn f(xs... : String) {}\nf("a", 1)', "ASN005"),
        ("fn f(xs... : Integer) { xs = 5 }\nf(1)", "ASN005"),
    ],
)
def test_variadic_call_errors(src, code):
    expect_error(src, code)


@feature("RUN.functions")
@pytest.mark.parametrize(
    "src, code",
    [("fn f(a) {}\nf(1, 2)", "RUN122"), ("fn f() {}\nf(1)", "RUN122")],
)
def test_non_variadic_functions_still_reject_surplus_arguments(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ name-only parameters (Phase 2)

SHOW_SEP = 'fn show(values..., sep : String = " ", tag = "") { __writeln(tag, values, "|", sep) }\n'


@feature("RUN.variadic")
@pytest.mark.parametrize(
    "call, out",
    [
        ("show(1, 2)", "[1, 2]| \n"),
        ('show(1, 2, sep = ", ")', "[1, 2]|, \n"),
        ('show(sep = "/", tag = "T")', "T[]|/\n"),
        ('show(1, tag = "x", sep = ";")', "x[1]|;\n"),
    ],
)
def test_parameters_after_the_variadic_are_name_only(call, out):
    expect_stdout(SHOW_SEP + call, out)


@feature("RUN.variadic")
def test_fixed_variadic_and_name_only_parameters_together():
    src = "fn f(a, b = 2, xs..., c = 3) { __writeln(a, b, xs, c) }\nf(1)\nf(1, 5, 6, 7, c = 0)"
    expect_stdout(src, "12[]3\n15[6, 7]0\n")


@feature("RUN.variadic")
@pytest.mark.parametrize(
    "src, code",
    [
        # a name-only parameter without a default must be named every call
        ("fn tag(parts..., label : String) {}\ntag(1, 2)", "RUN155"),
        ('fn f(xs..., sep = " ") {}\nf(1, sep = ",", 2)', "RUN141"),
        ('fn f(xs..., sep = " ") {}\nf(1, bogus = 2)', "RUN142"),
        ('fn f(xs..., sep = " ") {}\nf(sep = 1, sep = 2)', "RUN143"),
        ("!pragma enforce\nfn f(xs..., sep) -> Empty {}", "SYN076"),
    ],
)
def test_name_only_parameter_errors(src, code):
    expect_error(src, code)


@feature("RUN.variadic")
def test_required_name_only_parameter_binds_by_name():
    expect_stdout('fn tag(parts..., label : String) { __writeln(label, parts) }\ntag(1, label = "L")', "L[1]\n")


# ------------------------------------------------------------ spread (Phase 2)


@feature("RUN.variadic")
@pytest.mark.parametrize(
    "call, value",
    [
        ("show(1, xs..., 4)", "[1, 2, 3, 4]"),
        ("show(xs..., xs...)", "[2, 3, 2, 3]"),
        ("show([]...)", "[]"),
        ("show((7, 8)...)", "[7, 8]"),  # tuples spread too
        ("show(cast_arr...)", "[5, 6]"),  # typed arrays spread too
    ],
)
def test_spread_expands_into_positional_arguments(call, value):
    prelude = "var xs = [2, 3]\nvar cast_arr : Integer[] = [5, 6]\n"
    expect_value(SHOW + prelude + call, value)


@feature("RUN.variadic")
@pytest.mark.parametrize(
    "src, value",
    [
        # spread works for any callee: it expands before binding
        ("fn add(a, b) { return a + b }\nvar p = [2, 3]\nadd(p...)", "5"),
        ("struct P { var x = 0\nvar y = 0 }\nvar a = [4, 5]\nP(a...).y", "5"),
        ("var l = [1]\nvar args = [9, 0]\nl.push(args...)\nl", "[9, 1]"),
        ("var xs = [1, 2]\n__format(\"{}-{}\", xs...)", '"1-2"'),
    ],
)
def test_spread_works_for_every_kind_of_call(src, value):
    expect_value(src, value)


@feature("RUN.variadic")
def test_spread_forwards_a_variadic_and_its_name_only_settings():
    src = (
        SHOW_SEP
        + 'fn debug(parts..., sep : String = " ") { show("[debug]", parts..., sep = sep) }\n'
        + 'debug("x =", 5)\ndebug("a", "b", sep = "/")'
    )
    expect_stdout(src, '["[debug]", "x =", 5]| \n["[debug]", "a", "b"]|/\n')


@feature("RUN.variadic", "RUN.copy")
def test_spread_elements_are_copied_into_the_callee():
    src = (
        "var src = [[1], [2]]\n"
        "fn mut(xs...) { xs[0][0] = 99 }\n"
        "mut(src...)\nsrc"
    )
    expect_value(src, "[[1], [2]]")


@feature("RUN.variadic")
@pytest.mark.parametrize(
    "src, code",
    [
        ("fn f(xs...) {}\nf(5...)", "RUN156"),
        ('fn f(xs...) {}\nf("abc"...)', "RUN156"),
        ("fn add(a, b) {}\nadd([1, 2, 3]...)", "RUN122"),
        # spread elements are values, not literals: an Integer is not a Float
        ("fn f(ns... : Float) {}\nvar ls = [1, 2]\nf(ls...)", "ASN005"),
        ("fn f(a, xs...) {}\nf(a = 1, [2]...)", "RUN141"),
        ("var xs = [1]\nvar y = xs...", "SYN034"),
    ],
)
def test_spread_errors(src, code):
    expect_error(src, code)
