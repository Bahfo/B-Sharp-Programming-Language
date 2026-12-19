import sys
import time

from B_Sharp.Errors.errors import RunTimeError
from B_Sharp.ASTNodes.instances import *


class BuiltinFunction:
    def __init__(self, name, func):
        self.name = name
        self.func = func
        self.pos_start = None
        self.pos_end = None

    def set_pos(self, pos_start=None, pos_end=None):
        self.pos_start = pos_start
        self.pos_end = pos_end
        return self

    def set_context(self, context=None):
        self.context = context
        return self

    def true_(self):
        return True

    # -- operator protocol -----------------------------------------
    # `BuiltinFunction` deliberately does not subclass `Value`, but it
    # takes part in the same operator protocol by duck typing: without
    # it every operator applied to a builtin leaked a host
    # `AttributeError` (LEAK-3).

    def _comparison_domain(self):
        return "callable"

    def _op_error(self, op):
        return None, RunTimeError(
            self.pos_start,
            self.pos_end,
            "RUN099",
            {"type_name": "builtinfunction", "op": op},
        )

    def _domain_mismatch(self, other):
        if comparison_domain(other) == "callable":
            return None
        return ComparisonError(
            self.pos_start,
            self.pos_end,
            "CMP004",
            {
                "left_type": "BuiltinFunction",
                "right_type": type_spelling(other),
            },
        )

    def _ordering_unsupported(self, other):
        return ComparisonError(
            self.pos_start,
            self.pos_end,
            "CMP005",
            {"left_type": "BuiltinFunction"},
        )

    def addition(self, other):
        return self._op_error("addition")

    def subtraction(self, other):
        return self._op_error("subtraction")

    def multiplication(self, other):
        return self._op_error("multiplication")

    def division(self, other):
        return self._op_error("division")

    def integer_division(self, other):
        return self._op_error("division")

    def power(self, other):
        return self._op_error("power")

    def modulo_division(self, other):
        return self._op_error("modulo")

    def and_(self, other):
        return self._op_error("and")

    def or_(self, other):
        return self._op_error("or")

    def not_(self):
        return Boolean(not self.true_()), None

    def is_equal(self, other):
        mismatch = self._domain_mismatch(other)
        if mismatch:
            return None, mismatch
        return Boolean(self is other), None

    def not_equal(self, other):
        result, error = self.is_equal(other)
        if error:
            return None, error
        return Boolean(not result.value), None

    def less_than(self, other):
        mismatch = self._domain_mismatch(other)
        if mismatch:
            return None, mismatch
        return None, self._ordering_unsupported(other)

    def greater_than(self, other):
        mismatch = self._domain_mismatch(other)
        if mismatch:
            return None, mismatch
        return None, self._ordering_unsupported(other)

    def less_than_equal(self, other):
        mismatch = self._domain_mismatch(other)
        if mismatch:
            return None, mismatch
        return None, self._ordering_unsupported(other)

    def greater_than_equal(self, other):
        mismatch = self._domain_mismatch(other)
        if mismatch:
            return None, mismatch
        return None, self._ordering_unsupported(other)

    def execute(self, args, interpreter, call_pos_start=None, call_pos_end=None):
        from types import SimpleNamespace
        from B_Sharp.ASTNodes.interpreter import RunTimeResult

        res = RunTimeResult()
        self.pos_start = call_pos_start
        self.pos_end = call_pos_end
        try:
            call_node = SimpleNamespace(pos_start=call_pos_start, pos_end=call_pos_end)
            result = self.func(args, context=self.context, call_node=call_node)
        except RecursionError:
            # Rendering a value nested deeper than the host stack allows.
            return res.failure(RunTimeError(call_pos_start, call_pos_end, "RUN151"))
        except Exception as e:
            return res.failure(
                RunTimeError(
                    call_pos_start,
                    call_pos_end,
                    "RUN130",
                    {"function_name": self.name, "error_details": str(e)},
                )
            )
        if isinstance(result, tuple):
            value, error = result
            if error:
                # Errors raised inside builtins usually carry no source
                # position; stamp them with the call site so reports point
                # at the offending line.
                if error.pos_start is None or error.pos_end is None:
                    error.pos_start = call_pos_start
                    error.pos_end = call_pos_end
                return res.failure(error)
            return res.success(value)
        return res.success(result)

    def __repr__(self):
        return f"<builtin function {self.name}>"


def _render_for_print(value, call_node):
    """Python-style rendering: top-level strings unquoted, everything
    else via its repr (so nested strings inside lists stay quoted).
    Numbers honour the calling file's precision pragma."""
    from B_Sharp.CodeExecution.caller_macros import render_value, get_config

    cfg = get_config(call_node.pos_start.file_name if call_node else None)
    return render_value(value, cfg)


def _write(args, context, call_node):
    sys.stdout.write("".join(_render_for_print(arg, call_node) for arg in args))
    sys.stdout.flush()
    return Empty()


def _writeln(args, context, call_node):
    print("".join(_render_for_print(arg, call_node) for arg in args))
    return Empty()


def _format(args, context, call_node):
    import re

    from B_Sharp.CodeExecution.caller_macros import render_value, get_config

    if len(args) < 1:
        return None, RunTimeError(None, None, "RUN131")
    template = args[0]
    if not isinstance(template, String):
        return None, RunTimeError(None, None, "RUN132")
    cfg = get_config(call_node.pos_start.file_name if call_node else None)

    def _fmt_arg(arg):
        # Preserve historical format() rendering (repr, quoted strings) and
        # only special-case numbers when a precision pragma is active.
        if cfg.precision is not None and isinstance(arg, NumericValue):
            return render_value(arg, cfg)
        return str(arg)

    fmt_map = {str(i): _fmt_arg(arg) for i, arg in enumerate(args[1:])}
    # `{N}` selects argument N; a bare `{}` takes the next argument in
    # order. A placeholder without a matching argument stays as written.
    next_auto = [0]

    def _substitute(match):
        key = match.group(1)
        if key == "":
            key = str(next_auto[0])
            next_auto[0] += 1
        return fmt_map.get(key, match.group(0))

    result = re.sub(r"\{(\d*)\}", _substitute, template.value)
    return String(result), None


def _read(args, context, call_node):
    try:
        return String(input()), None
    except EOFError:
        return String(""), None
    except OSError as e:
        return None, RunTimeError(None, None, "RUN133", {"error_details": str(e)})


def _readln(args, context, call_node):
    prompt = ""
    if len(args) >= 1:
        if isinstance(args[0], String):
            prompt = args[0].value
        else:
            prompt = str(args[0])
    try:
        return String(input(prompt)), None
    except EOFError:
        return String(""), None
    except OSError as e:
        return None, RunTimeError(None, None, "RUN134", {"error_details": str(e)})


def _is_string(args, context, call_node):
    if len(args) != 1:
        return None, RunTimeError(None, None, "RUN135", {"function_name": "is_String"})
    return Boolean(isinstance(args[0], String)), None


def _predicate(name, cls):
    """Builds an `__is_X` type predicate over one runtime class."""

    def _check(args, context, call_node):
        if len(args) != 1:
            return None, RunTimeError(None, None, "RUN135", {"function_name": name})
        return Boolean(isinstance(args[0], cls)), None

    _check.__name__ = name
    return _check


_is_numeric = _predicate("is_Numeric", NumericValue)
_is_short = _predicate("is_Short", Short)
_is_single = _predicate("is_Single", Single)
_is_integer = _predicate("is_Integer", Integer)
_is_long = _predicate("is_Long", Long)
_is_float = _predicate("is_Float", Float)
_is_double = _predicate("is_Double", Double)
_is_char = _predicate("is_Char", Char)


def _is_empty(args, context, call_node):
    if len(args) != 1:
        return None, RunTimeError(None, None, "RUN135", {"function_name": "is_Empty"})
    return Boolean(isinstance(args[0], Empty)), None


def _is_bool(args, context, call_node):
    if len(args) != 1:
        return None, RunTimeError(None, None, "RUN135", {"function_name": "is_Bool"})
    return Boolean(isinstance(args[0], Boolean)), None


def _convert_to(args, context, call_node, func_name, target):
    """Shared implementation for `__to_Long` / `__to_Double`."""
    if len(args) != 1:
        return None, RunTimeError(None, None, "RUN135", {"function_name": func_name})
    val = args[0]
    if target == "Long" and isinstance(val, Long):
        return val, None
    if target == "Double" and isinstance(val, Double):
        return val, None
    converted, error = convert_scalar(val, target)
    if error:
        return None, error
    return converted, None


def _to_long(args, context, call_node):
    return _convert_to(args, context, call_node, "to_Long", "Long")


def _to_double(args, context, call_node):
    return _convert_to(args, context, call_node, "to_Double", "Double")


def _to_string(args, context, call_node):
    from B_Sharp.CodeExecution.caller_macros import render_value, get_config

    if len(args) != 1:
        return None, RunTimeError(None, None, "RUN135", {"function_name": "to_String"})
    val = args[0]
    cfg = get_config(call_node.pos_start.file_name if call_node else None)
    if isinstance(val, String):
        return val, None
    if isinstance(val, ErrorInstance):
        try:
            return (
                String(
                    val.error.as_string()
                    if hasattr(val.error, "as_string")
                    else str(val)
                ),
                None,
            )
        except Exception:
            return String(str(val)), None
    return String(render_value(val, cfg)), None


def _time_(args, context, call_node):
    if len(args) != 0:
        return None, RunTimeError(None, None, "RUN138")
    # Full-resolution timestamp: it comes to rest (stored, returned,
    # displayed) at the precision pragma like every other value.
    return Double(time.time())


BUILTIN_FUNCTIONS = {
    "__write": _write,
    "__writeln": _writeln,
    "__format": _format,
    "__read": _read,
    "__readln": _readln,
    "__is_String": _is_string,
    "__is_Char": _is_char,
    "__is_Numeric": _is_numeric,
    "__is_Short": _is_short,
    "__is_Single": _is_single,
    "__is_Integer": _is_integer,
    "__is_Long": _is_long,
    "__is_Float": _is_float,
    "__is_Double": _is_double,
    "__is_Empty": _is_empty,
    "__is_Bool": _is_bool,
    "__to_Long": _to_long,
    "__to_Double": _to_double,
    "__to_String": _to_string,
    "__time__": _time_,
}


def register_builtins(context):
    for name, func in BUILTIN_FUNCTIONS.items():
        builtin = BuiltinFunction(name, func)
        builtin.set_context(context)
        context.variables.define(
            name=name, data_type=None, value=builtin, is_const=True
        )
