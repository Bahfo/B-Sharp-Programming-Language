"""Comparison domains, truthiness, not, and/or (approved spec R1-R3)."""

import pytest

from utilities.checks import expect_error, expect_value

feature = pytest.mark.feature


@feature("RUN.compare")
@pytest.mark.parametrize(
    "src, value",
    [
        ("1 == 1", "true"), ("1 != 1", "false"), ("1 < 2", "true"), ("2 <= 2", "true"),
        ("3 > 4", "false"), ("4 >= 5", "false"),
        ("1 == 1.0", "true"), ("1.5 > 1", "true"),
        ("1 == true", "true"), ("2 > true", "true"), ("false < 1", "true"),
        ("1.0 == 1.0", "true"), ("0.1 + 0.2 == 0.3", "false"),
        ("nan == nan", "false"), ("nan != nan", "true"), ("nan < 5", "false"),
        ("inf == inf", "true"), ("inf == -inf", "false"), ("inf <= inf", "true"),
        ("inf > 1e308", "true"), ("-inf < -1e308", "true"),
        ('"a" == "a"', "true"), ('"a" < "b"', "true"), ('"B" < "a"', "true"),
        ("'a' < 'b'", "true"), ("'a' == 'a'", "true"),
        ("none == none", "true"),
        ("[1, 2] == [1, 2]", "true"), ("[1] == [2]", "false"),
        ("var a : Integer[] = [1]\na == [1]", "true"),
        ("(1, 2) == (1, 2)", "true"), ("(1,) != (2,)", "true"),
        ("1 is 1", "true"), ('"a" is "b"', "false"),
    ],
)
def test_comparisons(src, value):
    expect_value(src, value)


@feature("RUN.compare")
@pytest.mark.parametrize(
    "src, value",
    [
        ("struct P { var x = 0 }\nP() == P()", "true"),
        ("struct P { var x = 0 }\nP(x = 1) == P(x = 2)", "false"),
        ("struct P { var x = 0 }\nstruct Q { var x = 0 }\nP() == Q()", "false"),
        ("struct P { var x = 0 }\nvar p = P()\np.x = p\np == p", "true"),
        ("fn f() { }\nf == f", "true"),
        ("fn f() { }\nfn g() { }\nf == g", "false"),
        ("__writeln == __writeln", "true"),
        ("__writeln == __write", "false"),
        ("fn f() { }\nf == __writeln", "false"),
        ("var r = false\ntry { 1 / 0 } catch (Error e) { r = e == e }\nr", "true"),
    ],
)
def test_structural_and_identity_equality(src, value):
    expect_value(src, value)


@feature("RUN.compare")
@pytest.mark.parametrize(
    "src, code",
    [
        ("[1] == 1", "CMP004"), ('1 < "a"', "CMP004"), ("none == 1", "CMP004"),
        ("none < 1", "CMP004"), ("'a' == \"a\"", "CMP004"), ("[1] == (1,)", "CMP004"),
        ("fn f() { }\nf == 1", "CMP004"), ("__writeln == 1", "CMP004"),
        ("[1] < [2]", "CMP005"), ("(1,) < (2,)", "CMP005"), ("none < none", "CMP005"),
        ("__writeln < __writeln", "CMP005"),
        ("struct P { var x = 0 }\nP() < P()", "CMP005"),
    ],
)
def test_comparison_errors(src, code):
    expect_error(src, code)


@feature("RUN.truthiness")
@pytest.mark.parametrize(
    "cond, taken",
    [
        ("true", True), ("false", False), ("1", True), ("0", False), ("0.0", False),
        ("-1", True), ('"a"', True), ('""', False), ("none", False),
        ("[1]", True), ("[]", False), ("(1, 2)", True), ("()", False),
        ("__writeln", True), ("inf", True),
        ("struct P { var x = 0 }\nP()", True), ("struct E { }\nE()", False),
    ],
)
def test_truthiness_in_if(cond, taken):
    *prelude, expr = cond.split("\n")
    pre = "\n".join(prelude) + "\n" if prelude else ""
    expect_value(f"{pre}if ({expr}) then 1 else 2", "1" if taken else "2")


@feature("RUN.truthiness")
@pytest.mark.parametrize(
    "src, value",
    [("not true", "false"), ("not 0", "true"), ("not 1", "false"), ("not none", "true"),
     ('not ""', "true"), ('not "a"', "false"), ("not []", "true"), ("not [1]", "false"),
     ("not ()", "true"), ("not __writeln", "false"), ("not not 5", "true")],
)
def test_not_follows_truthiness(src, value):
    expect_value(src, value)


@feature("RUN.logic")
@pytest.mark.parametrize(
    "src, value",
    [
        ("true and true", "true"), ("true and false", "false"),
        ("false or true", "true"), ("false or false", "false"),
        ("true or false and false", "true"),
        ("false and (1 / 0 == 1)", "false"),   # short-circuit: right side not run
        ("true or (1 / 0 == 1)", "true"),
        ("1 < 2 and 2 < 3", "true"),
    ],
)
def test_and_or(src, value):
    expect_value(src, value)


@feature("RUN.logic")
@pytest.mark.parametrize(
    "src, code",
    [("1 and 2", "CMP002"), ("true and 1", "CMP002"), ("0 or true", "CMP003"),
     ("[] or 1", "CMP003"), ("false or 1", "CMP003")],
)
def test_and_or_require_bool_operands(src, code):
    expect_error(src, code)


@feature("RUN.logic")
def test_short_circuit_skips_side_effects():
    expect_value(
        "var hits = 0\nfn bump() { hits = hits + 1\nreturn true }\n"
        "false and bump()\ntrue or bump()\nhits",
        "0",
    )
