# Error Code Format: [CATEGORY][NUMBER]
# Categories:
#   LEX - Lexer Errors
#   SYN - Syntax Errors (Parser)
#   RUN - Runtime Errors
#   ASN - Assignment Errors
#   MOD - Modification Errors
#   CMP - Comparison Errors
#   IMP - Import Errors
#   MTH - Math Errors
#   SHD - Shadowing Errors
#   WRN - Warnings

ERROR_CATALOG = {
    # ==================== LEXER ERRORS ====================
    "LEX001": {
        "name": "Illegal Character",
        "message": "Character '{char}' is not allowed in B#",
        "hint": "Remove the unsupported character or replace it with a valid B# operator/identifier",
    },
    "LEX002": {
        "name": "Double Floating Assigned Error.",
        "message": "A number literal cannot contain more than one decimal point",
        "hint": "Use only one decimal point in number literals (e.g., 3.14, not 3.1.4)",
    },
    # ==================== SYNTAX ERRORS ====================
    # Not Equal Operator
    "SYN001": {
        "name": "Syntax Error",
        "message": "Expected an equalizer after NOT logical operation",
        "hint": "Use '!=' instead of '!' followed by '='",
    },
    # String Errors
    "SYN002": {
        "name": "Syntax Error",
        "message": "Invalid escape sequence '\\{char}'",
        "hint": "Valid escape sequences are: \\n (newline), \\t (tab), \\\\ (backslash), \\' (quote)",
    },
    "SYN003": {
        "name": "Syntax Error",
        "message": "Unterminated string literal, expected closing {quote_char}",
        "hint": "Add the closing quote character to complete the string",
    },
    # Comment Errors
    "SYN004": {
        "name": "Syntax Error",
        "message": "Unterminated block comment. Expected closing '*/'",
        "hint": "Add '*/' to close the block comment",
    },
    # Operator Errors
    "SYN005": {
        "name": "Syntax Error",
        "message": "The '**' operator is not defined",
        "hint": "Use '^' for exponentiation instead of '**'",
    },
    # Parenthesis Errors
    "SYN006": {
        "name": "Syntax Error",
        "message": "Expected ')'",
        "hint": "Add a closing parenthesis to complete the expression",
    },
    "SYN007": {
        "name": "Syntax Error",
        "message": "Expected int, float, identifier, '+', '-', '(', or keyword",
        "hint": "Check the syntax at the indicated position",
    },
    # Import Errors
    "SYN008": {
        "name": "Syntax Error",
        "message": "Expected 'using' keyword to import a module",
        "hint": "Use 'using \"filename\"' to import a module",
    },
    "SYN009": {
        "name": "Syntax Error",
        "message": "Module import name is expected to be a valid string file path",
        "hint": 'The import path must be a string: using "path/to/file"',
    },
    # If/Elif/Else Errors
    "SYN010": {
        "name": "Syntax Error",
        "message": "Expected 'if'",
        "hint": "Use 'if condition then' or 'if condition {{' to start an if statement",
    },
    "SYN011": {
        "name": "Syntax Error",
        "message": "Expected 'then' or '{{' after if condition",
        "hint": "Use 'if condition then' or 'if condition {{' syntax",
    },
    "SYN012": {
        "name": "Syntax Error",
        "message": "Expected 'then' or '{{' after elif condition",
        "hint": "Use 'elif condition then' or 'elif condition {{' syntax",
    },
    # Array Errors
    "SYN013": {
        "name": "Syntax Error",
        "message": "Expected ']' after type in array declaration",
        "hint": "Close the array type declaration with ']'",
    },
    "SYN014": {
        "name": "Syntax Error",
        "message": "Array of List is not supported. Use List for untyped collections.",
        "hint": "Use 'List' instead of 'Array[]' for untyped collections",
    },
    # Variable Declaration Errors
    "SYN015": {
        "name": "Syntax Error",
        "message": "Expected variable identifier name after 'var' or 'const'",
        "hint": "Use 'var name' or 'const name' to declare a variable",
    },
    "SYN016": {
        "name": "Syntax Error",
        "message": "Expected identifier name after ','",
        "hint": "Add a variable name after the comma in multi-variable declaration",
    },
    "SYN017": {
        "name": "Syntax Error",
        "message": "Expected type identifier after ':'",
        "hint": "Specify the variable type after the colon (e.g., 'var x: Integer')",
    },
    "SYN018": {
        "name": "Syntax Error",
        "message": "Unknown data type '{type_name}'",
        "hint": "Valid types are: Bool, Integer, Float, Char, String, Empty, List, Inf, NaN, Function, Tuple, Integer[], Float[], String[], Char[], Bool[], Empty[]",
    },
    "SYN019": {
        "name": "Syntax Error",
        "message": "Multiple initializers in assignment are not supported",
        "hint": "Use a single initializer: 'var x = value'",
    },
    "SYN020": {
        "name": "Syntax Error",
        "message": "Uninitialized 'const' declaration requires a value or type",
        "hint": "Provide a value or type: 'const x = value' or 'const x: Type'",
    },
    # List Errors
    "SYN021": {
        "name": "Syntax Error",
        "message": "Expected '[' for creating a list",
        "hint": "Start a list with '[' and end with ']'",
    },
    "SYN022": {
        "name": "Syntax Error",
        "message": "Expected a valid node inside list",
        "hint": "Check the syntax of the list element",
    },
    "SYN023": {
        "name": "Syntax Error",
        "message": "Expected ',' or ']' for a list definition",
        "hint": "Separate elements with ',' or close the list with ']'",
    },
    # Try/Catch Errors
    "SYN024": {
        "name": "Syntax Error",
        "message": "Expected '{{' after 'try'",
        "hint": "Start the try block with '{{'",
    },
    "SYN025": {
        "name": "Syntax Error",
        "message": "Empty 'try' block is not allowed",
        "hint": "Add at least one statement inside the try block",
    },
    "SYN026": {
        "name": "Syntax Error",
        "message": "Expected '}}' at end of 'try' block",
        "hint": "Close the try block with '}}'",
    },
    "SYN027": {
        "name": "Syntax Error",
        "message": "Expected '(' after 'catch'",
        "hint": "Use 'catch(ErrorType varName)' syntax",
    },
    "SYN028": {
        "name": "Syntax Error",
        "message": "Expected error type name after 'catch('",
        "hint": "Specify the error type: catch(Error e)",
    },
    "SYN029": {
        "name": "Syntax Error",
        "message": "Unknown error type '{error_type}'",
        "hint": "Valid error types are: Error, B_SharpSyntaxError, RunTimeError, AssignmentError, ModificationError, ComparisonError, BSharpMathError, ShadowingError",
    },
    "SYN030": {
        "name": "Syntax Error",
        "message": "Expected ')' after catch clause",
        "hint": "Close the catch parameter list with ')'",
    },
    "SYN031": {
        "name": "Syntax Error",
        "message": "Expected '{{' to start catch block",
        "hint": "Start the catch block with '{{'",
    },
    "SYN032": {
        "name": "Syntax Error",
        "message": "A 'try' block must be followed by at least one 'catch' clause",
        "hint": "Add a catch clause: catch(ErrorType varName)",
    },
    # Nesting/Depth Errors
    "SYN033": {
        "name": "Syntax Error",
        "message": "Expression or block nesting exceeds the maximum depth",
        "hint": "Reduce nesting by extracting sub-expressions or simplifying logic",
    },
    "SYN034": {
        "name": "Syntax Error",
        "message": "Unexpected token or invalid syntax",
        "hint": "Check the syntax at the indicated position",
    },
    # Block Errors
    "SYN035": {
        "name": "Syntax Error",
        "message": "Expected '{{'",
        "hint": "Start a block with '{{'",
    },
    "SYN036": {
        "name": "Syntax Error",
        "message": "Expected '}}'",
        "hint": "Close the block with '}}'",
    },
    # Increment/Decrement Errors
    "SYN037": {
        "name": "Syntax Error",
        "message": "Expected variable identifier after '++' or '--'",
        "hint": "Use 'x++' or '--x' with a variable name",
    },
    "SYN038": {
        "name": "Syntax Error",
        "message": "Invalid increment/decrement expression",
        "hint": "Use 'x++' or '--x' syntax",
    },
    # While Loop Errors
    "SYN039": {
        "name": "Syntax Error",
        "message": "Expected 'while'",
        "hint": "Use 'while condition' to start a while loop",
    },
    "SYN040": {
        "name": "Syntax Error",
        "message": "Expected '{{' or 'then' after while condition",
        "hint": "Use 'while condition then' or 'while condition {{' syntax",
    },
    # Do-While Loop Errors
    "SYN041": {
        "name": "Syntax Error",
        "message": "Expected 'do'",
        "hint": "Use 'do' to start a do-while loop",
    },
    "SYN042": {
        "name": "Syntax Error",
        "message": "Expected '{{' after 'do' statement",
        "hint": "Start the do block with '{{'",
    },
    "SYN043": {
        "name": "Syntax Error",
        "message": "Expected 'while' after 'do' block",
        "hint": "Add 'while condition' after the do block",
    },
    "SYN044": {
        "name": "Syntax Error",
        "message": "Expected '(' after 'while' in do/while",
        "hint": "Wrap the condition in parentheses: while (condition)",
    },
    "SYN045": {
        "name": "Syntax Error",
        "message": "Expected ')' after do/while condition",
        "hint": "Close the condition with ')'",
    },
    # For Loop Errors
    "SYN046": {
        "name": "Syntax Error",
        "message": "Expected 'for'",
        "hint": "Use 'for (init; condition; update)' to start a for loop",
    },
    "SYN047": {
        "name": "Syntax Error",
        "message": "Expected '(' after 'for'",
        "hint": "Wrap the for loop header in parentheses",
    },
    "SYN048": {
        "name": "Syntax Error",
        "message": "Expected ';' after for loop initializer",
        "hint": "Separate for loop parts with ';'",
    },
    "SYN049": {
        "name": "Syntax Error",
        "message": "Expected ';' after for loop condition",
        "hint": "Separate for loop parts with ';'",
    },
    "SYN050": {
        "name": "Syntax Error",
        "message": "Expected ')' after for loop header",
        "hint": "Close the for loop header with ')'",
    },
    "SYN051": {
        "name": "Syntax Error",
        "message": "Expected '{{' or 'then' after for loop expression",
        "hint": "Start the for loop body with '{{' or 'then'",
    },
    # Property Access Errors
    "SYN052": {
        "name": "Syntax Error",
        "message": "Expected property or method name",
        "hint": "Add a property or method name after the '.'",
    },
    # Index/Slice Errors
    "SYN053": {
        "name": "Syntax Error",
        "message": "Expected closing brackets ']'",
        "hint": "Close the index or slice with ']'",
    },
    # Method/Function Call Errors
    "SYN054": {
        "name": "Syntax Error",
        "message": "Expected ')' or ','",
        "hint": "Separate arguments with ',' or close the call with ')'",
    },
    "SYN055": {
        "name": "Syntax Error",
        "message": "Expected ',' or ')'",
        "hint": "Separate arguments with ',' or close the call with ')'",
    },
    # Function Definition Errors
    "SYN056": {
        "name": "Syntax Error",
        "message": "Expected 'fn' or 'function'",
        "hint": "Use 'fn name()' or 'function name()' to define a function",
    },
    "SYN057": {
        "name": "Syntax Error",
        "message": "Unallowed calling of a function by a keyword",
        "hint": "Use a different name that is not a keyword",
    },
    "SYN058": {
        "name": "Syntax Error",
        "message": "Expected function identifier after function name",
        "hint": "Provide a name for the function",
    },
    "SYN059": {
        "name": "Syntax Error",
        "message": "Expected '(' after function name",
        "hint": "Add parentheses for parameters: fn name(params)",
    },
    "SYN060": {
        "name": "Syntax Error",
        "message": "Expected parameter name identifier",
        "hint": "Add a parameter name (e.g., 'fn func(x: Integer)')",
    },
    "SYN061": {
        "name": "Syntax Error",
        "message": "Expected type identifier after ':'",
        "hint": "Specify the parameter type (e.g., 'x: Integer')",
    },
    "SYN062": {
        "name": "Syntax Error",
        "message": "Duplicate parameter name '{param_name}' in function '{func_name}'",
        "hint": "Use unique parameter names within a function",
    },
    "SYN063": {
        "name": "Syntax Error",
        "message": "Expected ',' or ')' in parameter list",
        "hint": "Separate parameters with ',' or close with ')'",
    },
    "SYN064": {
        "name": "Syntax Error",
        "message": "Unknown return type '{return_type}'",
        "hint": "The type you committed is not a valid type.",
    },
    "SYN065": {
        "name": "Syntax Error",
        "message": "Expected return type identifier after '->'",
        "hint": "Specify the return type: -> ReturnType",
    },
    "SYN066": {
        "name": "Syntax Error",
        "message": "Expected '{{' to start function body block",
        "hint": "Start the function body with '{{'",
    },
    "SYN067": {
        "name": "Syntax Error",
        "message": "Expected 'return'",
        "hint": "Use 'return value' to return from a function",
    },
    "SYN068": {
        "name": "Syntax Error",
        "message": "Expected a caller macro after exclamation.",
        "hint": "Use on of the predefined caller macros.",
    },
    # Struct Errors
    "SYN070": {
        "name": "Syntax Error",
        "message": "Expected 'struct'",
        "hint": "Use 'struct Name { ... }' to define a struct",
    },
    "SYN071": {
        "name": "Syntax Error",
        "message": "Expected struct name identifier",
        "hint": "Provide a name for the struct: struct Name { ... }",
    },
    "SYN072": {
        "name": "Syntax Error",
        "message": "Expected '{{' after struct name",
        "hint": "Start the struct body with '{{'",
    },
    "SYN073": {
        "name": "Syntax Error",
        "message": "Only variable declarations are allowed inside struct",
        "hint": "Structures may not include any non-variable definition code blocks",
    },
    "SYN074": {
        "name": "Syntax Error",
        "message": "Unknown caller macro '{name}'.",
        "hint": "Use one of the predefined caller macros (e.g. 'pragma').",
    },
    "SYN069": {
        "name": "Syntax Error",
        "message": "Caller macros must appear at the top of the file, before any code.",
        "hint": "Move all '!pragma' lines to the file header before any statements",
    },
    # ==================== ENFORCE ERRORS ====================
    "SYN075": {
        "name": "Syntax Error",
        "message": "'!pragma enforce' requires a type annotation for '{var_names}'.",
        "hint": "Declare variables with an explicit type: 'var x : Integer = ...'",
    },
    "SYN076": {
        "name": "Syntax Error",
        "message": "'!pragma enforce' requires a type for parameter '{param}' of '{func}'.",
        "hint": "Declare function parameters with an explicit type: '(value : Integer)'",
    },
    "SYN077": {
        "name": "Syntax Error",
        "message": "'!pragma enforce' requires function '{func}' to declare a return type.",
        "hint": "Add '-> Type' (use '-> Empty' for procedures that return nothing)",
    },
    # ==================== PRAGMA ARGUMENT ERRORS ====================
    "SYN078": {
        "name": "Syntax Error",
        "message": "Invalid argument for 'precision'. Expected an integer from 0 to 12 or 'default'.",
        "hint": "Usage: '!pragma precision 4' or '!pragma precision default'",
    },
    "SYN079": {
        "name": "Syntax Error",
        "message": "Caller macro '{name}' does not take arguments.",
        "hint": "Remove the argument (e.g. '!pragma enforce')",
    },
    "SYN080": {
        "name": "Syntax Error",
        "message": "Unknown pragma directive '{name}'.",
        "hint": "Known directives: 'enforce', 'precision'",
    },
    # ==================== TUPLE TYPE ERRORS ====================
    "SYN081": {
        "name": "Syntax Error",
        "message": "Malformed tuple type annotation: {reason}",
        "hint": "Valid forms: Tuple, Tuple(), Tuple(Integer), Tuple(4 : Integer), Tuple(Integer, String), Tuple(2 : Integer, 3 : String)",
    },
    "SYN082": {
        "name": "Syntax Error",
        "message": "Character literal must hold exactly one character, got {length}",
        "hint": "Use a single character ('a') or a double-quoted String for longer text",
    },
    "SYN084": {
        "name": "Syntax Error",
        "message": "Malformed cast expression: {reason}",
        "hint": "Use cast(value, Type), e.g. cast(x, Float)",
    },
    "SYN085": {
        "name": "Syntax Error",
        "message": "Invalid cast target '{type_name}'",
        "hint": "cast() targets must be scalar: Integer, Float, Char, String or Bool",
    },
    # ==================== CONTAINER ERRORS ====================
    "SYN086": {
        "name": "Syntax Error",
        "message": "Expected container name identifier",
        "hint": "Provide a name for the container: container Name { ... }",
    },
    "SYN087": {
        "name": "Syntax Error",
        "message": "Expected '{{' after container name",
        "hint": "Start the container body with '{{'",
    },
    "SYN088": {
        "name": "Syntax Error",
        "message": "Container declarations are only allowed at the top level or directly inside another container",
        "hint": "Move the container declaration out of the function or block",
    },
    "SYN089": {
        "name": "Syntax Error",
        "message": "Expected member name after '::'",
        "hint": "Use Container::member with an identifier after '::'",
    },
    "SYN090": {
        "name": "Syntax Error",
        "message": "'::' can only follow a container name",
        "hint": "Use Container::member or Parent::Child::member with identifiers",
    },
    "SYN091": {
        "name": "Syntax Error",
        "message": "'self::member' is invalid",
        "hint": "Use 'self.member' with a dot inside container init or methods",
    },
    "SYN092": {
        "name": "Syntax Error",
        "message": "Cannot assign to 'self' (it is read-only)",
        "hint": "Assign to a member instead: 'self.member = value'",
    },
    "SYN093": {
        "name": "Syntax Error",
        "message": "Unterminated conditional block: missing '[#endif]'",
        "hint": "Close every '[#ifver]', '[#ifdef]' or '[#ifndef]' block with a matching '[#endif]'",
    },
    "SYN094": {
        "name": "Syntax Error",
        "message": "Expected a directive after '!pragma'.",
        "hint": "Use a pragma directive, e.g. '!pragma enforce' or '!pragma precision 2'.",
    },
    "SYN095": {
        "name": "Syntax Error",
        "message": "Caller macro '!{name}' is not supported yet.",
        "hint": "Use '!pragma' with a directive, e.g. '!pragma enforce'.",
    },
    "SYN096": {
        "name": "Syntax Error",
        "message": "Expected a preprocessor directive after '[#'.",
        "hint": "Use '[#ifver] <OS macro>' ... '[#endif]'.",
    },
    "SYN097": {
        "name": "Syntax Error",
        "message": "Unknown preprocessor directive '{name}'.",
        "hint": "Supported directives: ifver, ifdef, ifndef, else, endif, define.",
    },
    "SYN107": {
        "name": "Syntax Error",
        "message": "Type '{name}' was removed in B# 0.2.0",
        "hint": "Use '{replacement}' instead: B# numbers are Integer (64-bit) and Float (64-bit)",
    },
    "SYN108": {
        "name": "Syntax Error",
        "message": "Numeric suffix '{suffix}' was removed in B# 0.2.0",
        "hint": "Write the number without a suffix: whole numbers are Integer, numbers with a '.' are Float; use cast() to convert",
    },
    "SYN109": {
        "name": "Syntax Error",
        "message": "'{keyword}' is only allowed directly inside a container or struct body",
        "hint": "Mark container or struct members: container C {{ private var x = 0 }}",
    },
    "SYN110": {
        "name": "Syntax Error",
        "message": "'{keyword}' cannot be nested inside another public or private block",
        "hint": "Close the first block before starting the next one",
    },
    "SYN111": {
        "name": "Syntax Error",
        "message": "Expected a member or '{{' after '{keyword}'",
        "hint": "Write '{keyword} var x = 0' or '{keyword} {{ ... }}'",
    },
    "SYN112": {
        "name": "Syntax Error",
        "message": "'extern' is only allowed at file level",
        "hint": "Declare C functions outside functions, blocks, containers and structs",
    },
    "SYN113": {
        "name": "Syntax Error",
        "message": "Unsupported ABI '{abi}' in extern block",
        "hint": "Only extern \"C\" is supported",
    },
    "SYN114": {
        "name": "Syntax Error",
        "message": "Expected 'from \"library\"' after extern \"C\"",
        "hint": "Write: extern \"C\" from \"libm\" {{ ... }}",
    },
    "SYN115": {
        "name": "Syntax Error",
        "message": "'{name}' is declared twice in this extern block",
        "hint": "Declare each C function and callback type once",
    },
    "SYN116": {
        "name": "Syntax Error",
        "message": "Only C function and callback declarations are allowed in an extern block",
        "hint": "Write 'fn name(p : c_int) -> c_int' or 'callback Name(p : c_int) -> c_int', with no body",
    },
    "SYN117": {
        "name": "Syntax Error",
        "message": "Unknown or missing C type '{type_name}'",
        "hint": "C types: c_int8..c_int64, c_uint8..c_uint64, c_int, c_uint, c_long, c_ulong, c_size, c_float, c_double, c_bool, c_string, Pointer, a callback type declared in the block; c_void for returns only",
    },
    "SYN098": {
        "name": "Syntax Error",
        "message": "Function '{func}' already has a variadic parameter '{param}...'",
        "hint": "A function collects surplus arguments into only one variadic parameter",
    },
    "SYN099": {
        "name": "Syntax Error",
        "message": "Variadic parameter '{param}...' cannot have a default value",
        "hint": "Remove the default: called with no extra arguments, '{param}' is an empty list",
    },
    "SYN100": {
        "name": "Syntax Error",
        "message": "Named argument '{name}' cannot be spread with '...'",
        "hint": "A named argument binds one value; spread positionally instead: f(xs...)",
    },
    "SYN101": {
        "name": "Syntax Error",
        "message": "Expected a name after '[#{directive}]'",
        "hint": "Name what to test or define, e.g. '[#{directive}] DEBUG'",
    },
    "SYN102": {
        "name": "Syntax Error",
        "message": "'[#define]' is only allowed at the top level of a file",
        "hint": "Move it out of the function, block or container body (it applies to the rest of the file)",
    },
    "SYN103": {
        "name": "Syntax Error",
        "message": "'[#{directive}]' without a matching '[#ifdef]', '[#ifndef]' or '[#ifver]'",
        "hint": "Open a conditional block first, or remove the stray directive",
    },
    "SYN104": {
        "name": "Syntax Error",
        "message": "A conditional block can have only one '[#else]'",
        "hint": "Nest another '[#ifdef]' ... '[#endif]' block inside the '[#else]' branch instead",
    },
    "SYN105": {
        "name": "Syntax Error",
        "message": "'{name}' is a built-in name and cannot be defined",
        "hint": "Built-in names (__BSHARP, __GNU_LINUX, __NT_KERNEL, __DARWIN) are set by B# itself; choose another name",
    },
    "SYN106": {
        "name": "Syntax Error",
        "message": "'[#define] {name}' takes only a name, not a value",
        "hint": "Write '[#define] {name}' on its own line; test it with '[#ifdef] {name}'",
    },
    # ==================== RUNTIME ERRORS ====================
    # Visitor/Operator Errors
    "RUN001": {
        "name": "RunTime Error",
        "message": "No visitor implemented for node '{node_type}'",
        "hint": "This is an internal error - please report it",
    },
    "RUN002": {
        "name": "RunTime Error",
        "message": "Unknown binary operator '{operator}'",
        "hint": "Check that the operator is supported for the given types",
    },
    "RUN003": {
        "name": "RunTime Error",
        "message": "Unary '{operator}' cannot be applied to {type_name}",
        "hint": "Unary '+' and '-' apply only to numeric, List, and Inf values",
    },
    "RUN004": {
        "name": "RunTime Error",
        "message": "Unknown unary operator '{operator}'",
        "hint": "Check that the operator is valid",
    },
    # Increment/Decrement Errors
    "RUN005": {
        "name": "RunTime Error",
        "message": "Increment/decrement operations are only supported on Integer values",
        "hint": "Use ++ or -- only on integer variables",
    },
    # Function Call Errors
    "RUN006": {
        "name": "RunTime Error",
        "message": "'{name}' is not a function",
        "hint": "Ensure you are calling a defined function",
    },
    "RUN007": {
        "name": "RunTime Error",
        "message": "Maximum call depth exceeded (recursion too deep)",
        "hint": "Reduce recursion depth or use iteration instead",
    },
    "RUN008": {
        "name": "RunTime Error",
        "message": "Cannot use 'return' outside of a function",
        "hint": "Use 'return' only inside function definitions",
    },
    # Property Access Errors
    "RUN009": {
        "name": "RunTime Error",
        "message": "Unexpected property '{property}' for ErrorInstance",
        "hint": "Supported properties: 'name', 'details', 'line', 'file', 'type'",
    },
    "RUN010": {
        "name": "RunTime Error",
        "message": "Unexpected property '{property}' for {type_name}",
        "hint": "Check the available properties for this type",
    },
    "RUN097": {
        "name": "RunTime Error",
        "message": "'{property}' is not a field of struct '{struct_name}'",
        "hint": "Check the struct definition for available fields",
    },
    "RUN098": {
        "name": "RunTime Error",
        "message": "Cannot instantiate '{type_name}' - not a struct",
        "hint": "Only struct types can be instantiated with structName()",
    },
    # Index Access Errors
    "RUN011": {
        "name": "RunTime Error",
        "message": "Index is out of bounds",
        "hint": "Ensure the index is within the valid range for this collection",
    },
    "RUN012": {
        "name": "RunTime Error",
        "message": "Given type is not indexable",
        "hint": "Only List, Array, and String types support indexing",
    },
    # Index Assignment Errors
    "RUN013": {
        "name": "RunTime Error",
        "message": "Cannot assign to string index (strings are immutable)",
        "hint": "Create a new string instead of modifying an existing one",
    },
    "RUN014": {
        "name": "RunTime Error",
        "message": "Target of assignment is not indexable",
        "hint": "Only List, Array, and String types support index assignment",
    },
    # Slice Errors
    "RUN015": {
        "name": "RunTime Error",
        "message": "Cannot slice this type",
        "hint": "Only List, Array, and String types support slicing",
    },
    # Import Errors
    "RUN016": {
        "name": "RunTime Error",
        "message": "Could not import '{file_path}': File not found",
        "hint": "Check that the file exists and the path is correct",
    },
    "RUN017": {
        "name": "RunTime Error",
        "message": "Failed to read module '{file_path}'",
        "hint": "Check file permissions and ensure the file is readable",
    },
    "RUN018": {
        "name": "RunTime Error",
        "message": "Failed to tokenize module '{file_path}'",
        "hint": "Check for syntax errors in the imported module",
    },
    "RUN019": {
        "name": "RunTime Error",
        "message": "Failed to parse module '{file_path}'",
        "hint": "Check for syntax errors in the imported module",
    },
    "RUN020": {
        "name": "RunTime Error",
        "message": "Symbol(s) not found in module '{file_path}'",
        "hint": "Ensure the symbols are exported from the module",
    },
    # Type Errors
    "RUN021": {
        "name": "RunTime Error",
        "message": "{label} must be an Integer",
        "hint": "Convert the value to an integer before using it as an index",
    },
    # Method Errors
    "RUN022": {
        "name": "RunTime Error",
        "message": "'{method}' is not a method of {type_name}",
        "hint": "Check the available methods for this type",
    },
    "RUN023": {
        "name": "RunTime Error",
        "message": "'{method}' expects {expected} argument(s), got {actual}",
        "hint": "Provide the correct number of arguments",
    },
    # Loop Control Errors
    "RUN024": {
        "name": "RunTime Error",
        "message": "'break' outside loop",
        "hint": "Use 'break' only inside while, for, or do-while loops",
    },
    "RUN025": {
        "name": "RunTime Error",
        "message": "'continue' outside loop",
        "hint": "Use 'continue' only inside while, for, or do-while loops",
    },
    # Module Errors
    "RUN026": {
        "name": "RunTime Error",
        "message": "Module '{file_path}' cannot be found",
        "hint": "Check that the file exists and the path is correct",
    },
    "RUN027": {
        "name": "RunTime Error",
        "message": "Module '{file_path}' exceeds the maximum nesting depth",
        "hint": "Reduce the number of nested imports",
    },
    # Function Return Errors
    "RUN028": {
        "name": "RunTime Error",
        "message": "Function '{func_name}' promises return type '{return_type}' but not all code paths return a value",
        "hint": "Ensure every branch in the function ends with 'return <value>'",
    },
    # ==================== TYPE-SPECIFIC RUNTIME ERRORS ====================
    # Division by Zero
    "RUN099": {
        "name": "RunTime Error",
        "message": "Unexpected type for {type_name} {op} operation.",
        "hint": "Check that the operation is supported for the given type",
    },
    "RUN100": {
        "name": "RunTime Error",
        "message": "Unallowed division by zero",
        "hint": "Ensure the divisor is not zero before dividing",
    },
    "RUN101": {
        "name": "RunTime Error",
        "message": "'%' integer division requires integer operands",
        "hint": "Convert operands to whole numbers before using '%' (integer division)",
    },
    "RUN102": {
        "name": "RunTime Error",
        "message": "Unexpected type for non-numeric types in modulo operation",
        "hint": "Ensure both operands are numeric for '~' (modulo) operations",
    },
    "RUN103": {
        "name": "RunTime Error",
        "message": "'~' modulo requires integer operands",
        "hint": "Convert operands to whole numbers before using '~' (modulo)",
    },
    "RUN104": {
        "name": "RunTime Error",
        "message": "Unallowed modulo by zero",
        "hint": "Ensure the divisor is not zero before '~' (modulo) operation",
    },
    "RUN105": {
        "name": "RunTime Error",
        "message": "Unallowed division by zero in exponentiation",
        "hint": "Cannot compute 0 raised to a negative power",
    },
    # Complex Numbers
    "RUN106": {
        "name": "RunTime Error",
        "message": "Complex numbers are not yet supported",
        "hint": "Avoid operations that would result in complex numbers",
    },
    # String Multiplication
    "RUN107": {
        "name": "RunTime Error",
        "message": "String multiplication requires a non-negative integer power factor",
        "hint": "Use a positive integer for string repetition",
    },
    "RUN108": {
        "name": "RunTime Error",
        "message": "String multiplication requires an integer factor",
        "hint": "Convert the multiplier to an integer",
    },
    # List/Array Errors
    "RUN109": {
        "name": "RunTime Error",
        "message": "Insert index {index} is out of bounds for length {length}",
        "hint": "Ensure the index is between 0 and the collection length",
    },
    "RUN110": {
        "name": "RunTime Error",
        "message": "Index {index} is out of bounds for length {length}",
        "hint": "Ensure the index is within the valid range",
    },
    "RUN111": {
        "name": "RunTime Error",
        "message": "List multiplication requires both lists to be the same size",
        "hint": "Use lists of equal length for element-wise multiplication",
    },
    "RUN112": {
        "name": "RunTime Error",
        "message": "Unsupported type '{type_name}' for list multiplication",
        "hint": "Only numeric and List types can be multiplied with lists",
    },
    "RUN113": {
        "name": "RunTime Error",
        "message": "Division between two lists is not supported",
        "hint": "Use scalar division instead",
    },
    "RUN114": {
        "name": "RunTime Error",
        "message": "Unsupported type '{type_name}' for list division",
        "hint": "Only a numeric type can divide a list",
    },
    # Array Validation Errors
    "RUN115": {
        "name": "RunTime Error",
        "message": "Expected {expected_type} element, got Empty (none)",
        "hint": "Use Empty[] for none values in typed arrays",
    },
    "RUN116": {
        "name": "RunTime Error",
        "message": "Expected {expected_type} element, got Empty inside nested list",
        "hint": "Ensure all elements match the array type",
    },
    "RUN117": {
        "name": "RunTime Error",
        "message": "Expected {expected_type} element, got {actual_type} inside nested list",
        "hint": "Ensure all nested elements match the array type",
    },
    "RUN118": {
        "name": "RunTime Error",
        "message": "Expected {expected_type} element, got {actual_type}",
        "hint": "Ensure the element type matches the array declaration",
    },
    "RUN119": {
        "name": "RunTime Error",
        "message": "Unsupported type '{type_name}' for array multiplication",
        "hint": "Only numeric types can multiply with arrays",
    },
    "RUN120": {
        "name": "RunTime Error",
        "message": "Division between two arrays or lists is not supported",
        "hint": "Use scalar division instead",
    },
    "RUN121": {
        "name": "RunTime Error",
        "message": "Unsupported type '{type_name}' for array division",
        "hint": "Only numeric types can divide an array",
    },
    # Function Execution Errors
    "RUN122": {
        "name": "RunTime Error",
        "message": "Function '{func_name}' expects {expected} arguments, but got {actual}",
        "hint": "Provide the correct number of arguments",
    },
    "RUN123": {
        "name": "RunTime Error",
        "message": "Function '{func_name}' returned type {actual_type}, expected {expected_type}",
        "hint": "Ensure the function returns the declared type",
    },
    # Builtin Function Errors
    "RUN130": {
        "name": "RunTime Error",
        "message": "{function_name}: {error_details}",
        "hint": "Check the builtin function documentation for usage",
    },
    "RUN131": {
        "name": "RunTime Error",
        "message": "'format' expects at least 1 argument (template string)",
        "hint": "Usage: format(template, ...args)",
    },
    "RUN132": {
        "name": "RunTime Error",
        "message": "First argument to 'format' must be a String",
        "hint": "The template string must be the first argument",
    },
    "RUN133": {
        "name": "RunTime Error",
        "message": "read failed: {error_details}",
        "hint": "Check that input is available",
    },
    "RUN134": {
        "name": "RunTime Error",
        "message": "readln failed: {error_details}",
        "hint": "Check that input is available",
    },
    "RUN135": {
        "name": "RunTime Error",
        "message": "'{function_name}' expects 1 argument",
        "hint": "Provide exactly one argument",
    },
    "RUN136": {
        "name": "RunTime Error",
        "message": "Cannot convert '{value}' to a number",
        "hint": "Ensure the string represents a valid number",
    },
    "RUN137": {
        "name": "RunTime Error",
        "message": "Cannot convert {type_name} to {target_type}",
        "hint": "Only String, Char, Bool and numeric types can be converted",
    },
    "RUN138": {
        "name": "RunTime Error",
        "message": "'time' function requires no arguments",
        "hint": "Call time() without arguments",
    },
    # Tuple Immutability Errors
    "RUN139": {
        "name": "RunTime Error",
        "message": "Cannot modify a tuple (tuples are immutable)",
        "hint": "Reassign the whole variable with a new tuple instead of editing elements",
    },
    # Argument Binding Errors
    "RUN140": {
        "name": "RunTime Error",
        "message": "Struct '{struct_name}' expects {expected} arguments, but got {actual}",
        "hint": "Pass at most that many positional values, or use StructName(field = value)",
    },
    "RUN141": {
        "name": "RunTime Error",
        "message": "positional argument cannot follow named argument",
        "hint": "Put every positional argument before the named ones",
    },
    "RUN142": {
        "name": "RunTime Error",
        "message": "function '{func_name}' has no parameter named '{param}'",
        "hint": "Check the parameter names in the function definition",
    },
    "RUN143": {
        "name": "RunTime Error",
        "message": "multiple values for argument '{param}'",
        "hint": "Pass each argument once, either positionally or by name",
    },
    "RUN144": {
        "name": "RunTime Error",
        "message": "struct '{struct_name}' has no field named '{field}'",
        "hint": "Check the field names in the struct definition",
    },
    # Container Errors
    "RUN145": {
        "name": "RunTime Error",
        "message": "'{name}' is a container, not a value",
        "hint": "Containers cannot be stored, passed, or used as values; use Container::member instead",
    },
    "RUN146": {
        "name": "RunTime Error",
        "message": "'{name}' is not a container",
        "hint": "Only declared containers can appear before '::'",
    },
    "RUN147": {
        "name": "RunTime Error",
        "message": "'{member}' is not a member of container '{container}'",
        "hint": "Check the container definition for available members",
    },
    "RUN148": {
        "name": "RunTime Error",
        "message": "Cannot call container '{name}' (containers cannot be instantiated)",
        "hint": "Call a method instead: 'Container::method(args)'",
    },
    "RUN149": {
        "name": "RunTime Error",
        "message": "'self' used outside container initialization or method",
        "hint": "Use 'self.member' only inside a container body or its methods",
    },
    "RUN150": {
        "name": "RunTime Error",
        "message": "Cannot use 'self' as an ordinary value",
        "hint": "Access a member instead: 'self.member'",
    },
    "RUN151": {
        "name": "RunTime Error",
        "message": "Program or data is nested too deeply to evaluate",
        "hint": "Reduce the nesting depth of the expression, statement or value",
    },
    "RUN152": {
        "name": "RunTime Error",
        "message": "A value of type {type_name} is not a function",
        "hint": "Only functions and struct definitions can be called",
    },
    "RUN153": {
        "name": "RunTime Error",
        "message": "Cannot assign to property '{property}' of {type_name}",
        "hint": "Only struct fields can be assigned with '.'; built-in properties are read-only",
    },
    "RUN154": {
        "name": "RunTime Error",
        "message": "Variadic parameter '{param}' of '{func_name}' cannot be passed by name",
        "hint": "Pass its values positionally, e.g. {func_name}(a, b, c)",
    },
    "RUN155": {
        "name": "RunTime Error",
        "message": "Function '{func_name}' requires the named argument '{param}'",
        "hint": "Parameters after a variadic can only be passed by name: {param} = value",
    },
    "RUN156": {
        "name": "RunTime Error",
        "message": "Cannot spread a value of type {type_name}",
        "hint": "Only List, Array and Tuple values can be spread with '...'",
    },
    "RUN157": {
        "name": "RunTime Error",
        "message": "'{member}' is private to container {container}",
        "hint": "Private members can only be used by the container's own code; use one of its public members",
    },
    "RUN158": {
        "name": "RunTime Error",
        "message": "Field '{field}' of struct {struct_name} is private to {file_path}",
        "hint": "Private struct fields can only be used in the file that defines the struct",
    },
    "RUN159": {
        "name": "RunTime Error",
        "message": "Argument {index} of C function '{name}' must be {expected}, got {type_name}",
        "hint": "Pass a value of the B# type the C type maps to (Integer, Float, Bool, String, Pointer, Function, or none for NULL)",
    },
    "RUN160": {
        "name": "RunTime Error",
        "message": "Value {value} does not fit C type {c_type} ({where} of '{name}')",
        "hint": "C integer types have fixed ranges; check the value before the call",
    },
    "RUN161": {
        "name": "RunTime Error",
        "message": "C library '{library}' could not be loaded",
        "hint": "Check the library name or path; relative paths are resolved from the B# file's folder",
    },
    "RUN162": {
        "name": "RunTime Error",
        "message": "C function '{name}' takes {expected} argument(s), got {actual}",
        "hint": "Pass exactly the arguments declared in the extern block",
    },
    "RUN163": {
        "name": "RunTime Error",
        "message": "C function '{name}' was not found in library '{library}'",
        "hint": "Check the function name and that the library exports it",
    },
    "RUN164": {
        "name": "RunTime Error",
        "message": "'extern' requires '!pragma ffi' at the top of the file",
        "hint": "Foreign calls can crash the interpreter; enable them explicitly with !pragma ffi",
    },
    "RUN165": {
        "name": "RunTime Error",
        "message": "Callback '{name}' was called from another thread",
        "hint": "B# callbacks can only run on the thread that runs the program",
    },
    # ==================== ASSIGNMENT ERRORS ====================
    "ASN001": {
        "name": "Uncaught Assignment Error",
        "message": "Attempting to redefine '{name}' which was already defined",
        "hint": "Use a different variable name or remove the existing definition",
    },
    "ASN002": {
        "name": "Uncaught Assignment Error",
        "message": "Attempting to access an unassigned variable '{name}'",
        "hint": "Declare the variable with 'var' before using it",
    },
    "ASN003": {
        "name": "Uncaught Assignment Error",
        "message": "'{name}' is not defined",
        "hint": "Declare the variable with 'var' before using it",
    },
    "ASN004": {
        "name": "Uncaught Assignment Error",
        "message": "Cannot assign value of type {actual_type} to a variable declared with Empty",
        "hint": "Use a compatible type or change the variable declaration",
    },
    "ASN005": {
        "name": "Uncaught Assignment Error",
        "message": "Cannot assign value of type {actual_type} to a variable declared with {expected_type}",
        "hint": "Ensure the value type matches the variable declaration",
    },
    "ASN006": {
        "name": "Uncaught Assignment Error",
        "message": "Tuple value does not match annotation {expected}: {reason}",
        "hint": "Provide a tuple with the required length and element types",
    },
    "ASN007": {
        "name": "Uncaught Assignment Error",
        "message": "Cannot unpack a tuple of {actual} element(s) into {expected} variable(s)",
        "hint": "Declare the same number of variables as there are tuple elements",
    },
    # ==================== MODIFICATION ERRORS ====================
    "MOD001": {
        "name": "Uncaught Modification Error",
        "message": "Cannot mutate a const list/array (it is immutable)",
        "hint": "Use 'var' instead of 'const' for mutable collections",
    },
    "MOD002": {
        "name": "Uncaught Modification Error",
        "message": "Cannot change value of '{name}' of type const",
        "hint": "Use 'var' instead of 'const' if you need to reassign this variable",
    },
    "MOD003": {
        "name": "Uncaught Modification Error",
        "message": "Cannot modify struct type '{name}' – struct types are immutable",
        "hint": "Create an instance via 'var a = Type()' and modify its fields",
    },
    "MOD004": {
        "name": "Uncaught Modification Error",
        "message": "Cannot assign to field '{property}' of temporary struct instance",
        "hint": "Assign via variable: 'var a = Type(); a.field = value'",
    },
    "MOD005": {
        "name": "Uncaught Modification Error",
        "message": "Cannot rebind member '{member}' of container '{container}'",
        "hint": "Functions, structs, and nested containers are immutable bindings; assign only to 'var' members",
    },
    # ==================== COMPARISON ERRORS ====================
    "CMP001": {
        "name": "Comparison Syntax Error",
        "message": "Chained comparisons are not supported",
        "hint": "Combine separate comparisons with 'and' or 'or' (e.g., 'a < b and b < c')",
    },
    "CMP002": {
        "name": "Comparison Syntax Error",
        "message": "Unexpected type for 'and' operation",
        "hint": "Both operands must be Bool types",
    },
    "CMP003": {
        "name": "Comparison Syntax Error",
        "message": "Unexpected type for 'or' operation",
        "hint": "Both operands must be Bool types",
    },
    "CMP004": {
        "name": "Comparison Type Error",
        "message": "Cannot compare {left_type} with {right_type}",
        "hint": "Compare values from the same type family (numbers with booleans, strings with strings, lists with lists/arrays, tuples with tuples, structs with structs)",
    },
    "CMP005": {
        "name": "Comparison Type Error",
        "message": "Ordering is not supported for {left_type}",
        "hint": "Only numbers, strings and chars can be ordered with '<', '>', '<=' and '>='",
    },
    # ==================== IMPORT ERRORS ====================
    "IMP001": {
        "name": "Circular Import Error",
        "message": "Circular import detected: '{file_path}' is already being loaded",
        "hint": "Remove the circular dependency between the imported files",
    },
    # ==================== MATH ERRORS ====================
    "MTH001": {
        "name": "Unexpected Mathematical Error",
        "message": "Result too large to represent",
        "hint": "Use smaller numbers or exponents to avoid overflow",
    },
    "MTH002": {
        "name": "Unexpected Mathematical Error",
        "message": "Result is not a real number",
        "hint": "A negative base raised to a fractional power has no real result",
    },
    # ==================== SHADOWING ERRORS ====================
    "SHD001": {
        "name": "Shadowing Error",
        "message": "Parameter name '{param_name}' shadows the function name '{func_name}'",
        "hint": "Use a different parameter name to avoid shadowing the function name",
    },
    # ==================== WARNINGS ====================
    "WRN001": {
        "name": "Unreachable Code",
        "message": "Unreachable code after 'return' in function '{func_name}'",
        "hint": "Remove or guard the unreachable code after 'return'",
    },
    "WRN002": {
        "name": "Precision Loss",
        "message": "Huge power {base}^{exponent} approximated as float; precision may be lost",
        "hint": "Consider using smaller exponents or a big-integer library",
    },
}


def get_error_info(error_code):
    """
    Retrieve error information for a given error code.

    Args:
        error_code: The error code (e.g., "SYN001", "RUN100")

    Returns:
        dict with 'name', 'message', and 'hint' keys, or None if not found
    """
    return ERROR_CATALOG.get(error_code)


def format_error_message(error_code, **context):
    """
    Format an error message with the given context.

    Args:
        error_code: The error code (e.g., "SYN001")
        **context: Variables to substitute in the message template

    Returns:
        Formatted error message string, or the raw template if formatting fails
    """
    error_info = ERROR_CATALOG.get(error_code)
    if error_info is None:
        return f"Unknown error code: {error_code}"

    try:
        return error_info["message"].format(**context)
    except (KeyError, IndexError):
        return error_info["message"]
