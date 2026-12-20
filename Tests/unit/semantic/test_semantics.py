"""Semantic rules: scopes, name resolution, const, functions, enforce mode."""

import pytest

from utilities.checks import expect_error, expect_value

feature = pytest.mark.feature


# ------------------------------------------------------------ scopes


@feature("SEM.scope")
@pytest.mark.parametrize(
    "src, value",
    [
        ("if true { var a = 1 }\na", "1"),
        ("if 1 { var a = 1 } elif 2 { var a = 2 }\na", "1"),
        ("if false { var a = 1 } else { var a = 2 }\na", "2"),
        ("fn f() { if true { var a = 3 }\nreturn a }\nf()", "3"),
        ("try { var q = 1 } catch (Error e) { }\nq", "1"),
        ("var i = 5\nfor (var i = 0; i < 1; i++) { }\ni", "5"),
        ("var x = 1\nfn f() { return x }\nf()", "1"),
        ("fn f() { return y }\nvar y = 3\nf()", "3"),
    ],
)
def test_scope_visibility(src, value):
    expect_value(src, value)


@feature("SEM.scope")
@pytest.mark.parametrize(
    "src",
    [
        "if false { var a = 1 }\na",
        "var i = 0\nwhile i < 1 { var w = 7\ni++ }\nw",
        "for (var k = 0; k < 3; k++) { var z = k }\nz",
        "for (var k = 0; k < 3; k++) { }\nk",
        "var i = 0\ndo { var d = 1\ni++ } while (i < 1)\nd",
        "fn f() { var z = 1 }\nf()\nz",
        "for (var i = 0; i < 3; i++) { if i == 1 { var leak = i } }\nleak",
        "try { 1 / 0 } catch (Error e) { }\ne",
    ],
)
def test_names_that_do_not_escape(src):
    expect_error(src, "ASN003")


@feature("SEM.scope")
def test_loop_body_can_update_outer_variables():
    expect_value("var n = 0\nfor (var i = 0; i < 4; i++) { n = n + i }\nn", "6")


@feature("SEM.scope")
def test_function_parameters_are_local_copies():
    expect_value("fn f(x) { x = 5 }\nvar a = 1\nf(a)\na", "1")


# ------------------------------------------------------------ names


@feature("SEM.names")
@pytest.mark.parametrize(
    "src, code",
    [
        ("x", "ASN003"),
        ("x = 1", "ASN003"),
        ("var x = x", "ASN003"),
        ("var x = 1\nx = y", "ASN003"),
        ("var x = 1\nvar x = 2", "ASN001"),
        ("const c = 1\nconst c = 2", "ASN001"),
        ("var a, a = 1", "ASN001"),
        ("fn f() { }\nfn f() { }", "ASN001"),
        ("struct P { var x = 0 }\nstruct P { var y = 0 }", "ASN001"),
        ("var __writeln = 1", "ASN001"),
        ("fn f(a) { var a = 1 }\nf(1)", "ASN001"),
        ("fn foo(foo : Integer) { return foo }", "SHD001"),
    ],
)
def test_name_errors(src, code):
    expect_error(src, code)


@feature("SEM.names")
def test_error_points_at_the_offending_line():
    expect_error("var a = 1\nvar b = 2\nvar c = zz", "ASN003", line=3)


@feature("SEM.names")
def test_inner_scope_may_shadow_outer_name():
    expect_value("var x = 1\nfn f() { var x = 2\nreturn x }\nf() + x", "3")


# ------------------------------------------------------------ const


@feature("SEM.const")
@pytest.mark.parametrize(
    "src, code",
    [
        ("const x = 1\nx = 2", "MOD002"),
        ("const x = [1]\nx[0] = 2", "MOD001"),
        ("const x = [1]\nx.push(2)", "MOD001"),
        ("const x = [[1]]\nx[0][0] = 2", "MOD001"),
        ("const x", "SYN020"),
        ("struct P { const k = 0 }\nvar p = P()\np.k = 1", "MOD002"),
        ("struct S { var a : Integer\nconst b : Integer = 99 }\nvar s = S(b = 5)", "MOD002"),
        ("container A { const v = 1 }\nA::v = 2", "MOD002"),
    ],
)
def test_const_violations(src, code):
    expect_error(src, code)


@feature("SEM.const")
@pytest.mark.parametrize(
    "src, value",
    [
        ("const x : Integer = 3\nx * 2", "6"),
        ("const x = [[1]]\nvar y = x[0]\ny[0] = 9\nx", "[[1]]"),
        ("const x = [1, 2]\nvar y = x\ny.push(3)\ny", "[1, 2, 3]"),
        ("const k : Integer\nk", "0"),
    ],
)
def test_const_reads_and_copies(src, value):
    expect_value(src, value)


# ------------------------------------------------------------ functions as values


@feature("SEM.functions")
@pytest.mark.parametrize(
    "src, value",
    [
        ("fn f() { return 1 }\nvar g = f\ng()", "1"),
        ("fn f() { return 1 }\nvar g : Function = f\ng()", "1"),
        ("fn twice(h, x) { return h(h(x)) }\nfn inc(n) { return n + 1 }\ntwice(inc, 5)", "7"),
        ("fn f() { fn g() { return 1 }\nreturn g }\nf()()", "1"),
        ("fn f() { var x = 1\nfn g() { return x }\nreturn g }\nvar h = f()\nh()", "1"),
        ("fn f() { var x = 1\nfn g() { x = x + 1\nreturn x }\nreturn g }\nvar h = f()\nh()\nh()", "3"),
        ("fn f() { return f }\nf()()() == f", "true"),
        ("fn f(g : Function) { return g(1) }\nf(__to_String)", '"1"'),
        ("fn f() -> Function { return __to_String }\nf()(3)", '"3"'),
        ("var w = __writeln\nw == __writeln", "true"),
        ("fn a() { }\nfn b() { }\na == b", "false"),
    ],
)
def test_first_class_functions(src, value):
    expect_value(src, value)


# ------------------------------------------------------------ enforce mode


@feature("SEM.enforce")
@pytest.mark.parametrize(
    "src, code",
    [
        ("!pragma enforce\nvar x = 1", "SYN075"),
        ("!pragma enforce\nconst x = 1", "SYN075"),
        ("!pragma enforce\nfn f(a) -> Integer { return a }", "SYN076"),
        ("!pragma enforce\nfn f(a : Integer) { return a }", "SYN077"),
        ("!pragma enforce\nfor (var i = 0; i < 1; i++) { }", "SYN075"),
        ("!pragma enforce everything", "SYN079"),
    ],
)
def test_enforce_requires_annotations(src, code):
    expect_error(src, code, phase="frontend")


@feature("SEM.enforce")
@pytest.mark.parametrize(
    "src, value",
    [
        ("!pragma enforce\nvar x : Integer = 1\nx", "1"),
        ("!pragma enforce\nfn f(a : Integer) -> Integer { return a + 1 }\nf(1)", "2"),
        ("!pragma enforce\nfor (var i : Integer = 0; i < 2; i++) { }\n5", "5"),
        ("!pragma enforce\n!pragma enforce\n1", "1"),
        ("var x = 1\nx", "1"),
    ],
)
def test_enforce_accepts_annotated_code(src, value):
    expect_value(src, value)
