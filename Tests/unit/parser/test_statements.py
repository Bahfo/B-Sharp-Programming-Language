"""Parser: statements, declarations, blocks, separators and syntax errors."""

import pytest

from utilities.harness import first_statement, parse, sexpr

feature = pytest.mark.feature


def node_types(src):
    result = parse(src)
    assert result.error is None, f"{src!r}: {result.error.error_code} {result.error.details}"
    return [type(n).__name__ for n in result.ast_root.statement_nodes]


def error_code(src):
    result = parse(src)
    assert result.error is not None, f"{src!r} unexpectedly parsed"
    return result.error.error_code


# ------------------------------------------------------------ declarations


@feature("PAR.decl")
@pytest.mark.parametrize(
    "src, tree",
    [
        ("var x = 1", "(var x 1)"),
        ("const k = 2", "(const k 2)"),
        ("var x : Integer = 1", "(var x:Integer 1)"),
        ("var x", "(var x nil)"),
        ("var x : Integer", "(var x:Integer nil)"),
        ("x = 3", "(set x 3)"),
        ("var x = var y = 3", "(var x (var y 3))"),
    ],
)
def test_declaration_trees(src, tree):
    assert sexpr(first_statement(src)) == tree


@feature("PAR.decl")
def test_multi_declaration_node():
    assert node_types("var a, b = 1") == ["MultiVariableAssignNode"]


@feature("PAR.decl", "PAR.errors")
@pytest.mark.parametrize(
    "src, code",
    [
        ("var", "SYN015"),
        ("var 1 = 2", "SYN015"),
        ("var none = 1", "SYN015"),
        ("var true = 1", "SYN015"),
        ("var Integer = 1", "SYN015"),
        ("var self = 1", "SYN015"),
        ("const x", "SYN020"),
        ("var x : = 1", None),
        ("var a, b : Integer = 1, 2", "SYN019"),
        ("var x += 1", None),
    ],
)
def test_declaration_errors(src, code):
    got = error_code(src)
    if code is not None:
        assert got == code


@feature("PAR.types")
@pytest.mark.parametrize(
    "annotation",
    ["Integer", "Float", "Bool", "Char", "String",
     "Empty", "List", "Tuple", "Function", "NaN", "Inf", "Integer[]", "Integer[][]",
     "String[]", "Tuple()", "Tuple(Integer)", "Tuple(2 : Integer)", "Tuple(Integer, String)",
     "Tuple(2 : Integer, 3 : String)", "Tuple(3 : Tuple(2 : Integer))", "Tuple(Integer[])"],
)
def test_valid_type_annotations(annotation):
    result = parse(f"var x : {annotation}")
    assert result.error is None, result.error and result.error.details


@feature("PAR.types", "PAR.errors")
@pytest.mark.parametrize(
    "annotation, code",
    [("Foo", "SYN018"), ("Tuple(", "SYN081"), ("Tuple(Integer", "SYN081"),
     ("Tuple(Foo)", "SYN081"), ("Tuple(-1 : Integer)", "SYN081")],
)
def test_invalid_type_annotations(annotation, code):
    assert error_code(f"var x : {annotation} = 1") == code


# ------------------------------------------------------------ functions


@feature("PAR.fn")
@pytest.mark.parametrize(
    "src",
    [
        "fn f() { }",
        "function f() { }",
        "fn f(a) { return a }",
        "fn f(a : Integer, b : String) -> Integer { return a }",
        "fn f(a = 1, b : Integer = 2) { return a }",
        "fn f() -> Tuple(2 : Integer) { return 1, 2 }",
        "fn f() -> Integer[] { return [1] }",
        "fn f() { return }",
        "fn f() { fn g() { return 1 }\nreturn g }",
    ],
)
def test_function_definitions_parse(src):
    assert node_types(src) == ["FunctionDefNode"]


@feature("PAR.fn", "PAR.errors")
@pytest.mark.parametrize(
    "src, code",
    [
        ("fn (x) { }", "SYN058"),
        ("fn f(a, a) { }", "SYN062"),
        ("fn f(x,) { }", "SYN063"),
        ("fn f() -> Foo { }", "SYN064"),
        ("fn foo(foo : Integer) { }", "SHD001"),
    ],
)
def test_function_definition_errors(src, code):
    assert error_code(src) == code


@feature("PAR.fn", "PAR.errors")
@pytest.mark.parametrize("src", ["fn f(", "fn f() {", "fn f() -> { }", "fn f() return 1"])
def test_incomplete_function_definitions(src):
    error_code(src)  # any diagnostic, never a crash or a silent parse


# ------------------------------------------------------------ control flow


@feature("PAR.control")
@pytest.mark.parametrize(
    "src, kind",
    [
        ("if x { 1 }", "IfNode"),
        ("if x then 1", "IfNode"),
        ("if x { 1 } elif y { 2 } else { 3 }", "IfNode"),
        ("if x then 1 else 2", "IfNode"),
        ("if (x) { 1 }", "IfNode"),
        ("while x { 1 }", "WhileNode"),
        ("while x then x = 1", "WhileNode"),
        ("do { 1 } while (x)", "DoNode"),
        ("for (var i = 0; i < 3; i++) { }", "ForNode"),
        ("for (var i = 0; i < 3; i++) then x = 1", "ForNode"),
        ("for (i = 0; i < 3; i = i + 1) { }", "ForNode"),
        ("break", "BreakNode"),
        ("continue", "ContinueNode"),
        ("pass", "PassNode"),
        ("return 1", "ReturnNode"),
        ("return 1, 2", "ReturnNode"),
        ("return", "ReturnNode"),
        ("++i", "IncrementNode"),
        ("--i", "IncrementNode"),
        ("i++", "IncrementNode"),
    ],
)
def test_control_statement_nodes(src, kind):
    assert node_types(src) == [kind]


@feature("PAR.control", "PAR.errors")
@pytest.mark.parametrize(
    "src, code",
    [
        ("if 1", "SYN011"),
        ("if", "SYN007"),
        ("if 1 then", "SYN007"),
        ("do { } while true", "SYN044"),
        ("for (;;) { }", "SYN007"),
        ("++5", "SYN037"),
    ],
)
def test_control_errors(src, code):
    assert error_code(src) == code


@feature("PAR.control", "PAR.errors")
@pytest.mark.parametrize(
    "src",
    ["while", "while x", "do { }", "for (var i = 0) { }", "for (var i = 0; i < 1; i++)",
     "if x { 1 } else", "if x { 1"],
)
def test_incomplete_control_flow_is_rejected(src):
    error_code(src)


# ------------------------------------------------------------ try / using


@feature("PAR.try")
@pytest.mark.parametrize(
    "src",
    [
        "try { 1 } catch (Error e) { 2 }",
        "try { 1 } catch (RunTimeError) { 2 }",
        "try { 1 } catch (AssignmentError e) { 2 } catch (Error e) { 3 }",
    ],
)
def test_try_catch_parses(src):
    assert node_types(src) == ["TryCatchNode"]


@feature("PAR.try", "PAR.errors")
@pytest.mark.parametrize(
    "src, code",
    [
        ("try { 1 }", "SYN032"),
        ("try { } catch (Error e) { 1 }", "SYN025"),
        ("try { 1 } catch (Nope e) { 2 }", "SYN029"),
    ],
)
def test_try_catch_errors(src, code):
    assert error_code(src) == code


@feature("PAR.using", "PAR.errors")
@pytest.mark.parametrize("src, code", [("using", "SYN009"), ("using 123", "SYN009")])
def test_using_requires_a_string(src, code):
    assert error_code(src) == code


@feature("PAR.using")
def test_using_missing_module_is_reported_at_parse_time():
    assert error_code('using "no/such/module_xyz"') == "RUN026"


# ------------------------------------------------------------ struct / container


@feature("PAR.struct")
@pytest.mark.parametrize(
    "src",
    ["struct P { }", "struct P { var x = 0 }", "struct P { var x : Integer\nvar y = 1 }",
     "struct P { const k = 1 }"],
)
def test_struct_definitions(src):
    assert node_types(src) == ["StructDefNode"]


@feature("PAR.struct", "PAR.errors")
def test_struct_body_only_allows_declarations():
    assert error_code("struct P { fn m() { } }") == "SYN073"


@feature("PAR.container")
@pytest.mark.parametrize(
    "src",
    ["container A { }", "container A { var v = 1 }",
     "container A { container B { var v = 1 } }",
     "container A { fn m() { return self.v }\nvar v = 1 }"],
)
def test_container_definitions(src):
    assert node_types(src) == ["ContainerDefNode"]


@feature("PAR.container", "PAR.errors")
@pytest.mark.parametrize(
    "src",
    ["fn f() { container A { } }", "if true { container A { } }",
     "while false { container A { } }",
     "for (var i = 0; i < 1; i++) { container A { } }"],
)
def test_container_placement_rule(src):
    assert error_code(src) == "SYN088"


@feature("PAR.container", "PAR.errors")
@pytest.mark.parametrize(
    "src, code",
    [("container P { var x = 1\nself::x }", "SYN091"),
     ("container P { var x = 1\nself = 5 }", "SYN092"),
     ("1::b", "SYN090")],
)
def test_container_syntax_errors(src, code):
    assert error_code(src) == code


# ------------------------------------------------------------ separators


@feature("PAR.separators")
@pytest.mark.parametrize(
    "src, count",
    [
        ("1\n2\n3", 3),
        ("1; 2; 3", 3),
        ("1;;;2", 2),
        ("\n\n1\n\n", 1),
        ("if x { 1 } 2", 2),
        ("fn f() { } f()", 2),
        ("", 0),
        ("// only comments\n/* here */", 0),
    ],
)
def test_statement_separation(src, count):
    assert len(node_types(src)) == count


@feature("PAR.separators", "PAR.errors")
def test_return_tuple_is_single_line():
    # `return a, b` must keep its values on one line
    assert node_types("fn f() { return 1, 2 }") == ["FunctionDefNode"]


@feature("PAR.separators")
def test_reassignment_does_not_chain():
    assert error_code("x = y = 1") is not None


# ------------------------------------------------------------ depth / EOF


@feature("PAR.depth")
@pytest.mark.parametrize(
    "src",
    ["(" * 400 + "1" + ")" * 400, "[" * 400 + "]" * 400, "not " * 400 + "true",
     "2^" * 400 + "1", "if true { " * 400 + "1" + " }" * 400],
)
def test_nesting_limit_is_a_diagnostic(src):
    assert error_code(src) == "SYN033"


@feature("PAR.depth")
def test_moderate_nesting_is_accepted():
    assert node_types("(" * 100 + "1" + ")" * 100) == ["NumberNode"]


@feature("PAR.errors")
@pytest.mark.parametrize("src", ["}", ")", "]", "else", "elif x", "catch (Error e) { }", ",", "="])
def test_stray_tokens_are_rejected(src):
    error_code(src)


# ------------------------------------------------------------ preprocessor


@feature("PAR.ifver")
@pytest.mark.parametrize(
    "src, code",
    [
        ("[#ifver] __GNU_LINUX", "SYN093"),
        ("[#ifver] __NT_KERNEL\n1", "SYN093"),
        ("[#ifver] FOO\n[#endif]", "SYN007"),
        ("[#endif]", "SYN103"),  # stray closing directive (was generic SYN034)
    ],
)
def test_preprocessor_errors(src, code):
    assert error_code(src) == code


@feature("PAR.ifdef")
def test_define_takes_a_name_not_a_value():
    # [#define] declares a name only; there is no value / text substitution
    assert error_code("[#define] X 1") == "SYN106"


@feature("PAR.ifver")
def test_nested_blocks_inside_skipped_block():
    src = ("[#ifver] __NT_KERNEL\n[#ifver] __GNU_LINUX\n1\n[#endif]\n2\n[#endif]\n3")
    assert parse(src).error is None


@feature("PAR.ifdef")
@pytest.mark.parametrize("src", ["[#ifdef] X\n1\n[#endif]", "[#ifdef]"])
def test_ifdef_does_not_crash_the_parser(src):
    # expected: a B# diagnostic (or a working directive), never a host exception
    try:
        result = parse(src)
    except Exception as exc:  # pragma: no cover - this is the defect
        raise AssertionError(f"host exception {type(exc).__name__}: {exc}")
    assert result.error is not None or result.ast_root is not None
