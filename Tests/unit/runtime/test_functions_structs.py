"""Functions, structs, containers, try/catch, copy semantics, limits."""

import pytest

from utilities.checks import expect_error, expect_value
from utilities.harness import run

feature = pytest.mark.feature


# ------------------------------------------------------------ functions


@feature("RUN.functions")
@pytest.mark.parametrize(
    "src, value",
    [
        ("fn f() { }\nf()", "none"),
        ("fn f(a, b) { return a - b }\nf(5, 3)", "2"),
        ("fn f(a, b) { return a - b }\nf(b = 3, a = 5)", "2"),
        ("fn f(a, b = 10) { return a + b }\nf(1)", "11"),
        ("fn f(a = 1, b) { return b }\nf(b = 2)", "2"),
        ("fn f(a : Integer) { return a }\nf(10)", "10"),
        ("fn f() -> Integer { return 1 }\nf()", "1"),
        ("fn f() { return 1, 2 }\nf()", "(1, 2)"),
        ("fn f() { return }\nf()", "none"),
        ("function f(x) { return x * 2 }\nf(21)", "42"),
        ("fn fact(n) { if n <= 1 then return 1\nreturn n * fact(n - 1) }\nfact(20)", "2432902008176640000"),
        ("fn fib(n) { if n < 2 then return n\nreturn fib(n - 1) + fib(n - 2) }\nfib(15)", "610"),
        ("fn even(n) { if n == 0 then return true\nreturn odd(n - 1) }\nfn odd(n) { if n == 0 then return false\nreturn even(n - 1) }\neven(10)", "true"),
        ("fn f(n) { if n == 0 then return 0\nreturn f(n - 1) }\nf(499)", "0"),
        ("fn f(x : Integer[]) { x.push(1)\nreturn x }\nvar a = [0]\nf(a)", "[0, 1]"),
    ],
)
def test_function_calls(src, value):
    expect_value(src, value)


@feature("RUN.functions")
@pytest.mark.parametrize(
    "src, code",
    [
        ("fn f(a) { return a }\nf()", "RUN122"),
        ("fn f(a) { return a }\nf(1, 2)", "RUN122"),
        ("fn f(a) { return a }\nf(b = 1)", "RUN142"),
        ("fn f(a) { return a }\nf(a = 1, a = 2)", "RUN143"),
        ("fn f(a, b) { return a }\nf(a = 1, 2)", "RUN141"),
        ("fn f(x, y) { return x }\nf(10, x = 20)", "RUN143"),
        ("fn f(a = g()) { return a }\nf()", "ASN003"),
        ("fn f(a : Integer) -> String { return a }\nf(1)", "RUN123"),
        ("fn f() -> Integer { }\nf()", "RUN028"),
        ("fn f() -> Integer { return }\nf()", "RUN028"),
        ("fn g(x : Integer) -> Integer { if (x > 0) { return 1 } }", "RUN028"),
        ("fn f(n : Integer) { return n }\nf(1.5)", "ASN005"),
        ("fn f(n : Float) { return n }\nf(10)", "ASN005"),
        ("fn f() -> Integer[] { return [1, \"a\"] }\nf()", "RUN118"),
        ("fn f(n) { return f(n) }\nf(1)", "RUN007"),
        ("fn f(a = f()) { return a }\nf()", "RUN007"),
        ("__writeln(1)(2)", "RUN152"),
        ("1(2)", "RUN152"),
        ("var x = 1\nx(2)", "RUN006"),
        ("__writeln(x = 1)", "RUN142"),
        ("fn base2() -> Integer { return 1 }\nbase2 = 5", "ASN005"),
    ],
)
def test_function_errors(src, code):
    expect_error(src, code)


@feature("RUN.warnings")
def test_unreachable_code_warning_goes_to_stderr():
    outcome = run("fn f() { return 1\n__writeln(2) }\nf()")
    assert outcome.ok and outcome.value_repr == "1"
    assert "WRN001" in outcome.stderr and outcome.stdout == ""


# ------------------------------------------------------------ structs


@feature("RUN.structs")
@pytest.mark.parametrize(
    "src, value",
    [
        ("struct P { var x = 0\nvar y }\nP()", "P { x: 0, y: none }"),
        ("struct P { var x = 0 }\nP(5).x", "5"),
        ("struct P { var x = 0\nvar y = 0 }\nP(y = 2, x = 1)", "P { x: 1, y: 2 }"),
        ("struct P { var x = 0 }\nvar p = P()\np.x = 3\np.x", "3"),
        ("struct P { }\nP()", "P {  }"),
        ("struct P { var x = [1] }\nvar p = P()\np.x[0] = 5\np.x", "[5]"),
        ("struct P { var x = [1] }\nvar a = P()\nvar b = P()\na.x[0] = 9\nb.x", "[1]"),
        ("struct P { var x = 0 }\nvar p = P()\np.x = p\np", "P { x: P { ... } }"),
        ("fn f() { struct P { var x = 1 }\nreturn P() }\nf().x", "1"),
        ("struct P { var x : Integer = 0 }\nvar p = P()\np.x = 5\np.x.type", '"Integer"'),
    ],
)
def test_structs(src, value):
    expect_value(src, value)


@feature("RUN.structs")
@pytest.mark.parametrize(
    "src, code",
    [
        ("struct P { var x = 0 }\nP(1, 2)", "RUN140"),
        ("struct P { var x = 0 }\nP(z = 1)", "RUN144"),
        ("struct S { var a : Integer\nvar b : Integer }\nS(a = 1, 2)", "RUN141"),
        ("struct S { var a : Integer }\nS(a = 1, a = 2)", "RUN143"),
        ('struct P { var x : Integer = 0 }\nP(x = "a")', "ASN005"),
        ("struct P { var x = 0 }\nvar p = P()\np.z", "RUN097"),
        ("struct P { var x = 0 }\nvar p = P()\np.z = 1", "RUN097"),
        ('struct P { var x : Integer = 0 }\nvar p = P()\np.x = "a"', "ASN005"),
        ("struct Pt { var x : Integer }\nPt().x = 5", "MOD004"),
        ("struct Pt { var x : Integer }\nPt.x = 5", "MOD003"),
        ("struct P { var x = 0 }\nP.x", "RUN010"),
        ("struct P { var x = 0\nvar x = 1 }\nP()", "ASN001"),
        ("struct P { var x = 0 }\nP()()", "RUN152"),
        ("struct P { var x = 0 }\ncast(P(), Integer)", "RUN137"),
        ("struct P { var x = P() }\nP()", "RUN007"),
        ("struct P { var x = 0 }\nvar p = P()\np.x.y = 1", "RUN153"),
    ],
)
def test_struct_errors(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ containers


@feature("RUN.containers")
@pytest.mark.parametrize(
    "src, value",
    [
        ("container A { var v = 1 }\nA::v", "1"),
        ("container A { var v = 1 }\nA::v = 2\nA::v", "2"),
        ("container A { container B { var v = 1 } }\nA::B::v", "1"),
        ("container A { fn m() { return self.v }\nvar v = 1 }\nA::m()", "1"),
        ("container A { var h : Float = 100.0\nfn hit(d : Float) { self.h = self.h - d } }\nA::hit(12.5)\nA::h", "87.5"),
        ("container A { container B { fn m() { return self.v }\nvar v = 2 } }\nA::B::m()", "2"),
        ("container A { fn m(x = self.v) { return x }\nvar v = 5 }\nA::m()", "5"),
        ("container A { struct S { var a = 1 } }\nA::S().a", "1"),
        ("container A { var v = [1] }\nA::v[0] = 5\nA::v", "[5]"),
        ("container E { }", "none"),
        ("container A { var v = 1 }\nA::v == A::v", "true"),
    ],
)
def test_containers(src, value):
    expect_value(src, value)


@feature("RUN.containers")
@pytest.mark.parametrize(
    "src, code",
    [
        ("container A { var v = 1 }\nA::w", "RUN147"),
        ("container A { var v = 1 }\nA", "RUN145"),
        ("container A { var v = 1 }\nvar x = A", "RUN145"),
        ("container A { var v = 1 }\nfn f(x) { return x }\nf(A)", "RUN145"),
        ("container A { var a = 1 }\nA + 1", "RUN145"),
        ("container A { var a = 1 }\nA()", "RUN148"),
        ("container A { var v = 1 }\ncontainer A { var v = 1 }", "ASN001"),
        ("container A { container B { var v = 1 } }\nA::B", "RUN145"),
        ("container A { fn m() { return self }\n}\nA::m()", "RUN150"),
        ("container A { fn m() { fn n() { return self.v }\nreturn n() }\nvar v = 1 }\nA::m()", "RUN149"),
        ("container A { fn m() { self.w = 1 } }\nA::m()", "RUN147"),
        ("container A { fn m() { self.m = 1 } }\nA::m()", "MOD005"),
        ("container A { var f = 1 }\nA::f()", "RUN006"),
        ("container A { var v = 1 }\nA::v::w", "RUN146"),
        ("var x = 1\nx::y", "RUN146"),
        ("container P { var x = nosuchvar }\nP::x", "ASN003"),
        ("container A { var x = 1 / 0 }", "RUN100"),
        ("container A { return 1 }", "RUN008"),
        ("self", "RUN150"),
        ("self.x", "RUN149"),
        ("self.x = 1", "RUN149"),
    ],
)
def test_container_errors(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ try / catch


@feature("RUN.try")
@pytest.mark.parametrize(
    "error_class, body",
    [
        ("RunTimeError", "1 / 0"),
        ("AssignmentError", "var x = 1\nvar x = 2"),
        ("ModificationError", "const c = 1\nc = 2"),
        ("ComparisonError", "[1] == 1"),
        ("BSharpMathError", "2 ^ 63"),
        ("BSharpMathError", "(-1) ^ 0.5"),
        ("RunTimeError", "fn f(n) { return f(n) }\nf(1)"),
        ("Error", "1 / 0"),
        ("Error", "undefined_name"),
    ],
)
def test_catch_by_class(error_class, body):
    src = f'var r = "no"\ntry {{ {body} }} catch ({error_class} e) {{ r = "caught" }}\nr'
    expect_value(src, '"caught"')


@feature("RUN.try")
@pytest.mark.parametrize(
    "src, code",
    [
        ("try { 1 / 0 } catch (AssignmentError e) { 1 }", "RUN100"),
        ("try { 1 / 0 } catch (B_SharpSyntaxError e) { 1 }", "RUN100"),
        ("try { 1 / 0 } catch (ShadowingError e) { 1 }", "RUN100"),
        ("try { 1 / 0 } catch (Error e) { 1 / 0 }", "RUN100"),
        ("try { 1 / 0 } catch (Error e) { var e = 1 }", "ASN001"),
        ("try { 1 / 0 } catch (RunTimeError e) { e.message }", "RUN009"),
        ("try { 1 / 0 } catch (Error e) { e + 1 }", "RUN099"),
    ],
)
def test_uncaught_or_failing_handlers(src, code):
    expect_error(src, code)


@feature("RUN.try")
@pytest.mark.parametrize(
    "prop, value",
    [("name", '"RunTime Error"'), ("type", '"RunTimeError"'), ("line", "2"),
     ("details", '"Unallowed division by zero"')],
)
def test_error_properties(prop, value):
    src = f"var r = none\ntry {{ 1 / 0 }} catch (RunTimeError e) {{ r = e.{prop} }}\nr"
    expect_value(src, value)


@feature("RUN.try")
@pytest.mark.parametrize(
    "src, value",
    [
        ('var r = ""\ntry { 1 / 0 } catch (AssignmentError e) { r = "a" } catch (Error e) { r = "b" }\nr', '"b"'),
        ('var r = ""\ntry { var x = 1 } catch (Error e) { r = "x" }\nr + "after"', '"after"'),
        ("fn f() { try { return 1 } catch (Error e) { return 2 } }\nf()", "1"),
        ("fn f() { try { 1 / 0 } catch (Error e) { return 2 } }\nf()", "2"),
        ('var r = ""\nfor (var i = 0; i < 3; i++) { try { break } catch (Error e) { r = "c" } }\nr + "done"', '"done"'),
        ("var n = 0\ntry { n = 1\n1 / 0\nn = 2 } catch (Error e) { }\nn", "1"),
    ],
)
def test_try_control_flow(src, value):
    expect_value(src, value)


@feature("RUN.try")
def test_caught_error_prints_its_diagnostic():
    outcome = run("try { 1 / 0 } catch (Error e) { __writeln(e) }")
    assert outcome.ok and "RUN100" in outcome.stdout


# ------------------------------------------------------------ copy semantics


@feature("RUN.copy")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var x = [1]\nvar y = x\nx[0] = 9\ny", "[1]"),
        ("var x = [1]\nvar y = [[0]]\ny[0] = x\nx[0] = 9\ny", "[[1]]"),
        ("var x = [1]\nfn f() { return x }\nvar y = f()\nx[0] = 9\ny", "[1]"),
        ("var x = [1]\nvar t = (x, 2)\nx[0] = 9\nt", "([1], 2)"),
        ("var x = [[1]]\nvar y = x[0]\nx[0][0] = 9\ny", "[1]"),
        ("var x = [1]\nx = [x, x]\nx[0][0] = 9\nx", "[[9], [1]]"),
        ("struct S { var l = [0] }\nvar s = S()\nvar x = s.l\nx[0] = 9\ns.l", "[0]"),
        ("fn f(x) { x.push(9) }\nvar a = [1]\nf(a)\na", "[1]"),
        # structs are shared references (documented asymmetry, SEM-5)
        ("struct P { var x = 0 }\nvar p = P()\nvar q = p\nq.x = 5\np.x", "5"),
    ],
)
def test_copy_semantics(src, value):
    expect_value(src, value)


@feature("RUN.copy")
@pytest.mark.parametrize(
    "src",
    [
        "var x = [1]\nstruct S { var l = [0] }\nvar s = S()\ns.l = x\nx[0] = 9\ns.l",
        "var x = [1]\nstruct S { var l = [0] }\nvar s = S(l = x)\nx[0] = 9\ns.l",
        "var x = [1]\ncontainer C { var v = [0] }\nC::v = x\nx[0] = 9\nC::v",
    ],
)
def test_lists_stored_in_fields_are_copies(src):
    expect_value(src, "[1]")


# ------------------------------------------------------------ limits


@feature("RUN.limits")
@pytest.mark.parametrize(
    "src, code",
    [
        ("fn f(n) { return f(n + 1) }\nf(0)", "RUN007"),
        ("fn loop() { return loop() }\nloop()", "RUN007"),
        ("fn f() { return f }\nf" + "()" * 5000, "RUN151"),
        ("var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\ncast(x, String)", "RUN151"),
    ],
)
def test_depth_limits(src, code):
    expect_error(src, code)


@feature("RUN.limits")
def test_nesting_error_points_at_the_statement():
    src = "var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\ncast(x, String)"
    expect_error(src, "RUN151", line=5)


@feature("RUN.limits")
def test_nesting_error_is_catchable():
    src = ("var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\n"
           'var r = ""\ntry { cast(x, String) } catch (RunTimeError e) { r = "caught" }\nr')
    expect_value(src, '"caught"')


@feature("RUN.limits")
def test_long_flat_expression_is_iterative():
    expect_value("1" + "+1" * 20000, "20001")
