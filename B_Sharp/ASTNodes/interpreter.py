from B_Sharp.ASTNodes.parser import *
from B_Sharp.ASTNodes.parser import _RECERSION_HEADROOM_LIMIT
from B_Sharp import typesys as _typesys
from B_Sharp.CodeExecution.caller_macros import (
    get_config,
    commit_value,
    render_value,
    preprocess_pragmas,
)
from B_Sharp.ASTNodes.instances import String


def _is_true_builtin(value):
    """A language builtin (not a ForeignFunction bound by `extern`,
    which subclasses BuiltinFunction but belongs to its module)."""
    return isinstance(value, BuiltinFunction) and not hasattr(value, "c_func")


class RunTimeResult:
    def __init__(self):
        self.error = None
        self.value = None
        self.func_return_value = None
        self.should_break = False
        self.should_continue = False

    def register(self, res):
        if isinstance(res, RunTimeResult):
            if res.error:
                self.error = res.error
            if res.func_return_value is not None:
                self.func_return_value = res.func_return_value
            if res.should_break:
                self.should_break = True
            if res.should_continue:
                self.should_continue = True
            return res.value
        return res

    def success(self, value):
        self.value = value
        return self

    def success_return(self, value):
        self.func_return_value = value
        return self

    def success_break(self, value):
        self.value = value
        self.should_break = True
        return self

    def success_continue(self, value):
        self.value = value
        self.should_continue = True
        return self

    def failure(self, error):
        self.error = error
        return self


class Interpreter:
    def __init__(self, max_call_depth=500):
        self.max_call_depth = max_call_depth
        self.current_call_depth = 0
        self.loaded_modules = {}
        self.loading_modules = set()
        # Active `self` owners: ContainerScope entries pushed while a
        # container initializes or one of its methods executes, None
        # sentinels pushed for ordinary function calls so nested
        # functions do not inherit `self`.
        self._self_stack = []
        # Set while a container's direct definition statement executes:
        # (owner ContainerScope, member-exec Context) or None.
        self._member_def = None
        # True while this interpreter's outermost visit is running.
        self._visit_active = False

    def _cfg(self, node):
        """Per-file config for the module a node textually belongs to."""
        if node is None or node.pos_start is None:
            return DEFAULT_CONFIG
        return get_config(node.pos_start.file_name)

    def _inside_function(self, context):
        current = context
        while current is not None:
            if getattr(current, "in_function", False):
                return True
            current = current.parent
        return False

    def _inside_loop(self, context):
        cur = context
        while cur is not None:
            if getattr(cur, "in_loop", False):
                return True
            if getattr(cur, "in_function", False):
                return False
            cur = cur.parent

        return False

    def visit(self, node, context):
        method = getattr(
            self, f"visit_{type(node).__name__}", self.no_visit_method
        )
        if self._visit_active:
            # Nested visits dispatch directly (one host frame per level).
            return method(node, context)
        return self._visit_outermost(method, node, context)

    def _visit_outermost(self, method, node, context):
        """
        Runs the outermost visit of this interpreter with raised recursion
        headroom, and turns host recursion exhaustion into a B# error
        (RUN151) instead of a leaked traceback.
        """
        limit = sys.getrecursionlimit()
        if limit < _RECERSION_HEADROOM_LIMIT:
            sys.setrecursionlimit(_RECERSION_HEADROOM_LIMIT)
        self._visit_active = True
        try:
            return method(node, context)
        except RecursionError:
            return RunTimeResult().failure(
                RunTimeError(
                    getattr(node, "pos_start", None),
                    getattr(node, "pos_end", None),
                    "RUN151",
                )
            )
        finally:
            self._visit_active = False
            if limit < _RECERSION_HEADROOM_LIMIT:
                sys.setrecursionlimit(limit)

    def no_visit_method(self, node, context):
        return RunTimeResult().failure(
            RunTimeError(
                getattr(node, "pos_start", None),
                getattr(node, "pos_end", None),
                "RUN001",
                {"node_type": type(node).__name__},
            )
        )

    ################################################################
    # Visitors
    ################################################################

    def visit_NumberNode(self, node, context):
        # Precision never rounds computed values: literals keep full
        # IEEE payloads. Rounding happens only when a value comes to
        # rest (stored, returned, bound, compared, tested, displayed).
        value = node.token.value
        literal_type = getattr(node, "literal_type", None) or (
            "Float" if isinstance(value, float) else "Integer"
        )
        spec = _typesys.TYPES[literal_type]
        if spec.kind == _typesys.INT and not _typesys.fits_signed(value, spec.bits):
            # An integer literal that does not fit its own type is an
            # overflow (MTH001), not a silently wrapped value.
            return RunTimeResult().failure(
                BSharpMathError(node.pos_start, node.pos_end)
            )
        literal_value = NUMERIC_CLASSES[literal_type](value)
        if literal_value._payload_is_inf():
            # A float literal too large for its type (`1e999`, `1e39f`)
            # overflows like an oversized integer literal does.
            return RunTimeResult().failure(
                BSharpMathError(node.pos_start, node.pos_end)
            )
        return RunTimeResult().success(
            literal_value.set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def _negated_integer_literal(self, node, context):
        """Exact negation of an integer literal.

        The minimum value of a signed type (`-9223372036854775808`) is
        written as a positive literal followed by '-', and that literal
        is one bit wider than the type allows.  Negating the literal
        text keeps the minimum value usable; negating the already
        wrapped value would report a spurious overflow.

        Returns (handled, value, error).
        """
        sign, raw_node = signed_literal_parts(node.node)
        if not isinstance(raw_node, NumberNode):
            return False, None, None
        raw = raw_node.token.value
        if isinstance(raw, float):
            return False, None, None
        literal_type = getattr(raw_node, "literal_type", None) or "Integer"
        spec = _typesys.TYPES[literal_type]
        if spec.kind != _typesys.INT:
            return False, None, None
        value = -sign * int(raw)
        if not _typesys.fits_signed(value, spec.bits):
            return True, None, BSharpMathError(node.pos_start, node.pos_end)
        literal = (
            NUMERIC_CLASSES[literal_type](value)
            .set_context(context)
            .set_pos(node.pos_start, node.pos_end)
        )
        return True, literal, None

    def _narrow_literal_value(self, value, target_cls, node, context):
        """Converts a numeric-literal-produced value into a declared numeric
        type when it converts cleanly (annotation narrowing for
        reassignment and struct-field stores).

        Returns (converted_value, None), or (None, ASN005 error) when the
        literal cannot convert (callers fall back to the normal exact-type
        check, which reports the same error).
        """
        payload, reason = _typesys.context_literal(
            value.value,
            value.type_name in _typesys.FLOAT_TYPE_NAMES,
            target_cls.__name__,
        )
        if reason is not None:
            return None, AssignmentError(
                node.pos_start,
                node.pos_end,
                "ASN005",
                {
                    "actual_type": type_spelling(value),
                    "expected_type": class_spelling(target_cls),
                },
            )
        converted = target_cls(payload)
        converted.set_context(context).set_pos(node.pos_start, node.pos_end)
        return converted, None

    def _type_numeric_literal(self, num_node, target_name, context, decl_node):
        """Builds a signed numeric literal directly as the declared type.

        Kind-strict (`var x : Integer = 5`): an int literal is accepted
        only for Integer, a float literal only for Float. Anything else is
        an ASN005 assignment error.
        """
        sign, raw_node = signed_literal_parts(num_node)
        raw = raw_node.token.value
        signed_raw = sign * raw
        literal_type = getattr(raw_node, "literal_type", None) or (
            "Float" if isinstance(raw, float) else "Integer"
        )
        if literal_type == target_name:
            if _typesys.TYPES[target_name].kind == _typesys.INT and not (
                _typesys.fits_signed(
                    signed_raw, _typesys.TYPES[target_name].bits
                )
            ):
                # The literal is wider than the type it is declared with:
                # an overflow (MTH001), not a silently wrapped value.
                return None, BSharpMathError(num_node.pos_start, num_node.pos_end)
            payload = _typesys.normalize_payload(target_name, signed_raw)
            return self._finish_typed_literal(target_name, payload, num_node, context)
        is_float = literal_type in _typesys.FLOAT_TYPE_NAMES
        payload, reason = _typesys.context_literal(signed_raw, is_float, target_name)
        if reason is not None:
            return None, AssignmentError(
                decl_node.pos_start,
                decl_node.pos_end,
                "ASN005",
                {
                    "actual_type": literal_type,
                    "expected_type": target_name,
                },
            )
        return self._finish_typed_literal(target_name, payload, num_node, context)

    def _finish_typed_literal(self, target_name, payload, num_node, context):
        """Boxes an annotation-typed literal; a float literal that is too
        large for its declared type overflows (MTH001)."""
        value = NUMERIC_CLASSES[target_name](payload)
        if value._payload_is_inf():
            return None, BSharpMathError(num_node.pos_start, num_node.pos_end)
        return (
            value.set_context(context).set_pos(num_node.pos_start, num_node.pos_end),
            None,
        )

    def visit_BooleanNode(self, node, context):
        value = node.token.value == "true"
        return RunTimeResult().success(
            Boolean(value).set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_NoneNode(self, node, context):
        return RunTimeResult().success(
            Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_ListNode(self, node, context):
        res = RunTimeResult()
        list_of_elements = []

        for element_node in node.list_of_expressions:
            list_of_elements.append(res.register(self.visit(element_node, context)))

            if res.error:
                return res

        return res.success(
            List(list_of_elements)
            .set_context(context)
            .set_pos(node.pos_start, node.pos_end)
        )

    def visit_TupleNode(self, node, context):
        res = RunTimeResult()
        elements = []

        for element_node in node.tuple_of_expressions:
            value = res.register(self.visit(element_node, context))
            if res.error:
                return res
            # Full isolation: snapshot mutable List/Array elements (Fix 3 rule)
            if isinstance(value, (List, Array)):
                value = value.copy()
            elements.append(value)

        return res.success(
            Tuple(elements).set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_BinaryOpNode(self, node, context):
        # Left-associative chains (`1 + 2 + 3 + ...`) form a left spine of
        # BinaryOpNodes. Walk the spine iteratively so a long flat
        # expression does not consume one host stack frame per operator.
        spine = []
        current = node
        while isinstance(current, BinaryOpNode):
            spine.append(current)
            current = current.left_node

        res = RunTimeResult()
        left = res.register(self.visit(current, context))
        if res.error:
            return res

        for op_node in reversed(spine):
            # 'and'/'or' short-circuit: the right operand is only evaluated
            # when the result can still change.
            if op_node.op_token.type == TOKEN_KEYWORD and op_node.op_token.value in (
                "and",
                "or",
            ):
                self.visit_short_circuit(op_node, left, res, context)
                if res.error:
                    return res
                left = res.value
                continue

            right = res.register(self.visit(op_node.right_node, context))
            if res.error:
                return res

            result, error = self._apply_binary_op(op_node, left, right)
            if error:
                error.pos_start = op_node.pos_start
                error.pos_end = op_node.pos_end
                return res.failure(error)
            # No rounding mid-chain: the whole expression completes at
            # full precision (1.0/3.0*3.0 is 1.0). The node's config still
            # drives display (string-concat rendering).
            left = result.set_pos(op_node.pos_start, op_node.pos_end)

        return res.success(left)

    def _apply_binary_op(self, node, left, right):
        """Applies a non-short-circuit binary operator to evaluated operands.

        Returns (result, error).
        """
        node_cfg = self._cfg(node)

        if node.op_token.type in (
            TOKEN_EE,
            TOKEN_NOT_E,
            TOKEN_LT,
            TOKEN_GT,
            TOKEN_LTE,
            TOKEN_GTE,
        ) or (node.op_token.type == TOKEN_KEYWORD and node.op_token.value == "is"):
            # Comparisons judge the precision-owned values: operands
            # come to rest at N decimals first, so (0.1 + 0.2) == 0.3
            # is true and chains like 1.0/3.0*3.0 compare as 1.0.
            left = commit_value(left, node_cfg)
            right = commit_value(right, node_cfg)

        if node.op_token.type == TOKEN_PLUS:
            # Under a precision pragma, string concatenation keeps the
            # per-file rendering of the number operand ("n=" + 3.14159 -> "n=3.14").
            if (
                node_cfg.precision is not None
                and isinstance(left, String)
                and isinstance(right, NumericValue)
            ):
                right = String(render_value(right, node_cfg))
            result, error = left.addition(right)
        elif node.op_token.type == TOKEN_MINUS:
            result, error = left.subtraction(right)
        elif node.op_token.type == TOKEN_MUL:
            result, error = left.multiplication(right)
            if error and hasattr(right, "_reversed_multiplication"):
                result, error = right._reversed_multiplication(left)
        elif node.op_token.type == TOKEN_DIV:
            result, error = left.division(right)
        elif node.op_token.type == TOKEN_IDIV:
            result, error = left.integer_division(right)
        elif node.op_token.type == TOKEN_POWER:
            result, error = left.power(right)
        elif node.op_token.type == TOKEN_EE:
            result, error = left.is_equal(right)
        elif node.op_token.type == TOKEN_NOT_E:
            result, error = left.not_equal(right)
        elif node.op_token.type == TOKEN_LT:
            result, error = left.less_than(right)
        elif node.op_token.type == TOKEN_GT:
            result, error = left.greater_than(right)
        elif node.op_token.type == TOKEN_LTE:
            result, error = left.less_than_equal(right)
        elif node.op_token.type == TOKEN_GTE:
            result, error = left.greater_than_equal(right)
        elif node.op_token.type == TOKEN_MODULO:
            result, error = left.modulo_division(right)
        elif node.op_token.type == TOKEN_KEYWORD and node.op_token.value == "is":
            result, error = left.is_equal(right)
        else:
            result, error = None, RunTimeError(
                node.op_token.pos_start,
                node.op_token.pos_end,
                "RUN002",
                {"operator": node.op_token.value or node.op_token.type},
            )

        return result, error

    def visit_short_circuit(self, node, left, res, context):
        is_and = node.op_token.value == "and"

        if isinstance(left, Boolean):
            if is_and:
                if left.value:
                    right = res.register(self.visit(node.right_node, context))
                    if res.error:
                        return res
                    result, error = left.and_(right)
                else:
                    result, error = Boolean(False), None
            else:
                if left.value:
                    result, error = Boolean(True), None
                else:
                    right = res.register(self.visit(node.right_node, context))
                    if res.error:
                        return res
                    result, error = left.or_(right)
        else:
            # Symmetric operand validation: a non-Bool left operand reports
            # the same CMP002/CMP003 as a non-Bool right operand, regardless
            # of position (`5 and true` behaves like `true and 5`).
            code = "CMP002" if is_and else "CMP003"
            return res.failure(ComparisonError(node.pos_start, node.pos_end, code))

        if error:
            return res.failure(error)
        return res.success(result.set_pos(node.pos_start, node.pos_end))

    def visit_UnaryOpNode(self, node, context):
        res = RunTimeResult()

        if node.op_token.type == TOKEN_MINUS:
            handled, literal, literal_error = self._negated_integer_literal(
                node, context
            )
            if handled:
                if literal_error:
                    return res.failure(literal_error)
                return res.success(literal.set_pos(node.pos_start, node.pos_end))

        operand = res.register(self.visit(node.node, context))
        if res.error:
            return res

        if node.op_token.type == TOKEN_MINUS:
            if isinstance(operand, Inf):
                # Negating infinity flips its sign instead of falling
                # through the multiplication path.
                result, error = operand.negated(), None
            elif isinstance(operand, (NumericValue, List, Array)):
                if isinstance(operand, NumericValue):
                    neg_one = type(operand)(-1)
                    bad = None
                else:
                    neg_one = Integer(-1)
                    bad = self._first_unnegatable(operand)
                if bad is not None:
                    # Negating a list negates each element, so an element
                    # '-' rejects fails the same way it does bare (D005).
                    result, error = None, RunTimeError(
                        node.op_token.pos_start,
                        node.pos_end,
                        "RUN003",
                        {"operator": "-", "type_name": type_spelling(bad)},
                    )
                elif isinstance(operand, NumericValue):
                    result, error = operand.multiplication(neg_one)
                else:
                    result, error = self._negate_list(operand)
            else:
                result, error = None, RunTimeError(
                    node.op_token.pos_start,
                    node.pos_end,
                    "RUN003",
                    {"operator": "-", "type_name": type_spelling(operand)},
                )
        elif node.op_token.type == TOKEN_PLUS:
            # Unary '+' accepts exactly the operands unary '-' does (D004).
            if isinstance(operand, (Inf, NumericValue, List, Array)):
                result, error = operand, None
            else:
                result, error = None, RunTimeError(
                    node.op_token.pos_start,
                    node.pos_end,
                    "RUN003",
                    {"operator": "+", "type_name": type_spelling(operand)},
                )
        elif node.op_token.type == TOKEN_KEYWORD and node.op_token.value == "not":
            result, error = operand.not_()
        else:
            result, error = None, RunTimeError(
                node.op_token.pos_start,
                node.op_token.pos_end,
                "RUN004",
                {"operator": node.op_token.value},
            )

        if error:
            return res.failure(error)
        return res.success(result.set_pos(node.pos_start, node.pos_end))

    @classmethod
    def _negate_list(cls, collection):
        """Element-wise negation (nested lists recurse). Numeric elements
        are multiplied by -1 as before; Inf elements flip their sign, as
        bare `-inf` does. Returns (List, error)."""
        new_elements = []
        for element in collection.list_of_elements:
            if isinstance(element, Inf):
                res, error = element.negated(), None
            elif isinstance(element, (List, Array)):
                res, error = cls._negate_list(element)
            else:
                res, error = element.multiplication(Integer(-1))
            if error:
                return None, error
            new_elements.append(res)
        if isinstance(collection, Array):
            # A typed array stays a typed array, as with `array * -1`.
            return collection._new_array(new_elements), None
        return (
            List(new_elements)
            .set_context(collection.context)
            .set_pos(collection.pos_start, collection.pos_end),
            None,
        )

    @staticmethod
    def _first_unnegatable(collection):
        """The first element (searching nested lists) that unary '-'
        rejects, or None when every element can be negated."""
        pending = [collection]
        while pending:
            for element in pending.pop().list_of_elements:
                if isinstance(element, (List, Array)):
                    pending.append(element)
                elif not isinstance(element, (Inf, NumericValue)):
                    return element
        return None

    def visit_VariableAccessNode(self, node, context):
        result = RunTimeResult()
        var_name = node.name.value
        value, error = context.variables.set_pos(node.pos_start, node.pos_end).get(
            var_name
        )

        if error:
            # A bare container name is never a value — upgrade the lookup
            # miss to an explicit container-misuse error.
            if var_name in self._registry_for(context):
                return result.failure(
                    RunTimeError(
                        node.pos_start,
                        node.pos_end,
                        "RUN145",
                        {"name": var_name},
                    )
                )
            return result.failure(error)
        return result.success(value)

    def visit_VariableAssignNode(self, node, context):
        res = RunTimeResult()
        var_name = node.name.value

        if self._member_def is None and self._is_root_context(context):
            if var_name in self._registry_for(context):
                return res.failure(
                    AssignmentError(
                        node.pos_start,
                        node.pos_end,
                        "ASN001",
                        {"name": var_name},
                    )
                )

        is_implicit = node.value is None

        data_type_name = node.data_type.value if node.data_type else None
        data_type_class = resolve_type(data_type_name)

        if is_implicit:
            # Fallback per Docs/1_Common/2_data_types.md:136
            value = default_for_type(
                data_type_class,
                node.pos_start,
                node.pos_end,
                context,
                depth=max(1, array_depth(data_type_name)),
            )
        elif (
            isinstance(data_type_class, type)
            and issubclass(data_type_class, NumericValue)
            and is_signed_numeric_literal(node.value)
        ):
            # Annotation narrowing: `var x : Integer = 5` types the
            # literal when it converts cleanly, else ASN005.
            value, error = self._type_numeric_literal(
                node.value, data_type_class.__name__, context, node
            )
            if error:
                return res.failure(error)
        else:
            value = res.register(self.visit(node.value, context))
            if res.error:
                return res

        if (
            data_type_class
            and issubclass(data_type_class, Array)
            and isinstance(value, List)
        ):
            value = data_type_class(
                value.list_of_elements, depth=max(1, array_depth(data_type_name))
            )
            value.type_name = data_type_name
            value.set_context(context).set_pos(node.pos_start, node.pos_end)
            err = value._validate_all()
            if err:
                return res.failure(err)

        # Fix 3: alias bug — List/Array assignment must copy (deep) to avoid mutating original
        if isinstance(value, (List, Array)):
            value = value.copy()

        # Precision: a stored value comes to rest at N decimals, so
        # store and show always agree (commit_value copies; sources
        # are never mutated as a side effect).
        value = commit_value(value, self._cfg(node))

        val, error = context.variables.set_pos(node.pos_start, node.pos_end).define(
            name=var_name,
            data_type=data_type_class,
            value=value,
            is_const=node.is_const,
            type_spelling=data_type_name,
        )

        if error:
            return res.failure(error)
        return res.success(val)

    def visit_MultiVariableAssignNode(self, node, context):
        res = RunTimeResult()

        if self._member_def is None and self._is_root_context(context):
            registry = self._registry_for(context)
            for name_tok in node.names:
                if name_tok.value in registry:
                    return res.failure(
                        AssignmentError(
                            name_tok.pos_start,
                            name_tok.pos_end,
                            "ASN001",
                            {"name": name_tok.value},
                        )
                    )

        is_implicit = node.value is None

        data_type_name = node.data_type.value if node.data_type else None
        data_type_class = resolve_type(data_type_name)

        if is_implicit:
            # Fallback per Docs/1_Common/2_data_types.md:136
            value = default_for_type(
                data_type_class,
                node.names[0].pos_start,
                node.names[0].pos_end,
                context,
                depth=max(1, array_depth(data_type_name)),
            )
        elif (
            isinstance(data_type_class, type)
            and issubclass(data_type_class, NumericValue)
            and is_signed_numeric_literal(node.value)
        ):
            # Annotation narrowing for whole-value multi-binding
            # (`var a, b : Integer = 5`).
            value, error = self._type_numeric_literal(
                node.value, data_type_class.__name__, context, node
            )
            if error:
                return res.failure(error)
        else:
            value = res.register(self.visit(node.value, context))
            if res.error:
                return res

        if (
            data_type_class
            and issubclass(data_type_class, Array)
            and isinstance(value, List)
        ):
            value = data_type_class(
                value.list_of_elements, depth=max(1, array_depth(data_type_name))
            )
            value.type_name = data_type_name
            value.set_context(context).set_pos(node.pos_start, node.pos_end)
            err = value._validate_all()
            if err:
                return res.failure(err)

        # Precision: bound values come to rest at N decimals
        # (recurses into tuple/list elements for both paths below).
        value = commit_value(value, self._cfg(node))

        # Destructuring: `var a, b = f()` / `var a, b = (1, 2)` unpacks a
        # tuple RHS. A Tuple *annotation* (`var a, b : Tuple = t`) opts out
        # and binds the whole tuple to each name (legacy same-value path).
        unpack = isinstance(value, Tuple) and not (
            data_type_class is not None and issubclass(data_type_class, Tuple)
        )
        if unpack:
            if len(node.names) != len(value.elements):
                return res.failure(
                    AssignmentError(
                        node.pos_start,
                        node.pos_end,
                        "ASN007",
                        {
                            "expected": len(node.names),
                            "actual": len(value.elements),
                        },
                    )
                )
            last_val = None
            for idx, name_tok in enumerate(node.names):
                element = value.elements[idx]
                if isinstance(element, (List, Array)):
                    element = element.copy()
                val, error = context.variables.set_pos(
                    name_tok.pos_start, name_tok.pos_end
                ).define(
                    name=name_tok.value,
                    data_type=data_type_class,
                    value=element,
                    is_const=node.is_const,
                    type_spelling=data_type_name,
                )
                if error:
                    return res.failure(error)
                last_val = val
            return res.success(last_val)

        last_val = value
        for name_tok in node.names:
            var_name = name_tok.value
            assigned_value = value.copy() if isinstance(value, (List, Array)) else value
            val, error = context.variables.set_pos(
                name_tok.pos_start, name_tok.pos_end
            ).define(
                name=var_name,
                data_type=data_type_class,
                value=assigned_value,
                is_const=node.is_const,
                type_spelling=data_type_name,
            )
            if error:
                return res.failure(error)
            last_val = val

        return res.success(last_val)

    def visit_VariableReassignNode(self, node, context):
        res = RunTimeResult()
        var_name = node.name.value

        value = res.register(self.visit(node.value, context))
        if res.error:
            return res

        declared_type, err = context.variables.get_type(
            var_name, node.pos_start, node.pos_end
        )
        if err:
            return res.failure(err)

        if (
            isinstance(declared_type, type)
            and issubclass(declared_type, NumericValue)
            and is_signed_numeric_literal(node.value)
            and isinstance(value, NumericValue)
            and type(value) is not declared_type
        ):
            # Annotation narrowing for reassignment (`x = 5` where
            # `x : Integer`), mirroring declarations. On failure the
            # assign() below reports the same ASN005.
            converted, conv_err = self._narrow_literal_value(
                value, declared_type, node, context
            )
            if conv_err is None:
                value = converted

        if (
            declared_type
            and issubclass(declared_type, Array)
            and isinstance(value, List)
        ):
            current, cur_err = context.variables.get(
                var_name, node.pos_start, node.pos_end
            )
            if cur_err:
                return res.failure(cur_err)
            depth = current.depth if isinstance(current, Array) else 1
            type_name = current.type_name if isinstance(current, Array) else None
            value = declared_type(value.list_of_elements, depth=depth)
            value.type_name = type_name
            value.set_context(context).set_pos(node.pos_start, node.pos_end)
            val_err = value._validate_all()
            if val_err:
                return res.failure(val_err)

        # Fix 3: reassignment alias — copy List/Array to keep variable independence
        if isinstance(value, (List, Array)):
            value = value.copy()

        value = commit_value(value, self._cfg(node))

        val, error = context.variables.set_pos(node.pos_start, node.pos_end).assign(
            name=var_name, value=value
        )

        if error:
            return res.failure(error)
        return res.success(val)

    def visit_IfNode(self, node, context):
        res = RunTimeResult()

        for condition, expression in node.cases:
            condition_value = res.register(self.visit(condition, context))
            if res.error:
                return res
            if res.should_break or res.should_continue:
                return res
            if res.func_return_value is not None:
                return res

            # Conditions test the precision-owned value (0.1 + 0.2 - 0.3
            # is 0.0 at precision 2, hence falsy).
            condition_value = commit_value(condition_value, self._cfg(node))
            if condition_value.true_():
                # Leaking: `var` inside `if` must be visible outside (no new Context)
                expression_value = res.register(self.visit(expression, context))
                if res.error:
                    return res
                if res.should_break or res.should_continue:
                    return res
                if res.func_return_value is not None:
                    return res
                return res.success(expression_value)

        if node.else_case:
            else_value = res.register(self.visit(node.else_case, context))
            if res.error:
                return res
            if res.should_break or res.should_continue:
                return res
            if res.func_return_value is not None:
                return res
            return res.success(else_value)

        return res.success(
            Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_StatementsNode(self, node, context):
        res = RunTimeResult()
        last_value = Empty().set_context(context)

        for stmt in node.statement_nodes:
            try:
                stmt_res = self.visit(stmt, context)
            except RecursionError:
                # Report at the innermost statement that can still handle
                # it, so the diagnostic points at the offending line.
                return res.failure(
                    RunTimeError(stmt.pos_start, stmt.pos_end, "RUN151")
                )
            value = res.register(stmt_res)
            if res.error:
                return res
            if res.func_return_value is not None:
                return res
            if res.should_break or res.should_continue:
                return res
            last_value = value

        # A statement's yielded value comes to rest (REPL echo, tests,
        # and the next stage all see the precision-owned value).
        last_value = commit_value(last_value, self._cfg(node))
        return res.success(last_value)

    def visit_StringNode(self, node, context):
        return RunTimeResult().success(
            String(node.token.value)
            .set_context(context)
            .set_pos(node.pos_start, node.pos_end)
        )

    def visit_CharNode(self, node, context):
        return RunTimeResult().success(
            Char(node.token.value)
            .set_context(context)
            .set_pos(node.pos_start, node.pos_end)
        )

    def visit_CastNode(self, node, context):
        res = RunTimeResult()
        value = res.register(self.visit(node.value_node, context))
        if res.error:
            return res
        target = node.type_tok.value
        if target == "String":
            # Strings render with the calling file's config (precision
            # pragma), exactly like __to_String.
            if isinstance(value, String):
                converted = value
            elif isinstance(value, Char):
                converted = String(value.value)
            elif isinstance(value, ErrorInstance):
                try:
                    converted = String(
                        value.error.as_string()
                        if hasattr(value.error, "as_string")
                        else str(value)
                    )
                except Exception:
                    converted = String(str(value))
            else:
                converted = String(render_value(value, self._cfg(node)))
            return res.success(
                converted.set_context(context).set_pos(node.pos_start, node.pos_end)
            )
        converted, error = convert_scalar(value, target, node.pos_start, node.pos_end)
        if error:
            return res.failure(error)
        return res.success(
            converted.set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_IncrementNode(self, node, context):
        res = RunTimeResult()

        var_name = node.var_name_tok.value
        val, error = context.variables.set_pos(node.pos_start, node.pos_end).get(
            var_name
        )

        if error:
            return res.failure(error)

        if not isinstance(val, NumericValue) or not val._is_int_kind:
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN005",
                )
            )

        val_cls = type(val)
        old_num = int(val.value)
        new_num = old_num + 1 if node.op_tok.type == TOKEN_INC else old_num - 1
        if not _typesys.fits_signed(
            new_num, _typesys.TYPES[val.type_name].bits
        ):
            # The increment leaves the variable's type range: an
            # overflow (MTH001), not a silently wrapped value.
            return res.failure(BSharpMathError(node.pos_start, node.pos_end))
        new_val = (
            val_cls(new_num).set_context(context).set_pos(node.pos_start, node.pos_end)
        )

        _, assign_err = context.variables.set_pos(node.pos_start, node.pos_end).assign(
            var_name, new_val
        )
        if assign_err:
            return res.failure(assign_err)

        return res.success(
            val_cls(old_num if node.is_postfix else new_num)
            .set_context(context)
            .set_pos(node.pos_start, node.pos_end)
        )

    def visit_WhileNode(self, node, context):
        res = RunTimeResult()

        while True:
            cond_val = res.register(self.visit(node.condition_node, context))
            if res.error:
                return res
            if res.should_break or res.should_continue:
                # The condition is evaluated in the enclosing context (the
                # loop contributes no in_loop scope of its own), so a
                # break/continue raised here was validated by an enclosing
                # loop and propagates to it. Same rule as the do-while
                # condition (visit_DoNode).
                return res
            if res.func_return_value is not None:
                return res

            cond_val = commit_value(cond_val, self._cfg(node))
            if not cond_val.true_():
                break

            body_context = BodyScopeContext(
                context, context, in_function=context.in_function
            )
            val = res.register(self.visit(node.body_node, body_context))
            if res.error:
                return res
            if res.func_return_value is not None:
                return res

            if res.should_break:
                res.should_break = False
                break

            if res.should_continue:
                res.should_continue = False
                continue

        return res.success(
            Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_DoNode(self, node, context):
        res = RunTimeResult()
        while True:
            body_ctx = BodyScopeContext(
                context, context, in_function=context.in_function
            )
            val = res.register(self.visit(node.body_node, body_ctx))
            if res.error:
                return res
            if res.func_return_value is not None:
                return res
            if res.should_break:
                res.should_break = False
                break
            if res.should_continue:
                res.should_continue = False
            cond_val = res.register(self.visit(node.condition_node, context))
            if res.error:
                return res
            if res.should_break or res.should_continue:
                return res
            if res.func_return_value is not None:
                return res
            cond_val = commit_value(cond_val, self._cfg(node))
            if not cond_val.true_():
                break
        return res.success(
            Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_ForNode(self, node, context):
        res = RunTimeResult()

        loop_context = Context(
            "<for>",
            context,
            node.pos_start,
            in_function=context.in_function,
            in_loop=True,
        )

        def run_update():
            """Evaluate the update expression under header-flag rules.

            Returns "done" when the loop must stop here (error set, or a
            return/break that the caller propagates or exits on), else
            "next" to continue with the condition test.
            """
            res.register(self.visit(node.update_node, loop_context))
            if res.error or res.func_return_value is not None:
                return "done"
            if res.should_break:
                # Validated by this loop's own header context: exit the loop.
                res.should_break = False
                return "done"
            if res.should_continue:
                # Update already ran: fall through to the condition test.
                res.should_continue = False
            return "next"

        res.register(self.visit(node.init_node, loop_context))
        if res.error:
            return res
        if res.func_return_value is not None:
            return res
        if res.should_break:
            # Validated by this loop's own header context: the loop never
            # runs its first iteration.
            res.should_break = False
            return res.success(
                Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
            )
        if res.should_continue:
            # A continue in the initializer proceeds to the condition test.
            res.should_continue = False

        while True:
            cond_val = res.register(self.visit(node.condition_node, loop_context))
            if res.error:
                return res
            if res.func_return_value is not None:
                return res
            if res.should_break:
                # Validated by this loop's own header context: exit the loop.
                res.should_break = False
                break
            if res.should_continue:
                # A continue in the condition skips the body: it runs the
                # update, then the condition is tested again.
                res.should_continue = False
                if run_update() == "done":
                    if res.error or res.func_return_value is not None:
                        return res
                    break
                continue

            cond_val = commit_value(cond_val, self._cfg(node))
            if not cond_val.true_():
                break

            body_context = BodyScopeContext(
                loop_context, context, in_function=loop_context.in_function
            )
            val = res.register(self.visit(node.body_node, body_context))
            if res.error:
                return res
            if res.func_return_value is not None:
                return res

            if res.should_break:
                res.should_break = False
                break

            if res.should_continue:
                res.should_continue = False

            if run_update() == "done":
                if res.error or res.func_return_value is not None:
                    return res
                break

        return res.success(
            Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_FunctionDefNode(self, node, context):
        res = RunTimeResult()

        func_name = node.var_name_tok.value
        body_node = node.body_node
        arg_nodes = node.arg_nodes
        return_type_tok = node.return_type_tok

        # A function defined directly in a container body is a method owned
        # by that container. It closes over the definition-site scope (so
        # bare names never implicitly see container members) and binds
        # `self` to its owner at call time. Its binding is immutable.
        container_owner = None
        func_is_const = False
        if (
            self._member_def is not None
            and self._member_def[1] is context
            and isinstance(node, FunctionDefNode)
        ):
            container_owner = self._member_def[0]
            func_is_const = True
        elif self._member_def is None and self._is_root_context(context):
            if func_name in self._registry_for(context):
                return res.failure(
                    AssignmentError(
                        node.var_name_tok.pos_start,
                        node.var_name_tok.pos_end,
                        "ASN001",
                        {"name": func_name},
                    )
                )

        func_value = Function(
            name=func_name,
            body_node=body_node,
            arg_nodes=arg_nodes,
            return_type_tok=return_type_tok,
            variadic_name=getattr(node, "variadic_name", None),
            parent_context=(
                container_owner.definition_context
                if container_owner is not None
                else context
            ),
            container_owner=container_owner,
        ).set_pos(node.pos_start, node.pos_end)

        # F1: if promised return type, body must guarantee a `return <value>` on
        # all paths. `-> Empty` is a procedure: falling off the end is the
        # intended completion, so no explicit return is demanded.
        if func_value.return_type is not None and func_value.return_type is not Empty:

            def _always_returns(n):
                if isinstance(n, ReturnNode):
                    return n.node_to_return is not None
                if isinstance(n, IfNode):
                    # all branches must always return and else must exist
                    if n.else_case is None:
                        return False
                    for _, expr in n.cases:
                        if not _always_returns(expr):
                            return False
                    if not _always_returns(n.else_case):
                        return False
                    return True
                if isinstance(n, StatementsNode):
                    for s in n.statement_nodes:
                        if _always_returns(s):
                            return True
                    return False
                if isinstance(n, WhileNode):
                    return False
                if isinstance(n, ForNode):
                    return False
                if isinstance(n, TryCatchNode):
                    if not _always_returns(n.try_body):
                        return False
                    for catch in n.catch_nodes:
                        if not _always_returns(catch.body_node):
                            return False
                    return True
                if isinstance(n, DoNode):
                    return False
                return False

            if not _always_returns(body_node):
                return res.failure(
                    B_SharpSyntaxError(
                        node.var_name_tok.pos_start,
                        node.var_name_tok.pos_end,
                        "RUN028",
                        {
                            "func_name": func_name,
                            "return_type": class_spelling(func_value.return_type),
                        },
                    )
                )

        # Emit warnings for unreachable code after return (for any function)
        def _always_returns_for_unreachable(n):
            if isinstance(n, ReturnNode):
                return n.node_to_return is not None or True  # any return dominates
            if isinstance(n, IfNode):
                if n.else_case is None:
                    return False
                for _, expr in n.cases:
                    if not _always_returns_for_unreachable(expr):
                        return False
                return _always_returns_for_unreachable(n.else_case)
            if isinstance(n, StatementsNode):
                for s in n.statement_nodes:
                    if _always_returns_for_unreachable(s):
                        return True
                return False
            if isinstance(n, TryCatchNode):
                if not _always_returns_for_unreachable(n.try_body):
                    return False
                for catch in n.catch_nodes:
                    if not _always_returns_for_unreachable(catch.body_node):
                        return False
                return True
            if isinstance(n, WhileNode):
                return False
            if isinstance(n, ForNode):
                return False
            if isinstance(n, DoNode):
                return False
            return False

        def _emit_unreachable(stmts):
            if isinstance(stmts, StatementsNode):
                seen_return = False
                for s in stmts.statement_nodes:
                    if seen_return:
                        try:
                            w = UnreachableCodeWarning(
                                s.pos_start,
                                s.pos_end,
                                func_name,
                            )
                            print(w, end="", file=sys.stderr)
                        except Exception:
                            pass
                    # check if this statement always returns
                    if _always_returns_for_unreachable(s):
                        seen_return = True
                    # recurse into nested blocks for internal unreachable
                    if isinstance(s, IfNode):
                        for _, expr in s.cases:
                            _emit_unreachable(expr)
                        if s.else_case:
                            _emit_unreachable(s.else_case)
                    elif isinstance(s, WhileNode):
                        _emit_unreachable(s.body_node)
                    elif isinstance(s, ForNode):
                        _emit_unreachable(s.body_node)
                    elif isinstance(s, TryCatchNode):
                        _emit_unreachable(s.try_body)
                        for c in s.catch_nodes:
                            _emit_unreachable(c.body_node)
                    elif isinstance(s, StatementsNode):
                        _emit_unreachable(s)

        try:
            _emit_unreachable(body_node)
        except Exception:
            pass

        val, error = context.variables.set_pos(node.pos_start, node.pos_end).define(
            name=func_name,
            data_type=Function,
            value=func_value,
            is_const=func_is_const,
        )

        if error:
            return res.failure(error)

        return res.success(func_value)

    def _expand_spread(self, spread_node, context):
        """Evaluates `expr...`; succeeds with the Python list of elements
        to pass as separate positional arguments."""
        res = RunTimeResult()
        value = res.register(self.visit(spread_node.node, context))
        if res.error:
            return res
        if isinstance(value, Tuple):
            return res.success(list(value.elements))
        if isinstance(value, (List, Array)):
            return res.success(list(value.list_of_elements))
        return res.failure(
            RunTimeError(
                spread_node.pos_start,
                spread_node.pos_end,
                "RUN156",
                {"type_name": type_spelling(value)},
            )
        )

    def visit_CallNode(self, node, context):
        res = RunTimeResult()

        inner = node.node_to_call
        if isinstance(inner, VariableAccessNode):
            if inner.name.value in self._registry_for(context):
                return res.failure(
                    RunTimeError(
                        node.pos_start,
                        node.pos_end,
                        "RUN148",
                        {"name": inner.name.value},
                    )
                )

        value_to_call = res.register(self.visit(node.node_to_call, context))
        if res.error:
            return res

        if not isinstance(value_to_call, (Function, BuiltinFunction, StructDefinition)):
            callee = node.node_to_call
            if isinstance(callee, (VariableAccessNode, ContainerAccessNode)):
                # A named callee: report the name the user wrote.
                return res.failure(
                    RunTimeError(
                        node.pos_start,
                        node.pos_end,
                        "RUN006",
                        {"name": str(callee)},
                    )
                )
            # Any other expression: describe the value, not the AST.
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN152",
                    {"type_name": type_spelling(value_to_call)},
                )
            )

        args = []
        arg_names = []
        arg_is_literal = []
        for i, arg_node in enumerate(node.arg_nodes):
            if isinstance(arg_node, SpreadNode):
                # `xs...` passes each element as its own positional
                # argument; spread elements are values, never literals.
                elements = res.register(self._expand_spread(arg_node, context))
                if res.error:
                    return res
                args.extend(elements)
                arg_names.extend([None] * len(elements))
                arg_is_literal.extend([False] * len(elements))
                continue
            arg_val = res.register(self.visit(arg_node, context))
            if res.error:
                return res
            args.append(arg_val)
            arg_names.append(node.arg_names[i])
            # Numeric literal arguments may narrow into declared numeric
            # parameter / field types (see Function.execute). Signed
            # literals (`-128`) count as literals.
            arg_is_literal.append(is_signed_numeric_literal(arg_node))

        if isinstance(value_to_call, BuiltinFunction):
            # Builtins declare no parameters, so they take positional
            # arguments only.
            for name_tok in arg_names:
                if name_tok is not None:
                    return res.failure(
                        RunTimeError(
                            name_tok.pos_start,
                            name_tok.pos_end,
                            "RUN142",
                            {
                                "func_name": value_to_call.name,
                                "param": name_tok.value,
                            },
                        )
                    )
            value_to_call.set_context(context)
            value_to_call.pos_start = node.pos_start
            value_to_call.pos_end = node.pos_end
            result = res.register(
                value_to_call.execute(
                    args, self, call_pos_start=node.pos_start, call_pos_end=node.pos_end
                )
            )
            if res.error:
                return res
            return res.success(result)

        if isinstance(value_to_call, StructDefinition):
            # Field defaults are evaluated during construction and may
            # construct further structs (`struct P { var x = P() }`), so
            # construction counts against the same call-depth limit.
            if self.current_call_depth >= self.max_call_depth:
                return res.failure(
                    RunTimeError(
                        node.pos_start,
                        node.pos_end,
                        "RUN007",
                    )
                )
            self.current_call_depth += 1
            try:
                instance, err = value_to_call.instantiate(
                    self,
                    args,
                    arg_names,
                    node.pos_start,
                    node.pos_end,
                    arg_is_literal,
                )
            finally:
                self.current_call_depth -= 1
            if err:
                return res.failure(err)
            return res.success(
                instance.set_pos(node.pos_start, node.pos_end).set_context(context)
            )

        if self.current_call_depth >= self.max_call_depth:
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN007",
                )
            )

        self.current_call_depth += 1
        # Bind `self` for the callee: its owning container for methods, a
        # None sentinel for ordinary functions so nested functions never
        # inherit an enclosing method's `self`.
        self._self_stack.append(getattr(value_to_call, "container_owner", None))
        try:
            return_value = res.register(
                value_to_call.execute(
                    args,
                    self,
                    arg_names=arg_names,
                    call_pos_start=node.pos_start,
                    call_pos_end=node.pos_end,
                    arg_is_literal=arg_is_literal,
                )
            )
        finally:
            self._self_stack.pop()
            self.current_call_depth -= 1

        if res.error:
            return res

        return res.success(return_value)

    def visit_ReturnNode(self, node, context):
        res = RunTimeResult()

        if not self._inside_function(context):
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN008",
                )
            )

        if node.node_to_return:
            return_val = res.register(self.visit(node.node_to_return, context))
            if res.error:
                return res
            if is_signed_numeric_literal(node.node_to_return):
                # A literal in return position may narrow into a declared
                # numeric return type (see Function.execute). The value is
                # freshly built by visit_NumberNode, so marking it is safe.
                try:
                    return_val._from_literal = True
                except AttributeError:
                    pass
        else:
            return_val = (
                Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
            )

        return_val = commit_value(return_val, self._cfg(node))
        return res.success_return(return_val)

    def visit_PropertyAccessNode(self, node, context):
        res = RunTimeResult()
        obj = res.register(self.visit(node.node, context))
        if res.error:
            return res

        _property = node.property_name_token.value
        pos = node.pos_start, node.pos_end

        # ErrorInstance exposes caught error properties: name, details, line, file, type
        if isinstance(obj, ErrorInstance):
            prop_val = obj.get_property(_property)
            if prop_val is not None:
                return res.success(prop_val.set_context(context).set_pos(*pos))
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN009",
                    {"property": _property},
                )
            )

        # Unified size API: both .length and .size work on every
        # sized builtin type (String, List, Array, Tuple).
        sized_types = (List, Array, String, Tuple)
        if isinstance(obj, sized_types) and _property in ("length", "size"):
            if isinstance(obj, String):
                size = len(obj.value)
            elif isinstance(obj, Tuple):
                size = len(obj.elements)
            else:
                size = len(obj.list_of_elements)
            return res.success(Integer(size).set_context(context).set_pos(*pos))

        if isinstance(obj, StructInstance):
            private_err = obj.private_field_error(
                _property, node.pos_start, node.pos_end
            )
            if private_err:
                return res.failure(private_err)
            field_val, err = obj.get_field(_property, node.pos_start, node.pos_end)
            if err:
                return res.failure(
                    RunTimeError(
                        node.pos_start,
                        node.pos_end,
                        "RUN097",
                        {"property": _property, "struct_name": obj.struct_name},
                    )
                )
            return res.success(field_val.set_pos(*pos))

        # Typed arrays must be checked before base Array/List (they subclass
        # both). Every array reports the same name.
        if isinstance(obj, Array):
            type_name = "Array"
        elif isinstance(obj, Tuple):
            type_name = "Tuple"
        elif isinstance(obj, List):
            type_name = "List"
        elif isinstance(obj, String):
            type_name = "String"
        elif isinstance(obj, Char):
            type_name = "Char"
        elif isinstance(obj, NumericValue):
            type_name = obj.type_name
        elif isinstance(obj, Boolean):
            type_name = "Bool"
        elif isinstance(obj, Empty):
            type_name = "Empty"
        elif isinstance(obj, NaN):
            type_name = "NaN"
        elif isinstance(obj, Inf):
            type_name = "Inf"
        elif isinstance(obj, (Function, BuiltinFunction)):
            type_name = "Function"
        else:
            type_name = type_spelling(obj)

        if _property == "type":
            return res.success(String(type_name).set_context(context).set_pos(*pos))

        expected = "'length' or 'size'" if isinstance(obj, sized_types) else "'type'"
        return res.failure(
            RunTimeError(
                node.pos_start,
                node.pos_end,
                "RUN010",
                {"property": _property, "type_name": type_name},
            )
        )

    def visit_IndexAccessNode(self, node, context):
        res = RunTimeResult()
        obj = res.register(self.visit(node.node, context))
        if res.error:
            return res

        index = res.register(self.visit(node.index_node, context))
        if res.error:
            return res

        if isinstance(obj, Tuple):
            i, err = self._require_int(index, node)
            if err:
                return res.failure(err)
            element, err = obj.get_at(i, node.pos_start, node.pos_end)
            if err:
                return res.failure(err)
            return res.success(element.set_pos(node.pos_start, node.pos_end))

        if isinstance(obj, (List, Array)):
            i, err = self._require_int(index, node)
            if err:
                return res.failure(err)

            if i < 0:
                i += len(obj.list_of_elements)
            if i < 0 or i >= len(obj.list_of_elements):
                return res.failure(
                    RunTimeError(
                        node.pos_start,
                        node.pos_end,
                        "RUN011",
                    )
                )

            element = obj.list_of_elements[i]
            return res.success(element.set_pos(node.pos_start, node.pos_end))

        if isinstance(obj, String):
            i, err = self._require_int(index, node)
            if err:
                return res.failure(err)

            if i < 0:
                i += len(obj.value)
            if i < 0 or i >= len(obj.value):
                return res.failure(
                    RunTimeError(
                        node.pos_start,
                        node.pos_end,
                        "RUN011",
                    )
                )
            return res.success(
                Char(obj.value[i])
                .set_context(context)
                .set_pos(node.pos_start, node.pos_end)
            )

        return res.failure(
            RunTimeError(
                node.pos_start,
                node.pos_end,
                "RUN012",
            )
        )

    def visit_IndexAssignNode(self, node, context):
        res = RunTimeResult()
        # target is an IndexAccess chain: root[i1][i2]...[in]
        target = node.target

        index_nodes = []
        cursor = target
        while isinstance(cursor, IndexAccessNode):
            index_nodes.append(cursor.index_node)
            cursor = cursor.node
        index_nodes.reverse()

        if not index_nodes:
            # Defensive: parser only builds index chains for assignment
            return res.failure(RunTimeError(node.pos_start, node.pos_end, "RUN014"))

        container = res.register(self.visit(cursor, context))
        if res.error:
            return res

        # Walk intermediate levels; missing/none rows auto-vivify
        for idx_node in index_nodes[:-1]:
            idx_val = res.register(self.visit(idx_node, context))
            if res.error:
                return res
            container = res.register(
                self._assign_step(container, idx_val, idx_node, context)
            )
            if res.error:
                return res

        index_val = res.register(self.visit(index_nodes[-1], context))
        if res.error:
            return res
        value = res.register(self.visit(node.value_node, context))
        if res.error:
            return res
        # Precision: the stored element comes to rest at N decimals.
        value = commit_value(value, self._cfg(node))

        if isinstance(container, Tuple):
            return res.failure(RunTimeError(node.pos_start, node.pos_end, "RUN139"))

        if isinstance(container, (List, Array)):
            i, err = self._require_int(index_val, node)
            if err:
                return res.failure(err)
            # assign_at handles negative wrap, dynamic growth, and const check
            _, err = container.assign_at(i, value)
            if err:
                return res.failure(err)
            return res.success(value.set_pos(node.pos_start, node.pos_end))

        if isinstance(container, String):
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN013",
                )
            )

        return res.failure(
            RunTimeError(
                node.pos_start,
                node.pos_end,
                "RUN014",
            )
        )

    def _assign_step(self, container, idx_val, idx_node, context):
        """Resolves one intermediate level of an index-assign chain.

        Missing rows and `none` slots auto-vivify (fresh row objects);
        non-indexable slots fail with RUN013/RUN014. Reads never vivify.
        """
        res = RunTimeResult()

        if isinstance(container, Tuple):
            return res.failure(
                RunTimeError(idx_node.pos_start, idx_node.pos_end, "RUN139")
            )

        if isinstance(container, (List, Array)):
            i, err = self._require_int(idx_val, idx_node)
            if err:
                return res.failure(err)
            n = len(container.list_of_elements)
            if i < 0:
                i += n
            if i < 0:
                return res.failure(
                    RunTimeError(idx_node.pos_start, idx_node.pos_end, "RUN011")
                )
            if i >= n:
                return self._vivify_slot(container, i, idx_node, context)
            slot = container.list_of_elements[i]
            if isinstance(slot, (List, Array)):
                return res.success(slot)
            if isinstance(slot, Empty):
                return self._vivify_slot(container, i, idx_node, context)
            if isinstance(slot, String):
                return res.failure(
                    RunTimeError(idx_node.pos_start, idx_node.pos_end, "RUN013")
                )
            return res.failure(
                RunTimeError(idx_node.pos_start, idx_node.pos_end, "RUN014")
            )

        if isinstance(container, String):
            return res.failure(
                RunTimeError(idx_node.pos_start, idx_node.pos_end, "RUN013")
            )
        return res.failure(RunTimeError(idx_node.pos_start, idx_node.pos_end, "RUN014"))

    def _vivify_slot(self, parent, i, idx_node, context):
        """Grows `parent` at index `i` with a fresh empty row and returns it."""
        res = RunTimeResult()

        if isinstance(parent, Array):
            row = parent.fresh_row()
            if row is None:
                # depth-1 typed array holds scalars: cannot nest into it
                return res.failure(
                    RunTimeError(idx_node.pos_start, idx_node.pos_end, "RUN014")
                )
        else:
            row = List([])
        row.set_pos(idx_node.pos_start, idx_node.pos_end).set_context(context)

        _, err = parent.assign_at(i, row)
        if err:
            return res.failure(err)
        # Re-read: typed assign_at stores an independent copy of the row
        return res.success(parent.list_of_elements[i])

    def _resolve_slice_bounds(self, node, context, res, length):
        """Evaluates optional slice endpoints.

        Negative values wrap Python-style; out-of-range values clamp into
        [0, length]. Returns (start, end) or (None, None) after registering
        a failure on `res`.
        """
        start = 0
        if node.start_node is not None:
            start_val = res.register(self.visit(node.start_node, context))
            if res.error:
                return None, None
            start, err = self._require_int(start_val, node, "Slice start")
            if err:
                res.failure(err)
                return None, None
        else:
            start = 0

        end = length
        if node.end_node is not None:
            end_val = res.register(self.visit(node.end_node, context))
            if res.error:
                return None, None
            end, err = self._require_int(end_val, node, "Slice end")
            if err:
                res.failure(err)
                return None, None

        if start < 0:
            start += length
        if end < 0:
            end += length
        start = max(0, min(start, length))
        end = max(0, min(end, length))
        if start > end:
            start = end
        return start, end

    def visit_SliceNode(self, node, context):
        res = RunTimeResult()
        obj = res.register(self.visit(node.node, context))
        if res.error:
            return res

        if isinstance(obj, Tuple):
            length = len(obj.elements)
            start, end = self._resolve_slice_bounds(node, context, res, length)
            if res.error:
                return res
            return res.success(
                Tuple(obj.elements[start:end])
                .set_context(context)
                .set_pos(node.pos_start, node.pos_end)
            )

        if isinstance(obj, (List, Array)):
            length = len(obj.list_of_elements)
            start, end = self._resolve_slice_bounds(node, context, res, length)
            if res.error:
                return res

            sliced = obj.list_of_elements[start:end]
            # Deep copy nested List/Array elements for full isolation
            deep_sliced = []
            for el in sliced:
                if isinstance(el, (List, Array)):
                    deep_sliced.append(el.copy())
                else:
                    deep_sliced.append(el)
            if isinstance(obj, Array):
                result = obj._new_array(deep_sliced)
            else:
                result = List(deep_sliced)
            return res.success(
                result.set_context(context).set_pos(node.pos_start, node.pos_end)
            )

        if isinstance(obj, String):
            length = len(obj.value)
            start, end = self._resolve_slice_bounds(node, context, res, length)
            if res.error:
                return res

            return res.success(
                String(obj.value[start:end])
                .set_context(context)
                .set_pos(node.pos_start, node.pos_end)
            )

        return res.failure(
            RunTimeError(
                node.pos_start,
                node.pos_end,
                "RUN015",
            )
        )

    def _load_module(self, node, res, file_path, importer_context=None):
        """Lexes, parses and executes a module exactly once.

        Returns the module's root Context (registered in loaded_modules)
        or None after registering a failure on `res`.
        """
        if file_path in self.loaded_modules:
            return self.loaded_modules[file_path]

        if not os.path.exists(file_path):
            err = RunTimeError(
                node.pos_start,
                node.pos_end,
                "RUN016",
                {"file_path": file_path},
            )
            err.phase = "frontend"
            res.failure(err)
            return None

        try:
            with open(file_path, "r", encoding="utf-8-sig") as f:
                script = f.read()
        except Exception as e:
            err = RunTimeError(
                node.pos_start,
                node.pos_end,
                "RUN017",
                {"file_path": file_path},
            )
            err.phase = "frontend"
            res.failure(err)
            return None

        from B_Sharp.lexer import Lexer

        lexer = Lexer(file_path, script)
        tokens, lexer_error = lexer.tokenize()
        if lexer_error:
            lexer_error.phase = "frontend"
            res.failure(lexer_error)
            return None

        tokens, module_cfg, macro_error = preprocess_pragmas(tokens, file_path)
        if macro_error:
            macro_error.phase = "frontend"
            res.failure(macro_error)
            return None

        module_parser = Parser(tokens, file_config=module_cfg)
        try:
            ast = module_parser.parser()
        except ParseDepthExceeded:
            depth_err = B_SharpSyntaxError(
                tokens[-1].pos_start,
                tokens[-1].pos_end,
                "RUN027",
                {"file_path": file_path},
            )
            depth_err.phase = "frontend"
            ast = ParserResults().failure(depth_err)
        if ast.error:
            ast.error.phase = "frontend"
            res.failure(ast.error)
            return None

        # The module gets its own isolated root scope: it can neither see
        # nor shadow the importer's globals.
        import_context = Context(file_path, is_program_root=True)
        register_builtins(import_context)
        if importer_context is not None:
            # Singleton containers live in one program-global registry so
            # an imported module's containers initialize once and stay
            # visible by qualified name without rerunning on re-import.
            import_context.container_registry = self._registry_for(
                importer_context
            )

        self.loading_modules.add(file_path)
        interpreter = Interpreter()
        interpreter.loaded_modules = self.loaded_modules
        interpreter.loading_modules = self.loading_modules
        try:
            result = interpreter.visit(ast.node, import_context)
        finally:
            self.loading_modules.discard(file_path)

        if result.error:
            res.failure(result.error)
            return None

        self.loaded_modules[file_path] = import_context
        return import_context

    def _module_exports(self, module_context):
        """Names exported by a module: everything it defines itself.

        Builtins and names the module itself imported are excluded, so
        two modules sharing a dependency never re-export its names.
        """
        imported = getattr(module_context, "imported_names", {})
        return {
            name: entry
            for name, entry in module_context.variables.variables.items()
            if not _is_true_builtin(entry["value"])
            and name not in imported
        }

    def visit_ImportNode(self, node, context):
        res = RunTimeResult()
        file_path = node.module_to_import
        symbols_to_import = node.symbols  # None or list of names

        if file_path in self.loading_modules:
            return res.failure(
                CircularImportError(
                    node.pos_start,
                    node.pos_end,
                    file_path,
                )
            )

        module_context = self._load_module(node, res, file_path, context)
        if module_context is None:
            return res

        exports = self._module_exports(module_context)

        # Two-pass: validate every requested symbol before injecting any,
        # so a failure never leaves partially imported state.
        if symbols_to_import is not None:
            missing = [s for s in symbols_to_import if s not in exports]
            if missing:
                return res.failure(
                    RunTimeError(
                        node.pos_start,
                        node.pos_end,
                        "RUN020",
                        {"file_path": file_path},
                    )
                )
            selected = {s: exports[s] for s in symbols_to_import}
        else:
            selected = exports

        # Inject copies of the entries through define(), so existing local
        # variables, consts, and builtins are protected from overwrite and
        # the importer never shares mutable binding state with the module.
        # Binding a name in the importer is a rest point: quantize under the
        # IMPORTER's precision config. commit_value is pure, so the module's
        # own stored objects are never touched.
        imported_names = getattr(context, "imported_names", None)
        for name, entry in selected.items():
            # Re-importing a name from the same module is a no-op: the
            # binding already exists and keeps its current value.
            if (
                imported_names is not None
                and imported_names.get(name) == file_path
                and name in context.variables.variables
            ):
                continue
            value = commit_value(entry["value"], self._cfg(node))
            if hasattr(value, "copy") and isinstance(value, (List, Array)):
                value = value.copy()
            _, error = context.variables.set_pos(node.pos_start, node.pos_end).define(
                name=name,
                data_type=entry["type"],
                value=value,
                is_const=entry["is_const"],
            )
            if error:
                return res.failure(error)
            if imported_names is not None:
                imported_names[name] = file_path

        return res.success(
            Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_NaNNode(self, node, context):
        res = RunTimeResult()
        return res.success(
            NaN().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_InfinityNode(self, node, context):
        return RunTimeResult().success(
            Inf().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def _require_int(self, value, node, label="Index"):
        """Converts a runtime integer (Integer) to a
        Python int.

        Booleans and floats are rejected; fixed-width integers pass
        through. Returns (int, None) or (None, error).
        """
        if not isinstance(value, NumericValue) or not value._is_int_kind:
            return None, RunTimeError(
                node.pos_start,
                node.pos_end,
                "RUN021",
                {"label": label},
            )
        return int(value.value), None

    def visit_MethodCallNode(self, node, context):
        res = RunTimeResult()
        obj = res.register(self.visit(node.object_node, context))
        if res.error:
            return res

        method_name = node.method_name_tok.value
        args = []
        for arg in node.arg_nodes:
            if isinstance(arg, SpreadNode):
                elements = res.register(self._expand_spread(arg, context))
                if res.error:
                    return res
                args.extend(elements)
                continue
            arg_val = res.register(self.visit(arg, context))
            if res.error:
                return res
            args.append(arg_val)

        if isinstance(obj, Tuple):
            return res.failure(RunTimeError(node.pos_start, node.pos_end, "RUN139"))

        if not isinstance(obj, (List, Array)):
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN022",
                    {"method": method_name, "type_name": type_spelling(obj)},
                )
            )

        arities = {
            "push": (1, 2),
            "append": (1, 1),
            "swap": (2, 2),
            "delete": (1, 1),
            "drop": (2, 2),
        }
        if method_name not in arities:
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN022",
                    {"method": method_name, "type_name": type_spelling(obj)},
                )
            )

        lo, hi = arities[method_name]
        if not (lo <= len(args) <= hi):
            expected = str(lo) if lo == hi else f"{lo} to {hi}"
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN023",
                    {"method": method_name, "expected": expected, "actual": len(args)},
                )
            )

        # All mutating methods operate on the SAME list/array object.
        # Only 'drop' returns a value: the extracted slice as a new List.
        if method_name == "push":
            index = None
            if len(args) == 2:
                index, err = self._require_int(args[1], node)
                if err:
                    return res.failure(err)
            _, error = obj.push(args[0], index)
        elif method_name == "append":
            _, error = obj.append(args[0])
        elif method_name == "swap":
            index, err = self._require_int(args[1], node)
            if err:
                return res.failure(err)
            _, error = obj.swap(args[0], index)
        elif method_name == "delete":
            index, err = self._require_int(args[0], node)
            if err:
                return res.failure(err)
            _, error = obj.delete(index)
        else:  # drop
            start, err = self._require_int(args[0], node, "Slice start")
            if err:
                return res.failure(err)
            end, err = self._require_int(args[1], node, "Slice end")
            if err:
                return res.failure(err)
            removed, error = obj.drop(start, end)
            if error:
                return res.failure(error)
            return res.success(
                removed.set_context(context).set_pos(node.pos_start, node.pos_end)
            )

        if error:
            return res.failure(error)
        return res.success(
            Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_PassNode(self, node, context):
        return RunTimeResult().success(
            Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_BreakNode(self, node, context):
        res = RunTimeResult()
        if not self._inside_loop(context):
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN024",
                )
            )
        res.should_break = True
        res.value = Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        return res

    def visit_ContinueNode(self, node, context):
        res = RunTimeResult()
        if not self._inside_loop(context):
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN025",
                )
            )
        res.should_continue = True
        res.value = Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
        return res

    def visit_TryCatchNode(self, node, context):
        res = RunTimeResult()
        res.register(self.visit(node.try_body, context))

        if res.error is None:
            if res.func_return_value is not None:
                return res
            if res.should_break or res.should_continue:
                return res
            return res.success(
                Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
            )

        caught_error = res.error
        res.error = None

        for catch_node in node.catch_nodes:
            err_type_name = catch_node.exception.value
            err_type_class = ERROR_TYPE_MAP.get(err_type_name)

            if err_type_class is None:
                continue

            if not isinstance(caught_error, err_type_class):
                continue

            err_var_tok = catch_node.exception_var

            if err_var_tok is not None:
                error_instance = (
                    ErrorInstance(caught_error)
                    .set_pos(err_var_tok.pos_start, err_var_tok.pos_end)
                    .set_context(context)
                )

                catch_context = Context(
                    display_name=f"<catch {err_type_name}>",
                    parent=context,
                    parent_entry_pos=catch_node.pos_start,
                    in_function=context.in_function,
                    in_loop=context.in_loop,
                )

                _, define_err = catch_context.variables.set_pos(
                    err_var_tok.pos_start, err_var_tok.pos_end
                ).define(
                    name=err_var_tok.value,
                    data_type=None,
                    value=error_instance,
                    is_const=False,
                )
                if define_err:
                    return res.failure(define_err)

                catch_res = res.register(
                    self.visit(catch_node.body_node, catch_context)
                )
            else:
                catch_res = res.register(self.visit(catch_node.body_node, context))

            if res.error:
                return res
            if res.func_return_value is not None:
                return res
            if res.should_break or res.should_continue:
                return res
            return res.success(
                Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
            )

        return res.failure(caught_error)

    def visit_StructDefNode(self, node, context):
        res = RunTimeResult()
        struct_name = node.name.value
        in_container_member = (
            self._member_def is not None and self._member_def[1] is context
        )
        if not in_container_member and self._member_def is None:
            if self._is_root_context(context):
                if struct_name in self._registry_for(context):
                    return res.failure(
                        AssignmentError(
                            node.pos_start,
                            node.pos_end,
                            "ASN001",
                            {"name": struct_name},
                        )
                    )
        struct_def = StructDefinition(
            name=struct_name,
            member_nodes=node.member_nodes,
            parent_context=(
                self._member_def[0].definition_context
                if in_container_member
                else context
            ),
        ).set_pos(node.pos_start, node.pos_end)

        _, error = context.variables.set_pos(node.pos_start, node.pos_end).define(
            name=struct_name,
            data_type=StructDefinition,
            value=struct_def,
            is_const=True,
        )
        if error:
            return res.failure(error)

        return res.success(struct_def)

    ################################################################
    # Containers
    ################################################################

    def _registry_for(self, context):
        """Program-global container registry, anchored at the root context.

        The dict is shared with imported modules (see _load_module) so a
        container initializes exactly once per program, and persists across
        REPL lines via the shared root context.
        """
        root = context
        while getattr(root, "parent", None) is not None:
            root = root.parent
        registry = getattr(root, "container_registry", None)
        if registry is None:
            registry = {}
            root.container_registry = registry
        return registry

    @staticmethod
    def _is_root_context(context):
        """True for program/module roots (never for function/loop/block scopes)."""
        return bool(getattr(context, "is_program_root", False)) or (
            getattr(context, "parent", None) is None
            and getattr(context, "container_scope", None) is None
        )

    def _unregister_container_tree(self, registry, qualified):
        """Removes a container and its nested children (failed init)."""
        prefix = qualified + "::"
        for key in [k for k in registry if k == qualified or k.startswith(prefix)]:
            del registry[key]

    def _resolve_container_path(self, path_toks, registry):
        """Resolves `A::B::member` to (owner_scope, member_name, entry).

        Every intermediate segment must be a nested container; the final
        segment must be an ordinary member. Returns
        (None, None, None, error) on failure.
        """
        first = path_toks[0]
        scope = registry.get(first.value)
        if scope is None:
            return None, None, None, RunTimeError(
                first.pos_start, first.pos_end, "RUN146", {"name": first.value}
            )
        for tok in path_toks[1:-1]:
            child = scope.children.get(tok.value)
            if (
                child is not None
                and getattr(child, "visibility", "public") == "private"
                and not self._inside_container(scope)
            ):
                return None, None, None, self._private_member_error(scope, tok)
            if child is None:
                if tok.value in scope.members.variables:
                    return None, None, None, RunTimeError(
                        tok.pos_start, tok.pos_end, "RUN146", {"name": tok.value}
                    )
                return None, None, None, RunTimeError(
                    tok.pos_start,
                    tok.pos_end,
                    "RUN147",
                    {"member": tok.value, "container": scope.qualified_name},
                )
            scope = child
        last = path_toks[-1]
        if last.value in scope.children:
            return None, None, None, RunTimeError(
                last.pos_start,
                last.pos_end,
                "RUN145",
                {"name": scope.child_qualified(last.value)},
            )
        entry = scope.members.variables.get(last.value)
        if entry is None:
            return None, None, None, RunTimeError(
                last.pos_start,
                last.pos_end,
                "RUN147",
                {"member": last.value, "container": scope.qualified_name},
            )
        if entry.get("visibility", "public") == "private" and not self._inside_container(
            scope
        ):
            return None, None, None, self._private_member_error(scope, last)
        return scope, last.value, entry, None

    def visit_ExternNodeBlock(self, node, context):
        """Loads the C library and binds every declared function as a
        const ForeignFunction. Every symbol is looked up before any is
        bound, so a misspelt name fails at the `extern` line."""
        from B_Sharp.CodeExecution.__ffi import (
            CallbackType,
            ForeignFunction,
            load_library,
        )

        res = RunTimeResult()
        if not self._cfg(node).ffi:
            return res.failure(
                RunTimeError(node.pos_start, node.pos_end, "RUN164", {})
            )

        file_name = node.pos_start.file_name
        base_dir = None
        if file_name and os.path.isfile(file_name):
            base_dir = os.path.dirname(os.path.abspath(file_name))
        library = load_library(node.library, base_dir)
        if library is None:
            return res.failure(
                RunTimeError(
                    node.pos_start, node.pos_end, "RUN161", {"library": node.library}
                )
            )

        callbacks = {
            cb.name_tok.value: CallbackType(
                cb.name_tok.value,
                [(p.value, t) for p, t in cb.params],
                cb.return_type,
            )
            for cb in node.callbacks
        }
        bound = []
        for fn in node.functions:
            name = fn.name_tok.value
            try:
                c_func = getattr(library, name)
            except AttributeError:
                return res.failure(
                    RunTimeError(
                        fn.pos_start,
                        fn.pos_end,
                        "RUN163",
                        {"name": name, "library": node.library},
                    )
                )
            foreign = ForeignFunction(
                name,
                c_func,
                [(p.value, t) for p, t in fn.params],
                fn.return_type,
                callbacks,
            )
            bound.append((fn, foreign))

        for fn, foreign in bound:
            foreign.set_context(context)
            _, error = context.variables.set_pos(fn.pos_start, fn.pos_end).define(
                name=fn.name_tok.value, data_type=None, value=foreign, is_const=True
            )
            if error:
                return res.failure(error)
        return res.success(Empty().set_context(context))

    def visit_VisibilityBlockNode(self, node, context):
        """Struct body: define the fields, then mark the new ones.

        (Container bodies unpack these blocks in visit_ContainerDefNode.)
        """
        res = RunTimeResult()
        table = context.variables.variables
        before = set(table)
        for member in node.member_nodes:
            res.register(self.visit(member, context))
            if res.error:
                return res
        for name in [n for n in table if n not in before]:
            table[name]["visibility"] = node.visibility
        return res.success(Empty().set_context(context))

    @staticmethod
    def _flatten_visibility(member_nodes):
        """Yields (member, visibility) for a container body, unpacking
        `public`/`private` blocks; members outside one are public."""
        for member in member_nodes:
            if isinstance(member, VisibilityBlockNode):
                for inner in member.member_nodes:
                    yield inner, member.visibility
            else:
                yield member, "public"

    def _inside_container(self, scope):
        """True when the running code belongs to `scope` or to a container
        nested in it: its methods, its init code, nested containers."""
        current = self._self_stack[-1] if self._self_stack else None
        while current is not None:
            if current is scope:
                return True
            current = current.parent_scope
        return False

    def _private_member_error(self, scope, tok):
        return RunTimeError(
            tok.pos_start,
            tok.pos_end,
            "RUN157",
            {"member": tok.value, "container": scope.qualified_name},
        )

    def _current_self_scope(self, node):
        """Innermost owning container for `self`, or (None, error)."""
        if not self._self_stack or self._self_stack[-1] is None:
            return None, RunTimeError(node.pos_start, node.pos_end, "RUN149", {})
        return self._self_stack[-1], None

    def _assign_container_member(self, scope, member_name, value_node, node, context):
        """Shared `Container::m = v` / `self.m = v` write path."""
        res = RunTimeResult()
        if member_name in scope.children:
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN145",
                    {"name": scope.child_qualified(member_name)},
                )
            )
        entry = scope.members.variables.get(member_name)
        if entry is None:
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN147",
                    {"member": member_name, "container": scope.qualified_name},
                )
            )
        if entry.get("kind") in (ContainerScope.FUNC, ContainerScope.STRUCT):
            return res.failure(
                ModificationError(
                    node.pos_start,
                    node.pos_end,
                    "MOD005",
                    {"member": member_name, "container": scope.qualified_name},
                )
            )
        val = res.register(self.visit(value_node, context))
        if res.error:
            return res
        declared = entry["type"]
        if (
            isinstance(declared, type)
            and issubclass(declared, NumericValue)
            and is_signed_numeric_literal(value_node)
            and isinstance(val, NumericValue)
            and type(val) is not declared
        ):
            converted, conv_err = self._narrow_literal_value(
                val, declared, value_node, context
            )
            if conv_err is None:
                val = converted
        # A stored list is a copy, like every other list store (D002).
        if isinstance(val, (List, Array)):
            val = val.copy()
        val = commit_value(val, self._cfg(node))
        assigned, err = scope.members.set_pos(
            node.pos_start, node.pos_end
        ).assign(member_name, val)
        if err:
            return res.failure(err)
        return res.success(assigned)

    def visit_ContainerDefNode(self, node, context):
        res = RunTimeResult()
        name = node.name.value

        if self._member_def is not None:
            # Nested container: direct child of another container body.
            parent_scope = self._member_def[0]
            definition_context = parent_scope.definition_context
            if (
                name in parent_scope.children
                or name in parent_scope.members.variables
            ):
                return res.failure(
                    AssignmentError(
                        node.name.pos_start,
                        node.name.pos_end,
                        "ASN001",
                        {"name": name},
                    )
                )
            qualified = parent_scope.child_qualified(name)
            registry = self._registry_for(definition_context)
            if qualified in registry:
                return res.failure(
                    AssignmentError(
                        node.name.pos_start,
                        node.name.pos_end,
                        "ASN001",
                        {"name": name},
                    )
                )
        else:
            # Top level: parser enforces placement; recheck here as backstop.
            if not self._is_root_context(context):
                return res.failure(
                    B_SharpSyntaxError(node.pos_start, node.pos_end, "SYN088")
                )
            parent_scope = None
            definition_context = context
            registry = self._registry_for(context)
            if name in registry or name in context.variables.variables:
                return res.failure(
                    AssignmentError(
                        node.name.pos_start,
                        node.name.pos_end,
                        "ASN001",
                        {"name": name},
                    )
                )
            qualified = name

        new_scope = ContainerScope(
            name,
            qualified,
            parent_scope,
            definition_context.variables,
            node.pos_start,
            node.pos_end,
        )
        new_scope.definition_context = definition_context
        exec_ctx = Context(
            f"<container {qualified}>",
            parent=definition_context,
            container_scope=new_scope,
        )
        new_scope.init_context = exec_ctx

        # Register before init so self-qualified refs resolve during init.
        registry[qualified] = new_scope
        if parent_scope is not None:
            parent_scope.children[name] = new_scope

        self._self_stack.append(new_scope)
        try:
            for stmt, visibility in self._flatten_visibility(node.member_nodes):
                if isinstance(stmt, ContainerDefNode):
                    saved = self._member_def
                    self._member_def = (new_scope, exec_ctx)
                    try:
                        r = self.visit(stmt, definition_context)
                    finally:
                        self._member_def = saved
                    if r.error:
                        res.failure(r.error)
                        break
                    new_scope.children[stmt.name.value].visibility = visibility
                elif isinstance(
                    stmt,
                    (
                        VariableAssignNode,
                        MultiVariableAssignNode,
                        FunctionDefNode,
                        StructDefNode,
                    ),
                ):
                    before = set(exec_ctx.variables.variables.keys())
                    saved = self._member_def
                    self._member_def = (new_scope, exec_ctx)
                    try:
                        r = self.visit(stmt, exec_ctx)
                    finally:
                        self._member_def = saved
                    if r.error:
                        res.failure(r.error)
                        break
                    if isinstance(stmt, VariableAssignNode):
                        kind = (
                            ContainerScope.CONST
                            if stmt.is_const
                            else ContainerScope.DATA
                        )
                    elif isinstance(stmt, MultiVariableAssignNode):
                        kind = (
                            ContainerScope.CONST
                            if stmt.is_const
                            else ContainerScope.DATA
                        )
                    elif isinstance(stmt, FunctionDefNode):
                        kind = ContainerScope.FUNC
                    else:
                        kind = ContainerScope.STRUCT
                    for key in [
                        k for k in exec_ctx.variables.variables.keys() if k not in before
                    ]:
                        if (
                            key in new_scope.children
                            or key in new_scope.members.variables
                        ):
                            res.failure(
                                AssignmentError(
                                    stmt.pos_start,
                                    stmt.pos_end,
                                    "ASN001",
                                    {"name": key},
                                )
                            )
                            break
                        entry = exec_ctx.variables.variables.pop(key)
                        entry["kind"] = kind
                        entry["visibility"] = visibility
                        new_scope.members.variables[key] = entry
                    if res.error:
                        break
                else:
                    r = self.visit(stmt, exec_ctx)
                    if r.error:
                        res.failure(r.error)
                        break
                    if r.func_return_value is not None:
                        res.failure(
                            RunTimeError(
                                stmt.pos_start,
                                stmt.pos_end,
                                "RUN008",
                                {},
                            )
                        )
                        break
            else:
                return res.success(
                    Empty().set_context(context).set_pos(node.pos_start, node.pos_end)
                )
        finally:
            self._self_stack.pop()

        # Failed init: never expose a seemingly-initialized container.
        self._unregister_container_tree(registry, qualified)
        if parent_scope is not None:
            parent_scope.children.pop(name, None)
        return res

    def visit_ContainerAccessNode(self, node, context):
        res = RunTimeResult()
        _, _, entry, err = self._resolve_container_path(
            node.path_toks, self._registry_for(context)
        )
        if err:
            return res.failure(err)
        return res.success(entry["value"])

    def visit_ContainerAssignNode(self, node, context):
        res = RunTimeResult()
        scope, member_name, _, err = self._resolve_container_path(
            node.path_toks, self._registry_for(context)
        )
        if err:
            return res.failure(err)
        return self._assign_container_member(
            scope, member_name, node.value_node, node, context
        )

    def visit_SelfNode(self, node, context):
        # Bare `self` is never a value.
        return RunTimeResult().failure(
            RunTimeError(node.pos_start, node.pos_end, "RUN150", {})
        )

    def visit_SelfAccessNode(self, node, context):
        res = RunTimeResult()
        scope, err = self._current_self_scope(node)
        if err:
            return res.failure(err)
        member = node.member_tok.value
        if member in scope.children:
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN145",
                    {"name": scope.child_qualified(member)},
                )
            )
        entry = scope.members.variables.get(member)
        if entry is None:
            return res.failure(
                RunTimeError(
                    node.pos_start,
                    node.pos_end,
                    "RUN147",
                    {"member": member, "container": scope.qualified_name},
                )
            )
        return res.success(entry["value"])

    def visit_SelfAssignNode(self, node, context):
        res = RunTimeResult()
        scope, err = self._current_self_scope(node)
        if err:
            return res.failure(err)
        return self._assign_container_member(
            scope, node.member_tok.value, node.value_node, node, context
        )

    def visit_PropertyAssignNode(self, node, context):
        res = RunTimeResult()
        obj = res.register(self.visit(node.target, context))
        if res.error:
            return res

        val = res.register(self.visit(node.value, context))
        if res.error:
            return res

        # --- Struct type immutability: cannot modify struct definition itself ---
        if isinstance(obj, StructDefinition):
            struct_name = getattr(obj, "name", "struct")
            return res.failure(
                ModificationError(
                    node.pos_start,
                    node.pos_end,
                    "MOD003",
                    {"name": struct_name},
                )
            )

        if isinstance(obj, StructInstance):
            private_err = obj.private_field_error(
                node.property_name.value, node.pos_start, node.pos_end
            )
            if private_err:
                return res.failure(private_err)
            if isinstance(node.target, CallNode):
                prop_name = node.property_name.value
                return res.failure(
                    ModificationError(
                        node.pos_start,
                        node.pos_end,
                        "MOD004",
                        {"property": prop_name},
                    )
                )
            prop_name = node.property_name.value
            declared = obj.field_type(prop_name)
            if (
                isinstance(declared, type)
                and issubclass(declared, NumericValue)
                and is_signed_numeric_literal(node.value)
                and isinstance(val, NumericValue)
                and type(val) is not declared
            ):
                # Annotation narrowing for struct-field stores
                # (`p.x = 5` where `x : Integer`).
                converted, conv_err = self._narrow_literal_value(
                    val, declared, node, context
                )
                if conv_err is None:
                    val = converted
            # A stored list is a copy, like every other list store (D002).
            if isinstance(val, (List, Array)):
                val = val.copy()
            # Precision: the stored field comes to rest at N decimals.
            val = commit_value(val, self._cfg(node))
            assigned_val, err = obj.set_field(
                prop_name, val, node.pos_start, node.pos_end
            )
            if err:
                if isinstance(err, AssignmentError) and err.error_code == "ASN002":
                    return res.failure(
                        RunTimeError(
                            node.pos_start,
                            node.pos_end,
                            "RUN097",
                            {"property": prop_name, "struct_name": obj.struct_name},
                        )
                    )
                return res.failure(err)
            return res.success(assigned_val)

        # Only struct fields can be assigned through '.'; built-in
        # properties such as `.length` are read-only.
        return res.failure(
            RunTimeError(
                node.pos_start,
                node.pos_end,
                "RUN153",
                {
                    "property": node.property_name.value,
                    "type_name": type_spelling(obj),
                },
            )
        )
