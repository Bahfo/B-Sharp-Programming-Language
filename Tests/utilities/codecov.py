"""
Line coverage of the B# implementation without third-party packages.

Uses `sys.monitoring` (Python 3.12+). Only files under B_Sharp/ and
bsharp.py are measured; code executed in CLI subprocesses is not (those
tests verify behavior, the in-process tests provide the coverage).
"""

from __future__ import annotations

import json
import sys
import types
from pathlib import Path

# Deliberately independent of harness.py: coverage must start before the
# implementation modules are imported, or their import-time lines are lost.
REPO_ROOT = Path(__file__).resolve().parents[2]

TOOL_ID = 3  # sys.monitoring.COVERAGE_ID


def _measured_files():
    files = sorted((REPO_ROOT / "B_Sharp").rglob("*.py"))
    files.append(REPO_ROOT / "bsharp.py")
    return [str(p.resolve()) for p in files]


def _executable_lines(path: str):
    source = Path(path).read_text(encoding="utf-8")
    try:
        code = compile(source, path, "exec")
    except SyntaxError:
        return set()
    lines, stack = set(), [code]
    while stack:
        co = stack.pop()
        for _, _, line in co.co_lines():
            if line is not None:
                lines.add(line)
        stack.extend(c for c in co.co_consts if isinstance(c, types.CodeType))
    # A module docstring/first line of a def is reported by co_lines too;
    # keep them: they execute on import.
    return lines


class LineCoverage:
    available = hasattr(sys, "monitoring")

    def __init__(self):
        self.files = set(_measured_files())
        self.hits = {f: set() for f in self.files}

    def _on_line(self, code, line):
        hits = self.hits.get(code.co_filename)
        if hits is not None:
            hits.add(line)
            return None
        return sys.monitoring.DISABLE

    def start(self):
        mon = sys.monitoring
        mon.use_tool_id(TOOL_ID, "bsharp-tests")
        mon.register_callback(TOOL_ID, mon.events.LINE, self._on_line)
        mon.set_events(TOOL_ID, mon.events.LINE)

    def stop(self):
        mon = sys.monitoring
        mon.set_events(TOOL_ID, 0)
        mon.register_callback(TOOL_ID, mon.events.LINE, None)
        mon.free_tool_id(TOOL_ID)

    def report(self):
        per_file, total_exec, total_hit = [], 0, 0
        for path in sorted(self.files):
            executable = _executable_lines(path)
            hit = self.hits[path] & executable
            total_exec += len(executable)
            total_hit += len(hit)
            per_file.append(
                {
                    "file": str(Path(path).relative_to(REPO_ROOT)),
                    "executable": len(executable),
                    "covered": len(hit),
                    "percent": round(100.0 * len(hit) / len(executable), 1)
                    if executable
                    else 100.0,
                    "missing": sorted(executable - hit),
                }
            )
        return {
            "tool": "sys.monitoring line events",
            "scope": "in-process execution only (CLI subprocesses not measured)",
            "executable_lines": total_exec,
            "covered_lines": total_hit,
            "percent": round(100.0 * total_hit / total_exec, 1) if total_exec else 0.0,
            "files": per_file,
        }

    def write(self, out_dir: Path):
        data = self.report()
        (out_dir / "code_coverage.json").write_text(json.dumps(data, indent=1))
        lines = [
            "# Code coverage (implementation lines)",
            "",
            f"Measured with {data['tool']}; {data['scope']}.",
            "",
            f"**Total: {data['covered_lines']}/{data['executable_lines']} lines "
            f"({data['percent']}%)**",
            "",
            "| File | Covered | Executable | % |",
            "|---|---:|---:|---:|",
        ]
        for f in data["files"]:
            lines.append(
                f"| {f['file']} | {f['covered']} | {f['executable']} | {f['percent']} |"
            )
        (out_dir / "code_coverage.md").write_text("\n".join(lines) + "\n")
        return data
