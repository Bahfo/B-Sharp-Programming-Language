"""
Execution harness for B# tests.

Every helper drives the real implementation (lexer, pragma pre-pass,
parser, interpreter, CLI); nothing is mocked. The harness separates three
kinds of results so tests never confuse them:

* a B# value               -> Outcome.value / Outcome.value_repr
* a B# diagnostic          -> Outcome.error / Outcome.error_code
* an internal host failure -> Outcome.internal_error (a Python exception
                              that escaped the implementation: always a bug)
"""

from __future__ import annotations

import contextlib
import io
import itertools
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parents[2]
TESTS_ROOT = REPO_ROOT / "Tests"
FIXTURES = TESTS_ROOT / "fixtures"
BSHARP_PY = REPO_ROOT / "bsharp.py"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from B_Sharp.lexer import Lexer  # noqa: E402
from B_Sharp.frontend import parse_source  # noqa: E402
from B_Sharp.ASTNodes.instances import Context  # noqa: E402
from B_Sharp.builtins import register_builtins  # noqa: E402
import bsharp as bsharp_cli  # noqa: E402
from .timeouts import TestTimeout  # noqa: E402

_run_ids = itertools.count(1)

DEFAULT_CLI_TIMEOUT = 60


def unique_file_name(stem: str = "case") -> str:
    """A file name no other run in this process uses.

    Per-file configuration (pragmas) is registered by file name, so a
    unique name keeps every run's configuration isolated.
    """
    return f"{stem}_{next(_run_ids)}.bsharp"


@dataclass
class Outcome:
    """Result of running one B# program in-process."""

    source: str
    value: object = None
    error: object = None
    internal_error: Optional[BaseException] = None
    stdout: str = ""
    stderr: str = ""

    @property
    def ok(self) -> bool:
        return self.error is None and self.internal_error is None

    @property
    def error_code(self) -> Optional[str]:
        return getattr(self.error, "error_code", None)

    @property
    def error_phase(self) -> Optional[str]:
        return getattr(self.error, "phase", None)

    @property
    def error_line(self) -> Optional[int]:
        pos = getattr(self.error, "pos_start", None)
        return None if pos is None else pos.line + 1

    @property
    def value_repr(self) -> Optional[str]:
        return None if self.value is None else repr(self.value)

    @property
    def value_type(self) -> Optional[str]:
        if self.value is None:
            return None
        from B_Sharp.ASTNodes.instances import type_spelling

        return type_spelling(self.value)

    def describe(self) -> str:
        if self.internal_error is not None:
            return f"INTERNAL {type(self.internal_error).__name__}: {self.internal_error}"
        if self.error is not None:
            return f"ERROR {self.error_code}: {getattr(self.error, 'details', '')}"
        return f"VALUE {self.value_repr!r} stdout={self.stdout!r}"


def run(
    source: str,
    file_name: Optional[str] = None,
    context: Optional[Context] = None,
    stdin: Optional[str] = None,
) -> Outcome:
    """Runs B# source through the public `run_source` entry point.

    stdout/stderr are captured; stdin is replaced (empty by default) so a
    program that reads input never blocks a test run.
    """
    file_name = file_name or unique_file_name()
    outcome = Outcome(source=source)
    out, err = io.StringIO(), io.StringIO()
    old_stdin = sys.stdin
    sys.stdin = io.StringIO(stdin or "")
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            value, error, _ = bsharp_cli.run_source(file_name, source, context)
        outcome.value, outcome.error = value, error
    except (KeyboardInterrupt, SystemExit, TestTimeout):
        raise
    except BaseException as exc:  # an escaped host exception is a defect
        outcome.internal_error = exc
    finally:
        sys.stdin = old_stdin
    outcome.stdout, outcome.stderr = out.getvalue(), err.getvalue()
    return outcome


def new_session() -> Context:
    """A persistent root context, like the REPL's, for multi-step runs."""
    context = Context("<main>", is_program_root=True)
    register_builtins(context)
    return context


def lex(source: str, file_name: str = "lex.bsharp"):
    """Tokenizes source. Returns (tokens, error)."""
    return Lexer(file_name, source).tokenize()


def token_kinds(source: str):
    """[(type, value)] for every token except EOF; asserts lexing succeeded."""
    tokens, error = lex(source)
    assert error is None, f"unexpected lex error {getattr(error, 'error_code', error)}"
    return [(t.type, t.value) for t in tokens if t.type != "EOF"]


def parse(source: str, file_name: Optional[str] = None):
    """Runs the full frontend (lex + pragmas + parse). Returns FrontendResult."""
    return parse_source(file_name or unique_file_name("parse"), source)


# ---------------------------------------------------------------------------
# AST S-expressions
# ---------------------------------------------------------------------------

_OPERATOR_SPELLING = {
    "PLUS": "+",
    "MINUS": "-",
    "MUL": "*",
    "DIV": "/",
    "IDIV": "%",
    "MODULO": "~",
    "POWER": "^",
    "EQUAL_EQUAL": "==",
    "NOT_EQUAL": "!=",
    "LESS_THAN": "<",
    "GREATER_THAN": ">",
    "LESS_THAN_EQUAL": "<=",
    "GREATER_THAN_EQUAL": ">=",
}


def _op(tok) -> str:
    if tok.type == "KEYWORD":
        return tok.value
    return _OPERATOR_SPELLING.get(tok.type, tok.type)


def sexpr(node) -> str:
    """Compact, position-free rendering of an AST for structural asserts."""
    name = type(node).__name__
    if node is None:
        return "nil"
    if isinstance(node, list):
        return " ".join(sexpr(n) for n in node)
    if name == "StatementsNode":
        return "(block " + " ".join(sexpr(n) for n in node.statement_nodes) + ")"
    if name in ("NumberNode", "StringNode", "CharNode"):
        return repr(node.token.value)
    if name == "BooleanNode":
        return str(node.token.value)
    if name == "NoneNode":
        return "none"
    if name == "VariableAccessNode":
        return node.name.value
    if name == "BinaryOpNode":
        return f"({_op(node.op_token)} {sexpr(node.left_node)} {sexpr(node.right_node)})"
    if name == "UnaryOpNode":
        return f"({_op(node.op_token)}u {sexpr(node.node)})"
    if name == "ListNode":
        return "(list " + " ".join(sexpr(n) for n in node.list_of_expressions) + ")"
    if name == "TupleNode":
        return "(tuple " + " ".join(sexpr(n) for n in node.tuple_of_expressions) + ")"
    if name == "CallNode":
        parts = []
        for arg, arg_name in zip(node.arg_nodes, node.arg_names):
            text = sexpr(arg)
            parts.append(f"{arg_name.value}={text}" if arg_name is not None else text)
        return f"(call {sexpr(node.node_to_call)}" + "".join(" " + p for p in parts) + ")"
    if name == "VariableAssignNode":
        kw = "const" if node.is_const else "var"
        typ = f":{node.data_type.value}" if node.data_type is not None else ""
        return f"({kw} {node.name.value}{typ} {sexpr(node.value)})"
    if name == "VariableReassignNode":
        return f"(set {node.name.value} {sexpr(node.value)})"
    if name == "SliceNode":
        return f"(slice {sexpr(node.node)} {sexpr(node.start_node)} {sexpr(node.end_node)})"
    if name == "IfNode":
        cases = " ".join(f"({sexpr(c)} {sexpr(b)})" for c, b in node.cases)
        tail = f" (else {sexpr(node.else_case)})" if node.else_case else ""
        return f"(if {cases}{tail})"
    if name == "IndexAccessNode":
        return f"(index {sexpr(node.node)} {sexpr(node.index_node)})"
    if name == "PropertyAccessNode":
        return f"(prop {sexpr(node.node)} {node.property_name_token.value})"
    if name == "ContainerAccessNode":
        return "(:: " + " ".join(t.value for t in node.path_toks) + ")"
    if name == "CastNode":
        return f"(cast {sexpr(node.value_node)} {node.type_tok.value})"
    return f"<{name}>"


def first_statement(source: str):
    """Parses source and returns the AST of its first statement."""
    result = parse(source)
    assert result.error is None, f"parse failed: {result.error.error_code}"
    return result.ast_root.statement_nodes[0]


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


@dataclass
class CliResult:
    args: list
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool = False

    @property
    def stderr_plain(self) -> str:
        return strip_ansi(self.stderr)


def run_cli(
    args,
    stdin: str = "",
    cwd: Optional[os.PathLike] = None,
    timeout: float = DEFAULT_CLI_TIMEOUT,
) -> CliResult:
    """Runs `python bsharp.py <args>` as a user would; never raises on timeout."""
    cmd = [sys.executable, str(BSHARP_PY), *[str(a) for a in args]]
    try:
        proc = subprocess.run(
            cmd,
            input=stdin,
            capture_output=True,
            text=True,
            cwd=str(cwd) if cwd else None,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        return CliResult(
            cmd,
            -1,
            exc.stdout or "",
            exc.stderr or "",
            timed_out=True,
        )
    return CliResult(cmd, proc.returncode, proc.stdout, proc.stderr)


def strip_ansi(text: str) -> str:
    import re

    return re.sub(r"\x1b\[[0-9;]*m", "", text)


# ---------------------------------------------------------------------------
# Fixture directives
# ---------------------------------------------------------------------------


@dataclass
class FixtureSpec:
    """Expectations embedded in a fixture as `// @key: value` comments.

    Supported keys:
      @value:   repr of the program's resulting value
      @stdout:  one line of expected stdout (repeatable, in order)
      @error:   expected B# error code
      @line:    expected 1-based error line
      @feature: feature id(s) the fixture exercises (comma separated)
      @defect:  known-defect id; the fixture documents a known bug
    """

    path: Path
    source: str
    value: Optional[str] = None
    stdout_lines: list = field(default_factory=list)
    error: Optional[str] = None
    line: Optional[int] = None
    features: list = field(default_factory=list)
    defect: Optional[str] = None

    @property
    def expects_stdout(self) -> bool:
        return bool(self.stdout_lines)


def parse_fixture(path: Path) -> FixtureSpec:
    source = path.read_text(encoding="utf-8")
    spec = FixtureSpec(path=path, source=source)
    for raw in source.splitlines():
        line = raw.strip()
        if not line.startswith("// @"):
            continue
        key, _, value = line[4:].partition(":")
        key, value = key.strip(), value.strip()
        if key == "value":
            spec.value = value
        elif key == "stdout":
            spec.stdout_lines.append(value)
        elif key == "error":
            spec.error = value
        elif key == "line":
            spec.line = int(value)
        elif key == "feature":
            spec.features.extend(v.strip() for v in value.split(",") if v.strip())
        elif key == "defect":
            spec.defect = value
        else:
            raise ValueError(f"{path}: unknown fixture directive '@{key}'")
    return spec


def fixture_files(sub: str):
    return sorted((FIXTURES / sub).glob("*.bsharp"))
