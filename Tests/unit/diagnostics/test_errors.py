"""Error catalog integrity and diagnostic rendering."""

import re
import string

import pytest

from B_Sharp.Errors.error_catalog import ERROR_CATALOG
from B_Sharp.Errors.errors import RunTimeError
from utilities.harness import REPO_ROOT, run, strip_ansi

feature = pytest.mark.feature

CODE_RE = re.compile(r'"((?:LEX|SYN|RUN|ASN|MOD|CMP|IMP|MTH|SHD|WRN)\d{3})"')


def codes_used_by_implementation():
    used = set()
    for path in (REPO_ROOT / "B_Sharp").rglob("*.py"):
        if path.name == "error_catalog.py":
            continue
        used.update(CODE_RE.findall(path.read_text(encoding="utf-8")))
    return used


@feature("ERR.catalog")
def test_every_raised_code_is_in_the_catalog():
    missing = codes_used_by_implementation() - set(ERROR_CATALOG)
    assert not missing, f"codes raised but not catalogued: {sorted(missing)}"


@feature("ERR.catalog")
@pytest.mark.parametrize("code", sorted(ERROR_CATALOG))
def test_catalog_entry_is_complete(code):
    entry = ERROR_CATALOG[code]
    assert re.fullmatch(r"(LEX|SYN|RUN|ASN|MOD|CMP|IMP|MTH|SHD|WRN)\d{3}", code)
    for key in ("name", "message", "hint"):
        assert isinstance(entry.get(key), str) and entry[key].strip(), f"{code}: {key}"


@feature("ERR.catalog")
@pytest.mark.parametrize("code", sorted(ERROR_CATALOG))
def test_message_template_formats(code):
    fields = [f for _, f, _, _ in string.Formatter().parse(ERROR_CATALOG[code]["message"]) if f]
    ctx = {f: f"<{f}>" for f in fields}
    err = RunTimeError(None, None, code, ctx)
    for f in fields:
        assert f"<{f}>" in err.details


@feature("ERR.catalog")
def test_missing_context_falls_back_to_raw_template():
    err = RunTimeError(None, None, "ASN003", {})
    assert err.details == ERROR_CATALOG["ASN003"]["message"]


@feature("ERR.catalog")
def test_unknown_code_is_still_renderable():
    err = RunTimeError(None, None, "RUN999")
    assert err.error_name == "Unknown Error" and "RUN999" in err.as_string()


@feature("ERR.render")
def test_rendered_diagnostic_layout():
    outcome = run("var a = 1\nvar b = a / 0", file_name="layout.bsharp")
    text = strip_ansi(str(outcome.error))
    lines = text.splitlines()
    assert lines[0] == "Error: RunTime Error (RUN100)"
    assert lines[1] == "╭─ layout.bsharp: in Line 2: Col 9"
    assert "├─> var b = a / 0" in text
    pointer = next(l for l in lines if l.strip().endswith("^") and "─" not in l)
    assert pointer.index("^") - pointer.index("│") - 4 == 8  # column 9, 1-based
    assert "│   Unallowed division by zero" in text
    assert lines[-1].startswith("╰─> HINT: ")


@feature("ERR.render")
def test_diagnostic_without_position_is_plain():
    text = str(RunTimeError(None, None, "RUN100"))
    assert text.startswith("RunTime Error (RUN100):") and "Unallowed division" in text


@feature("ERR.render")
@pytest.mark.parametrize(
    "src, line, col",
    [("1 +", 1, None), ('"open', 1, 1), ("var x = 1\n\n  y", 3, 3), ("x = @", 1, 5)],
)
def test_error_positions(src, line, col):
    outcome = run(src)
    assert outcome.error is not None and outcome.internal_error is None
    assert outcome.error.pos_start.line + 1 == line
    if col is not None:
        assert outcome.error.pos_start.col + 1 == col


@feature("ERR.render")
def test_phase_attribution():
    assert run("1 +").error_phase == "frontend"
    assert run("@").error_phase == "frontend"
    assert run("!pragma nope").error_phase == "frontend"
    assert run("1 / 0").error_phase == "runtime"


@feature("ERR.render", "RUN.warnings")
def test_warning_rendering():
    outcome = run("fn f() { return 1\n2 }")
    text = strip_ansi(outcome.stderr)
    assert text.startswith("Warning: Unreachable Code (WRN001)")
    assert "Unreachable code after 'return' in function 'f'" in text
