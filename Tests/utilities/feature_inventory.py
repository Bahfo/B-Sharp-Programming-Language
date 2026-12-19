"""
Inventory of B# features, discovered from the implementation (not the docs).

Each entry:
  id          stable identifier used by `@pytest.mark.feature("<id>")`
  area        subsystem
  title       what the feature is
  where       implementation location(s)
  status      implemented | partial | not_implemented | env_limited
  defects     known-defect ids (see KNOWN_DEFECTS) affecting the feature

The coverage report (Tests/reports/feature_coverage.*) combines this table
with the outcome of every tagged test. Status meanings in the report:

  fully tested      implemented, has tests, all of them passed
  partially tested  tests exist but some failed or the feature is `partial`
  untested          implemented but no test is tagged with it
  known defective   at least one strict-xfail defect test documents a bug
  not implemented   status not_implemented (tests only pin the rejection)
  not applicable    env_limited and the environment cannot run it
"""

FEATURES = [
    # ------------------------------------------------------------- lexer
    ("LEX.int", "lexer", "Integer literals (default Long)", "lexer.py:numberize"),
    ("LEX.float", "lexer", "Float literals incl. scientific notation", "lexer.py:numberize"),
    ("LEX.suffix", "lexer", "Numeric type suffixes b s i L f d", "lexer.py:numberize, typesys.SUFFIX_TO_TYPE"),
    ("LEX.string", "lexer", "Double-quoted strings and escapes", "lexer.py:stringnize"),
    ("LEX.char", "lexer", "Single-quoted character literals", "lexer.py:charnize"),
    ("LEX.ident", "lexer", "Identifiers, keywords, type keywords", "lexer.py:identifiers, tokens.py"),
    ("LEX.operators", "lexer", "Operators and punctuation", "lexer.py:tokenize"),
    ("LEX.comments", "lexer", "Line and block comments", "lexer.py:commentize"),
    ("LEX.layout", "lexer", "Whitespace, newlines, semicolons, CR", "lexer.py:tokenize"),
    ("LEX.positions", "lexer", "Token source positions", "position.py, lexer.py:Token"),
    ("LEX.errors", "lexer", "Lexical errors (illegal char, unterminated)", "lexer.py, error_catalog LEX/SYN"),
    ("LEX.macros", "lexer", "Caller macro and preprocessor tokens", "lexer.py:check_pragma/check_predefined_macros"),
    ("LEX.ellipsis", "lexer", "'...' ellipsis token", "lexer.py:tokenize ('.' branch)"),
    # ------------------------------------------------------------ parser
    ("PAR.precedence", "parser", "Operator precedence and associativity", "parser.py:expression..power"),
    ("PAR.unary", "parser", "Unary +, -, not", "parser.py:_unary"),
    ("PAR.literals", "parser", "Literal atoms, lists, tuples, grouping", "parser.py:_atom, make_list"),
    ("PAR.decl", "parser", "var/const declarations, multi-declare, chains", "parser.py:var_decl"),
    ("PAR.types", "parser", "Type annotations incl. arrays and tuple specs", "parser.py:_parse_type_after_base"),
    ("PAR.fn", "parser", "Function definitions (fn/function, defaults, return type)", "parser.py:fn_def"),
    ("PAR.variadic", "parser", "Variadic parameters (name... / name... : T), name-only params, call spread xs...", "parser.py:_parse_param, fn_def, _call_argument"),
    ("PAR.call", "parser", "Calls, named arguments", "parser.py:call, finish_call"),
    ("PAR.postfix", "parser", "Index, slice, property, method suffixes", "parser.py:call, parse_index_or_slice"),
    ("PAR.control", "parser", "if/elif/else, while, do-while, for, jumps", "parser.py"),
    ("PAR.try", "parser", "try/catch syntax", "parser.py:try_statement"),
    ("PAR.using", "parser", "using statement and path resolution", "parser.py:import_module"),
    ("PAR.struct", "parser", "struct definitions", "parser.py:struct_def"),
    ("PAR.container", "parser", "container definitions and placement rule", "parser.py:container_def"),
    ("PAR.cast", "parser", "Contextual cast(value, Type)", "parser.py:_cast_expression"),
    ("PAR.separators", "parser", "Statement separators and edge rules", "parser.py:statements"),
    ("PAR.errors", "parser", "Syntax errors, EOF, malformed input", "parser.py"),
    ("PAR.depth", "parser", "Nesting depth limit (SYN033)", "parser.py:MAX_PARSE_DEPTH"),
    ("PAR.ifver", "parser", "[#ifver] OS-conditional blocks", "parser.py:_check_version"),
    ("PAR.ifdef", "parser", "[#ifdef]/[#ifndef]/[#else]/[#define] and -D NAME", "parser.py:_conditional_block, _define; bsharp.py -D"),
    # -------------------------------------------------------- type system
    ("TYP.table", "types", "Type table: i8 i16 i32 i64 float double i1 ptr", "typesys.TYPES"),
    ("TYP.promotion", "types", "Numeric promotion rules", "typesys.promote"),
    ("TYP.ranges", "types", "Integer ranges, wrap/fit helpers", "typesys.wrap_signed/fits_signed"),
    ("TYP.f32", "types", "binary32 rounding and display", "typesys.to_f32/f32_repr"),
    ("TYP.annotations", "types", "Strict annotations and literal narrowing", "instances.EnvironmentVariable, typesys.context_literal"),
    ("TYP.arrays", "types", "Typed arrays (T[], T[][])", "instances.Array"),
    ("TYP.tuples", "types", "Tuple type specs", "instances.TupleTypeSpec"),
    ("TYP.special", "types", "Empty, NaN, Inf, Bool, Char, String, Function", "instances.py"),
    ("TYP.cast", "types", "Explicit conversions (cast)", "instances.convert_scalar, typesys.convert_numeric"),
    # ---------------------------------------------- semantics and scoping
    ("SEM.scope", "semantic", "Scope rules (if leaks; loops/functions don't)", "interpreter.py"),
    ("SEM.names", "semantic", "Undefined names, redefinition, shadowing", "instances.EnvironmentVariable"),
    ("SEM.const", "semantic", "const restrictions", "instances.py"),
    ("SEM.functions", "semantic", "First-class functions, closures", "instances.Function"),
    ("SEM.enforce", "semantic", "!pragma enforce mandatory annotations", "parser.py, caller_macros.py"),
    # ------------------------------------------------------------ runtime
    ("RUN.int_arith", "runtime", "Checked integer arithmetic", "instances.NumericValue"),
    ("RUN.float_arith", "runtime", "Float arithmetic and overflow", "instances.NumericValue"),
    ("RUN.div", "runtime", "/ (true), % (int div), ~ (remainder), zero checks", "instances.NumericValue"),
    ("RUN.power", "runtime", "^ exponentiation", "instances.NumericValue.power"),
    ("RUN.compare", "runtime", "Comparison domains", "instances.Value._domain_mismatch"),
    ("RUN.truthiness", "runtime", "Truthiness and not", "instances.*.true_"),
    ("RUN.logic", "runtime", "and/or short-circuit (Bool operands)", "interpreter.visit_short_circuit"),
    ("RUN.strings", "runtime", "String/Char operations", "instances.String/Char"),
    ("RUN.lists", "runtime", "Lists: index, slice, methods, auto-grow", "instances.List, interpreter"),
    ("RUN.tuples", "runtime", "Tuples: index, slice, immutability", "instances.Tuple"),
    ("RUN.props", "runtime", ".length/.size/.type properties", "interpreter.visit_PropertyAccessNode"),
    ("RUN.increment", "runtime", "++ / -- (prefix and postfix)", "interpreter.visit_IncrementNode"),
    ("RUN.control", "runtime", "Executing if/while/do/for, break/continue", "interpreter.py"),
    ("RUN.functions", "runtime", "Calls, defaults, named args, returns, recursion", "instances.Function"),
    ("RUN.variadic", "runtime", "Variadic binding (List / T[]), name-only params, spread expansion", "instances.Function._bind_arguments, _build_variadic, interpreter._expand_spread"),
    ("RUN.structs", "runtime", "Struct definition, construction, fields", "instances.StructDefinition"),
    ("RUN.containers", "runtime", "Containers, ::, self", "interpreter.visit_ContainerDefNode"),
    ("RUN.try", "runtime", "try/catch, error classes, error properties", "interpreter.visit_TryCatchNode"),
    ("RUN.copy", "runtime", "Copy semantics of collections and structs", "interpreter.py, instances.py"),
    ("RUN.imports", "runtime", "Module loading, selective/circular/idempotent imports", "interpreter._load_module"),
    ("RUN.precision", "runtime", "!pragma precision", "caller_macros.py"),
    ("RUN.limits", "runtime", "Call-depth and nesting guards (RUN007, RUN151)", "interpreter.py"),
    ("RUN.warnings", "runtime", "Unreachable-code warning (WRN001)", "interpreter.visit_FunctionDefNode"),
    # ----------------------------------------------------------- builtins
    ("BI.write", "builtins", "__write / __writeln", "builtins.py"),
    ("BI.format", "builtins", "__format", "builtins.py"),
    ("BI.read", "builtins", "__read / __readln", "builtins.py"),
    ("BI.is", "builtins", "__is_<Type> predicates", "builtins.py"),
    ("BI.to", "builtins", "__to_Long / __to_Double / __to_String", "builtins.py"),
    ("BI.time", "builtins", "__time__", "builtins.py"),
    ("BI.protocol", "builtins", "Builtins as values (==, operators, Function)", "builtins.BuiltinFunction"),
    # ------------------------------------------------------- diagnostics
    ("ERR.catalog", "diagnostics", "Error catalog integrity", "Errors/error_catalog.py"),
    ("ERR.render", "diagnostics", "Diagnostic rendering", "Errors/errors.py, Errors/format.py"),
    # ------------------------------------------------------ standard lib
    ("STD.stdio", "stdlib", "StdIO/stdi.bsharp print", "StdLib/StdIO"),
    ("STD.math", "stdlib", "StdMath/math.bsharp constants", "StdLib/StdMath"),
    ("STD.f90", "stdlib", "StdFortran/f90.bsharp (declarations only)", "StdLib/StdFortran"),
    ("STD.empty_modules", "stdlib", "istream/ostream/stdo, CPP_Core, StdNet (empty)", "StdLib/"),
    # --------------------------------------------------------------- CLI
    ("CLI.run", "cli", "bsharp [run] <file>", "bsharp.py:main/run_file"),
    ("CLI.options", "cli", "-m/--measure, -h/--help, argument errors", "bsharp.py:main"),
    ("CLI.errors", "cli", "File errors, exit codes, stderr diagnostics", "bsharp.py:run_file"),
    ("CLI.repl", "cli", "Interactive REPL", "bsharp.py:run_repl"),
    ("CLI.build", "cli", "bsharp build (compilation command)", "not present"),
    # ------------------------------------------------- compiler / tooling
    ("COMP.backend", "compiler", "Compiler / code-generation backend (LLVM, D, C++)", "not present in tree"),
    ("SDK.templates", "sdk", "bsharp init project templates", "SDK/Utils/scan.d"),
    ("SDK.build", "sdk", "Building and running the D SDK shell", "SDK/ (dub)"),
    ("PLG.vscode", "tooling", "VSCode TextMate grammar and snippets", "Plugins/VSCode"),
]

STATUS = {
    "CLI.build": "not_implemented",
    "COMP.backend": "not_implemented",
    "STD.empty_modules": "not_implemented",
    "SDK.build": "env_limited",
}

KNOWN_DEFECTS = {
    "D006": {
        "title": "Typed arrays never narrow numeric literals",
        "where": "instances.Array element validation (declaration, index store, push, arguments)",
        "expected": "the scalar rule: `var a : Short[] = [1, 2]` narrows like `var x : Short = 1`",
        "actual": "RUN118 'Expected Short[] element, got Long' (also Single/Integer/Float/Double arrays)",
        "class": "unresolved (inconsistent with scalar annotation narrowing; needs owner decision)",
        "features": ["TYP.arrays"],
    },
}

FEATURE_IDS = {f[0] for f in FEATURES}


def features_as_dicts():
    defects_by_feature = {}
    for did, d in KNOWN_DEFECTS.items():
        for fid in d["features"]:
            defects_by_feature.setdefault(fid, []).append(did)
    return [
        {
            "id": fid,
            "area": area,
            "title": title,
            "where": where,
            "status": STATUS.get(fid, "implemented"),
            "defects": defects_by_feature.get(fid, []),
        }
        for fid, area, title, where in FEATURES
    ]
