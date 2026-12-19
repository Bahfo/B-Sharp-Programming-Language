"""
Stress tests: large programs, deep nesting, heavy repetition.

Fast cases run by default; heavier ones are marked `slow`
(run with `python Tests/run.py stress --slow` or `-m "stress"`).
Each asserts a correct result, not merely "did not crash".
"""

import gc
import tracemalloc

import pytest

from utilities.checks import expect_error, expect_value
from utilities.harness import new_session, parse, run

feature = pytest.mark.feature


@feature("PAR.separators", "RUN.int_arith")
@pytest.mark.bsharp_timeout(60)
def test_five_thousand_declarations():
    lines = [f"var v{i} = {i}" for i in range(5000)]
    lines.append("v0 + v2500 + v4999")
    expect_value("\n".join(lines), str(0 + 2500 + 4999))


@feature("RUN.functions")
@pytest.mark.bsharp_timeout(60)
def test_two_thousand_functions():
    lines = [f"fn f{i}(x) {{ return x + {i} }}" for i in range(2000)]
    lines.append("var s = 0")
    lines += [f"s = s + f{i}(0)" for i in range(0, 2000, 7)]
    lines.append("s")
    expect_value("\n".join(lines), str(sum(range(0, 2000, 7))))


# MAX_PARSE_DEPTH (350) is a budget of parser recursion levels: a nested
# parenthesis or list bracket costs two levels, a nested block one.
@feature("PAR.depth")
@pytest.mark.parametrize(
    "make, limit",
    [
        (lambda d: "(" * d + "1" + ")" * d, 174),
        (lambda d: "[" * d + "]" * d, 175),
        (lambda d: "if true { " * d + "7" + " }" * d, 348),
        (lambda d: "fn f() { " * d + "1" + " }" * d, 348),
    ],
    ids=["parens", "lists", "if-blocks", "fn-blocks"],
)
def test_nesting_limit_boundaries(make, limit):
    assert parse(make(limit)).error is None
    assert parse(make(limit + 1)).error.error_code == "SYN033"


@feature("PAR.depth")
def test_deepest_legal_nesting_evaluates():
    expect_value("(" * 174 + "1" + ")" * 174, "1")
    expect_value("if true { " * 348 + "7" + " }" * 348, "7")


@feature("RUN.limits")
@pytest.mark.parametrize("terms", [10_000, 50_000])
def test_long_flat_expressions(terms):
    expect_value("1" + " + 1" * (terms - 1), str(terms))


@feature("RUN.limits")
def test_long_boolean_chain():
    expect_value("true" + " and true" * 5000 + " and false", "false")


@feature("RUN.functions", "RUN.limits")
def test_recursion_up_to_the_call_limit():
    expect_value("fn f(n) { if n == 0 then return 0\nreturn 1 + f(n - 1) }\nf(499)", "499")
    expect_error("fn f(n) { if n == 0 then return 0\nreturn 1 + f(n - 1) }\nf(500)", "RUN007")


@feature("RUN.lists")
@pytest.mark.bsharp_timeout(120)
def test_twenty_thousand_element_list():
    expect_value(
        "var l = []\nfor (var i = 0; i < 20000; i++) { l.push(i) }\n"
        "var s = 0\nfor (var i = 0; i < l.length; i++) { s = s + l[i] }\ns",
        str(sum(range(20000))),
    )


@feature("RUN.strings")
def test_megabyte_string():
    expect_value('var s = "ab" * 500000\ns.length', "1000000")
    expect_value('var s = "x" * 1000000\ns[999999]', "'x'")


@feature("RUN.lists")
def test_auto_grow_to_the_limit():
    expect_value("var l = []\nl[999999] = 1\nl.length", "1000000")


@feature("ERR.render", "SEM.names")
@pytest.mark.bsharp_timeout(120)
def test_repeated_runs_are_isolated_and_do_not_leak():
    gc.collect()
    tracemalloc.start()
    for i in range(50):
        assert run(f"var x = {i}\nx").value_repr == str(i)
    baseline, _ = tracemalloc.get_traced_memory()
    for i in range(300):
        outcome = run(f"var x = {i}\nstruct S{i % 3} {{ var a = {i} }}\nS{i % 3}().a + x")
        assert outcome.ok and outcome.value_repr == str(2 * i)
    gc.collect()
    after, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    # 300 runs may cache a little (per-file pragma configs); not megabytes
    assert after - baseline < 5_000_000


@feature("CLI.repl", "RUN.functions")
def test_long_session():
    ctx = new_session()
    for i in range(500):
        assert run(f"var v{i} = {i}", context=ctx).ok
    assert run("v0 + v499", context=ctx).value_repr == "499"


@feature("RUN.control")
@pytest.mark.slow
@pytest.mark.bsharp_timeout(300)
def test_quarter_million_loop_iterations():
    expect_value("var s = 0\nfor (var i = 0; i < 250000; i++) { s = s + 1 }\ns", "250000")


@feature("RUN.copy")
@pytest.mark.slow
@pytest.mark.bsharp_timeout(300)
def test_deep_nested_list_building():
    # known performance limitation: building is O(n^2) (copy on reassign)
    expect_value(
        "var x = [1]\nvar i = 0\nwhile i < 2000 { x = [x]\ni++ }\ncast(x, String).length",
        str(2 * 2001 + 1),  # 2001 bracket pairs around "1"
    )
