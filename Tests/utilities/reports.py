"""
Report generation: summary, feature coverage, traceability matrix and
known defects, as JSON (machine-readable) and Markdown (human-readable).
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from .feature_inventory import KNOWN_DEFECTS, features_as_dicts

# A feature is "fully tested" when it is implemented, every tagged test
# that ran passed, and at least this many tests exercise it.
FULL_COVERAGE_MIN_TESTS = 5

CLASS_ORDER = [
    "fully tested",
    "partially tested",
    "tested, failing",
    "known defective",
    "untested",
    "not implemented",
    "not applicable",
]


def classify(feature, counts):
    status = feature["status"]
    ran = counts["passed"] + counts["failed"] + counts["error"] + counts["xfailed"]
    if status == "not_implemented":
        return "not implemented"
    if status == "env_limited" and ran == 0:
        return "not applicable"
    if counts["failed"] or counts["error"] or counts["xpassed"]:
        return "tested, failing"
    if counts["xfailed"]:
        return "known defective"
    if counts["passed"] == 0:
        return "untested"
    if status == "partial" or counts["passed"] < FULL_COVERAGE_MIN_TESTS:
        return "partially tested"
    return "fully tested"


INTERNAL_OPTIONS = ("--bsharp-events", "--bsharp-only-ids", "--bsharp-label", "--junitxml")


def clean_selection(selection):
    """The run's command line without plumbing options or machine paths."""
    repo = str(Path(__file__).resolve().parents[2])
    out, skip = [], False
    for tok in (selection or "").split():
        if skip:
            skip = False
            continue
        if tok in INTERNAL_OPTIONS:
            skip = True
            continue
        if tok.startswith(tuple(o + "=" for o in INTERNAL_OPTIONS)):
            continue
        out.append(tok.replace(repo + "/", "").replace(repo, "."))
    return " ".join(out)


def write_reports(out_dir: Path, results, items, code_cov, duration, selection, label=None):
    features = features_as_dicts()
    selection = clean_selection(selection)
    per_feature = {
        f["id"]: {
            "tests": [],
            "counts": Counter(passed=0, failed=0, error=0, skipped=0, xfailed=0, xpassed=0),
        }
        for f in features
    }
    totals = Counter(passed=0, failed=0, error=0, skipped=0, xfailed=0, xpassed=0)
    for nodeid, res in results.items():
        totals[res["outcome"]] += 1
        for fid in items.get(nodeid, {}).get("features", []):
            entry = per_feature[fid]
            entry["tests"].append(nodeid)
            entry["counts"][res["outcome"]] += 1

    feature_rows = []
    for f in features:
        entry = per_feature[f["id"]]
        cls = classify(f, entry["counts"])
        feature_rows.append({**f, "classification": cls, "counts": dict(entry["counts"]),
                             "tests": sorted(entry["tests"])})

    by_class = Counter(r["classification"] for r in feature_rows)
    with_tests = sum(1 for r in feature_rows if r["tests"])
    summary = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "selection": selection or "(default)",
        "label": label or selection or "(default)",
        "duration_seconds": round(duration, 1),
        "tests": {"total": sum(totals.values()), **dict(totals)},
        "features": {
            "total": len(feature_rows),
            "with_tests": with_tests,
            "without_tests": len(feature_rows) - with_tests,
            "by_class": {k: by_class[k] for k in CLASS_ORDER if by_class[k]},
        },
        "known_defects": len(KNOWN_DEFECTS),
        "code_coverage": code_cov["percent"] if code_cov else None,
        "report_dir": str(out_dir),
    }

    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1))
    (out_dir / "feature_coverage.json").write_text(json.dumps(feature_rows, indent=1))
    detailed = {
        nodeid: dict(res, features=items.get(nodeid, {}).get("features", []),
                     defects=items.get(nodeid, {}).get("defects", []))
        for nodeid, res in results.items()
    }
    (out_dir / "test_results.json").write_text(json.dumps(detailed, indent=1, sort_keys=True))
    _write_markdown(out_dir, summary, feature_rows)
    return summary


def _write_markdown(out_dir, summary, rows):
    t, f = summary["tests"], summary["features"]
    lines = [
        "# B# test report",
        "",
        f"Generated {summary['generated']} for selection `{summary['selection']}` "
        f"({summary['duration_seconds']} s).",
        "",
        "## Tests",
        "",
        "| total | passed | failed | errors | skipped | xfailed (known defects) | xpassed |",
        "|---:|---:|---:|---:|---:|---:|---:|",
        f"| {t['total']} | {t['passed']} | {t['failed']} | {t['error']} | {t['skipped']} "
        f"| {t['xfailed']} | {t['xpassed']} |",
        "",
        "## Features",
        "",
        f"{f['total']} features inventoried; {f['with_tests']} have tests in this "
        f"selection, {f['without_tests']} do not.",
        "",
        "| classification | features |",
        "|---|---:|",
    ]
    for cls, n in f["by_class"].items():
        lines.append(f"| {cls} | {n} |")
    if summary["code_coverage"] is not None:
        lines += ["", f"Implementation line coverage: **{summary['code_coverage']}%** "
                  "(see code_coverage.md)."]
    lines += [
        "",
        f"\"fully tested\" = implemented, all tagged tests passed, at least "
        f"{FULL_COVERAGE_MIN_TESTS} tests. It is a statement about the tests in "
        "this repository, not a proof of correctness.",
        "",
        "## Feature coverage",
        "",
        "| id | title | status | classification | pass | fail | xfail | skip |",
        "|---|---|---|---|---:|---:|---:|---:|",
    ]
    for r in rows:
        c = r["counts"]
        lines.append(
            f"| {r['id']} | {r['title']} | {r['status']} | {r['classification']} "
            f"| {c['passed']} | {c['failed'] + c['error']} | {c['xfailed']} | {c['skipped']} |"
        )
    (out_dir / "report.md").write_text("\n".join(lines) + "\n")

    matrix = ["# Feature-to-test traceability matrix", ""]
    for r in rows:
        matrix.append(f"## {r['id']} — {r['title']}")
        matrix.append("")
        matrix.append(f"Implementation: `{r['where']}` · status: {r['status']} · "
                      f"classification: **{r['classification']}**")
        if r["defects"]:
            matrix.append(f"Known defects: {', '.join(r['defects'])}")
        matrix.append("")
        if r["tests"]:
            for nodeid in r["tests"]:
                matrix.append(f"- `{nodeid}`")
        else:
            matrix.append("- _no tests in this selection_")
        matrix.append("")
    (out_dir / "traceability.md").write_text("\n".join(matrix))

    defects = ["# Known implementation defects", ""]
    for did, d in KNOWN_DEFECTS.items():
        defects += [
            f"## {did} — {d['title']}",
            "",
            f"- Location: `{d['where']}`",
            f"- Classification: {d['class']}",
            f"- Expected: {d['expected']}",
            f"- Actual: {d['actual']}",
            f"- Features: {', '.join(d['features'])}",
            "",
        ]
    (out_dir / "known_defects.md").write_text("\n".join(defects))
