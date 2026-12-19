"""Self-tests of the test framework itself."""

import re
import subprocess
import sys
from collections import Counter

import pytest

import bsharp
from utilities import harness
from utilities.codecov import _executable_lines
from utilities.feature_inventory import FEATURES, FEATURE_IDS, KNOWN_DEFECTS, STATUS
from utilities.harness import TESTS_ROOT, parse_fixture, run
from utilities.reports import FULL_COVERAGE_MIN_TESTS, classify
from utilities.timeouts import TestTimeout


# ------------------------------------------------------------ harness


def test_outcome_distinguishes_value_error_and_internal(monkeypatch):
    assert run("1 + 1").ok
    bad = run("1 / 0")
    assert bad.error_code == "RUN100" and bad.internal_error is None

    def explode(*args, **kwargs):
        raise ZeroDivisionError("host bug")

    monkeypatch.setattr(bsharp, "run_source", explode)
    crashed = run("1")
    assert isinstance(crashed.internal_error, ZeroDivisionError)
    assert crashed.error is None and not crashed.ok
    assert "INTERNAL" in crashed.describe()


@pytest.mark.bsharp_timeout(2)
def test_timeout_interrupts_a_runaway_program():
    with pytest.raises(TestTimeout):
        run("while true { }")


def test_timeout_is_not_swallowed_as_an_internal_error(monkeypatch):
    def hang(*args, **kwargs):
        raise TestTimeout("simulated")

    monkeypatch.setattr(bsharp, "run_source", hang)
    with pytest.raises(TestTimeout):
        run("1")


def test_reading_programs_never_block():
    assert run("__read()").value_repr == '""'
    assert run("__readln()", stdin="x\n").value_repr == '"x"'


def test_output_is_captured_per_run():
    first = run('__writeln("one")')
    second = run('__writeln("two")')
    assert (first.stdout, second.stdout) == ("one\n", "two\n")


def test_runs_get_unique_file_names():
    names = {harness.unique_file_name() for _ in range(100)}
    assert len(names) == 100


def test_pragmas_do_not_leak_between_runs():
    assert run("!pragma precision 1\n1.0 / 3.0").value_repr == "0.3"
    assert run("1.0 / 3.0").value_repr == "0.3333333333333333"


def test_cli_runner_reports_timeouts(tmp_path):
    path = tmp_path / "loop.bsharp"
    path.write_text("while true { }")
    result = harness.run_cli([path], timeout=2)
    assert result.timed_out and result.returncode == -1


def test_sexpr_is_position_free():
    a = harness.sexpr(harness.first_statement("1+2*3"))
    b = harness.sexpr(harness.first_statement("  1 +  2 *   3"))
    assert a == b == "(+ 1 (* 2 3))"


# ------------------------------------------------------------ fixtures


def test_fixture_directives(tmp_path):
    path = tmp_path / "f.bsharp"
    path.write_text("// @value: 3\n// @stdout: a\n// @stdout: b\n// @error: RUN100\n"
                    "// @line: 4\n// @feature: RUN.div, RUN.try\n// @defect: D001\n1")
    spec = parse_fixture(path)
    assert (spec.value, spec.stdout_lines, spec.error, spec.line) == ("3", ["a", "b"], "RUN100", 4)
    assert spec.features == ["RUN.div", "RUN.try"] and spec.defect == "D001"


def test_unknown_fixture_directive_is_rejected(tmp_path):
    path = tmp_path / "f.bsharp"
    path.write_text("// @expect: 1\n1")
    with pytest.raises(ValueError):
        parse_fixture(path)


def test_program_fixtures_reference_known_features():
    for path in (TESTS_ROOT / "fixtures" / "programs").glob("*.bsharp"):
        for fid in parse_fixture(path).features:
            assert fid in FEATURE_IDS, f"{path.name}: {fid}"


# ------------------------------------------------------------ inventory


def test_feature_ids_are_unique_and_well_formed():
    ids = [f[0] for f in FEATURES]
    dupes = [i for i, n in Counter(ids).items() if n > 1]
    assert not dupes
    assert all(re.fullmatch(r"[A-Z]+\.[a-z0-9_]+", i) for i in ids)


def test_status_and_defects_reference_real_features():
    assert set(STATUS) <= FEATURE_IDS
    assert set(STATUS.values()) <= {"implemented", "partial", "not_implemented", "env_limited"}
    for did, d in KNOWN_DEFECTS.items():
        assert re.fullmatch(r"D\d{3}", did)
        assert set(d["features"]) <= FEATURE_IDS
        for key in ("title", "where", "expected", "actual", "class"):
            assert d[key]


def _ids_referenced_by_tests():
    text = ""
    for path in TESTS_ROOT.rglob("*.py"):
        if "utilities" not in path.parts and path.name != "conftest.py":
            text += path.read_text(encoding="utf-8")
    for path in (TESTS_ROOT / "fixtures").rglob("*.bsharp"):
        text += path.read_text(encoding="utf-8")
    ids = {fid for fid in FEATURE_IDS if re.search(rf'["\s,]{re.escape(fid)}["\s,]', text)}
    for did, d in KNOWN_DEFECTS.items():  # defect markers tag their features
        if f'defect("{did}")' in text:
            ids.update(d["features"])
    return ids


def test_every_feature_is_referenced_by_some_test():
    unreferenced = sorted(FEATURE_IDS - _ids_referenced_by_tests())
    assert not unreferenced, f"features without any test: {unreferenced}"


def test_every_known_defect_has_a_reproduction():
    text = "".join(p.read_text() for p in TESTS_ROOT.rglob("test_*.py"))
    for did in KNOWN_DEFECTS:
        assert f'defect("{did}")' in text, f"{did} has no @pytest.mark.defect test"


# ------------------------------------------------------------ reports


def _counts(**kw):
    base = dict(passed=0, failed=0, error=0, skipped=0, xfailed=0, xpassed=0)
    base.update(kw)
    return base


@pytest.mark.parametrize(
    "status, counts, expected",
    [
        ("implemented", _counts(passed=FULL_COVERAGE_MIN_TESTS), "fully tested"),
        ("implemented", _counts(passed=1), "partially tested"),
        ("partial", _counts(passed=50), "partially tested"),
        ("implemented", _counts(passed=9, failed=1), "tested, failing"),
        ("implemented", _counts(passed=9, xpassed=1), "tested, failing"),
        ("implemented", _counts(passed=9, xfailed=1), "known defective"),
        ("implemented", _counts(), "untested"),
        ("implemented", _counts(skipped=3), "untested"),
        ("not_implemented", _counts(passed=3), "not implemented"),
        ("env_limited", _counts(skipped=1), "not applicable"),
        ("env_limited", _counts(passed=6), "fully tested"),
    ],
)
def test_feature_classification(status, counts, expected):
    assert classify({"status": status}, counts) == expected


# ------------------------------------------------------------ tooling


def test_runner_lists_suites():
    out = subprocess.run([sys.executable, str(TESTS_ROOT / "run.py"), "--list"],
                         capture_output=True, text=True, check=True).stdout
    for suite in ("lexer", "parser", "runtime", "regression", "stress", "bench"):
        assert re.search(rf"^\s+{suite}\s", out, re.M)


def test_codecov_counts_executable_lines(tmp_path):
    path = tmp_path / "m.py"
    path.write_text("x = 1\n\n# comment\ndef f():\n    return 2\n")
    assert _executable_lines(str(path)) >= {1, 4, 5}
    assert 3 not in _executable_lines(str(path))
