"""
End-to-end golden tests: complete programs run through the CLI.

For every Tests/fixtures/programs/NAME.bsharp:
  expected/NAME.stdout   exact expected stdout (required)
  expected/NAME.exit     expected exit code (default 0)
  expected/NAME.stderr   exact expected stderr, ANSI-stripped (optional;
                         without it, a passing program must write nothing
                         to stderr and a failing one must write a diagnostic)

Expected files are written by hand from the program's meaning and are
never regenerated automatically. On a mismatch the actual output is saved
to Tests/reports/golden/NAME.actual.* for review.
"""

import pytest

from utilities.harness import FIXTURES, TESTS_ROOT, parse_fixture, run_cli

PROGRAMS = FIXTURES / "programs"
EXPECTED = FIXTURES / "expected"
ACTUAL = TESTS_ROOT / "reports" / "golden"


def _cases():
    cases = []
    for path in sorted(PROGRAMS.glob("*.bsharp")):
        spec = parse_fixture(path)
        marks = [pytest.mark.feature(*spec.features)] if spec.features else []
        cases.append(pytest.param(path, marks=marks, id=path.stem))
    return cases


def _save_actual(name, result):
    ACTUAL.mkdir(parents=True, exist_ok=True)
    (ACTUAL / f"{name}.actual.stdout").write_text(result.stdout)
    (ACTUAL / f"{name}.actual.stderr").write_text(result.stderr_plain)
    (ACTUAL / f"{name}.actual.exit").write_text(f"{result.returncode}\n")


@pytest.mark.parametrize("path", _cases())
def test_program(path):
    name = path.stem
    stdout_file = EXPECTED / f"{name}.stdout"
    assert stdout_file.exists(), f"missing golden file {stdout_file.name}"
    exit_file = EXPECTED / f"{name}.exit"
    stderr_file = EXPECTED / f"{name}.stderr"
    expected_exit = int(exit_file.read_text()) if exit_file.exists() else 0

    # run from the programs directory so diagnostics show a relative path
    result = run_cli([path.name], cwd=PROGRAMS)
    assert not result.timed_out, "program timed out"
    try:
        assert result.returncode == expected_exit, result.stderr_plain
        assert result.stdout == stdout_file.read_text(encoding="utf-8")
        if stderr_file.exists():
            assert result.stderr_plain == stderr_file.read_text(encoding="utf-8")
        elif expected_exit == 0:
            assert result.stderr == ""
        else:
            assert "Error" in result.stderr_plain and "Traceback" not in result.stderr
    except AssertionError:
        _save_actual(name, result)
        raise


def test_every_program_has_golden_output():
    names = {p.stem for p in PROGRAMS.glob("*.bsharp")}
    goldens = {p.name.split(".")[0] for p in EXPECTED.iterdir()}
    assert names <= goldens, f"programs without golden files: {sorted(names - goldens)}"
    assert goldens <= names, f"orphan golden files: {sorted(goldens - names)}"
