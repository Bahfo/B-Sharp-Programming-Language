"""Frontend/runtime interplay: lexer -> pragmas -> parser -> interpreter."""

import pytest

from B_Sharp.CodeExecution.caller_macros import get_config
from utilities.harness import new_session, parse, run

feature = pytest.mark.feature


@feature("RUN.precision", "SEM.enforce")
def test_pragma_config_is_registered_per_file():
    a = parse("!pragma precision 3\n1", file_name="cfg_a.bsharp")
    b = parse("!pragma enforce\nvar x : Integer = 1", file_name="cfg_b.bsharp")
    assert a.error is None and b.error is None
    assert get_config("cfg_a.bsharp").precision == 3
    assert get_config("cfg_a.bsharp").enforce_types is False
    assert get_config("cfg_b.bsharp").enforce_types is True
    assert get_config("cfg_b.bsharp").precision is None


@feature("RUN.precision")
def test_reparsing_a_file_rebuilds_its_config():
    parse("!pragma precision 2\n1", file_name="cfg_c.bsharp")
    parse("1", file_name="cfg_c.bsharp")
    assert get_config("cfg_c.bsharp").precision is None


@feature("RUN.precision")
def test_unknown_file_gets_default_config():
    cfg = get_config("never_seen.bsharp")
    assert cfg.precision is None and cfg.enforce_types is False


@feature("CLI.repl", "RUN.functions")
def test_session_context_persists_definitions():
    ctx = new_session()
    assert run("fn sq(n) { return n * n }", context=ctx).ok
    assert run("var base = 3", context=ctx).ok
    outcome = run("sq(base)", context=ctx)
    assert outcome.ok and outcome.value_repr == "9"


@feature("CLI.repl", "SEM.names")
def test_failed_line_keeps_earlier_session_state():
    ctx = new_session()
    run("var x = 1", context=ctx)
    assert run("var x = 2", context=ctx).error_code == "ASN001"
    assert run("x", context=ctx).value_repr == "1"


@feature("RUN.containers")
def test_containers_live_in_the_session_registry():
    ctx = new_session()
    assert run("container A { var v = 1 }", context=ctx).ok
    assert run("A::v", context=ctx).value_repr == "1"
    fresh = run("A::v")
    assert fresh.error_code == "RUN146"      # a new program does not see A


@feature("ERR.render")
def test_separate_runs_are_isolated():
    assert run("var shared = 1").ok
    assert run("shared").error_code == "ASN003"


@feature("PAR.errors", "LEX.errors")
def test_lexer_errors_win_over_parser_errors():
    assert run("1 + @").error_code == "LEX001"


@feature("SEM.enforce", "PAR.errors")
def test_pragma_errors_win_over_parse_errors():
    assert run("!pragma nope\n1 +").error_code == "SYN080"


@feature("RUN.functions", "RUN.try", "RUN.lists", "RUN.structs")
def test_features_compose():
    src = """
struct Account { var owner = ""
var balance : Integer = 0 }
fn deposit(acc, amount : Integer) {
    if amount <= 0 { return false }
    acc.balance = acc.balance + amount
    return true
}
var accounts = []
for (var i = 0; i < 3; i++) { accounts.push(Account(owner = "u" + i)) }
var ok = 0
var failures = 0
for (var i = 0; i < accounts.length; i++) {
    var acc = accounts[i]
    if deposit(acc, (i + 1) * 100) { ok++ }
    try { var bad = acc.balance / (i - 1) } catch (RunTimeError e) { failures++ }
}
ok * 10 + failures
"""
    outcome = run(src)
    assert outcome.ok, outcome.describe()
    assert outcome.value_repr == "31"
