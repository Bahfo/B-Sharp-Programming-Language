"""`public` / `private` members of containers and structs.

Containers: a private member is usable only by the container's own code
(its methods, its init code and containers nested in it).
Structs (which have no methods): a private field is usable only in the
file that defines the struct.
"""

import pytest

from utilities.checks import expect_error, expect_stdout, expect_value
from utilities.harness import parse, run

feature = pytest.mark.feature

BANK = """
container Bank {
    private {
        var balance = 0
        fn log(msg) { __write("[", msg, "]") }
    }
    fn deposit(n) {
        self.balance = self.balance + n
        self.log("deposit")
    }
    public fn get() { return self.balance }
    private container Vault { var gold = 7 }
    fn gold() { return Bank::Vault::gold }
    container Branch { fn peek() { return Bank::balance } }
}
"""


# ------------------------------------------------------------ parser


@feature("RUN.visibility", "PAR.errors")
@pytest.mark.parametrize(
    "src, code",
    [
        ("private var x = 1", "SYN109"),                      # file level
        ("public { var x = 1 }", "SYN109"),
        ("fn f() { private var x = 1 }", "SYN109"),            # function body
        ("container C { fn f() { private var x = 1 } }", "SYN109"),  # method body
        ("container C { if true { private var x = 1 } }", "SYN109"),
        ("container C { private { public var x = 1 } }", "SYN110"),  # nested
        ("container C { private { private { } } }", "SYN110"),
        ("container C { private }", "SYN111"),                 # nothing after it
        ("container C { private __writeln(1) }", "SYN111"),    # not a declaration
        ("container C { private { var x = 1\n__writeln(x) } }", "SYN111"),
        ("struct S { private fn f() { } }", "SYN073"),         # structs hold fields only
        ("struct S { private { fn f() { } } }", "SYN073"),
        ("container C { private { var x = 1 }", "SYN036"),     # unclosed container
    ],
)
def test_visibility_syntax_errors(src, code):
    expect_error(src, code)


@feature("RUN.visibility")
@pytest.mark.parametrize(
    "src",
    [
        "container C { private var x = 1 }",
        "container C { public var x = 1 }",
        "container C { private { } }",
        "container C { private {\n var a = 1\n const b = 2\n fn f() { }\n struct S { var q = 0 }\n container D { }\n } }",
        "container C { private var a, b : Integer = 1 }",
        "struct S { private var x = 1 }",
        "struct S { public { var x = 1\n var y = 2 } }",
    ],
)
def test_visibility_declarations_parse(src):
    assert parse(src).error is None


@feature("RUN.visibility")
def test_public_and_private_are_keywords():
    assert run("var public = 1").error is not None
    assert run("var private = 1").error is not None


# ------------------------------------------------------------ containers


@feature("RUN.visibility", "RUN.containers")
def test_private_members_work_through_public_ones():
    expect_stdout(BANK + "Bank::deposit(5)\n__writeln(Bank::get())", "[deposit]5\n")


@feature("RUN.visibility", "RUN.containers")
@pytest.mark.parametrize(
    "src, value",
    [
        ("Bank::gold()", "7"),             # own method reaches a private nested container
        ("Bank::Branch::peek()", "0"),     # nested container reaches its parent's privates
        ("Bank::get()", "0"),
    ],
)
def test_private_members_inside_the_container(src, value):
    expect_value(BANK + src, value)


@feature("RUN.visibility", "RUN.containers")
@pytest.mark.parametrize(
    "src",
    [
        "Bank::balance",                  # read
        "Bank::balance = 9",              # write
        "Bank::log(\"x\")",               # call
        "Bank::Vault::gold",              # private nested container
        "fn f() { return Bank::balance }\nf()",          # same file, outside the container
        "container Other { fn f() { return Bank::balance } }\nOther::f()",
    ],
)
def test_private_members_outside_the_container(src):
    outcome = expect_error(BANK + src, "RUN157")
    assert "private to container Bank" in outcome.error.details


@feature("RUN.visibility", "RUN.containers")
def test_private_container_init_code_can_use_private_members():
    expect_value("container C {\n private var a = 2\n var b = C::a * 3\n}\nC::b", "6")


@feature("RUN.visibility", "RUN.containers")
def test_parent_cannot_reach_a_nested_containers_privates():
    src = "container A {\n container B { private var x = 1 }\n fn f() { return A::B::x }\n}\nA::f()"
    expect_error(src, "RUN157")


@feature("RUN.visibility", "RUN.containers")
def test_default_and_public_members_stay_reachable():
    expect_value("container C {\n var a = 1\n public var b = 2\n}\nC::a + C::b", "3")


# ------------------------------------------------------------ structs (file-private)


@feature("RUN.visibility", "RUN.structs")
@pytest.mark.parametrize(
    "src, value",
    [
        ("struct P { var a = 1\n private var s = 2 }\nP().s", "2"),
        ("struct P { var a = 1\n private var s = 2 }\nvar p = P()\np.s = 5\np.s", "5"),
        ("struct P { var a = 1\n private var s = 2 }\nP(s = 9).s", "9"),
        ("struct P { var a = 1\n private var s = 2 }\nP(3, 4)", "P { a: 3, s: 4 }"),
        ("struct P { private {\n var a = 1\n var b = 2\n } }\nP()", "P { a: 1, b: 2 }"),
    ],
)
def test_private_struct_fields_in_their_own_file(src, value):
    expect_value(src, value)


@pytest.fixture
def account(tmp_path):
    lib = tmp_path / "acct.bsharp"
    lib.write_text(
        "struct Account {\n var owner = \"\"\n private var pin = 1234\n}\n"
        "fn check(a, p) { return a.pin == p }\n"
        "fn make(o, p) { return Account(o, p) }\n"
        "container Store {\n private var stock = 3\n"
        " fn take() { self.stock = self.stock - 1\n return self.stock }\n}\n"
    )
    return lib


def _main(account, body):
    return f'using "{account}"\n{body}'


@feature("RUN.visibility", "RUN.structs", "RUN.imports")
@pytest.mark.parametrize(
    "body",
    [
        "Account().pin",
        "var a = Account()\na.pin = 1",
        "Account(pin = 1)",
        "Account(\"x\", 1)",             # positional argument landing on the private field
        "make(\"x\", 1).pin",
    ],
)
def test_private_struct_fields_from_another_file(account, body):
    outcome = expect_error(_main(account, body), "RUN158")
    assert "acct.bsharp" in outcome.error.details


@feature("RUN.visibility", "RUN.structs", "RUN.imports")
@pytest.mark.parametrize(
    "body, value",
    [
        ('check(make("ana", 42), 42)', "true"),   # the defining file's functions still work
        ('Account("x").owner', '"x"'),
        ('Account("x")', 'Account { owner: "x", pin: 1234 }'),  # printing shows every field
        ("Store::take()", "2"),
    ],
)
def test_public_access_from_another_file(account, body, value):
    expect_value(_main(account, body), value)


@feature("RUN.visibility", "RUN.containers", "RUN.imports")
def test_private_container_member_from_another_file(account):
    expect_error(_main(account, "Store::stock"), "RUN157")
