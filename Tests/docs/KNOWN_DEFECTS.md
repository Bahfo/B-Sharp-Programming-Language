<!-- Snapshot generated 2026-12-19 by `python Tests/run.py coverage --slow` / `python Tests/run.py bench`. Regenerate; do not edit by hand. Live copies: Tests/reports/. -->

# Known implementation defects

## D001 — [#ifdef] crashes the parser with a host AttributeError

- Location: `B_Sharp/ASTNodes/parser.py:Parser._pass (stub printing 'Hi')`
- Classification: crash
- Expected: a B# syntax diagnostic (or a working directive)
- Actual: AttributeError: 'NoneType' object has no attribute 'pos_start'
- Features: PAR.ifdef

## D006 — Typed arrays never narrow numeric literals

- Location: `instances.Array element validation (declaration, index store, push, arguments)`
- Classification: unresolved (inconsistent with scalar annotation narrowing; needs owner decision)
- Expected: the scalar rule: `var a : Short[] = [1, 2]` narrows like `var x : Short = 1`
- Actual: RUN118 'Expected Short[] element, got Long' (also Single/Integer/Float/Double arrays)
- Features: TYP.arrays
