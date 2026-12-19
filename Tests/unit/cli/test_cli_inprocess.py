"""bsharp.py entry points called in-process (main, run_file, run_repl).

The subprocess tests in test_cli.py prove user-visible behaviour; these
drive the same functions directly so their exit codes and streams are
checked without process boundaries.
"""

import io
import sys

import pytest

import bsharp

feature = pytest.mark.feature


def call_main(monkeypatch, capsys, *args, stdin=""):
    monkeypatch.setattr(sys, "argv", ["bsharp.py", *map(str, args)])
    monkeypatch.setattr(sys, "stdin", io.StringIO(stdin))
    code = 0
    try:
        bsharp.main()
    except SystemExit as exc:
        code = exc.code
    out = capsys.readouterr()
    return code, out.out, out.err


@feature("CLI.run")
def test_main_runs_a_file(monkeypatch, capsys, tmp_path):
    path = tmp_path / "p.bsharp"
    path.write_text('__writeln("hi")\n40 + 2')
    assert call_main(monkeypatch, capsys, path) == (0, "hi\n42\n", "")
    assert call_main(monkeypatch, capsys, "run", path) == (0, "hi\n42\n", "")


@feature("CLI.options")
def test_main_measure_and_help(monkeypatch, capsys, tmp_path):
    path = tmp_path / "p.bsharp"
    path.write_text("1")
    code, out, _ = call_main(monkeypatch, capsys, path, "--measure", "-m")
    assert code == 0 and out.startswith("1\nMeasured runtime: ")
    code, out, _ = call_main(monkeypatch, capsys, "--help")
    assert code == 0 and "Usage:" in out


@feature("CLI.options")
@pytest.mark.parametrize(
    "args, needle",
    [(["run"], "No file specified"), (["-x"], "Unknown option"),
     (["a.bsharp", "b.bsharp"], "Expected one file")],
)
def test_main_argument_errors(monkeypatch, capsys, args, needle):
    code, out, err = call_main(monkeypatch, capsys, *args)
    assert code == 1 and out == "" and needle in err


@feature("CLI.errors")
@pytest.mark.parametrize(
    "src, code",
    [("1 +", 2), ("1 / 0", 1), ("var x = (1,)\nvar i = 0\nwhile i < 5000 { x = (x,)\ni++ }\nx", 1)],
)
def test_main_exit_codes(monkeypatch, capsys, tmp_path, src, code):
    path = tmp_path / "p.bsharp"
    path.write_text(src)
    got, out, err = call_main(monkeypatch, capsys, path)
    assert got == code and "Error" in err and "Traceback" not in err


@feature("CLI.errors")
@pytest.mark.parametrize("kind", ["missing", "ext", "directory", "binary"])
def test_run_file_validation(monkeypatch, capsys, tmp_path, kind):
    target = {"missing": tmp_path / "no.bsharp", "ext": tmp_path / "x.txt",
              "directory": tmp_path / "d.bsharp", "binary": tmp_path / "b.bsharp"}[kind]
    if kind == "ext":
        target.write_text("1")
    elif kind == "directory":
        target.mkdir()
    elif kind == "binary":
        target.write_bytes(b"\xff\xfe")
    code, out, err = call_main(monkeypatch, capsys, target)
    assert code in (1, 2) and out == "" and err.startswith("Error")


@feature("CLI.repl")
def test_repl_in_process(monkeypatch, capsys):
    code, out, err = call_main(
        monkeypatch, capsys,
        stdin="var x = 4\n\nx * x\n1 / 0\nstruct P { var y = 0 }\nvar p = P()\np.y = p\np\nquit()\n")
    assert code == 0
    assert "bsharp> 4\n" in out and "bsharp> 16\n" in out
    assert "P { y: P { ... } }" in out
    assert "RUN100" in err


@feature("CLI.repl")
def test_repl_deep_value_reports_instead_of_crashing(monkeypatch, capsys):
    src = "var x = (1,); var i = 0; while i < 5000 { x = (x,); i++ }; x\n"
    code, out, err = call_main(monkeypatch, capsys, stdin=src)
    assert code == 0 and "RUN151" in err


@feature("CLI.repl")
def test_repl_eof_exits(monkeypatch, capsys):
    code, out, _ = call_main(monkeypatch, capsys, stdin="")
    assert code == 0 and "Exiting B_Sharp." in out


@feature("CLI.run")
def test_run_source_returns_triple():
    value, error, elapsed = bsharp.run_source("t.bsharp", "﻿2 + 2", measure_time=True)
    assert repr(value) == "4" and error is None and elapsed >= 0
    value, error, elapsed = bsharp.run_source("t.bsharp", "1 +")
    assert value is None and error.phase == "frontend" and elapsed is None
    value, error, _ = bsharp.run_source("t.bsharp", "1 / 0")
    assert error.phase == "runtime"
