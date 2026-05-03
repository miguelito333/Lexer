from tokens import Token, TokenType, lookup_token_type


class Lexer:
    """
    Analizador léxico para un subconjunto de Go.

    Lee el código fuente carácter a carácter y lo transforma
    en una secuencia de Tokens.
    """

    def __init__(self, source: str) -> None:
        self._source: str  = source
        self._position: int = 0       # posición actual
        self._read_position: int = 0  # posición siguiente (look-ahead)
        self._character: str = ""     # carácter actual
        self._line: int = 1
        self._column: int = 0

        self._read_character()        # carga el primer carácter

    # ─────────────────────────────────────────────────────────────
    # Interfaz pública
    # ─────────────────────────────────────────────────────────────

    def next_token(self) -> Token:
        """Devuelve el siguiente token del código fuente."""
        self._skip_whitespace()

        line, col = self._line, self._column

        match self._character:
            # ── Operadores de 1 o 2 caracteres ──────────────────
            case "+":
                match self._peek_character():
                    case "+":
                        self._read_character()
                        tok = self._make_token(TokenType.PLUS_PLUS, "++", line, col)
                    case "=":
                        self._read_character()
                        tok = self._make_token(TokenType.PLUS_ASSIGN, "+=", line, col)
                    case _:
                        tok = self._make_token(TokenType.PLUS, "+", line, col)

            case "-":
                match self._peek_character():
                    case "-":
                        self._read_character()
                        tok = self._make_token(TokenType.MINUS_MINUS, "--", line, col)
                    case "=":
                        self._read_character()
                        tok = self._make_token(TokenType.MINUS_ASSIGN, "-=", line, col)
                    case _:
                        tok = self._make_token(TokenType.MINUS, "-", line, col)

            case "*":
                if self._peek_character() == "=":
                    self._read_character()
                    tok = self._make_token(TokenType.ASTERISK_ASSIGN, "*=", line, col)
                else:
                    tok = self._make_token(TokenType.ASTERISK, "*", line, col)

            case "/":
                match self._peek_character():
                    case "/":
                        tok = self._read_line_comment(line, col)
                    case "*":
                        tok = self._read_block_comment(line, col)
                    case "=":
                        self._read_character()
                        tok = self._make_token(TokenType.SLASH_ASSIGN, "/=", line, col)
                    case _:
                        tok = self._make_token(TokenType.SLASH, "/", line, col)

            case "%":
                if self._peek_character() == "=":
                    self._read_character()
                    tok = self._make_token(TokenType.PERCENT_ASSIGN, "%=", line, col)
                else:
                    tok = self._make_token(TokenType.PERCENT, "%", line, col)

            case "=":
                if self._peek_character() == "=":
                    self._read_character()
                    tok = self._make_token(TokenType.EQ, "==", line, col)
                else:
                    tok = self._make_token(TokenType.ASSIGN, "=", line, col)

            case "!":
                if self._peek_character() == "=":
                    self._read_character()
                    tok = self._make_token(TokenType.NOT_EQ, "!=", line, col)
                else:
                    tok = self._make_token(TokenType.NOT, "!", line, col)

            case "<":
                match self._peek_character():
                    case "=":
                        self._read_character()
                        tok = self._make_token(TokenType.LT_EQ, "<=", line, col)
                    case "<":
                        self._read_character()
                        if self._peek_character() == "=":
                            self._read_character()
                            tok = self._make_token(TokenType.LSHIFT_ASSIGN, "<<=", line, col)
                        else:
                            tok = self._make_token(TokenType.LSHIFT, "<<", line, col)
                    case "-":
                        self._read_character()
                        tok = self._make_token(TokenType.ARROW, "<-", line, col)
                    case _:
                        tok = self._make_token(TokenType.LT, "<", line, col)

            case ">":
                match self._peek_character():
                    case "=":
                        self._read_character()
                        tok = self._make_token(TokenType.GT_EQ, ">=", line, col)
                    case ">":
                        self._read_character()
                        if self._peek_character() == "=":
                            self._read_character()
                            tok = self._make_token(TokenType.RSHIFT_ASSIGN, ">>=", line, col)
                        else:
                            tok = self._make_token(TokenType.RSHIFT, ">>", line, col)
                    case _:
                        tok = self._make_token(TokenType.GT, ">", line, col)

            case "&":
                match self._peek_character():
                    case "&":
                        self._read_character()
                        tok = self._make_token(TokenType.AND, "&&", line, col)
                    case "^":
                        self._read_character()
                        tok = self._make_token(TokenType.AND_NOT, "&^", line, col)
                    case "=":
                        self._read_character()
                        tok = self._make_token(TokenType.AMP_ASSIGN, "&=", line, col)
                    case _:
                        tok = self._make_token(TokenType.AMPERSAND, "&", line, col)

            case "|":
                match self._peek_character():
                    case "|":
                        self._read_character()
                        tok = self._make_token(TokenType.OR, "||", line, col)
                    case "=":
                        self._read_character()
                        tok = self._make_token(TokenType.PIPE_ASSIGN, "|=", line, col)
                    case _:
                        tok = self._make_token(TokenType.PIPE, "|", line, col)

            case "^":
                if self._peek_character() == "=":
                    self._read_character()
                    tok = self._make_token(TokenType.CARET_ASSIGN, "^=", line, col)
                else:
                    tok = self._make_token(TokenType.CARET, "^", line, col)

            case ":":
                if self._peek_character() == "=":
                    self._read_character()
                    tok = self._make_token(TokenType.SHORT_ASSIGN, ":=", line, col)
                else:
                    tok = self._make_token(TokenType.COLON, ":", line, col)

            case ".":
                if self._peek_character() == "." :
                    self._read_character()
                    if self._peek_character() == ".":
                        self._read_character()
                        tok = self._make_token(TokenType.ELLIPSIS, "...", line, col)
                    else:
                        tok = self._make_token(TokenType.ILLEGAL, "..", line, col)
                else:
                    tok = self._make_token(TokenType.DOT, ".", line, col)

            # ── Delimitadores simples ────────────────────────────
            case "(": tok = self._make_token(TokenType.LPAREN,   "(", line, col)
            case ")": tok = self._make_token(TokenType.RPAREN,   ")", line, col)
            case "{": tok = self._make_token(TokenType.LBRACE,   "{", line, col)
            case "}": tok = self._make_token(TokenType.RBRACE,   "}", line, col)
            case "[": tok = self._make_token(TokenType.LBRACKET, "[", line, col)
            case "]": tok = self._make_token(TokenType.RBRACKET, "]", line, col)
            case ";": tok = self._make_token(TokenType.SEMICOLON,";", line, col)
            case ",": tok = self._make_token(TokenType.COMMA,    ",", line, col)

            # ── Strings ──────────────────────────────────────────
            case '"':
                tok = self._read_string(line, col)

            # ── Runas ────────────────────────────────────────────
            case "'":
                tok = self._read_rune(line, col)

            # ── Raw strings (backtick) ───────────────────────────
            case "`":
                tok = self._read_raw_string(line, col)

            # ── EOF ──────────────────────────────────────────────
            case "":
                tok = self._make_token(TokenType.EOF, "", line, col)

            # ── Identificadores, palabras clave y números ────────
            case _:
                if self._is_letter(self._character):
                    return self._read_identifier_or_keyword(line, col)
                elif self._character.isdigit():
                    return self._read_number(line, col)
                else:
                    tok = self._make_token(TokenType.ILLEGAL, self._character, line, col)

        self._read_character()
        return tok

    def tokenize(self) -> list[Token]:
        """Retorna la lista completa de tokens del código fuente."""
        tokens: list[Token] = []
        while True:
            tok = self.next_token()
            tokens.append(tok)
            if tok.token_type == TokenType.EOF:
                break
        return tokens

    # ─────────────────────────────────────────────────────────────
    # Navegación de caracteres
    # ─────────────────────────────────────────────────────────────

    def _read_character(self) -> None:
        """Avanza al siguiente carácter del código fuente."""
        if self._read_position >= len(self._source):
            self._character = ""
        else:
            self._character = self._source[self._read_position]

        self._position = self._read_position
        self._read_position += 1

        if self._character == "\n":
            self._line += 1
            self._column = 0
        else:
            self._column += 1

    def _peek_character(self) -> str:
        """Mira el siguiente carácter sin avanzar (look-ahead)."""
        if self._read_position >= len(self._source):
            return ""
        return self._source[self._read_position]

    # ─────────────────────────────────────────────────────────────
    # Lectura de tokens complejos
    # ─────────────────────────────────────────────────────────────

    def _read_identifier_or_keyword(self, line: int, col: int) -> Token:
        start = self._position
        while self._is_letter(self._character) or self._character.isdigit():
            self._read_character()
        literal = self._source[start:self._position]
        token_type = lookup_token_type(literal)
        return Token(token_type, literal, line, col)

    def _read_number(self, line: int, col: int) -> Token:
        start = self._position
        is_float = False

        # Detectar literales hex, octal, binario
        if self._character == "0" and self._peek_character() in ("x", "X"):
            self._read_character()  # consume '0'
            self._read_character()  # consume 'x'/'X'
            while self._character in "0123456789abcdefABCDEF_":
                self._read_character()
            return Token(TokenType.INT, self._source[start:self._position], line, col)

        if self._character == "0" and self._peek_character() in ("o", "O"):
            self._read_character()
            self._read_character()
            while self._character in "01234567_":
                self._read_character()
            return Token(TokenType.INT, self._source[start:self._position], line, col)

        if self._character == "0" and self._peek_character() in ("b", "B"):
            self._read_character()
            self._read_character()
            while self._character in "01_":
                self._read_character()
            return Token(TokenType.INT, self._source[start:self._position], line, col)

        while self._character.isdigit() or self._character == "_":
            self._read_character()

        if self._character == "." and self._peek_character().isdigit():
            is_float = True
            self._read_character()  # consume '.'
            while self._character.isdigit() or self._character == "_":
                self._read_character()

        # Notación científica: 1e10, 1.5E-3
        if self._character in ("e", "E"):
            is_float = True
            self._read_character()
            if self._character in ("+", "-"):
                self._read_character()
            while self._character.isdigit():
                self._read_character()

        literal = self._source[start:self._position]
        token_type = TokenType.FLOAT if is_float else TokenType.INT
        return Token(token_type, literal, line, col)

    def _read_string(self, line: int, col: int) -> Token:
        """Lee un string entre comillas dobles con soporte de escapes."""
        result = []
        self._read_character()  # consume la " inicial
        while self._character != "" and self._character != '"':
            if self._character == "\\":
                self._read_character()  # consume la barra
                escape_map = {
                    "n": "\n", "t": "\t", "r": "\r",
                    '"': '"',  "\\": "\\", "0": "\0",
                }
                result.append(escape_map.get(self._character, self._character))
            else:
                result.append(self._character)
            self._read_character()
        # consume la " de cierre
        tok = Token(TokenType.STRING, "".join(result), line, col)
        self._read_character()
        return tok

    def _read_raw_string(self, line: int, col: int) -> Token:
        """Lee un raw string entre backticks (sin procesamiento de escapes)."""
        result = []
        self._read_character()  # consume el ` inicial
        while self._character != "" and self._character != "`":
            result.append(self._character)
            self._read_character()
        tok = Token(TokenType.STRING, "".join(result), line, col)
        self._read_character()
        return tok

    def _read_rune(self, line: int, col: int) -> Token:
        """Lee un literal de runa entre comillas simples."""
        self._read_character()  # consume la ' inicial
        if self._character == "\\":
            self._read_character()
            escape_map = {
                "n": "\n", "t": "\t", "r": "\r",
                "'": "'",  "\\": "\\", "0": "\0",
            }
            literal = escape_map.get(self._character, self._character)
            self._read_character()
        else:
            literal = self._character
            self._read_character()
        # consume la ' de cierre
        self._read_character()
        return Token(TokenType.RUNE, literal, line, col)

    def _read_line_comment(self, line: int, col: int) -> Token:
        """Lee un comentario de línea // hasta el fin de línea."""
        start = self._position
        while self._character != "\n" and self._character != "":
            self._read_character()
        return Token(TokenType.COMMENT, self._source[start:self._position].strip(), line, col)

    def _read_block_comment(self, line: int, col: int) -> Token:
        """Lee un comentario de bloque /* ... */."""
        self._read_character()  # consume '/'
        self._read_character()  # consume '*'
        start = self._position
        while self._character != "":
            if self._character == "*" and self._peek_character() == "/":
                literal = self._source[start:self._position].strip()
                self._read_character()  # consume '*'
                self._read_character()  # consume '/'
                self._read_character()  # avanza al siguiente
                return Token(TokenType.BLOCK_COMMENT, literal, line, col)
            self._read_character()
        return Token(TokenType.ILLEGAL, "comentario sin cerrar", line, col)

    # ─────────────────────────────────────────────────────────────
    # Utilidades
    # ─────────────────────────────────────────────────────────────

    def _skip_whitespace(self) -> None:
        while self._character in (" ", "\t", "\n", "\r"):
            self._read_character()

    @staticmethod
    def _is_letter(char: str) -> bool:
        return char.isalpha() or char == "_"

    @staticmethod
    def _make_token(
        token_type: TokenType,
        literal: str,
        line: int,
        col: int,
    ) -> Token:
        return Token(token_type, literal, line, col)