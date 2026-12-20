# (C) COPYRIGHT 2026 Gizmo Microsystems - All Rights Reserved.
# The source code of B_Sharp Programming Language.
# The code is guarded and licensed under the GPLv3 License.
# ----------------------------------------------------------------
# Module: parser.py: House of Parser of B-Sharp.

import os
import sys

from B_Sharp.tokens import *
from B_Sharp.Errors.errors import *
from B_Sharp.ASTNodes.nodes import *
from B_Sharp.ASTNodes.instances import *
from B_Sharp.builtins import BuiltinFunction, register_builtins
from B_Sharp.CodeExecution.__ffi import C_TYPES
from B_Sharp.CodeExecution.__predefined import (
    __match_macro_to_os as match_macro_to_os,
)
from B_Sharp.CodeExecution.caller_macros import (
    DEFAULT_CONFIG,
    FileConfig,
    builtin_defines,
    command_line_defines,
    is_builtin_define_name,
)

MAX_PARSE_DEPTH = 350
_RECERSION_HEADROOM_LIMIT = 8000

_VALID_TYPES_MESSAGE = (
    "Valid types (uppercase required): "
    "Bool, Integer, Float, Char, String, "
    "Empty, List, Inf, NaN, Function, Tuple, "
    "Integer[], Float[], String[], Char[], Bool[], Empty[]. "
    "The [] suffix may be repeated for nesting, e.g. Integer[][]. "
    "Tuple annotations: Tuple, Tuple(), Tuple(Integer), "
    "Tuple(4 : Integer), Tuple(Integer, String), "
    "Tuple(2 : Integer, 3 : String)."
)


class ParseDepthExceeded(Exception):
    """
    Internal signal: source nesting exceeded MAX_PARSE_DEPTH.
    """


def _with_recursion_headroom(fn):
    """
    Runs fn with a temporarily raised Python recursion limit.

    The limit is only raised on the outermost call and restored afterwards,
    so the process-global setting is never permanently mutated.
    """

    def wrapper(*args, **kwargs):
        limit = sys.getrecursionlimit()
        if limit >= _RECERSION_HEADROOM_LIMIT:
            return fn(*args, **kwargs)
        sys.setrecursionlimit(_RECERSION_HEADROOM_LIMIT)
        try:
            return fn(*args, **kwargs)
        finally:
            sys.setrecursionlimit(limit)

    return wrapper


class ParserResults:
    def __init__(self):
        self.error = None
        self.node = None
        self.forward_count = 0

    def register(self, res):
        if isinstance(res, ParserResults):
            if res.error:
                self.error = res.error
            return res.node
        return res

    def register_forward(self):
        self.forward_count += 1

    def success(self, node):
        self.node = node
        return self

    def failure(self, error):
        if not self.error or self.forward_count == 0:
            self.error = error

        return self


class Parser:
    def __init__(self, tokens, file_config=None):
        self.tokens = tokens
        self.file_config = file_config if file_config is not None else DEFAULT_CONFIG
        self.token_index = -1
        self.current_token = None
        self.depth = 0
        self._block_depth = 0
        # Bodies (block(), try, container) entered; `[#define]` is only
        # legal at depth 0. Conditional blocks do not count.
        self._scope_depth = 0
        self._body_types = []  # container, struct, block or visibility
        # `[#define]` names of this file (a REPL session carries them over).
        self.defines = set(getattr(self.file_config, "defines", ()))
        self.forward()

    def forward(self):
        self.token_index += 1
        if self.token_index < len(self.tokens):
            self.current_token = self.tokens[self.token_index]
        return self.current_token

    def _depth_enter(self):
        self.depth += 1
        if self.depth > MAX_PARSE_DEPTH:
            raise ParseDepthExceeded()

    def _depth_exit(self):
        self.depth -= 1

    def _skip_newlines(self, res):
        while self.current_token.type in (TOKEN_NEWLINE, TOKEN_SEMICOLON):
            res.register_forward()
            self.forward()

    ################################################################
    # Grammar Rules
    # Precedence (lowest to highest):
    #   expression  → and | or
    #   comparison  → == != < > <= >=
    #   term        → + -
    #   factor      → * /
    #   unary       → + - not
    #   power       → ^
    #   atom        → INT FLOAT BOOLEAN IDENTIFIER none (expr)
    ################################################################

    def atom(self):
        self._depth_enter()
        try:
            return self._atom()
        finally:
            self._depth_exit()

    def _atom(self):
        res = ParserResults()
        tok = self.current_token

        # Prefix ++x or --x
        if tok.type in (TOKEN_INC, TOKEN_DEC):
            return self.increment_or_decrement()

        # Identifier: Var access OR Postfix x++ / x-- OR cast(value, Type)
        elif tok.type == TOKEN_IDENTIFIER:
            var_tok = tok
            res.register_forward()
            self.forward()

            if var_tok.value == "cast" and self.current_token.type == TOKEN_LPAREN:
                return self._cast_expression(res, var_tok)

            if self.current_token.type in (TOKEN_INC, TOKEN_DEC):
                op_tok = self.current_token
                res.register_forward()
                self.forward()
                return res.success(IncrementNode(var_tok, op_tok, is_postfix=True))

            return res.success(VariableAccessNode(var_tok))

        elif tok.type in (TOKEN_INT, TOKEN_FLOAT):
            res.register_forward()
            self.forward()
            return res.success(NumberNode(tok))

        elif tok.type == TOKEN_STRING:
            res.register_forward()
            self.forward()
            return res.success(StringNode(tok))

        elif tok.type == TOKEN_CHAR:
            res.register_forward()
            self.forward()
            return res.success(CharNode(tok))

        elif tok.type == TOKEN_LPAREN:
            pos_start = tok.pos_start.copy()
            res.register_forward()
            self.forward()
            self._skip_newlines(res)

            # () is the empty tuple
            if self.current_token.type == TOKEN_RPAREN:
                pos_end = self.current_token.pos_end.copy()
                res.register_forward()
                self.forward()
                return res.success(TupleNode([], pos_start, pos_end))

            first = res.register(self.expression())
            if res.error:
                return res
            self._skip_newlines(res)

            # (a, b, ...) is a tuple literal; (a) stays a grouping
            if self.current_token.type == TOKEN_COMMA:
                elements = [first]
                while self.current_token.type == TOKEN_COMMA:
                    res.register_forward()
                    self.forward()
                    self._skip_newlines(res)
                    if self.current_token.type == TOKEN_RPAREN:
                        break  # trailing comma: (1,) is a 1-tuple
                    element = res.register(self.expression())
                    if res.error:
                        return res
                    elements.append(element)
                    self._skip_newlines(res)

                if self.current_token.type != TOKEN_RPAREN:
                    return res.failure(
                        B_SharpSyntaxError(
                            self.current_token.pos_start,
                            self.current_token.pos_end,
                            "SYN006",
                        )
                    )
                pos_end = self.current_token.pos_end.copy()
                res.register_forward()
                self.forward()
                return res.success(TupleNode(elements, pos_start, pos_end))

            if self.current_token.type == TOKEN_RPAREN:
                res.register_forward()
                self.forward()
                return res.success(first)
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN006",
                )
            )

        elif self.current_token.type == TOKEN_LBRACKET:
            list_expression = res.register(self.make_list())
            if res.error:
                return res

            return res.success(list_expression)

        elif tok.type == TOKEN_KEYWORD and tok.value == "self":
            res.register_forward()
            self.forward()
            return res.success(SelfNode(tok))

        elif tok.type == TOKEN_KEYWORD and tok.value in ("true", "false"):
            res.register_forward()
            self.forward()
            return res.success(BooleanNode(tok))

        elif tok.type == TOKEN_KEYWORD and tok.value == "none":
            res.register_forward()
            self.forward()
            return res.success(NoneNode(tok))

        elif tok.type == TOKEN_KEYWORD and tok.value == "if":
            return self.if_expression()

        elif tok.type == TOKEN_KEYWORD and tok.value == "nan":
            return self._not_a_number()

        elif tok.type == TOKEN_KEYWORD and tok.value == "inf":
            return self._infinity_value()

        elif tok.type == TOKEN_PREPROC and tok.value in self._CONDITIONAL_DIRECTIVES:
            return self._conditional_block()

        return res.failure(
            B_SharpSyntaxError(
                tok.pos_start,
                tok.pos_end,
                "SYN007",
            )
        )

    # Directives that open a conditional block, closed by `[#endif]`.
    _CONDITIONAL_DIRECTIVES = ("ifver", "ifdef", "ifndef")

    def _is_defined(self, name):
        """True when `[#ifdef] name` holds: defined by this file, by `-D`
        on the command line, or built in (`__BSHARP`, the host OS)."""
        return (
            name in self.defines
            or name in command_line_defines()
            or name in builtin_defines()
        )

    def _at_preproc(self, *values):
        return (
            self.current_token.type == TOKEN_PREPROC
            and self.current_token.value in values
        )

    def _conditional_block(self):
        """Parses `[#ifver] OS` / `[#ifdef] NAME` / `[#ifndef] NAME` ...
        [ `[#else]` ... ] `[#endif]`.

        Resolved while parsing: the chosen branch's statements are returned
        (as one StatementsNode) and the other branch is skipped token by
        token, so it never becomes code.
        """
        res = ParserResults()
        directive = self.current_token.value
        pos_start = self.current_token.pos_start.copy()

        res.register_forward()
        self.forward()

        if directive == "ifver":
            if self.current_token.type != TOKEN_PREDEFINED:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN007",
                    )
                )
            condition = match_macro_to_os(self.current_token.value)
        else:
            if self.current_token.type not in (TOKEN_IDENTIFIER, TOKEN_PREDEFINED):
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN101",
                        {"directive": directive},
                    )
                )
            condition = self._is_defined(self.current_token.value)
            if directive == "ifndef":
                condition = not condition

        res.register_forward()
        self.forward()

        if condition:
            body = res.register(self.statements())
            if res.error:
                return res
            if self._at_preproc("else"):
                res.register_forward()
                self.forward()
                err = self._skip_conditional_branch(res, pos_start, allow_else=False)
                if err:
                    return res.failure(err)
            elif not self._at_preproc("endif"):
                # The block is never closed: an unterminated conditional
                # block is a syntax error, not a silently accepted construct.
                return res.failure(
                    B_SharpSyntaxError(pos_start, self.current_token.pos_end, "SYN093")
                )
            res.register_forward()
            self.forward()  # consume [#endif]
            return res.success(body)

        err = self._skip_conditional_branch(res, pos_start, allow_else=True)
        if err:
            return res.failure(err)
        if not self._at_preproc("else"):
            res.register_forward()
            self.forward()  # consume [#endif]
            return res.success(StatementsNode([]))

        res.register_forward()
        self.forward()  # consume [#else]
        body = res.register(self.statements())
        if res.error:
            return res
        if self._at_preproc("else"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start, self.current_token.pos_end, "SYN104"
                )
            )
        if not self._at_preproc("endif"):
            return res.failure(
                B_SharpSyntaxError(pos_start, self.current_token.pos_end, "SYN093")
            )
        res.register_forward()
        self.forward()  # consume [#endif]
        return res.success(body)

    def _skip_conditional_branch(self, res, pos_start, allow_else):
        """Skips tokens up to this block's `[#endif]` (or its `[#else]`
        when allow_else), tracking nested conditional blocks so an inner
        `[#endif]` does not close this one. Leaves the stopping directive
        as the current token; returns an error or None."""
        nested = 0
        while True:
            tok = self.current_token
            if tok.type == TOKEN_EOF:
                return B_SharpSyntaxError(pos_start, tok.pos_end, "SYN093")
            if tok.type == TOKEN_PREPROC:
                if tok.value in self._CONDITIONAL_DIRECTIVES:
                    nested += 1
                elif tok.value == "endif":
                    if nested == 0:
                        return None
                    nested -= 1
                elif tok.value == "else" and nested == 0:
                    if allow_else:
                        return None
                    return B_SharpSyntaxError(tok.pos_start, tok.pos_end, "SYN104")
            res.register_forward()
            self.forward()

    def _define(self):
        """Parses `[#define] NAME`: from here to the end of this file,
        `[#ifdef] NAME` holds. It declares no variable and does nothing at
        run time; only allowed at the top level of a file (conditional
        blocks are transparent)."""
        res = ParserResults()
        define_tok = self.current_token
        res.register_forward()
        self.forward()

        if self._scope_depth > 0:
            return res.failure(
                B_SharpSyntaxError(define_tok.pos_start, define_tok.pos_end, "SYN102")
            )
        if self.current_token.type not in (TOKEN_IDENTIFIER, TOKEN_PREDEFINED):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN101",
                    {"directive": "define"},
                )
            )
        name_tok = self.current_token
        if is_builtin_define_name(name_tok.value):
            return res.failure(
                B_SharpSyntaxError(
                    name_tok.pos_start,
                    name_tok.pos_end,
                    "SYN105",
                    {"name": name_tok.value},
                )
            )
        res.register_forward()
        self.forward()
        if self.current_token.type not in (TOKEN_NEWLINE, TOKEN_SEMICOLON, TOKEN_EOF):
            # Names only: a define never carries a value or replacement text.
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN106",
                    {"name": name_tok.value},
                )
            )
        self.defines.add(name_tok.value)
        return res.success(StatementsNode([]))

    def _cast_expression(self, res, cast_tok):
        """Parses the `cast(value, Type)` conversion form.

        `cast` is a contextual special form, not a keyword: it is only
        treated as a conversion when an identifier `cast` is immediately
        followed by `(`. The second argument must be a scalar type name
        (Integer, Float, Char, String, Bool).
        """
        pos_start = cast_tok.pos_start.copy()
        res.register_forward()
        self.forward()  # consume '('

        value_node = res.register(self.expression())
        if res.error:
            return res

        if self.current_token.type != TOKEN_COMMA:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN084",
                    {"reason": "expected ',' between the value and the type"},
                )
            )
        res.register_forward()
        self.forward()

        if self.current_token.type not in (TOKEN_KEYWORD, TOKEN_IDENTIFIER):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN084",
                    {"reason": "expected a type name after ','"},
                )
            )
        type_tok = self.current_token
        res.register_forward()
        self.forward()

        if resolve_type(type_tok.value) is None:
            return res.failure(
                B_SharpSyntaxError(
                    type_tok.pos_start,
                    type_tok.pos_end,
                    "SYN018",
                    {"type_name": type_tok.value},
                )
            )
        if not is_castable_type(type_tok.value):
            return res.failure(
                B_SharpSyntaxError(
                    type_tok.pos_start,
                    type_tok.pos_end,
                    "SYN085",
                    {"type_name": type_tok.value},
                )
            )

        if self.current_token.type != TOKEN_RPAREN:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN084",
                    {"reason": "expected ')' to close the cast expression"},
                )
            )
        pos_end = self.current_token.pos_end.copy()
        res.register_forward()
        self.forward()
        return res.success(CastNode(value_node, type_tok, pos_start, pos_end))

    def _not_a_number(self):
        res = ParserResults()

        pos_start = self.current_token.pos_start.copy()

        res.register_forward()
        self.forward()

        return res.success(NaNNode(pos_start))

    def _infinity_value(self):
        res = ParserResults()

        pos_start = self.current_token.pos_start.copy()

        res.register_forward()
        self.forward()

        return res.success(InfinityNode(pos_start))

    def import_module(self):
        res = ParserResults()
        pos_start = self.current_token.pos_start.copy()

        if self.current_token.type != TOKEN_KEYWORD:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN008",
                )
            )

        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_STRING:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN009",
                )
            )

        file_path_node = res.register(self.atom())
        if res.error:
            return res

        raw_import_str = file_path_node.token.value
        pos_end = file_path_node.pos_end

        if ":" in raw_import_str:
            file_path_str, symbols_str = raw_import_str.split(":", 1)
            symbols = [s.strip() for s in symbols_str.split(",") if s.strip()]
        else:
            file_path_str = raw_import_str
            symbols = None

        resolved = self.resolve_import_path(file_path_str)
        if resolved is None:
            return res.failure(
                RunTimeError(
                    pos_start,
                    pos_end,
                    "RUN026",
                    {"file_path": file_path_str},
                )
            )

        return res.success(ImportNode(resolved, symbols, pos_start, pos_end))

    def resolve_import_path(self, file_path: str):
        try:
            if os.path.isabs(file_path):
                resolved = os.path.abspath(file_path)
            else:
                caller_dir = (
                    os.path.dirname(os.path.abspath(self.tokens[0].pos_start.file_name))
                    if self.tokens and self.tokens[0].pos_start
                    else os.getcwd()
                )
                resolved = os.path.abspath(os.path.join(caller_dir, file_path))

            if not os.path.exists(resolved):
                if not resolved.endswith(".bsharp"):
                    resolved_with_ext = resolved + ".bsharp"
                    if os.path.exists(resolved_with_ext):
                        return resolved_with_ext
                return None

            return resolved
        except Exception:
            return None

    def if_expression(self):
        res = ParserResults()
        cases = []
        else_case = None

        if not self.current_token.matches(TOKEN_KEYWORD, "if"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN010",
                )
            )

        res.register_forward()
        self.forward()

        condition = res.register(self.expression())
        if res.error:
            return res

        # Check for block '{' or keyword 'then'
        if self.current_token.type == TOKEN_LCURLY:
            expr = res.register(self.block())
            if res.error:
                return res
            cases.append((condition, expr))
        elif self.current_token.matches(TOKEN_KEYWORD, "then"):
            res.register_forward()
            self.forward()
            expr = res.register(self.statement())
            if res.error:
                return res
            cases.append((condition, expr))
        else:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN011",
                )
            )

        # Handle 'elif' clauses
        while self.current_token.matches(TOKEN_KEYWORD, "elif"):
            res.register_forward()
            self.forward()

            condition = res.register(self.expression())
            if res.error:
                return res

            if self.current_token.type == TOKEN_LCURLY:
                expr = res.register(self.block())
                if res.error:
                    return res
                cases.append((condition, expr))
            elif self.current_token.matches(TOKEN_KEYWORD, "then"):
                res.register_forward()
                self.forward()
                expr = res.register(self.statement())
                if res.error:
                    return res
                cases.append((condition, expr))
            else:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN012",
                    )
                )

        # Handle 'else' clause
        if self.current_token.matches(TOKEN_KEYWORD, "else"):
            res.register_forward()
            self.forward()

            if self.current_token.type == TOKEN_LCURLY:
                else_case = res.register(self.block())
                if res.error:
                    return res
            elif self.current_token.matches(TOKEN_KEYWORD, "then"):
                res.register_forward()
                self.forward()
                else_case = res.register(self.statement())
                if res.error:
                    return res
            else:
                else_case = res.register(self.statement())
                if res.error:
                    return res

        return res.success(IfNode(cases, else_case))

    def power(self):
        res = ParserResults()
        left = res.register(self.call())
        if res.error:
            return res

        if self.current_token.type == TOKEN_POWER:
            op_token = self.current_token
            res.register(self.forward())
            right = res.register(self.unary())
            if res.error:
                return res
            left = BinaryOpNode(left, op_token, right)

        return res.success(left)

    def unary(self):
        self._depth_enter()
        try:
            return self._unary()
        finally:
            self._depth_exit()

    def _unary(self):
        res = ParserResults()
        token = self.current_token

        if token.type in (TOKEN_PLUS, TOKEN_MINUS):
            res.register(self.forward())
            operand = res.register(self.unary())
            if res.error:
                return res
            return res.success(UnaryOpNode(token, operand))

        if token.type == TOKEN_KEYWORD and token.value == "not":
            res.register(self.forward())
            operand = res.register(self.unary())
            if res.error:
                return res
            return res.success(UnaryOpNode(token, operand))

        return self.power()

    COMPARISON_TOKENS = (
        TOKEN_EE,
        TOKEN_NOT_E,
        TOKEN_LT,
        TOKEN_GT,
        TOKEN_LTE,
        TOKEN_GTE,
    )

    def factor(self):
        return self.binary_operation(
            self.unary, (TOKEN_MUL, TOKEN_DIV, TOKEN_IDIV, TOKEN_MODULO)
        )

    def term(self):
        return self.binary_operation(self.factor, (TOKEN_PLUS, TOKEN_MINUS))

    def comparison(self):
        res = ParserResults()
        left = res.register(self.term())
        if res.error:
            return res

        if self.current_token.type in self.COMPARISON_TOKENS:
            op_token = self.current_token
            res.register(self.forward())
            right = res.register(self.term())
            if res.error:
                return res
            left = BinaryOpNode(left, op_token, right)

            if self.current_token.type in self.COMPARISON_TOKENS:
                return res.failure(
                    ComparisonError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "CMP001",
                    )
                )

        return res.success(left)

    def and_expression(self):
        return self.binary_operation(self.is_expression, ("and",))

    def or_expression(self):
        return self.binary_operation(self.and_expression, ("or",))

    def is_expression(self):
        return self.binary_operation(self.comparison, ("is",))

    def expression(self):
        return self.or_expression()

    def binary_operation(self, function, operations):
        res = ParserResults()
        left = res.register(function())
        if res.error:
            return res

        while self.current_token.type in operations or (
            self.current_token.type == TOKEN_KEYWORD
            and self.current_token.value in operations
        ):
            op_token = self.current_token
            res.register(self.forward())
            right = res.register(function())

            if res.error:
                return res

            left = BinaryOpNode(left, op_token, right)

        return res.success(left)

    ################################################################
    # Variable Parsing Rules
    ################################################################

    def _parse_type_after_base(self, type_tok):
        """Finishes a type annotation whose base token was already consumed:
        optional Tuple(...) parameter list, then any [] suffixes.
        Returns (type_tok, error)."""
        if type_tok.value == "Tuple" and self.current_token.type == TOKEN_LPAREN:
            type_tok, err = self._parse_tuple_params(type_tok)
            if err:
                return None, err
        return self._parse_array_suffix(type_tok)

    def _read_slot_type(self):
        """Reads one complete type inside Tuple(...) parameters."""
        if self.current_token.type not in (TOKEN_KEYWORD, TOKEN_IDENTIFIER):
            return None, B_SharpSyntaxError(
                self.current_token.pos_start,
                self.current_token.pos_end,
                "SYN081",
                {"reason": "expected a type name inside 'Tuple(...)'"},
            )
        tok = self.current_token
        res = ParserResults()
        res.register_forward()
        self.forward()
        return self._parse_type_after_base(tok)

    def _parse_tuple_params(self, type_tok):
        """Parses `(...)` after a `Tuple` type token.

        Supported forms: Tuple(), Tuple(T), Tuple(N : T), Tuple(T1, T2, ...),
        and any mix of counted/uncounted slots such as
        Tuple(2 : Integer, 3 : String).
        On success mutates type_tok.value to the full spelling and returns
        (type_tok, None). The current token must be '('.
        """
        throwaway = ParserResults()
        self.forward()  # consume '('
        self._skip_newlines(throwaway)

        if self.current_token.type == TOKEN_RPAREN:
            pos_end = self.current_token.pos_end
            self.forward()
            type_tok.value = "Tuple()"
            type_tok.pos_end = pos_end
            return type_tok, None

        slots = []
        while True:
            if self.current_token.type == TOKEN_INT:
                count_tok = self.current_token
                self.forward()
                if self.current_token.type != TOKEN_COLON:
                    return None, B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN081",
                        {
                            "reason": "expected ':' after the element count, "
                            "e.g. '4 : Integer'"
                        },
                    )
                self.forward()
                slot_tok, err = self._read_slot_type()
                if err:
                    return None, err
                slots.append(f"{count_tok.value} : {slot_tok.value}")
            else:
                slot_tok, err = self._read_slot_type()
                if err:
                    return None, err
                slots.append(slot_tok.value)
            self._skip_newlines(throwaway)
            if self.current_token.type == TOKEN_COMMA:
                self.forward()
                self._skip_newlines(throwaway)
                if self.current_token.type == TOKEN_RPAREN:
                    break  # trailing comma tolerated
                continue
            break
        if self.current_token.type != TOKEN_RPAREN:
            return None, B_SharpSyntaxError(
                self.current_token.pos_start,
                self.current_token.pos_end,
                "SYN081",
                {"reason": "expected ')' after tuple parameters"},
            )
        pos_end = self.current_token.pos_end
        self.forward()
        type_tok.value = "Tuple(" + ", ".join(slots) + ")"
        type_tok.pos_end = pos_end
        spec, reason = parse_tuple_type(type_tok.value)
        if spec is None:
            return None, B_SharpSyntaxError(
                type_tok.pos_start,
                type_tok.pos_end,
                "SYN081",
                {"reason": reason},
            )
        return type_tok, None

    def _parse_array_suffix(self, type_tok):
        """Consumes any number of `[]` suffixes after a type token.

        Returns (modified_token, error). `Integer[][]` is valid; a single
        non-`]` inside a suffix (e.g. `Integer[3]`) is SYN013; `List[]`
        remains rejected as SYN014.
        """
        while self.current_token.type == TOKEN_LBRACKET:
            self.forward()
            if self.current_token.type != TOKEN_RBRACKET:
                return None, B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN013",
                )
            self.forward()
            if type_tok.value == "List":
                return None, B_SharpSyntaxError(
                    type_tok.pos_start,
                    type_tok.pos_end,
                    "SYN014",
                )
            type_tok.value = type_tok.value + "[]"
        return type_tok, None

    def var_decl(self):
        """Parses variable declarations:
        `var x : Integer = 10`
        `const y = 12`
        `var x, y, z : Integer = 15`
        """
        res = ParserResults()
        is_const = self.current_token.value == "const"
        start_tok = self.current_token
        res.register(self.forward())

        if self.current_token.type != TOKEN_IDENTIFIER:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN015",
                )
            )

        names = [self.current_token]
        res.register(self.forward())

        while self.current_token.type == TOKEN_COMMA:
            res.register(self.forward())
            if self.current_token.type != TOKEN_IDENTIFIER:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN016",
                    )
                )
            names.append(self.current_token)
            res.register(self.forward())

        type_tok = None
        if self.current_token.type == TOKEN_COLON:
            res.register(self.forward())
            if self.current_token.type in (TOKEN_KEYWORD, TOKEN_IDENTIFIER):
                type_tok = self.current_token
                res.register(self.forward())
            else:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN017",
                    )
                )

            type_tok, err = self._parse_type_after_base(type_tok)
            if err:
                return res.failure(err)

            if resolve_type(type_tok.value) is None:
                return res.failure(
                    B_SharpSyntaxError(
                        type_tok.pos_start,
                        type_tok.pos_end,
                        "SYN018",
                        {"type_name": type_tok.value},
                    )
                )

        if self.file_config.enforce_types and type_tok is None:
            return res.failure(
                B_SharpSyntaxError(
                    names[0].pos_start,
                    names[0].pos_end,
                    "SYN075",
                    {"var_names": ", ".join(name.value for name in names)},
                )
            )

        value_node = None
        if self.current_token.type == TOKEN_EQUAL:
            res.register(self.forward())

            if (
                self.current_token.type == TOKEN_KEYWORD
                and self.current_token.value in ("var", "const")
            ):
                value_node = res.register(self.var_decl())
            else:
                value_node = res.register(self.expression())

            if res.error:
                return res

            if self.current_token.type == TOKEN_COMMA:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN019",
                    )
                )

        if is_const and type_tok is None and value_node is None:
            return res.failure(
                B_SharpSyntaxError(
                    start_tok.pos_start,
                    self.current_token.pos_end,
                    "SYN020",
                )
            )

        if len(names) == 1:
            return res.success(
                VariableAssignNode(
                    names[0], value_node, is_const=is_const, type_define=type_tok
                )
            )
        else:
            return res.success(
                MultiVariableAssignNode(
                    names, value_node, is_const=is_const, type_define=type_tok
                )
            )

    def make_list(self):
        res = ParserResults()
        list_of_elements = []
        pos_start = self.current_token.pos_start.copy()

        if self.current_token.type != TOKEN_LBRACKET:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN021",
                )
            )

        res.register_forward()
        self.forward()

        self._skip_newlines(res)

        if self.current_token.type == TOKEN_RBRACKET:
            res.register_forward()
            self.forward()
            return res.success(
                ListNode(list_of_elements, pos_start, self.current_token.pos_end.copy())
            )

        else:
            list_of_elements.append(res.register(self.expression()))
            if res.error:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN022",
                    )
                )

            while self.current_token.type == TOKEN_COMMA:
                res.register_forward()
                self.forward()
                self._skip_newlines(res)

                if self.current_token.type == TOKEN_RBRACKET:
                    break

                list_of_elements.append(res.register(self.expression()))
                if res.error:
                    return res

            self._skip_newlines(res)

            if self.current_token.type != TOKEN_RBRACKET:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN023",
                    )
                )

            res.register_forward()
            self.forward()

            return res.success(
                ListNode(list_of_elements, pos_start, self.current_token.pos_end.copy())
            )

    def try_statement(self):
        self._depth_enter()
        try:
            return self._try_statement()
        finally:
            self._depth_exit()

    def _try_statement(self):
        res = ParserResults()
        pos_start = self.current_token.pos_start.copy()

        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_LCURLY:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN024",
                )
            )

        res.register_forward()
        self.forward()

        if self.current_token.type == TOKEN_RCURLY:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN025",
                )
            )

        self._scope_depth += 1
        try:
            body_node = res.register(self.statements())
        finally:
            self._scope_depth -= 1
        if res.error:
            return res

        # A missing '}' is reported before emptiness, so an unterminated
        # `try {` is not misreported as an empty block (D007).
        if self.current_token.type != TOKEN_RCURLY:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN026",
                )
            )

        if not body_node.statement_nodes:
            return res.failure(
                B_SharpSyntaxError(
                    pos_start,
                    self.current_token.pos_end,
                    "SYN025",
                )
            )

        rcurly_pos = self.current_token.pos_end.copy()
        res.register_forward()
        self.forward()

        catch_nodes = []
        while True:
            temp_idx = self.token_index
            while temp_idx < len(self.tokens) and self.tokens[temp_idx].type in (
                TOKEN_NEWLINE,
                TOKEN_SEMICOLON,
            ):
                temp_idx += 1
            if temp_idx >= len(self.tokens) or not self.tokens[temp_idx].matches(
                TOKEN_KEYWORD, "catch"
            ):
                break
            self._skip_newlines(res)
            if not self.current_token.matches(TOKEN_KEYWORD, "catch"):
                break
            catch_pos_start = self.current_token.pos_start.copy()
            res.register_forward()
            self.forward()

            if self.current_token.type != TOKEN_LPAREN:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN027",
                    )
                )
            res.register_forward()
            self.forward()

            if self.current_token.type not in (TOKEN_IDENTIFIER, TOKEN_KEYWORD):
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN028",
                    )
                )
            exception_tok = self.current_token
            if ERROR_TYPE_MAP.get(exception_tok.value) is None:
                return res.failure(
                    B_SharpSyntaxError(
                        exception_tok.pos_start,
                        exception_tok.pos_end,
                        "SYN029",
                        {"error_type": exception_tok.value},
                    )
                )
            res.register_forward()
            self.forward()

            exception_var_tok = None
            if self.current_token.type == TOKEN_IDENTIFIER:
                exception_var_tok = self.current_token
                res.register_forward()
                self.forward()

            if self.current_token.type != TOKEN_RPAREN:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN030",
                    )
                )
            res.register_forward()
            self.forward()

            self._skip_newlines(res)

            if self.current_token.type != TOKEN_LCURLY:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN031",
                    )
                )

            catch_body = res.register(self.block())
            if res.error:
                return res

            catch_pos_end = (
                catch_body.pos_end.copy()
                if catch_body.pos_end
                else catch_pos_start.copy()
            )
            catch_nodes.append(
                CatchNode(
                    catch_pos_start,
                    catch_pos_end,
                    catch_body,
                    exception=exception_tok,
                    exception_var=exception_var_tok,
                )
            )

        if not catch_nodes:
            return res.failure(
                B_SharpSyntaxError(
                    pos_start,
                    rcurly_pos,
                    "SYN032",
                )
            )

        final_pos_end = catch_nodes[-1].pos_end.copy()
        return res.success(
            TryCatchNode(pos_start, final_pos_end, body_node, catch_nodes)
        )

    def visibility_member(self):
        """Parses `public`/`private` inside a container or struct body.

        Two forms: a block (`private { var a \n fn f() {} }`) or a single
        member (`private var a`). Both produce a VisibilityBlockNode whose
        members the container/struct marks with the visibility. Allowed
        only directly in a container or struct body; never nested.
        """
        res = ParserResults()
        kw = self.current_token

        if self._body_types and self._body_types[-1] == "visibility":
            return res.failure(
                B_SharpSyntaxError(
                    kw.pos_start, kw.pos_end, "SYN110", {"keyword": kw.value}
                )
            )
        if not self._body_types or self._body_types[-1] not in ("container", "struct"):
            return res.failure(
                B_SharpSyntaxError(
                    kw.pos_start, kw.pos_end, "SYN109", {"keyword": kw.value}
                )
            )

        res.register_forward()
        self.forward()

        self._body_types.append("visibility")
        try:
            if self.current_token.type == TOKEN_LCURLY:
                res.register_forward()
                self.forward()
                self._skip_newlines(res)
                members = []
                while self.current_token.type != TOKEN_RCURLY:
                    if self.current_token.type == TOKEN_EOF:
                        return res.failure(
                            B_SharpSyntaxError(
                                self.current_token.pos_start,
                                self.current_token.pos_end,
                                "SYN036",
                            )
                        )
                    stmt = res.register(self.statement())
                    if res.error:
                        return res
                    members.append(stmt)
                    self._skip_newlines(res)
                pos_end = self.current_token.pos_end
                res.register_forward()
                self.forward()
            else:
                if self.current_token.type in (
                    TOKEN_NEWLINE,
                    TOKEN_SEMICOLON,
                    TOKEN_RCURLY,
                    TOKEN_EOF,
                ):
                    return res.failure(
                        B_SharpSyntaxError(
                            self.current_token.pos_start,
                            self.current_token.pos_end,
                            "SYN111",
                            {"keyword": kw.value},
                        )
                    )
                stmt = res.register(self.statement())
                if res.error:
                    return res
                members = [stmt]
                pos_end = stmt.pos_end
        finally:
            self._body_types.pop()

        declarations = (
            VariableAssignNode,
            MultiVariableAssignNode,
            FunctionDefNode,
            StructDefNode,
            ContainerDefNode,
        )
        for member in members:
            if not isinstance(member, declarations):
                return res.failure(
                    B_SharpSyntaxError(
                        member.pos_start,
                        member.pos_end,
                        "SYN111",
                        {"keyword": kw.value},
                    )
                )

        return res.success(
            VisibilityBlockNode(kw.value, members, kw.pos_start, pos_end)
        )

    def _extern_error(self, code, params=None, tok=None):
        tok = tok or self.current_token
        return ParserResults().failure(
            B_SharpSyntaxError(tok.pos_start, tok.pos_end, code, params or {})
        )

    def extern_block(self):
        """Parses `extern "C" from "library" { ... }`.

        The block holds C function declarations
        (`fn name(p : c_type, ...) [-> c_type]`, no body) and callback
        types (`callback Name(p : c_type) [-> c_type]`) that later
        parameters may use. Legal only at file level. `from`,
        `callback` and the C type names are not keywords: they are
        matched by value here only.
        """
        res = ParserResults()
        extern_tok = self.current_token

        if self._scope_depth > 0 or self._body_types:
            return self._extern_error("SYN112")
        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_STRING or self.current_token.value != "C":
            return self._extern_error("SYN113", {"abi": self.current_token.value})
        res.register_forward()
        self.forward()

        if not (
            self.current_token.type == TOKEN_IDENTIFIER
            and self.current_token.value == "from"
        ):
            return self._extern_error("SYN114")
        res.register_forward()
        self.forward()
        if self.current_token.type != TOKEN_STRING:
            return self._extern_error("SYN114")
        library = self.current_token.value
        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_LCURLY:
            return self._extern_error("SYN035")
        res.register_forward()
        self.forward()
        self._skip_newlines(res)

        functions = []
        callbacks = []
        seen = set()
        while self.current_token.type != TOKEN_RCURLY:
            if self.current_token.type == TOKEN_EOF:
                return self._extern_error("SYN036")
            is_callback = (
                self.current_token.type == TOKEN_IDENTIFIER
                and self.current_token.value == "callback"
            )
            decl = res.register(
                self._extern_function(
                    {cb.name_tok.value for cb in callbacks}, is_callback
                )
            )
            if res.error:
                return res
            name = decl.name_tok.value
            if name in seen:
                return self._extern_error("SYN115", {"name": name}, decl.name_tok)
            seen.add(name)
            (callbacks if is_callback else functions).append(decl)
            self._skip_newlines(res)

        pos_end = self.current_token.pos_end
        res.register_forward()
        self.forward()
        return res.success(
            ExternNodeBlock(
                "C", library, functions, extern_tok.pos_start, pos_end, callbacks
            )
        )

    def _extern_function(self, callback_names, is_callback):
        """One `fn name(p : c_type, ...) [-> c_type]` (or `callback Name(...)`)
        with no body. Function parameters may use the callback types
        declared earlier in the block; callbacks may not."""
        res = ParserResults()
        starts_ok = is_callback or (
            self.current_token.type == TOKEN_KEYWORD
            and self.current_token.value in ("fn", "function")
        )
        if not starts_ok:
            return self._extern_error("SYN116")
        pos_start = self.current_token.pos_start
        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_IDENTIFIER:
            return self._extern_error("SYN116")
        name_tok = self.current_token
        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_LPAREN:
            return self._extern_error("SYN116")
        res.register_forward()
        self.forward()

        param_types = set() if is_callback else callback_names
        params = []
        seen_params = set()
        while self.current_token.type != TOKEN_RPAREN:
            if self.current_token.type != TOKEN_IDENTIFIER:
                return self._extern_error("SYN116")
            param_tok = self.current_token
            if param_tok.value in seen_params:
                return self._extern_error("SYN115", {"name": param_tok.value})
            seen_params.add(param_tok.value)
            res.register_forward()
            self.forward()
            if self.current_token.type != TOKEN_COLON:  # C parameters must be typed
                return self._extern_error("SYN117", {"type_name": ""})
            res.register_forward()
            self.forward()
            c_type = self._c_type(res, param_types, allow_void=False)
            if res.error:
                return res
            params.append((param_tok, c_type))
            if self.current_token.type == TOKEN_COMMA:
                res.register_forward()
                self.forward()
                # A long signature may continue on the next line.
                while self.current_token.type == TOKEN_NEWLINE:
                    res.register_forward()
                    self.forward()
            elif self.current_token.type != TOKEN_RPAREN:
                return self._extern_error("SYN116")
        pos_end = self.current_token.pos_end
        res.register_forward()
        self.forward()  # ')'

        return_type = "c_void"
        if self.current_token.type == TOKEN_ARROW:
            res.register_forward()
            self.forward()
            ret_tok = self.current_token
            return_type = self._c_type(res, set(), allow_void=True)
            if res.error:
                return res
            if is_callback and return_type == "c_string":
                # A string returned from a callback would point at memory
                # Python frees right away.
                return self._extern_error(
                    "SYN117", {"type_name": "c_string"}, ret_tok
                )
            pos_end = ret_tok.pos_end

        if self.current_token.type == TOKEN_LCURLY:  # bodies are not allowed
            return self._extern_error("SYN116")

        return res.success(
            ExternFunctionNode(name_tok, params, return_type, pos_start, pos_end)
        )

    def _c_type(self, res, callback_names, allow_void):
        """Reads one C type name (or a declared callback type); records
        SYN117 on `res` when it is not one."""
        tok = self.current_token
        valid = tok.type in (TOKEN_IDENTIFIER, TOKEN_KEYWORD) and (
            (tok.value in C_TYPES and (allow_void or tok.value != "c_void"))
            or tok.value in callback_names
        )
        if not valid:
            res.failure(
                B_SharpSyntaxError(
                    tok.pos_start, tok.pos_end, "SYN117", {"type_name": tok.value}
                )
            )
            return None
        res.register_forward()
        self.forward()
        return tok.value

    def statement(self):
        res = ParserResults()

        # Caller macros are stripped by the pre-pass; a macro token that
        # reaches the parser was declared after code already started.
        if self.current_token.type == TOKEN_MACRO:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN069",
                )
            )

        if self.current_token.type == TOKEN_PREPROC:
            if self.current_token.value in self._CONDITIONAL_DIRECTIVES:
                return self._conditional_block()
            if self.current_token.value == "define":
                return self._define()
            if self.current_token.value in ("else", "endif"):
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN103",
                        {"directive": self.current_token.value},
                    )
                )
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN034",
                )
            )

        if self.current_token.matches(TOKEN_KEYWORD, "pass"):
            tok = self.current_token
            res.register_forward()
            self.forward()
            return res.success(PassNode(tok.pos_start, tok.pos_end))

        elif self.current_token.matches(TOKEN_KEYWORD, "break"):
            tok = self.current_token
            res.register_forward()
            self.forward()
            return res.success(BreakNode(tok.pos_start, tok.pos_end))

        elif self.current_token.matches(TOKEN_KEYWORD, "continue"):
            tok = self.current_token
            res.register_forward()
            self.forward()
            return res.success(ContinueNode(tok.pos_start, tok.pos_end))

        if self.current_token.type == TOKEN_KEYWORD:
            if self.current_token.value in ("var", "const"):
                return self.var_decl()
            elif self.current_token.value in ("fn", "function"):
                return self.fn_def()
            elif self.current_token.value == "return":
                return self.return_statement()
            elif self.current_token.value == "if":
                return self.if_expression()
            elif self.current_token.value == "while":
                return self.while_expression()
            elif self.current_token.value == "do":
                return self.do_expression()
            elif self.current_token.value == "for":
                return self.for_expression()
            elif self.current_token.value == "using":
                return self.import_module()
            elif self.current_token.value == "try":
                return self.try_statement()
            elif self.current_token.value == "struct":
                return self.struct_def()
            elif self.current_token.value == "container":
                return self.container_def()
            elif self.current_token.value == "self":
                return self.self_statement()
            elif self.current_token.value in ("public", "private"):
                return self.visibility_member()
            elif self.current_token.value == "extern":
                return self.extern_block()

        # Prefix ++i / --i
        if self.current_token.type in (TOKEN_INC, TOKEN_DEC):
            return self.increment_or_decrement()

        if self.current_token.type == TOKEN_IDENTIFIER and self.token_index + 1 < len(
            self.tokens
        ):
            next_tok = self.tokens[self.token_index + 1]

            if next_tok.type == TOKEN_EQUAL:
                name_tok = self.current_token
                res.register(self.forward())
                res.register(self.forward())
                value_node = res.register(self.expression())
                if res.error:
                    return res
                return res.success(VariableReassignNode(name_tok, value_node))

        saved_index = self.token_index
        saved_token = self.current_token
        saved_depth = self.depth
        temp_res = ParserResults()
        lhs = temp_res.register(self.call())
        if not temp_res.error and self.current_token.type == TOKEN_EQUAL:
            if isinstance(lhs, IndexAccessNode):
                res.register(self.forward())  # consume '='
                value_node = res.register(self.expression())
                if res.error:
                    return res
                return res.success(IndexAssignNode(lhs, value_node))

            if isinstance(lhs, PropertyAccessNode):
                res.register(self.forward())  # consume '='
                value_node = res.register(self.expression())
                if res.error:
                    return res
                return res.success(
                    PropertyAssignNode(lhs.node, lhs.property_name_token, value_node)
                )

            if isinstance(lhs, ContainerAccessNode):
                res.register(self.forward())  # consume '='
                value_node = res.register(self.expression())
                if res.error:
                    return res
                return res.success(ContainerAssignNode(lhs.path_toks, value_node))

            if isinstance(lhs, SelfAccessNode):
                res.register(self.forward())  # consume '='
                value_node = res.register(self.expression())
                if res.error:
                    return res
                return res.success(
                    SelfAssignNode(lhs.self_tok, lhs.member_tok, value_node)
                )

        self.token_index = saved_index
        self.current_token = saved_token
        self.depth = saved_depth

        return self.expression()

    def statements(self):
        res = ParserResults()
        statement_list = []

        while self.current_token.type in (TOKEN_NEWLINE, TOKEN_SEMICOLON):
            res.register_forward()
            self.forward()

        if self.current_token.type in (TOKEN_EOF, TOKEN_RCURLY):
            return res.success(StatementsNode([]))

        if self._at_preproc("endif", "else"):
            return res.success(StatementsNode([]))

        stmt = res.register(self.statement())
        if res.error:
            return res
        statement_list.append(stmt)

        while True:
            newline_count = 0
            while self.current_token.type in (TOKEN_NEWLINE, TOKEN_SEMICOLON):
                res.register_forward()
                self.forward()
                newline_count += 1

            if self.current_token.type in (TOKEN_EOF, TOKEN_RCURLY):
                break

            # `[#else]` / `[#endif]` belong to an enclosing conditional
            # block; leave them for _conditional_block() to consume.
            if self._at_preproc("endif", "else"):
                break

            if newline_count == 0:
                previous_is_rcurly = (
                    self.token_index > 0
                    and self.tokens[self.token_index - 1].type == TOKEN_RCURLY
                )
                if not previous_is_rcurly:
                    break

            stmt = res.register(self.statement())
            if res.error:
                return res
            statement_list.append(stmt)

        return res.success(StatementsNode(statement_list))

    @_with_recursion_headroom
    def parser(self):
        try:
            res = self.statements()
        except ParseDepthExceeded:
            return ParserResults().failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN033",
                )
            )
        if not res.error and self._at_preproc("endif", "else"):
            # A closing directive with no open conditional block.
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN103",
                    {"directive": self.current_token.value},
                )
            )
        if not res.error and self.current_token.type != TOKEN_EOF:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN034",
                )
            )
        return res

    def block(self):
        self._depth_enter()
        try:
            return self._block()
        finally:
            self._depth_exit()

    def _block(self):
        res = ParserResults()

        if self.current_token.type != TOKEN_LCURLY:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN035",
                )
            )

        lcurly_pos = self.current_token.pos_start
        res.register_forward()
        self.forward()

        self._block_depth += 1
        self._scope_depth += 1
        self._body_types.append("block")
        try:
            statements_node = res.register(self.statements())
        finally:
            self._block_depth -= 1
            self._scope_depth -= 1
            self._body_types.pop()
        if res.error:
            return res

        if self.current_token.type != TOKEN_RCURLY:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN036",
                )
            )

        rcurly_pos = self.current_token.pos_end
        if not statements_node.statement_nodes:
            statements_node.pos_start = lcurly_pos
            statements_node.pos_end = rcurly_pos

        res.register_forward()
        self.forward()

        return res.success(statements_node)

    def increment_or_decrement(self):
        res = ParserResults()

        # Prefix ++i or --i
        if self.current_token.type in (TOKEN_INC, TOKEN_DEC):
            op_tok = self.current_token
            res.register_forward()
            self.forward()

            if self.current_token.type != TOKEN_IDENTIFIER:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN037",
                    )
                )

            var_tok = self.current_token
            res.register_forward()
            self.forward()
            return res.success(IncrementNode(var_tok, op_tok, is_postfix=False))

        return res.failure(
            B_SharpSyntaxError(
                self.current_token.pos_start,
                self.current_token.pos_end,
                "SYN038",
            )
        )

    def while_expression(self):
        res = ParserResults()

        if not self.current_token.matches(TOKEN_KEYWORD, "while"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN039",
                )
            )

        res.register_forward()
        self.forward()

        condition = res.register(self.expression())
        if res.error:
            return res

        if self.current_token.type == TOKEN_LCURLY:
            body = res.register(self.block())
        elif self.current_token.matches(TOKEN_KEYWORD, "then"):
            res.register_forward()
            self.forward()
            body = res.register(self.statement())
        else:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN040",
                )
            )

        if res.error:
            return res

        return res.success(WhileNode(condition, body))

    def do_expression(self):
        res = ParserResults()

        if not self.current_token.matches(TOKEN_KEYWORD, "do"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN041",
                )
            )

        pos_start = self.current_token.pos_start.copy()
        res.register_forward()
        self.forward()

        if not self.current_token.type == TOKEN_LCURLY:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN042",
                )
            )

        body = res.register(self.block())
        if res.error:
            return res

        if not self.current_token.matches(TOKEN_KEYWORD, "while"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN043",
                )
            )
        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_LPAREN:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN044",
                )
            )
        res.register_forward()
        self.forward()
        self._skip_newlines(res)
        condition = res.register(self.expression())
        if res.error:
            return res
        self._skip_newlines(res)
        if self.current_token.type != TOKEN_RPAREN:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN045",
                )
            )
        rparen_end = self.current_token.pos_end.copy()
        res.register_forward()
        self.forward()

        return res.success(DoNode(body, condition, pos_start, rparen_end))

    def for_expression(self):
        res = ParserResults()

        if not self.current_token.matches(TOKEN_KEYWORD, "for"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN046",
                )
            )

        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_LPAREN:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN047",
                )
            )

        res.register_forward()
        self.forward()

        init_node = res.register(self.statement())
        if res.error:
            return res

        if self.current_token.type != TOKEN_SEMICOLON:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN048",
                )
            )

        res.register_forward()
        self.forward()

        condition_node = res.register(self.expression())
        if res.error:
            return res

        if self.current_token.type != TOKEN_SEMICOLON:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN049",
                )
            )

        res.register_forward()
        self.forward()

        update_node = res.register(self.statement())
        if res.error:
            return res

        if self.current_token.type != TOKEN_RPAREN:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN050",
                )
            )

        res.register_forward()
        self.forward()

        if self.current_token.type == TOKEN_LCURLY:
            body_node = res.register(self.block())
        elif self.current_token.matches(TOKEN_KEYWORD, "then"):
            res.register_forward()
            self.forward()
            body_node = res.register(self.statement())
        else:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN051",
                )
            )

        if res.error:
            return res

        return res.success(ForNode(init_node, condition_node, update_node, body_node))

    def call(self):
        res = ParserResults()
        node = res.register(self.atom())
        if res.error:
            return res

        while True:
            if self.current_token.type == TOKEN_LPAREN:
                node = res.register(self.finish_call(node))
                if res.error:
                    return res

            elif self.current_token.type == TOKEN_LBRACKET:
                node = res.register(self.parse_index_or_slice(node))
                if res.error:
                    return res

            elif self.current_token.type == TOKEN_DOT:
                res.register_forward()
                self.forward()
                if self.current_token.type != TOKEN_IDENTIFIER:
                    return res.failure(
                        B_SharpSyntaxError(
                            self.current_token.pos_start,
                            self.current_token.pos_end,
                            "SYN052",
                        )
                    )
                property_tok = self.current_token
                res.register_forward()
                self.forward()

                if isinstance(node, SelfNode):
                    access = SelfAccessNode(node.tok, property_tok)
                    if self.current_token.type == TOKEN_LPAREN:
                        node = res.register(self.finish_call(access))
                        if res.error:
                            return res
                    else:
                        node = access
                elif self.current_token.type == TOKEN_LPAREN:
                    node = res.register(self.finish_method_call(node, property_tok))
                    if res.error:
                        return res
                else:
                    node = PropertyAccessNode(node, property_tok)

            elif self.current_token.type == TOKEN_DCOLON:
                if isinstance(node, SelfNode):
                    return res.failure(
                        B_SharpSyntaxError(
                            node.pos_start,
                            node.pos_end,
                            "SYN091",
                        )
                    )
                if isinstance(node, VariableAccessNode):
                    path_toks = [node.name]
                elif isinstance(node, ContainerAccessNode):
                    path_toks = list(node.path_toks)
                else:
                    return res.failure(
                        B_SharpSyntaxError(
                            node.pos_start,
                            node.pos_end,
                            "SYN090",
                        )
                    )
                while self.current_token.type == TOKEN_DCOLON:
                    res.register_forward()
                    self.forward()
                    if self.current_token.type != TOKEN_IDENTIFIER:
                        return res.failure(
                            B_SharpSyntaxError(
                                self.current_token.pos_start,
                                self.current_token.pos_end,
                                "SYN089",
                            )
                        )
                    path_toks.append(self.current_token)
                    res.register_forward()
                    self.forward()
                node = ContainerAccessNode(path_toks)

            else:
                break
        return res.success(node)

    def parse_index_or_slice(self, node):
        res = ParserResults()
        res.register_forward()
        self.forward()  # skip '['

        self._skip_newlines(res)

        start_node = None
        end_node = None
        is_slice = False

        if self.current_token.type == TOKEN_DOTDOT:
            is_slice = True
            res.register_forward()
            self.forward()  # skip '..'
            self._skip_newlines(res)
            end_node = res.register(self.expression())
            if res.error:
                return res
        else:
            expr = res.register(self.expression())
            if res.error:
                return res

            self._skip_newlines(res)

            if self.current_token.type == TOKEN_DOTDOT:
                is_slice = True
                start_node = expr
                res.register_forward()
                self.forward()  # skip '..'
                self._skip_newlines(res)
                if self.current_token.type != TOKEN_RBRACKET:
                    end_node = res.register(self.expression())
                    if res.error:
                        return res
            else:
                start_node = expr

        self._skip_newlines(res)

        if self.current_token.type != TOKEN_RBRACKET:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN053",
                )
            )

        rbracket_pos = self.current_token.pos_end
        res.register_forward()
        self.forward()

        if is_slice:
            return res.success(SliceNode(node, start_node, end_node, rbracket_pos))
        else:
            return res.success(IndexAccessNode(node, start_node))

    def finish_method_call(self, object_node, method_name_tok):
        res = ParserResults()
        arg_nodes = []
        res.register_forward()
        self.forward()  # skip '('

        self._skip_newlines(res)

        if self.current_token.type == TOKEN_RPAREN:
            rparen_pos = self.current_token.pos_end
            res.register_forward()
            self.forward()
            return res.success(
                MethodCallNode(object_node, method_name_tok, arg_nodes, rparen_pos)
            )

        arg_nodes.append(self._method_argument(res))
        if res.error:
            return res

        while self.current_token.type == TOKEN_COMMA:
            res.register_forward()
            self.forward()
            self._skip_newlines(res)
            arg_nodes.append(self._method_argument(res))
            if res.error:
                return res

        self._skip_newlines(res)

        if self.current_token.type != TOKEN_RPAREN:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN054",
                )
            )

        rparen_pos = self.current_token.pos_end
        res.register_forward()
        self.forward()
        return res.success(
            MethodCallNode(object_node, method_name_tok, arg_nodes, rparen_pos)
        )

    def _call_argument(self, res):
        """Parses one call argument: `value`, or `name = value`.

        Returns the (name_token | None, value_node) pair; a parse failure is
        left in `res`. The name is kept as a token so the interpreter can bind
        it to a parameter without pretending an assignment happened.
        """
        name_tok = None
        if (
            self.current_token.type == TOKEN_IDENTIFIER
            and self.token_index + 1 < len(self.tokens)
            and self.tokens[self.token_index + 1].type == TOKEN_EQUAL
        ):
            name_tok = self.current_token
            res.register_forward()
            self.forward()
            res.register_forward()
            self.forward()

        value_node = res.register(self.expression())
        if res.error:
            return None, None
        if self.current_token.type == TOKEN_ELLIPSIS:
            if name_tok is not None:
                # A named argument binds exactly one value.
                res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN100",
                        {"name": name_tok.value},
                    )
                )
                return None, None
            value_node = self._spread(res, value_node)
        return name_tok, value_node

    def _spread(self, res, value_node):
        """Wraps an argument followed by `...` in a SpreadNode."""
        ellipsis_tok = self.current_token
        res.register_forward()
        self.forward()
        return SpreadNode(value_node, ellipsis_tok)

    def _method_argument(self, res):
        """Parses one method-call argument: `value` or `value...`."""
        value_node = res.register(self.expression())
        if res.error:
            return None
        if self.current_token.type == TOKEN_ELLIPSIS:
            value_node = self._spread(res, value_node)
        return value_node

    def _param_default(self, res):
        """Parses an optional `= <expression>` parameter default.

        Returns the default node, or None when the parameter declares no
        default (or when the expression itself failed to parse, leaving the
        error in `res`).
        """
        if self.current_token.type != TOKEN_EQUAL:
            return None
        res.register_forward()
        self.forward()
        default_node = res.register(self.expression())
        if res.error:
            return None
        return default_node

    def finish_call(self, node_to_call):
        res = ParserResults()
        arg_nodes = []
        arg_names = []

        res.register_forward()
        self.forward()

        self._skip_newlines(res)

        if self.current_token.type == TOKEN_RPAREN:
            rparen_pos = self.current_token.pos_end
            res.register_forward()
            self.forward()
            return res.success(
                CallNode(node_to_call, arg_nodes, arg_names, pos_end=rparen_pos)
            )

        while True:
            name_tok, value_node = self._call_argument(res)
            if res.error:
                return res
            arg_names.append(name_tok)
            arg_nodes.append(value_node)

            if self.current_token.type != TOKEN_COMMA:
                break
            res.register_forward()
            self.forward()
            self._skip_newlines(res)

        self._skip_newlines(res)

        if self.current_token.type != TOKEN_RPAREN:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN055",
                )
            )

        rparen_pos = self.current_token.pos_end
        res.register_forward()
        self.forward()
        return res.success(
            CallNode(node_to_call, arg_nodes, arg_names, pos_end=rparen_pos)
        )

    def _parse_param(self, res, func_name_tok, seen_param_names, not_identifier_code):
        """Parses one parameter: `name [...] [: type] [= default]`.

        Returns (name_tok, type_tok, default_node, is_variadic); on failure
        the error is left in `res` (and None is returned). `name...`
        declares a variadic parameter: it collects every remaining
        positional argument into a List (a `T[]` when typed `: T`, where
        the type names each argument).
        """
        if self.current_token.type != TOKEN_IDENTIFIER:
            res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    not_identifier_code,
                )
            )
            return None

        param_name = self.current_token
        res.register_forward()
        self.forward()

        is_variadic = False
        if self.current_token.type == TOKEN_ELLIPSIS:
            is_variadic = True
            res.register_forward()
            self.forward()

        param_type = None
        if self.current_token.type == TOKEN_COLON:
            res.register_forward()
            self.forward()
            if self.current_token.type in (TOKEN_KEYWORD, TOKEN_IDENTIFIER):
                param_type = self.current_token
                res.register_forward()
                self.forward()
                param_type, err = self._parse_type_after_base(param_type)
                if err:
                    res.failure(err)
                    return None
                if resolve_type(param_type.value) is None:
                    res.failure(
                        B_SharpSyntaxError(
                            param_type.pos_start,
                            param_type.pos_end,
                            "SYN018",
                            {"type_name": param_type.value},
                        )
                    )
                    return None
            else:
                res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN061",
                    )
                )
                return None

        # Enforce mode demands parameter annotations; a variadic is exempt,
        # since B# has no "any" type for a heterogeneous `values...`.
        if self.file_config.enforce_types and param_type is None and not is_variadic:
            res.failure(
                B_SharpSyntaxError(
                    param_name.pos_start,
                    param_name.pos_end,
                    "SYN076",
                    {"param": param_name.value, "func": func_name_tok.value},
                )
            )
            return None

        if is_variadic and self.current_token.type == TOKEN_EQUAL:
            # With no arguments a variadic is simply empty.
            res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN099",
                    {"param": param_name.value},
                )
            )
            return None

        param_default = self._param_default(res)
        if res.error:
            return None

        if param_name.value in seen_param_names:
            if param_name.value == func_name_tok.value:
                res.failure(
                    ShadowingError(
                        param_name.pos_start,
                        param_name.pos_end,
                        param_name.value,
                        func_name_tok.value,
                    )
                )
                return None
            res.failure(
                B_SharpSyntaxError(
                    param_name.pos_start,
                    param_name.pos_end,
                    "SYN062",
                    {
                        "param_name": param_name.value,
                        "func_name": func_name_tok.value,
                    },
                )
            )
            return None
        seen_param_names.add(param_name.value)

        return param_name, param_type, param_default, is_variadic

    def fn_def(self):
        res = ParserResults()

        if not self.current_token.matches(
            TOKEN_KEYWORD, "fn"
        ) and not self.current_token.matches(TOKEN_KEYWORD, "function"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN056",
                )
            )

        res.register_forward()
        self.forward()

        # Name casting rule: anonymous functions are invalid
        if self.current_token.type == TOKEN_KEYWORD:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN057",
                )
            )

        if self.current_token.type != TOKEN_IDENTIFIER:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN058",
                )
            )

        var_name_tok = self.current_token
        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_LPAREN:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN059",
                )
            )

        res.register_forward()
        self.forward()
        arg_nodes = []
        seen_param_names = {var_name_tok.value}
        variadic_name = None

        self._skip_newlines(res)

        if self.current_token.type == TOKEN_RPAREN:
            res.register_forward()
            self.forward()
        else:
            param = self._parse_param(res, var_name_tok, seen_param_names, "SYN060")
            if res.error:
                return res
            arg_nodes.append(param[:3])
            if param[3]:
                variadic_name = param[0].value

            while self.current_token.type == TOKEN_COMMA:
                res.register_forward()
                self.forward()
                self._skip_newlines(res)

                # Parameters after a variadic are name-only: it takes every
                # remaining positional argument.
                param = self._parse_param(res, var_name_tok, seen_param_names, "SYN063")
                if res.error:
                    return res
                if param[3] and variadic_name is not None:
                    return res.failure(
                        B_SharpSyntaxError(
                            param[0].pos_start,
                            param[0].pos_end,
                            "SYN098",
                            {"param": variadic_name, "func": var_name_tok.value},
                        )
                    )
                arg_nodes.append(param[:3])
                if param[3]:
                    variadic_name = param[0].value

            self._skip_newlines(res)

            if self.current_token.type != TOKEN_RPAREN:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN063",
                    )
                )

            res.register_forward()
            self.forward()

        if self.file_config.enforce_types and self.current_token.type != TOKEN_ARROW:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN077",
                    {"func": var_name_tok.value},
                )
            )

        return_type_tok = None
        if self.current_token.type == TOKEN_ARROW:
            res.register_forward()
            self.forward()

            if self.current_token.type in (TOKEN_KEYWORD, TOKEN_IDENTIFIER):
                return_type_tok = self.current_token
                res.register_forward()
                self.forward()
                return_type_tok, err = self._parse_type_after_base(return_type_tok)
                if err:
                    return res.failure(err)
                if resolve_type(return_type_tok.value) is None:
                    return res.failure(
                        B_SharpSyntaxError(
                            return_type_tok.pos_start,
                            return_type_tok.pos_end,
                            "SYN064",
                            {"return_type": return_type_tok.value},
                        )
                    )
            else:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN065",
                    )
                )

        if self.current_token.type != TOKEN_LCURLY:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN066",
                )
            )

        body_node = res.register(self.block())
        if res.error:
            return res

        return res.success(
            FunctionDefNode(
                var_name_tok,
                arg_nodes,
                return_type_tok,
                body_node,
                variadic_name=variadic_name,
            )
        )

    def return_statement(self):
        res = ParserResults()

        if not self.current_token.matches(TOKEN_KEYWORD, "return"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN067",
                )
            )

        start_pos = self.current_token.pos_start.copy()
        end_pos = self.current_token.pos_end.copy()

        res.register_forward()
        self.forward()

        if self.current_token.type in (
            TOKEN_NEWLINE,
            TOKEN_SEMICOLON,
            TOKEN_RCURLY,
            TOKEN_EOF,
        ):
            return res.success(ReturnNode(None, start_pos, end_pos))

        first = res.register(self.expression())
        if res.error:
            return res

        # `return a, b` yields a tuple; `return a` stays a plain value.
        # The bare comma form is single-line only: after a comma the next
        # token must be an expression or the statement terminator
        # (trailing comma `return x,` -> 1-tuple). Multiline tuples
        # use parentheses: `return (a,\n b)`.
        if self.current_token.type == TOKEN_COMMA:
            elements = [first]
            while self.current_token.type == TOKEN_COMMA:
                res.register_forward()
                self.forward()
                if self.current_token.type in (
                    TOKEN_NEWLINE,
                    TOKEN_SEMICOLON,
                    TOKEN_RCURLY,
                    TOKEN_EOF,
                ):
                    break
                element = res.register(self.expression())
                if res.error:
                    return res
                elements.append(element)
            tuple_node = TupleNode(elements, start_pos, elements[-1].pos_end)
            return res.success(ReturnNode(tuple_node, start_pos, tuple_node.pos_end))

        return res.success(ReturnNode(first, start_pos, first.pos_end))

    def struct_def(self):
        res = ParserResults()

        if not self.current_token.matches(TOKEN_KEYWORD, "struct"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN070",
                )
            )

        res.register_forward()
        self.forward()

        if self.current_token.type == TOKEN_KEYWORD:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN057",
                )
            )

        if self.current_token.type != TOKEN_IDENTIFIER:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN071",
                )
            )

        name_tok = self.current_token
        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_LCURLY:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN072",
                )
            )

        res.register_forward()
        self.forward()

        self._skip_newlines(res)

        member_nodes = []
        while self.current_token.type != TOKEN_RCURLY:
            if self.current_token.type == TOKEN_EOF:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN036",
                    )
                )

            self._body_types.append("struct")
            try:
                stmt = res.register(self.statement())
            finally:
                self._body_types.pop()
            if res.error:
                return res
            # Only var/const allowed inside struct (C-style) – includes
            # MultiVariableAssignNode for `var a, b: Type`, also inside a
            # public/private block.
            fields = (
                stmt.member_nodes if isinstance(stmt, VisibilityBlockNode) else [stmt]
            )
            for field in fields:
                if not isinstance(field, (VariableAssignNode, MultiVariableAssignNode)):
                    return res.failure(
                        B_SharpSyntaxError(
                            field.pos_start,
                            field.pos_end,
                            "SYN073",
                        )
                    )
            member_nodes.append(stmt)

            self._skip_newlines(res)

        pos_end = self.current_token.pos_end
        res.register_forward()
        self.forward()

        return res.success(StructDefNode(name_tok, member_nodes, pos_end))

    def self_statement(self):
        """Parses a statement starting with `self`.

        Handles `self.member`, `self.member = expr`, and
        `self.member(args)`. Bare `self` parses to SelfNode (rejected at
        runtime as a non-value); `self::...` and `self = ...` are syntax
        errors here for a precise diagnostic.
        """
        res = ParserResults()
        self_tok = self.current_token
        res.register_forward()
        self.forward()

        if self.current_token.type == TOKEN_DCOLON:
            return res.failure(
                B_SharpSyntaxError(
                    self_tok.pos_start,
                    self.current_token.pos_end,
                    "SYN091",
                )
            )

        if self.current_token.type == TOKEN_EQUAL:
            return res.failure(
                B_SharpSyntaxError(
                    self_tok.pos_start,
                    self_tok.pos_end,
                    "SYN092",
                )
            )

        if self.current_token.type != TOKEN_DOT:
            return res.success(SelfNode(self_tok))

        res.register_forward()
        self.forward()
        if self.current_token.type != TOKEN_IDENTIFIER:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN052",
                )
            )
        member_tok = self.current_token
        res.register_forward()
        self.forward()

        access = SelfAccessNode(self_tok, member_tok)
        if self.current_token.type == TOKEN_LPAREN:
            node = res.register(self.finish_call(access))
            if res.error:
                return res
            return res.success(node)

        if self.current_token.type == TOKEN_EQUAL:
            res.register(self.forward())  # consume '='
            value_node = res.register(self.expression())
            if res.error:
                return res
            return res.success(SelfAssignNode(self_tok, member_tok, value_node))

        return res.success(access)

    def container_def(self):
        res = ParserResults()

        if not self.current_token.matches(TOKEN_KEYWORD, "container"):
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN070",
                )
            )

        # Placement: only top level or directly inside another container
        # body. Every other body (functions, control flow) is parsed via
        # block(), which raises _block_depth.
        if self._block_depth > 0:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN088",
                )
            )

        pos_start = self.current_token.pos_start
        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_IDENTIFIER:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN086",
                )
            )

        name_tok = self.current_token
        res.register_forward()
        self.forward()

        if self.current_token.type != TOKEN_LCURLY:
            return res.failure(
                B_SharpSyntaxError(
                    self.current_token.pos_start,
                    self.current_token.pos_end,
                    "SYN087",
                )
            )

        res.register_forward()
        self.forward()

        self._skip_newlines(res)

        # Free-form initialization region: any statements in source order.
        # Parsed directly (not via block()) so nested containers stay
        # legal as direct children.
        member_nodes = []
        while self.current_token.type != TOKEN_RCURLY:
            if self.current_token.type == TOKEN_EOF:
                return res.failure(
                    B_SharpSyntaxError(
                        self.current_token.pos_start,
                        self.current_token.pos_end,
                        "SYN036",
                    )
                )

            self._scope_depth += 1
            self._body_types.append("container")
            try:
                stmt = res.register(self.statement())
            finally:
                self._scope_depth -= 1
                self._body_types.pop()
            if res.error:
                return res
            member_nodes.append(stmt)

            self._skip_newlines(res)

        pos_end = self.current_token.pos_end
        res.register_forward()
        self.forward()

        return res.success(ContainerDefNode(name_tok, member_nodes, pos_start, pos_end))
