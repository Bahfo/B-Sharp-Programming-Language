"""
Compiler / backend status.

The repository contains no compiler or code-generation backend: the only
backend-facing artifact is the LLVM type metadata in typesys.TYPES (tested
in unit/types). These tests pin that fact so it cannot silently change:
when a backend is added they fail, and real backend tests (and
interpreter/compiler differential tests) must replace them.
"""

import re

import pytest

from utilities.harness import REPO_ROOT, run_cli

pytestmark = pytest.mark.feature("COMP.backend")

BACKEND_HINTS = re.compile(
    r"\b(llvmlite|import llvm|ir\.Module|emit_llvm|codegen|def emit_|class Emitter|"
    r"class Compiler|subprocess.*(clang|gcc|dmd|ldc2))\b"
)


def test_no_backend_code_in_the_implementation():
    offenders = []
    for path in list((REPO_ROOT / "B_Sharp").rglob("*.py")) + [REPO_ROOT / "bsharp.py"]:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if BACKEND_HINTS.search(line) and not line.lstrip().startswith("#"):
                offenders.append(f"{path.relative_to(REPO_ROOT)}:{n}: {line.strip()}")
    assert not offenders, (
        "backend code detected - add backend tests and update the inventory:\n"
        + "\n".join(offenders)
    )


def test_foreign_call_module_is_an_empty_placeholder():
    path = REPO_ROOT / "B_Sharp" / "ASTNodes" / "foreign_call.py"
    assert path.exists() and path.read_text().strip() == ""


@pytest.mark.feature("CLI.build")
@pytest.mark.parametrize("args", [["build", "x.bsharp"], ["build"], ["compile", "x.bsharp"]])
def test_build_commands_are_not_available(args, tmp_path):
    result = run_cli(args, cwd=tmp_path)
    assert result.returncode == 1
    assert result.stdout == ""
    assert "Error" in result.stderr
    assert list(tmp_path.iterdir()) == []  # no artifacts produced
