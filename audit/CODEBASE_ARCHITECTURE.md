# B# Language — Codebase Architecture

## Overview

B# (B-Sharp) is an interpreted programming language implemented in Python. The implementation consists of a complete frontend (lexer → parser → AST) and a tree-walking interpreter with a sophisticated runtime value system.

**Entry Point:** `bsharp.py` — CLI with three modes:
- `python3 bsharp.py` — REPL
- `python3 bsharp.py file.bsharp` — execute file
- `python3 bsharp.py file.bsharp --measure` — execute with timing

## Execution Pipeline

```
Source Code (.bsharp)
    │
    ▼
Lexer (B_Sharp/lexer.py) ──► Tokens
    │                           │
    │                           ▼
    │                    Preprocess Pragmas (CodeExecution/caller_macros.py)
    │                           │
    │                           ▼
    │                    Parser (B_Sharp/ASTNodes/parser.py) ──► AST
    │                                                     │
    ▼                                                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Interpreter (B_Sharp/ASTNodes/interpreter.py)│
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ Runtime Values (B_Sharp/ASTNodes/instances.py)             │ │
│  │   • NumericValue subclasses (Long, Double, Short, etc.)    │ │
│  │   • String, Char, Boolean, Empty, NaN, Inf                 │ │
│  │   • List, Array, Tuple                                     │ │
│  │   • Function, BuiltinFunction, StructDefinition            │ │
│  │   • ContainerScope, ErrorInstance                          │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
Result (Value / Error / stdout)
```

## Component Details

### 1. Lexer (`B_Sharp/lexer.py`)

**Class:** `Lexer`  
**Main Method:** `tokenize()` → `(tokens: List[Token], error: Error | None)`

**Token Types** (from `tokens.py`):
- Literals: `INT`, `FLOAT`, `STRING`, `CHAR`
- Keywords: `KEYWORD` (var, const, fn, if, while, for, etc.)
- Identifiers: `IDENTIFIER`, `PREDEFINED` (__GNU_LINUX, etc.)
- Operators: `PLUS`, `MINUS`, `MUL`, `DIV`, `IDIV` (%), `MODULO` (~), `POWER` (^), `INC` (++), `DEC` (--)
- Comparisons: `EE` (==), `NOT_E` (!=), `LT`, `GT`, `LTE`, `GTE`
- Delimiters: `LPAREN`, `RPAREN`, `LBRACKET`, `RBRACKET`, `LCURLY`, `RCURLY`, `COMMA`, `COLON`, `DCOLON` (::), `DOT`, `DOTDOT` (..), `ELLIPSIS` (...) — **defined but never emitted**, `SEMICOLON`, `NEWLINE`, `EOF`
- Macros: `MACRO` (!pragma), `PREPROC` ([#ifver], [#endif])

**Verified Issues (corrected from `.agents/MISMATCHES.md`):**
- **M-LEX-1 (as documented) is wrong.** `...` lexes as **`DOTDOT` + `DOT`**, never `ELLIPSIS`. The guard is `if self.peek(2) == ".."` (`lexer.py:402`), but `peek()` returns a single character, so it can never equal `".."` and the branch is dead. There is no `ELLIPSIS`+`DOTDOT` double emission. See LEAK-2.
- **M-LEX-2 (as documented) is wrong.** `panic`/`allow`/`remember` do **not** "always fail": the macro name before a directive is not validated, so `!panic enforce` and `!allow precision 2` succeed. Only an unknown *directive* fails (`SYN080`).
- **M-LEX-3:** Token names contradict characters: `%` = `IDIV` (integer division), `~` = `MODULO`. Verified.

### 2. Pragma Preprocessing (`B_Sharp/CodeExecution/caller_macros.py`)

**Function:** `preprocess_pragmas(tokens, file_name)` → `(clean_tokens, FileConfig, error)`

**Pragmas:**
- `!pragma enforce` — requires type annotations on variables, parameters, return types, for-loop counters
- `!pragma precision N` — N ∈ [0, 12] or `default`; controls decimal rounding on stored/displayed values

**FileConfig:** Per-file settings (enforce_types, precision). Isolated per file; REPL accumulates.

### 3. Parser (`B_Sharp/ASTNodes/parser.py`)

**Class:** `Parser`  
**Main Method:** `parser()` → `ParserResults` (node, error)

**Grammar Highlights:**
- Precedence: `or` < `and` < `is` < comparisons < `+/-` < `*/%~` < unary < `^` < atom
- Statements separated by newline or semicolon; `}` ends block without separator
- `if` as expression: `if cond then expr` or `if cond { block }`
- Functions: `fn name(params) -> ReturnType { body }` (return type optional unless `!pragma enforce`)
- Containers: `container Name { ... }` — only at top level or nested in container
- Structs: `struct Name { var field : Type }`
- Imports: `using "path"` or `using "path:sym1,sym2"`
- Try-catch: `try { ... } catch (ErrorType var) { ... }` (at least one catch required)

**Verified Issues (corrected from `.agents/MISMATCHES.md`):**
- **M-PP-1 (LEAK-1):** `[#ifdef]` crashes the parser — `_pass()` (`parser.py:1205`) prints `"Hi"` and returns `None`, causing `AttributeError` in `StatementsNode.__init__` (`pos_start` or `pos_end` depending on position).
- **M-PP-2 (as documented) is wrong:** an optional `]` after `[#ifver` is **not** accepted — `[#ifver __GNU_LINUX]` → `SYN007`. Only `[#ifver] word` parses.
- **M-SYN-1 (as documented) is wrong:** container placement is enforced at **parse time** with `SYN088` inside `fn`/`if`/`while`/`for`, not at runtime via `_block_depth`.
- **M-SYN-2:** `self` validity is runtime-only (RUN149/RUN150). Verified.
- **M-SYN-3:** `!pragma enforce` changes accepted syntax (SYN075/076/077).
- **M-SYN-4:** Trailing comma asymmetry — allowed in lists/tuples/returns, rejected in calls/params (`SYN063`).
- **M-SYN-5:** `using "path:sym1,sym2"` — symbols parsed from string content, not grammar.
- **M-SYN-6:** `cast` is contextual — only a keyword when followed by `(`.
- **M-SYN-7:** Statement separation edge rules (tuple returns single-line only, etc.).

**Error Recovery:** Uses `ParserResults` with forward-counting for error recovery; only first error reported unless later error advances further.

### 4. AST Nodes (`B_Sharp/ASTNodes/nodes.py`)

Key node types:
- Literals: `NumberNode`, `StringNode`, `CharNode`, `BooleanNode`, `NoneNode`, `NaNNode`, `InfinityNode`
- Variables: `VariableAssignNode`, `MultiVariableAssignNode`, `VariableReassignNode`, `VariableAccessNode`
- Expressions: `BinaryOpNode`, `UnaryOpNode`, `CallNode`, `CastNode`, `IndexAccessNode`, `SliceNode`, `PropertyAccessNode`, `MethodCallNode`
- Control: `IfNode`, `WhileNode`, `DoNode`, `ForNode`, `ReturnNode`, `BreakNode`, `ContinueNode`, `PassNode`
- Functions: `FunctionDefNode`
- Structs/Containers: `StructDefNode`, `ContainerDefNode`, `ContainerAccessNode`, `ContainerAssignNode`, `SelfNode`, `SelfAccessNode`, `SelfAssignNode`
- Error handling: `TryCatchNode`, `CatchNode`
- Imports: `ImportNode`
- Collections: `ListNode`, `TupleNode`, `IndexAssignNode`, `PropertyAssignNode`

### 5. Runtime Values (`B_Sharp/ASTNodes/instances.py`)

**Type System** (mirrors LLVM semantics):
- Integers: `Short` (i8), `Single` (i16), `Integer` (i32), `Long` (i64) — two's complement wrap
- Floats: `Float` (f32, rounded per op), `Double` (f64) — IEEE-754
- `Boolean`, `Char` (i32), `String`, `Empty` (none), `NaN`, `Inf` (±∞)
- Collections: `List` (heterogeneous), `Array` (typed, multi-dim via depth), `Tuple` (immutable, deep copy on creation)
- Functions: `Function` (user), `BuiltinFunction` (native), `StructDefinition`
- Containers: `ContainerScope` (singleton, hierarchical)

**Operations:** Each value type implements `addition`, `subtraction`, `multiplication`, `division`, `integer_division`, `modulo_division`, `power`, `is_equal`, `not_equal`, `less_than`, `greater_than`, `less_than_equal`, `greater_than_equal`, `and_`, `or_`, `not_`, `true_`.

**Precision Pragmas:** Values commit to precision when stored, returned, compared, or displayed (`commit_value` in `caller_macros.py`). Intermediate arithmetic stays at full precision.

**Key Behaviors:**
- Array: strict element type validation, dynamic growth up to 1,000,000, auto-vivification on index assignment
- List: heterogeneous, copy-on-assign (Fix 3), element-wise operations
- Tuple: deep copy of nested List/Array on creation
- String: concatenation with anything, multiplication by non-negative int
- Struct: fixed fields, const fields immutable (MOD002), field type narrowing on store

### 6. Interpreter (`B_Sharp/ASTNodes/interpreter.py`)

**Class:** `Interpreter`  
**Main Method:** `visit(node, context)` → `RunTimeResult`

**Context System:** Hierarchical scopes (`Context` in `instances.py`):
- `variables` — SymbolTable for var/const/fn
- `container_scope` — current ContainerScope (for `self`)
- `in_function`, `in_loop` — flags for break/continue/return validation
- `container_registry` — program-global singleton containers

**Execution Model:**
- Tree-walking visitor pattern (`visit_NodeType` methods)
- `RunTimeResult` carries value, error, func_return_value, should_break, should_continue
- Function calls: new `Context` with parent linkage; `_self_stack` tracks container `self`
- Containers: initialize once, register in global registry, nested containers share parent registry
- Imports: isolated module context; exports copied into importer (quantized to importer's precision)

**Error Handling:** All errors wrapped in B# error classes (`RunTimeError`, `AssignmentError`, `ModificationError`, `ComparisonError`, `CircularImportError`, `BSharpMathError`). Python exceptions in builtins caught and wrapped as `RUN130`.

### 7. Built-ins (`B_Sharp/builtins.py`)

| Function | Description |
|----------|-------------|
| `__write(args...)` | Print without newline |
| `__writeln(args...)` | Print with newline |
| `__format(template, ...)` | Python-style `{0}` formatting |
| `__read()` | Read line from stdin |
| `__readln(prompt?)` | Read line with optional prompt |
| `__to_String(x)` | Stringify with file's precision |
| `__to_Long(x)` | Convert to Long (int/float/bool) |
| `__to_Double(x)` | Convert to Double |
| `__is_X(x)` | Type predicates (Numeric, Long, Char, Bool, Empty, String) |
| `__time__()` | Unix timestamp as Double |

### 8. Type System (`B_Sharp/typesys.py`)

Single source of truth for both interpreter and (planned) LLVM backend:
- `BSharpType` descriptors (name, kind, bits, LLVM type, rank, ABI tag)
- `promote()` — binary operation result type
- `convert_numeric()` — LLVM-equivalent casting
- `context_literal()` — annotation narrowing rules (kind-strict)
- `wrap_signed()`, `to_f32()` — wrapping/rounding semantics

### 9. Errors (`B_Sharp/Errors/`)

- `errors.py` — Error classes (`Error`, `RunTimeError`, `AssignmentError`, etc.) with `as_string()` formatting
- `error_catalog.py` — `ERROR_CATALOG` mapping codes to messages/hints
- `format.py` — Source-line formatting for error display

**Error Code Categories:** LEX, SYN, RUN, ASN, MOD, CMP, IMP, MTH, SHD, WRN

### 10. Standard Library (`StdLib/`)

- `StdIO/` — I/O primitives
- `StdMath/` — Real and complex math
- `StdNet/` — networking (placeholder)
- `StdAlgorithm/`, `StdComplex/`, `StdFS/`, `StdGUI/`, `StdHTTP/`, `StdProcess/`, `StdRandom/`, `StdRegex/`, `StdString/`, `StdSystem/`, `StdThread/`, `StdTUI/` — planned (empty)

### 11. Alternative Backend (Planned)

`B_Sharp/Grammar/` — Grammar definition for a native compiler backend (LLVM). Not currently functional.

## Test Organization

```
Tests/
├── test_*.py              # Unit/integration tests (971 tests passing)
├── test_*.bsharp          # B# source fixtures
├── data_types/            # Type system tests (corpus-driven)
├── conformance/           # Conformance programs with golden outputs
├── programs/              # 13 conformance programs with expected outputs
├── golden/                # Golden test infrastructure
├── ast/                   # AST snippet tests
├── D-Backend/             # D-language backend tests (planned)
├── conformance_runner.py  # Runs conformance suite
├── golden_runner.py       # Runs corpus golden tests
└── report.md              # Test report

Tests/audit/               # Added by this audit (156 tests, 3 xfailed)
├── _harness.py            # In-process parse+visit helper
├── _leak_worker.py        # Out-of-process single-program worker
├── _batch.py              # Timeout-bounded batch runner
├── test_invalid_programs.py
├── test_valid_programs.py
├── test_python_exception_leakage.py
├── test_semantics_characterization.py
├── test_stress_and_fuzz.py
├── test_large_programs.py
└── fixtures/
    ├── 0[1-6]_*.bsharp            # Six large programs (>=300 meaningful lines)
    ├── expected/*.stdout          # Golden snapshots (+ empty .stderr)
    ├── invalid/*.bsharp + manifest.json  # 22 parse-error fixtures
    └── defects/*.bsharp           # Confirmed-defect reproductions
```

**Test Commands:**
- `python -m pytest Tests/ --ignore=Tests/fuzz` — full suite (971 project + 156 audit = 1127)
- `python -m pytest Tests/ --ignore=Tests/fuzz --ignore=Tests/audit -q` — project suite only (971)
- `python -m pytest Tests/audit/ -q` — audit suite only (156 passed, 3 xfailed)
- `python Tests/golden_runner.py --check` — corpus golden parity
- `python Tests/conformance_runner.py --check` — conformance parity

## Key Design Decisions

1. **If-block declarations leak** (owner-confirmed) — `var` in `if` visible outside
2. **Loop/function declarations don't leak** — new scope for each iteration/call
3. **Function values are first-class** — can be passed, stored, called indirectly
4. **Precision on commit, not compute** — chains complete at full precision
5. **Copy-on-assign for List/Array** — Fix 3 prevents aliasing bugs
6. **Container singleton semantics** — initialize once, persist globally
7. **Module isolation** — imports get own scope, exports copied not shared