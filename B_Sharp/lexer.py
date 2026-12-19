from B_Sharp.position import Position
from B_Sharp.Errors.errors import *
from B_Sharp.tokens import *

import string

DIGITS = "0123456789"
LETTERS = string.ascii_letters + "_"
LETTERS_DIGITS = LETTERS + DIGITS


class Token:
    def __init__(self, type, value=None, pos_start=None, pos_end=None):
        self.type = type
        self.value = value
        self.pos_start = None
        self.pos_end = None

        if pos_start:
            self.pos_start = pos_start.copy()
            self.pos_end = pos_start.copy()
            self.pos_end.forward()

        if pos_end:
            self.pos_end = pos_end.copy()

    def matches(self, type_, value=None):
        return self.type == type_ and (value is None or self.value == value)

    def __repr__(self):
        if self.value is not None:
            return f"{self.type} : {self.value}"
        return f"{self.type}"


class Lexer:
    def __init__(self, file_name, text):
        self.text = text
        self.file_name = file_name
        self.pos = Position(-1, 0, -1, self.file_name, self.text)
        self.current_char = None
        self.forward()

    def forward(self):
        self.pos.forward(self.current_char)
        if self.pos.index < len(self.text):
            self.current_char = self.text[self.pos.index]
        else:
            self.current_char = None

    def peek(self, offset=1):
        peek_index = self.pos.index + offset
        if peek_index < len(self.text):
            return self.text[peek_index]
        return None

    def numberize(self):
        number_str = ""
        dot_count = 0
        pos_start = self.pos.copy()

        while self.current_char != None and self.current_char in DIGITS + ".":
            if self.current_char == ".":
                if dot_count == 1:
                    return None, DoubleFloatingAssignedError(
                        pos_start,
                        self.pos,
                    )

                if self.peek() is None or self.peek() not in DIGITS:
                    break
                dot_count += 1
                number_str += "."
            else:
                number_str += self.current_char
            self.forward()

        # Scientific notation: 1e5, 2.5E-3, 7e+10
        if (
            self.current_char is not None
            and self.current_char in ("e", "E")
            and number_str
            and number_str != "."
        ):
            exponent_part = ""
            offset = 1
            if self.peek(offset) in ("+", "-"):
                exponent_part += self.peek(offset)
                offset += 1
            if self.peek(offset) is not None and self.peek(offset) in DIGITS:
                while self.peek(offset) is not None and self.peek(offset) in DIGITS:
                    exponent_part += self.peek(offset)
                    offset += 1

                for _ in range(offset):
                    self.forward()
                number_str += "e" + exponent_part
                dot_count = max(dot_count, 1)

        from B_Sharp.typesys import SUFFIX_TO_TYPE

        # Numeric type suffixes: 5i, 5s, 5b, 5L, 1.5f, 5.0D. A suffix letter
        # only counts when it is not glued to a longer identifier (so `5if`
        # still lexes as `5` + `if`, and `5for` as `5` + `for`).
        literal_type = None
        if (
            self.current_char is not None
            and self.current_char in LETTERS_DIGITS
            and self.current_char.lower() in SUFFIX_TO_TYPE
        ):
            suffix = self.current_char.lower()
            # Peek the character after the suffix letter.
            peek_index = self.pos.index + 1
            following = (
                self.text[peek_index]
                if peek_index < len(self.text)
                else None
            )
            if following is None or following not in LETTERS_DIGITS:
                candidate = SUFFIX_TO_TYPE[suffix]
                if dot_count == 0 and candidate in ("Float", "Double"):
                    if suffix == "f":
                        # `5f` is a Float literal holding an integer value.
                        literal_type = "Float"
                    elif suffix == "d":
                        literal_type = "Double"
                    else:
                        literal_type = None
                elif dot_count != 0 and candidate not in ("Float", "Double"):
                    # Integer suffixes never apply to dotted literals
                    # (`5.0b` is a syntax error, not Short).
                    return None, B_SharpSyntaxError(
                        pos_start,
                        self.pos,
                        "SYN083",
                        {"suffix": self.current_char},
                    )
                else:
                    literal_type = candidate
                if literal_type is not None:
                    self.forward()

        if dot_count == 0:
            token = Token(TOKEN_INT, int(number_str), pos_start, self.pos)
            token.literal_type = (
                literal_type if literal_type is not None else "Long"
            )
            return token, None
        else:
            token = Token(TOKEN_FLOAT, float(number_str), pos_start, self.pos)
            token.literal_type = (
                literal_type if literal_type is not None else "Double"
            )
            return token, None

    def identifiers(self):
        pos_start = self.pos.copy()
        identifier = ""  # An empty string to hold the identifier

        while self.current_char is not None and self.current_char in LETTERS_DIGITS:
            identifier += self.current_char
            self.forward()

        if identifier in KEYWORDS:
            token_type = TOKEN_KEYWORD
        elif identifier in SPECIAL_MACRO_KEYWORDS:
            token_type = TOKEN_PREDEFINED
        else:
            token_type = TOKEN_IDENTIFIER

        # Returning the new token
        return Token(token_type, identifier, pos_start, self.pos)

    # For compatability reasons, this function's name stayed make_token_not_equal
    # even though it also identifies the caller macro 'pragma' and its behavior,
    # we can change it, but let's face it, we are lazy too much to find and replace.
    def make_token_not_equal(self):
        pos_start = self.pos.copy()
        self.forward()

        if self.current_char == "=":
            self.forward()
            return Token(TOKEN_NOT_E, pos_start=pos_start, pos_end=self.pos), None

        return self.check_pragma(pos_start)

    def check_pragma(self, bang_pos):
        """
        Function to check caller macros by identifiying if the keyword
        after the (!) mark is `pragma`.
        """
        pos_start = self.pos.copy()
        identifier = ""

        while self.current_char is not None and self.current_char in LETTERS_DIGITS:
            identifier += self.current_char
            self.forward()

        if identifier == "":
            return None, B_SharpSyntaxError(bang_pos, self.pos, "SYN068")

        if identifier in CALLER_MACROS:
            return Token(TOKEN_MACRO, identifier, pos_start, self.pos), None
        else:
            return None, B_SharpSyntaxError(
                pos_start, self.pos, "SYN074", {"name": identifier}
            )

    def check_predefined_macros(self, bang_pos):
        pos_start = self.pos.copy()
        identifier = ""

        while self.current_char is not None and self.current_char in LETTERS_DIGITS:
            identifier += self.current_char
            self.forward()

        if identifier == "":
            return None, B_SharpSyntaxError(bang_pos, self.pos, "SYN096")

        if identifier in PREDEFINED_MACROS:
            return Token(TOKEN_PREPROC, identifier, pos_start, self.pos), None
        else:
            return None, B_SharpSyntaxError(
                pos_start, self.pos, "SYN097", {"name": identifier}
            )

    def make_token_equal(self):
        pos_start = self.pos.copy()
        token_type = TOKEN_EQUAL
        self.forward()

        if self.current_char == "=":
            self.forward()
            token_type = TOKEN_EE

        return Token(token_type, pos_start=pos_start, pos_end=self.pos)

    def make_token_greater_than(self):
        pos_start = self.pos.copy()
        token_type = TOKEN_GT
        self.forward()

        if self.current_char == "=":
            self.forward()
            token_type = TOKEN_GTE

        return Token(token_type, pos_start=pos_start, pos_end=self.pos)

    def make_token_less_than(self):
        pos_start = self.pos.copy()
        token_type = TOKEN_LT
        self.forward()

        if self.current_char == "=":
            self.forward()
            token_type = TOKEN_LTE

        return Token(token_type, pos_start=pos_start, pos_end=self.pos)

    def stringnize(self, quote_char):
        # IDK why I called it like this
        string_val = ""
        pos_start = self.pos.copy()
        escape_character = False
        self.forward()

        escape_characters = {
            "n": "\n",
            "t": "\t",
            "r": "\r",
            "\\": "\\",
            '"': '"',
            "'": "'",
        }

        while self.current_char is not None and (
            self.current_char != quote_char or escape_character
        ):
            if escape_character:
                char = self.current_char
                if char in escape_characters:
                    string_val += escape_characters[char]
                else:
                    return None, B_SharpSyntaxError(
                        pos_start, self.pos, "SYN002", {"char": char}
                    )
                escape_character = False
            else:
                if self.current_char == "\\":
                    escape_character = True
                else:
                    string_val += self.current_char
            self.forward()

        if self.current_char != quote_char:
            return None, B_SharpSyntaxError(
                pos_start, self.pos, "SYN003", {"quote_char": quote_char}
            )

        self.forward()
        return Token(TOKEN_STRING, string_val, pos_start, self.pos), None

    def charnize(self):
        """Lexes a single-quoted character literal: exactly one character."""
        char_val = ""
        pos_start = self.pos.copy()
        escape_character = False
        self.forward()

        escape_characters = {
            "n": "\n",
            "t": "\t",
            "r": "\r",
            "\\": "\\",
            '"': '"',
            "'": "'",
        }

        while self.current_char is not None and (
            self.current_char != "'" or escape_character
        ):
            if escape_character:
                char = self.current_char
                if char in escape_characters:
                    char_val += escape_characters[char]
                else:
                    return None, B_SharpSyntaxError(
                        pos_start, self.pos, "SYN002", {"char": char}
                    )
                escape_character = False
            else:
                if self.current_char == "\\":
                    escape_character = True
                else:
                    char_val += self.current_char
            self.forward()

        if self.current_char != "'":
            return None, B_SharpSyntaxError(
                pos_start, self.pos, "SYN003", {"quote_char": "'"}
            )

        self.forward()
        if len(char_val) != 1:
            return None, B_SharpSyntaxError(
                pos_start, self.pos, "SYN082", {"length": len(char_val)}
            )
        return Token(TOKEN_CHAR, char_val, pos_start, self.pos), None

    def commentize(self, comment_type: str):
        if comment_type == "single":
            while self.current_char is not None and self.current_char != "\n":
                self.forward()
            return None
        elif comment_type == "multi":
            while self.current_char is not None:
                if self.current_char == "*" and self.peek() == "/":
                    self.forward()  # skip '*'
                    self.forward()  # skip '/'
                    return None
                self.forward()

            return B_SharpSyntaxError(
                pos_start=self.pos.copy(),
                pos_end=self.pos.copy(),
                error_code="SYN004",
            )

        return None

    def tokenize(self):
        tokens = []

        while self.current_char != None:
            if self.current_char in " \t\x0b\x0c":
                self.forward()
            elif self.current_char in ("\n", ";"):
                token_type = (
                    TOKEN_NEWLINE if self.current_char == "\n" else TOKEN_SEMICOLON
                )
                tokens.append(Token(token_type, pos_start=self.pos))
                self.forward()
            elif self.current_char == "/" and self.peek() == "/":
                self.forward()  # skip first '/'
                self.forward()  # skip second '/'
                self.commentize("single")
            elif self.current_char == "/" and self.peek() == "*":
                self.forward()  # skip first '/'
                self.forward()  # skip '*'
                comment_error = self.commentize("multi")
                if comment_error:
                    return [], comment_error
            elif self.current_char == "\r":
                self.forward()  # Skip carriage return
            elif self.current_char == "{":
                tokens.append(Token(TOKEN_LCURLY, pos_start=self.pos))
                self.forward()
            elif self.current_char == "}":
                tokens.append(Token(TOKEN_RCURLY, pos_start=self.pos))
                self.forward()
            elif self.current_char == ".":
                # `peek` returns one character, so `...` checks both
                # following characters (D003).
                if self.peek() == "." and self.peek(2) == ".":
                    ellipsis_start = self.pos.copy()
                    self.forward()
                    self.forward()
                    self.forward()
                    tokens.append(
                        Token(TOKEN_ELLIPSIS, pos_start=ellipsis_start, pos_end=self.pos)
                    )
                elif self.peek() == ".":
                    tokens.append(Token(TOKEN_DOTDOT, pos_start=self.pos))
                    self.forward()
                    self.forward()
                else:
                    tokens.append(Token(TOKEN_DOT, pos_start=self.pos))
                    self.forward()
            elif self.current_char in LETTERS:
                tokens.append(self.identifiers())
            elif self.current_char in DIGITS:
                token, error = self.numberize()
                if error:
                    return [], error
                tokens.append(token)
            elif self.current_char == "+":
                pos_start = self.pos.copy()
                self.forward()
                if self.current_char == "+":
                    self.forward()
                    tokens.append(
                        Token(TOKEN_INC, pos_start=pos_start, pos_end=self.pos)
                    )
                else:
                    tokens.append(
                        Token(TOKEN_PLUS, pos_start=pos_start, pos_end=self.pos)
                    )
            elif self.current_char == "-":
                pos_start = self.pos.copy()
                self.forward()
                if self.current_char == "-":
                    self.forward()
                    tokens.append(
                        Token(TOKEN_DEC, pos_start=pos_start, pos_end=self.pos)
                    )
                elif self.current_char == ">":
                    self.forward()
                    tokens.append(
                        Token(TOKEN_ARROW, pos_start=pos_start, pos_end=self.pos)
                    )
                else:
                    tokens.append(
                        Token(TOKEN_MINUS, pos_start=pos_start, pos_end=self.pos)
                    )
            elif self.current_char == "%":
                pos_start = self.pos.copy()
                self.forward()
                tokens.append(Token(TOKEN_IDIV, pos_start=pos_start, pos_end=self.pos))
            elif self.current_char == "~":
                pos_start = self.pos.copy()
                self.forward()
                tokens.append(
                    Token(TOKEN_MODULO, pos_start=pos_start, pos_end=self.pos)
                )
            elif self.current_char == "*":
                pos_start = self.pos.copy()
                self.forward()
                if self.current_char == "*":
                    return [], B_SharpSyntaxError(
                        pos_start,
                        self.pos,
                        "SYN005",
                    )
                tokens.append(Token(TOKEN_MUL, pos_start=pos_start, pos_end=self.pos))
            elif self.current_char == "/":
                pos_start = self.pos.copy()
                self.forward()
                tokens.append(Token(TOKEN_DIV, pos_start=pos_start, pos_end=self.pos))
            elif self.current_char == "(":
                tokens.append(Token(TOKEN_LPAREN, pos_start=self.pos))
                self.forward()
            elif self.current_char == ")":
                tokens.append(Token(TOKEN_RPAREN, pos_start=self.pos))
                self.forward()
            elif self.current_char == "^":
                tokens.append(Token(TOKEN_POWER, pos_start=self.pos))
                self.forward()
            elif self.current_char == ":":
                pos_start = self.pos.copy()
                self.forward()
                if self.current_char == ":":
                    self.forward()
                    tokens.append(
                        Token(TOKEN_DCOLON, pos_start=pos_start, pos_end=self.pos)
                    )
                else:
                    tokens.append(Token(TOKEN_COLON, pos_start=pos_start))
            elif self.current_char == ",":
                tokens.append(Token(TOKEN_COMMA, pos_start=self.pos))
                self.forward()
            elif self.current_char == "!":
                token, error = self.make_token_not_equal()
                if error:
                    return [], error
                if token:
                    tokens.append(token)
            elif self.current_char == "=":
                tokens.append(self.make_token_equal())
            elif self.current_char == ">":
                tokens.append(self.make_token_greater_than())
            elif self.current_char == "<":
                tokens.append(self.make_token_less_than())
            elif self.current_char == "[":  # [#ifver], [#define], [#endif]
                if self.peek() == "#":
                    self.forward()
                    current_pos = self.pos.copy()
                    self.forward()

                    token, error = self.check_predefined_macros(current_pos)
                    if error:
                        return [], error
                    if token:
                        tokens.append(token)
                    if self.current_char == "]":
                        self.forward()
                else:
                    tokens.append(Token(TOKEN_LBRACKET, pos_start=self.pos))
                    self.forward()
            elif self.current_char == "]":
                tokens.append(Token(TOKEN_RBRACKET, pos_start=self.pos))
                self.forward()
            elif self.current_char == '"':
                token, error = self.stringnize(self.current_char)
                if error:
                    return [], error
                tokens.append(token)
            elif self.current_char == "'":
                token, error = self.charnize()
                if error:
                    return [], error
                tokens.append(token)
            else:
                pos_start = self.pos.copy()
                char = self.current_char
                self.forward()
                return [], IllegalCharacterError(pos_start, self.pos, "'" + char + "'")

        tokens.append(Token(TOKEN_EOF, pos_start=self.pos))
        return tokens, None
