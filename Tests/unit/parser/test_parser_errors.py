"""Parser error branches: each malformed construct gets its specific code.

Codes were checked against their catalog messages (the message must
describe the actual problem in the input).
"""

import pytest

from utilities.harness import parse

ERRORS = [
    # functions
    ("fn", "SYN058", "PAR.fn"), ("fn f", "SYN059", "PAR.fn"), ("fn f(", "SYN060", "PAR.fn"),
    ("fn f(1) { }", "SYN060", "PAR.fn"), ("fn f(a : ) { }", "SYN061", "PAR.fn"),
    ("fn f(a : Foo) { }", "SYN018", "PAR.fn"), ("fn f(a = ) { }", "SYN007", "PAR.fn"),
    ("fn f() -> { }", "SYN065", "PAR.fn"), ("fn f() -> Integer", "SYN066", "PAR.fn"),
    ("fn f() return 1", "SYN066", "PAR.fn"), ("fn f() {", "SYN036", "PAR.fn"),
    ("fn f() -> Tuple(", "SYN081", "PAR.fn"),
    # try / catch
    ("try", "SYN024", "PAR.try"), ("try { 1", "SYN026", "PAR.try"),
    ("try { 1 } catch", "SYN027", "PAR.try"), ("try { 1 } catch (", "SYN028", "PAR.try"),
    ("try { 1 } catch (Error", "SYN030", "PAR.try"), ("try { 1 } catch (Error e", "SYN030", "PAR.try"),
    ("try { 1 } catch (Error e)", "SYN031", "PAR.try"), ("try { 1 } catch (Error e) {", "SYN036", "PAR.try"),
    # struct / container
    ("struct", "SYN071", "PAR.struct"), ("struct 1 { }", "SYN071", "PAR.struct"),
    ("struct P", "SYN072", "PAR.struct"), ("struct P {", "SYN036", "PAR.struct"),
    ("struct P { var x = 0", "SYN036", "PAR.struct"), ("struct P { 1 }", "SYN073", "PAR.struct"),
    ("container", "SYN086", "PAR.container"), ("container 1 { }", "SYN086", "PAR.container"),
    ("container A", "SYN087", "PAR.container"), ("container A {", "SYN036", "PAR.container"),
    # loops
    ("for", "SYN047", "PAR.control"), ("for (", "SYN007", "PAR.control"),
    ("for (var i = 0", "SYN048", "PAR.control"), ("for (var i = 0; i < 1", "SYN049", "PAR.control"),
    ("for (var i = 0; i < 1; i++", "SYN050", "PAR.control"),
    ("for (var i = 0; i < 1; i++)", "SYN051", "PAR.control"),
    ("do", "SYN042", "PAR.control"), ("do {", "SYN036", "PAR.control"), ("do { }", "SYN043", "PAR.control"),
    ("do { } while", "SYN044", "PAR.control"), ("do { } while (1", "SYN045", "PAR.control"),
    ("while", "SYN007", "PAR.control"), ("while true", "SYN040", "PAR.control"),
    ("while true {", "SYN036", "PAR.control"), ("if true { 1 } elif false", "SYN012", "PAR.control"),
    ("if true then", "SYN007", "PAR.control"),
    # postfix / atoms / types
    ("f(", "SYN007", "PAR.call"), ("f(a =", "SYN007", "PAR.call"), ("x[", "SYN007", "PAR.postfix"),
    ("x[1", "SYN053", "PAR.postfix"), ("x.", "SYN052", "PAR.postfix"), ("x.1", "SYN052", "PAR.postfix"),
    ("A::", "SYN089", "PAR.postfix"), ("A::1", "SYN089", "PAR.postfix"), ("self.", "SYN052", "PAR.postfix"),
    ("cast(", "SYN007", "PAR.cast"), ("cast(1,", "SYN084", "PAR.cast"), ("(1, 2", "SYN006", "PAR.literals"),
    ("var x : Integer[", "SYN013", "PAR.types"), ("var x : Tuple(2 :", "SYN081", "PAR.types"),
]


@pytest.mark.parametrize(
    "src, code",
    [pytest.param(s, c, marks=pytest.mark.feature("PAR.errors", f), id=s) for s, c, f in ERRORS],
)
def test_syntax_error_code(src, code):
    result = parse(src)
    assert result.error is not None, f"{src!r} parsed"
    assert result.error.error_code == code


@pytest.mark.feature("PAR.separators")
def test_trailing_comma_after_return_values_is_allowed():
    assert parse("fn f() { return 1, }").error is None


@pytest.mark.feature("PAR.try")
def test_unterminated_try_block_is_not_called_empty():
    assert parse("try {").error.error_code == "SYN026"
