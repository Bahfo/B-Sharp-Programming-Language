"""
Run history: every reported test run is recorded under reports/history/.

  runs.jsonl          one summary line per run (oldest first)
  <run_id>.json       full detail: every test outcome + failure texts

Kept dependency-free and import-light: the console reads it without
importing the B# implementation.
"""

from __future__ import annotations

import json
import subprocess
from datetime import datetime
from pathlib import Path

TESTS_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = TESTS_ROOT.parent
DEFAULT_REPORTS = TESTS_ROOT / "reports"
MAX_RUNS = 200
FAILING = ("failed", "error", "xpassed")


def history_dir(reports: Path = DEFAULT_REPORTS) -> Path:
    return Path(reports) / "history"


def git_info():
    """(short commit, dirty flag); (None, None) outside a git checkout."""
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO_ROOT,
                                capture_output=True, text=True, timeout=3).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"],
                               cwd=REPO_ROOT, capture_output=True, text=True,
                               timeout=3).stdout.strip() != ""
        return (commit or None), (dirty if commit else None)
    except (OSError, subprocess.SubprocessError):
        return None, None


def new_run_id(directory: Path) -> str:
    """Timestamp id, suffixed -2, -3 ... within one second. Suffixes only
    grow (computed from the index), so a pruned or deleted id is never
    handed out again."""
    base = datetime.now().strftime("%Y%m%d-%H%M%S")
    n = 0
    for r in load_runs(directory.parent):
        rid = r.get("id", "")
        if rid == base:
            n = max(n, 1)
        elif rid.startswith(base + "-") and rid[len(base) + 1:].isdigit():
            n = max(n, int(rid[len(base) + 1:]))
    run_id = base if n == 0 else f"{base}-{n + 1}"
    while (directory / f"{run_id}.json").exists():
        n = max(n, 1) + 1
        run_id = f"{base}-{n}"
    return run_id


def record(summary, results, failures, exitstatus, reports: Path = DEFAULT_REPORTS) -> str:
    """Stores one run. `results`: nodeid -> {outcome, duration};
    `failures`: nodeid -> {message, text}. Returns the run id."""
    directory = history_dir(reports)
    directory.mkdir(parents=True, exist_ok=True)
    run_id = new_run_id(directory)
    commit, dirty = git_info()
    failed = sorted(n for n, r in results.items() if r["outcome"] in FAILING)
    entry = {
        "id": run_id,
        "time": datetime.now().isoformat(timespec="seconds"),
        "selection": summary.get("selection", ""),
        "label": summary.get("label") or summary.get("selection", ""),
        "tests": summary["tests"],
        "duration_seconds": summary.get("duration_seconds"),
        "code_coverage": summary.get("code_coverage"),
        "features": summary.get("features", {}).get("by_class", {}),
        "exitstatus": int(exitstatus),
        "commit": commit,
        "dirty": dirty,
        "failed": failed[:200],
    }
    detail = dict(entry, results=results, failures=failures)
    (directory / f"{run_id}.json").write_text(json.dumps(detail))
    with open(directory / "runs.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    _prune(directory)
    return run_id


def load_runs(reports: Path = DEFAULT_REPORTS):
    """All recorded runs, oldest first (malformed lines are skipped)."""
    index = history_dir(reports) / "runs.jsonl"
    if not index.exists():
        return []
    runs = []
    for line in index.read_text(encoding="utf-8").splitlines():
        try:
            runs.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return runs


def load_detail(run_id: str, reports: Path = DEFAULT_REPORTS):
    path = history_dir(reports) / f"{run_id}.json"
    return json.loads(path.read_text()) if path.exists() else None


def latest(reports: Path = DEFAULT_REPORTS):
    runs = load_runs(reports)
    return runs[-1] if runs else None


def previous_of(run_id: str, reports: Path = DEFAULT_REPORTS):
    runs = load_runs(reports)
    ids = [r["id"] for r in runs]
    if run_id in ids and ids.index(run_id) > 0:
        return runs[ids.index(run_id) - 1]
    return None


def diff(old_detail, new_detail):
    """Changes between two runs' detail records."""
    old = {n: r["outcome"] for n, r in (old_detail or {}).get("results", {}).items()}
    new = {n: r["outcome"] for n, r in (new_detail or {}).get("results", {}).items()}
    both = old.keys() & new.keys()
    return {
        "newly_failing": sorted(n for n in both if new[n] in FAILING and old[n] not in FAILING),
        "fixed": sorted(n for n in both if old[n] in FAILING and new[n] not in FAILING),
        "still_failing": sorted(n for n in both if old[n] in FAILING and new[n] in FAILING),
        "added": sorted(new.keys() - old.keys()),
        "removed": sorted(old.keys() - new.keys()),
    }


def delete(run_id: str, reports: Path = DEFAULT_REPORTS) -> bool:
    directory = history_dir(reports)
    runs = load_runs(reports)
    kept = [r for r in runs if r["id"] != run_id]
    if len(kept) == len(runs):
        return False
    _write_index(directory, kept)
    (directory / f"{run_id}.json").unlink(missing_ok=True)
    return True


def clear(reports: Path = DEFAULT_REPORTS) -> int:
    directory = history_dir(reports)
    runs = load_runs(reports)
    for r in runs:
        (directory / f"{r['id']}.json").unlink(missing_ok=True)
    (directory / "runs.jsonl").unlink(missing_ok=True)
    return len(runs)


def _write_index(directory: Path, runs):
    text = "".join(json.dumps(r) + "\n" for r in runs)
    (directory / "runs.jsonl").write_text(text, encoding="utf-8")


def _prune(directory: Path):
    runs = load_runs(directory.parent)
    if len(runs) <= MAX_RUNS:
        return
    drop, keep = runs[:-MAX_RUNS], runs[-MAX_RUNS:]
    for r in drop:
        (directory / f"{r['id']}.json").unlink(missing_ok=True)
    _write_index(directory, keep)
