<!-- Snapshot generated 2026-12-17 by `python Tests/run.py coverage --slow` / `python Tests/run.py bench`. Regenerate; do not edit by hand. Live copies: Tests/reports/. -->

# Known implementation defects

## D001 — [#ifdef] crashes the parser with a host AttributeError

- Location: `B_Sharp/ASTNodes/parser.py:Parser._pass (stub printing 'Hi')`
- Classification: crash
- Expected: a B# syntax diagnostic (or a working directive)
- Actual: AttributeError: 'NoneType' object has no attribute 'pos_start'
- Features: PAR.ifdef

## D002 — Lists stored into struct fields / container members alias the source

- Location: `interpreter.visit_PropertyAssignNode, StructDefinition.instantiate, container member assign`
- Classification: semantic inconsistency (needs owner decision)
- Expected: a copy, like every other list store (var, reassign, index store, push, argument)
- Actual: the field shares the list: mutating the variable changes the field
- Features: RUN.copy

## D003 — '...' never produces ELLIPSIS; the lexer branch is unreachable

- Location: `B_Sharp/lexer.py: `if self.peek(2) == '..'` (peek returns one char)`
- Classification: dead code
- Expected: TOKEN_ELLIPSIS for '...'
- Actual: DOTDOT followed by DOT
- Features: LEX.ellipsis

## D004 — Unary '+' accepts non-numeric operands while unary '-' rejects them

- Location: `interpreter.visit_UnaryOpNode`
- Classification: unresolved (asymmetric operator validation)
- Expected: RUN003 for +"a", like -"a"
- Actual: +"a" evaluates to "a"
- Features: PAR.unary

## D005 — Element-wise list arithmetic silently keeps elements it cannot operate on

- Location: `instances.List multiplication/division/negation (element loop)`
- Classification: silent error suppression
- Expected: RUN099 like the same operation on the bare element ([true] * 2 vs true * 2)
- Actual: [true] * 2 -> [true], [none] / 2 -> [none], -[1, "a"] -> [-1, "a"]
- Features: RUN.lists

## D006 — Typed arrays never narrow numeric literals

- Location: `instances.Array element validation (declaration, index store, push, arguments)`
- Classification: unresolved (inconsistent with scalar annotation narrowing; needs owner decision)
- Expected: the scalar rule: `var a : Short[] = [1, 2]` narrows like `var x : Short = 1`
- Actual: RUN118 'Expected Short[] element, got Long' (also Single/Integer/Float/Double arrays)
- Features: TYP.arrays

## D007 — Unterminated `try {` is reported as an empty try block

- Location: `parser.py:_try_statement`
- Classification: misleading diagnostic
- Expected: SYN026 "Expected '}' at end of 'try' block"
- Actual: SYN025 "Empty 'try' block is not allowed"
- Features: PAR.try
