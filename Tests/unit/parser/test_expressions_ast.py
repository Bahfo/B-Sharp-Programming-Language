"""Parser: expression structure (precedence, associativity, postfix, atoms)."""

import pytest

from utilities.harness import first_statement, parse, sexpr

feature = pytest.mark.feature


def ast(src):
    return sexpr(first_statement(src))


@feature("PAR.precedence")
@pytest.mark.parametrize(
    "src, tree",
    [
        ("1 + 2 * 3", "(+ 1 (* 2 3))"),
        ("1 * 2 + 3", "(+ (* 1 2) 3)"),
        ("(1 + 2) * 3", "(* (+ 1 2) 3)"),
        ("1 - 2 - 3", "(- (- 1 2) 3)"),
        ("8 / 4 / 2", "(/ (/ 8 4) 2)"),
        ("7 % 2 ~ 3", "(~ (% 7 2) 3)"),
        ("2 ^ 3 ^ 2", "(^ 2 (^ 3 2))"),
        ("2 * 3 ^ 2", "(* 2 (^ 3 2))"),
        ("-2 ^ 2", "(-u (^ 2 2))"),
        ("2 ^ -1", "(^ 2 (-u 1))"),
        ("1 + 2 < 4", "(< (+ 1 2) 4)"),
        ("1 < 2 and 3 > 2", "(and (< 1 2) (> 3 2))"),
        ("true or false and false", "(or true (and false false))"),
        ("a or b or c", "(or (or a b) c)"),
        ("a and b and c", "(and (and a b) c)"),
        ("not a and b", "(and (notu a) b)"),
        # grammar: unary `not` binds tighter than comparison
        ("not a == b", "(== (notu a) b)"),
        ("1 == 1 is true", "(is (== 1 1) true)"),
        ("a is b is c", "(is (is a b) c)"),
        ("x + y * z - w / v", "(- (+ x (* y z)) (/ w v))"),
        ("- - 1", "(-u (-u 1))"),
        ("+1", "(+u 1)"),
    ],
)
def test_precedence_and_associativity(src, tree):
    assert ast(src) == tree


@feature("PAR.precedence", "PAR.errors")
@pytest.mark.parametrize("src", ["1 < 2 < 3", "1 == 1 == 1", "a != b <= c"])
def test_chained_comparison_rejected(src):
    result = parse(src)
    assert result.error.error_code == "CMP001"


@feature("PAR.literals")
@pytest.mark.parametrize(
    "src, tree",
    [
        ("42", "42"),
        ("1.5", "1.5"),
        ('"s"', "'s'"),
        ("'c'", "'c'"),
        ("true", "true"),
        ("false", "false"),
        ("none", "none"),
        ("[]", "(list )"),
        ("[1, 2, 3]", "(list 1 2 3)"),
        ("[1, 2,]", "(list 1 2)"),
        ("[[1], []]", "(list (list 1) (list ))"),
        ("()", "(tuple )"),
        ("(1,)", "(tuple 1)"),
        ("(1, 2)", "(tuple 1 2)"),
        ("(1, (2, 3))", "(tuple 1 (tuple 2 3))"),
        ("(1)", "1"),
        ("((x))", "x"),
    ],
)
def test_atoms(src, tree):
    assert ast(src) == tree


@feature("PAR.postfix", "PAR.call")
@pytest.mark.parametrize(
    "src, tree",
    [
        ("f()", "(call f)"),
        ("f(1, 2)", "(call f 1 2)"),
        ("f(a = 1, b = 2)", "(call f a=1 b=2)"),
        ("f(1, b = 2)", "(call f 1 b=2)"),
        ("f()()", "(call (call f))"),
        ("f(g(1))", "(call f (call g 1))"),
        ("x[0]", "(index x 0)"),
        ("x[0][1]", "(index (index x 0) 1)"),
        ("x[i + 1]", "(index x (+ i 1))"),
        ("x[1..2]", "(slice x 1 2)"),
        ("x[1..]", "(slice x 1 nil)"),
        ("x[..2]", "(slice x nil 2)"),
        ("s.length", "(prop s length)"),
        ("f(1).type", "(prop (call f 1) type)"),
        ("A::b", "(:: A b)"),
        ("A::B::c", "(:: A B c)"),
        ("A::f(1)", "(call (:: A f) 1)"),
        ("-x[0]", "(-u (index x 0))"),
        ("x[0] ^ 2", "(^ (index x 0) 2)"),
        ("cast(1.5, Integer)", "(cast 1.5 Integer)"),
        ("cast(x + 1, String)", "(cast (+ x 1) String)"),
    ],
)
def test_postfix_and_calls(src, tree):
    assert ast(src) == tree


@feature("PAR.cast")
def test_cast_is_contextual():
    # `cast` is only a conversion when followed by '('
    assert ast("cast") == "cast"
    assert ast("var cast = 1") == "(var cast 1)"


@feature("PAR.literals")
@pytest.mark.parametrize(
    "src, tree",
    [
        ("if x then 1 else 2", "(if (x 1) (else 2))"),
        ("if x then 1 elif y then 2 else 3", "(if (x 1) (y 2) (else 3))"),
        ("if x { 1 }", "(if (x (block 1)))"),
    ],
)
def test_if_is_an_expression(src, tree):
    assert ast(src) == tree


@feature("PAR.literals", "PAR.errors")
@pytest.mark.parametrize(
    "src, code",
    [
        ("(,)", "SYN007"),
        ("[,]", "SYN007"),
        ("[1,,2]", "SYN007"),
        ("(1", "SYN006"),
        ("[1, 2", "SYN023"),
        ("1 +", "SYN007"),
        ("* 1", "SYN007"),
        ("f(1, )", "SYN007"),
        ("x[..]", "SYN007"),
        ("cast(1)", "SYN084"),
        ("cast(1, Integer, 2)", "SYN084"),
        ("cast(1, Nope)", "SYN018"),
        ("cast(1, List)", "SYN085"),
        ("1 2", "SYN034"),
        ("5++", "SYN034"),
    ],
)
def test_malformed_expressions(src, code):
    result = parse(src)
    assert result.error is not None, f"{src!r} unexpectedly parsed"
    assert result.error.error_code == code
