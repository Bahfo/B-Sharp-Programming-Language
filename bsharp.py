# Main Entrance for the B-Sharp Programming Language
# Once compiled, the program becomes a standalone executable. In other
# terms, it can be called as: `bsharp run ...` or `bsharp build ...`

# Written by Bahaa Nofal

import time
import sys
import os

from B_Sharp.frontend import parse_source
from B_Sharp.ASTNodes.instances import Context, Empty
from B_Sharp.builtins import register_builtins
from B_Sharp.ASTNodes.interpreter import Interpreter
from B_Sharp.ASTNodes.parser import _with_recursion_headroom
from B_Sharp.Errors.errors import RunTimeError
from B_Sharp.CodeExecution.caller_macros import (
    get_config,
    is_builtin_define_name,
    render_value,
    set_command_line_defines,
)


@_with_recursion_headroom
def _render_value_safely(value, file_name):
    """
    Renders a program's resulting value for display. Returns
    (text, error): a value nested deeper than the host stack allows
    yields a B# diagnostic (RUN151) instead of a host traceback.
    """
    try:
        return render_value(value, get_config(file_name)), None
    except RecursionError:
        return None, RunTimeError(
            getattr(value, "pos_start", None),
            getattr(value, "pos_end", None),
            "RUN151",
        )


def run_source(file_name, source_text, context=None, measure_time=False):
    """
    Executes B_Sharp source text through frontend parser and AST Interpreter.
    Always returns a 3-tuple: (value, error, elapsed_time)
    """
    start_time = time.perf_counter()

    if source_text.startswith("\ufeff"):
        source_text = source_text[1:]

    if context is None:
        context = Context("<main>", is_program_root=True)
        register_builtins(context)

    frontend_res = parse_source(file_name, source_text)
    if frontend_res.has_error:
        frontend_res.error.phase = "frontend"
        return None, frontend_res.error, None

    interpreter = Interpreter()
    result = interpreter.visit(frontend_res.ast_root, context)
    if result.error:
        if not getattr(result.error, "phase", None):
            result.error.phase = "runtime"
        return None, result.error, None

    elapsed_time = (time.perf_counter() - start_time) if measure_time else None
    return result.value, None, elapsed_time


def run_file(file_path, measure_time=False):
    """
    Validates and interprets a .bsharp file.
    """
    if not file_path.endswith(".bsharp"):
        print(
            "Error: Invalid file extension. B_Sharp runner supports '.bsharp' files.",
            file=sys.stderr,
        )
        sys.exit(1)

    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' does not exist.", file=sys.stderr)
        sys.exit(1)

    try:
        with open(file_path, "r", encoding="utf-8-sig") as f:
            source_text = f.read()
    except UnicodeDecodeError:
        print(
            f"Error reading file '{file_path}': not valid UTF-8 text.",
            file=sys.stderr,
        )
        sys.exit(2)
    except Exception as e:
        print(f"Error reading file '{file_path}': {e}", file=sys.stderr)
        sys.exit(1)

    value, error, elapsed_time = run_source(
        file_path, source_text, measure_time=measure_time
    )

    if error:
        # Diagnostics belong on stderr so that program output stays
        # separable from failure reports (CLI-1).
        print(error, file=sys.stderr)
        sys.exit(2 if getattr(error, "phase", "runtime") == "frontend" else 1)
    elif value is not None and not isinstance(value, Empty):
        text, render_error = _render_value_safely(value, file_path)
        if render_error:
            print(render_error, file=sys.stderr)
            sys.exit(1)
        print(text)

    if elapsed_time is not None:
        print(f"Measured runtime: {elapsed_time:.6f}s")


def run_repl():
    """
    Interactive Command Line REPL for B_Sharp.
    """
    print("B_Sharp Language REPL v1.0 [Dynamic Interpreter / Compiler Driver]")
    print("Type 'exit()','quit()' or press Ctrl+C to exit.\n")

    global_context = Context("<main>", is_program_root=True)
    register_builtins(global_context)

    while True:
        try:
            line = input("bsharp> ")
            if line.strip() in ("exit()", "quit()"):
                break
            if not line.strip():
                continue

            try:
                value, error, _ = run_source("<stdin>", line, global_context)
            except KeyboardInterrupt:
                # Ctrl+C while a line runs cancels that line only; Ctrl+C
                # at the prompt still leaves the REPL.
                print("\nExecution interrupted.", file=sys.stderr)
                continue

            if error:
                print(error, file=sys.stderr)
            elif value is not None and not isinstance(value, Empty):
                text, render_error = _render_value_safely(value, "<stdin>")
                if render_error:
                    print(render_error, file=sys.stderr)
                else:
                    print(text)

        except (KeyboardInterrupt, EOFError):
            print("\nExiting B_Sharp.")
            break


def print_usage(stream=None):
    # Resolved at call time so redirected stdout (embedding, tests) is honoured.
    stream = stream or sys.stdout
    print("Usage:", file=stream)
    print("  bsharp [-D NAME]...                Start REPL", file=stream)
    print("  bsharp [run] <file.bsharp> [-m]    Interpret file", file=stream)
    print("Options:", file=stream)
    print("  -m, --measure                      Print the measured runtime", file=stream)
    print("  -D NAME, --define NAME             Define NAME for [#ifdef] in every file", file=stream)
    print("  -h, --help                         Show this help", file=stream)


def _extract_defines(args):
    """
    Removes every `-D NAME` / `-DNAME` / `--define NAME` from args.
    Returns (remaining_args, names, error_message).
    """
    remaining, names = [], []
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in ("-D", "--define"):
            if i + 1 >= len(args):
                return None, None, f"Option '{arg}' needs a name, e.g. {arg} DEBUG."
            name = args[i + 1]
            i += 2
        elif arg.startswith("-D") and len(arg) > 2:
            name = arg[2:]
            i += 1
        else:
            remaining.append(arg)
            i += 1
            continue
        if not (name[0].isalpha() or name[0] == "_") or not all(
            c.isalnum() or c == "_" for c in name
        ):
            return None, None, f"Invalid define name '{name}': use letters, digits and '_'."
        if is_builtin_define_name(name):
            return None, None, f"'{name}' is a built-in name and cannot be defined."
        names.append(name)
    return remaining, names, None


def main():
    args = sys.argv[1:]

    if not args:
        run_repl()
        return

    if any(arg in ("-h", "--help") for arg in args):
        print_usage()
        return

    args, defines, define_error = _extract_defines(args)
    if define_error:
        print(f"Error: {define_error}", file=sys.stderr)
        print_usage(sys.stderr)
        sys.exit(1)
    set_command_line_defines(defines)
    if not args and defines:
        # `bsharp -D NAME` starts the REPL with NAME defined.
        run_repl()
        return

    measure_time = False
    while "--measure" in args or "-m" in args:
        measure_time = True
        args.remove("--measure" if "--measure" in args else "-m")

    # `bsharp run <file>` and `bsharp <file>` are equivalent.
    if args and args[0] == "run":
        args = args[1:]

    unknown = [arg for arg in args if arg.startswith("-")]
    if unknown:
        print(f"Error: Unknown option '{unknown[0]}'.", file=sys.stderr)
        print_usage(sys.stderr)
        sys.exit(1)

    if not args:
        print("Error: No file specified.", file=sys.stderr)
        print_usage(sys.stderr)
        sys.exit(1)

    if len(args) > 1:
        print(
            f"Error: Expected one file, got {len(args)}: {' '.join(args)}",
            file=sys.stderr,
        )
        print_usage(sys.stderr)
        sys.exit(1)

    try:
        run_file(args[0], measure_time=measure_time)
    except KeyboardInterrupt:
        print("\nExecution interrupted by user.", file=sys.stderr)
        sys.exit(130)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted. Exiting B_Sharp.", file=sys.stderr)
        sys.exit(130)
