"""Every builtin function: arity, argument types, results, side effects."""

import pytest

from utilities.checks import expect_error, expect_stdout, expect_type, expect_value
from utilities.harness import new_session, run

feature = pytest.mark.feature

EXPECTED_BUILTINS = {
    "__write", "__writeln", "__format", "__read", "__readln", "__time__",
    "__is_String", "__is_Char", "__is_Numeric", "__is_Short", "__is_Single",
    "__is_Integer", "__is_Long", "__is_Float", "__is_Double", "__is_Empty", "__is_Bool",
    "__to_Long", "__to_Double", "__to_String",
}


@feature("BI.protocol")
def test_registered_builtins_are_exactly_the_tested_set():
    # Discovery guard: a new builtin must get tests before this passes.
    from B_Sharp.builtins import BuiltinFunction

    ctx = new_session()
    names = {n for n, e in ctx.variables.variables.items()
             if isinstance(e["value"], BuiltinFunction)}
    assert names == EXPECTED_BUILTINS


# ------------------------------------------------------------ output


@feature("BI.write")
@pytest.mark.parametrize(
    "src, out",
    [
        ("__write(1)", "1"),
        ('__write("a", "b")', "ab"),
        ("__write()", ""),
        ("__writeln()", "\n"),
        ("__writeln(42)", "42\n"),
        ('__writeln("hi", 1, true)', "hi1true\n"),
        ("__writeln(1.5, 'c', none)", "1.5cnone\n"),
        ('__writeln([1, "a"])', '[1, "a"]\n'),
        ("__writeln((1, 2))", "(1, 2)\n"),
        ("struct P { var x }\n__writeln(P(5))", "P { x: 5 }\n"),
        ("fn f() { }\n__writeln(f)", "<function f>\n"),
        ("__writeln(__writeln)", "<builtin function __writeln>\n"),
        ("__writeln(5f)", "5.0\n"),
        ('__write("a\\n")\n__write("b")', "a\nb"),
        ("!pragma precision 2\n__writeln(1.23456, [1.5, 2])", "1.23[1.50, 2.00]\n"),
    ],
)
def test_write_and_writeln(src, out):
    expect_stdout(src, out)


@feature("BI.write")
def test_write_returns_none():
    expect_value("__writeln(1)", "none")
    expect_value("__write(1)", "none")


@feature("BI.write")
def test_writeln_rejects_named_arguments():
    expect_error("__writeln(x = 1)", "RUN142")


# ------------------------------------------------------------ format


@feature("BI.format")
@pytest.mark.parametrize(
    "src, value",
    [
        ('__format("a={0} b={1}", 1, "x")', '"a=1 b="x""'),
        ('__format("{1} {0}", 1, 2)', '"2 1"'),
        ('__format("{0}{0}", 7)', '"77"'),
        ('__format("{} and {}", 1, 2)', '"1 and 2"'),
        ('__format("{} {} {}", 1)', '"1 {} {}"'),
        ('__format("{5}", 1)', '"{5}"'),
        ('__format("no placeholders")', '"no placeholders"'),
        ('__format("{x}", 1)', '"{x}"'),
        ('__format("{", 1)', '"{"'),
        ('__format("{0.__class__}", 1)', '"{0.__class__}"'),
        ('__format("{:>10000000000}", 1)', '"{:>10000000000}"'),
        ('!pragma precision 2\n__format("{0}", 1.239)', '"1.24"'),
    ],
)
def test_format(src, value):
    expect_value(src, value)


@feature("BI.format")
@pytest.mark.parametrize("src, code", [("__format()", "RUN131"), ("__format(123)", "RUN132")])
def test_format_errors(src, code):
    expect_error(src, code)


# ------------------------------------------------------------ input


@feature("BI.read")
@pytest.mark.parametrize(
    "src, stdin, value",
    [
        ("__read()", "hello\n", '"hello"'),
        ("__readln()", "line one\nline two\n", '"line one"'),
        ("__read()\n__read()", "a\nb\n", '"b"'),
        ("__read()", "", '""'),            # EOF yields an empty string
        ("__readln()", "", '""'),
        ("cast(__readln(), Long) + 1", "41\n", "42"),
    ],
)
def test_read(src, stdin, value):
    expect_value(src, value, stdin=stdin)


@feature("BI.read")
def test_readln_prompt_is_written():
    outcome = run('__readln("name? ")', stdin="bob\n")
    assert outcome.ok and outcome.value_repr == '"bob"'
    assert outcome.stdout == "name? "


@feature("BI.read")
def test_readln_non_string_prompt_is_rendered():
    outcome = run("__readln(5)", stdin="x\n")
    assert outcome.ok and outcome.stdout == "5"


# ------------------------------------------------------------ predicates


PREDICATES = {
    "__is_String": ['"a"'],
    "__is_Char": ["'a'"],
    "__is_Numeric": ["5", "5b", "5s", "5i", "1.5", "1.5f"],
    "__is_Short": ["5b"],
    "__is_Single": ["5s"],
    "__is_Integer": ["5i"],
    "__is_Long": ["5", "5L"],
    "__is_Float": ["1.5f"],
    "__is_Double": ["1.5"],
    "__is_Empty": ["none"],
    "__is_Bool": ["true", "false"],
}
SAMPLES = ['"a"', "'a'", "5", "5b", "5s", "5i", "1.5", "1.5f", "none", "true",
           "[1]", "(1,)", "nan", "inf", "__writeln"]


@feature("BI.is")
@pytest.mark.parametrize("fn", sorted(PREDICATES))
@pytest.mark.parametrize("sample", SAMPLES)
def test_predicates(fn, sample):
    expected = "true" if sample in PREDICATES[fn] else "false"
    expect_value(f"{fn}({sample})", expected)


@feature("BI.is")
@pytest.mark.parametrize("fn", sorted(PREDICATES))
@pytest.mark.parametrize("args", ["", "1, 2"])
def test_predicates_take_exactly_one_argument(fn, args):
    expect_error(f"{fn}({args})", "RUN135")


# ------------------------------------------------------------ conversions


@feature("BI.to")
@pytest.mark.parametrize(
    "src, value, type_name",
    [
        ('__to_Long("42")', "42", "Long"),
        ("__to_Long(3.9)", "3", "Long"),
        ("__to_Long(true)", "1", "Long"),
        ("__to_Long('a')", "97", "Long"),
        ('__to_Double("1.5")', "1.5", "Double"),
        ("__to_Double(2)", "2.0", "Double"),
        ('__to_Double("inf")', "inf", "Double"),
        ('__to_Double("-infinity")', "-inf", "Double"),
        ('__to_Double("nan")', "nan", "Double"),
        ("__to_String(42)", '"42"', "String"),
        ("__to_String(none)", '"none"', "String"),
        ("__to_String([1.234, 2])", '"[1.234, 2]"', "String"),
        ("struct P { var x }\n__to_String(P(5))", '"P { x: 5 }"', "String"),
        ("fn f() { return 1 }\n__to_String(f)", '"<function f>"', "String"),
        ("__to_String(__writeln)", '"<builtin function __writeln>"', "String"),
        ('__to_String("s")', '"s"', "String"),
        ("!pragma precision 2\n__to_String(1.23456)", '"1.23"', "String"),
        ("!pragma precision 0\n__to_String(3.7)", '"4"', "String"),
    ],
)
def test_conversions(src, value, type_name):
    expect_value(src, value)
    expect_type(src, type_name)


@feature("BI.to")
@pytest.mark.parametrize(
    "src, code",
    [
        ('__to_Long("abc")', "RUN136"), ('__to_Long("")', "RUN136"),
        ('__to_Long("1e400")', "RUN136"), ("__to_Long([1])", "RUN137"),
        ("__to_Long(inf)", "RUN137"), ("__to_Long(nan)", "RUN137"),
        ("__to_Long()", "RUN135"), ("__to_Long(1, 2)", "RUN135"),
        ('__to_Double("abc")', "RUN136"), ("__to_Double([1])", "RUN137"),
        ("__to_Double()", "RUN135"), ("__to_String()", "RUN135"),
    ],
)
def test_conversion_errors(src, code):
    expect_error(src, code)


@feature("BI.to")
def test_to_string_of_caught_error_is_its_diagnostic():
    outcome = run('var s = ""\ntry { 1 / 0 } catch (Error e) { s = __to_String(e) }\ns')
    assert outcome.ok and "RUN100" in outcome.value_repr


# ------------------------------------------------------------ time


@feature("BI.time")
def test_time_is_a_monotonic_double():
    expect_type("__time__()", "Double")
    expect_value("var a = __time__()\nvar b = __time__()\nb >= a", "true")


@feature("BI.time")
def test_time_takes_no_arguments():
    expect_error("__time__(1)", "RUN138")


# ------------------------------------------------------------ builtins as values


@feature("BI.protocol")
@pytest.mark.parametrize(
    "src, value",
    [
        ("var f = __writeln\nf(1)", "none"),
        ("__writeln == __writeln", "true"),
        ("__writeln != __write", "true"),
        ("not __writeln", "false"),
        ("__writeln.type", '"Function"'),
        ("fn call(g) { return g(\"x\") }\ncall(__to_String)", '"x"'),
    ],
)
def test_builtins_are_values(src, value):
    expect_value(src, value)


@feature("BI.protocol")
@pytest.mark.parametrize(
    "src, code",
    [("__writeln + 1", "RUN099"), ("-__writeln", "RUN003"), ("__writeln < __write", "CMP005"),
     ("__writeln == 1", "CMP004"), ("__writeln[0]", "RUN012"), ("__writeln.x()", "RUN022")],
)
def test_builtin_operator_protocol(src, code):
    expect_error(src, code)
