from enum import Enum, auto


class TokenType(Enum):
    # ─── Especiales ───────────────────────────────────────────────
    ILLEGAL   = auto()   # carácter desconocido
    EOF       = auto()   # fin de archivo

    # ─── Literales ────────────────────────────────────────────────
    IDENTIFIER = auto()  # x, y, foo, bar
    INT        = auto()  # 10, 42, 0
    FLOAT      = auto()  # 3.14, 0.5
    STRING     = auto()  # "hello"
    RUNE       = auto()  # 'a', '\n'
    BOOL       = auto()  # true, false (literal especial)

    # ─── Operadores aritméticos ───────────────────────────────────
    PLUS       = auto()  # +
    MINUS      = auto()  # -
    ASTERISK   = auto()  # *
    SLASH      = auto()  # /
    PERCENT    = auto()  # %

    # ─── Operadores de incremento/decremento ─────────────────────
    PLUS_PLUS   = auto() # ++
    MINUS_MINUS = auto() # --

    # ─── Operadores de asignación ────────────────────────────────
    ASSIGN         = auto()  # =
    PLUS_ASSIGN    = auto()  # +=
    MINUS_ASSIGN   = auto()  # -=
    ASTERISK_ASSIGN= auto()  # *=
    SLASH_ASSIGN   = auto()  # /=
    PERCENT_ASSIGN = auto()  # %=
    SHORT_ASSIGN   = auto()  # :=

    # ─── Operadores de comparación ───────────────────────────────
    EQ       = auto()  # ==
    NOT_EQ   = auto()  # !=
    LT       = auto()  # <
    GT       = auto()  # >
    LT_EQ    = auto()  # <=
    GT_EQ    = auto()  # >=

    # ─── Operadores lógicos ──────────────────────────────────────
    AND = auto()  # &&
    OR  = auto()  # ||
    NOT = auto()  # !

    # ─── Operadores bit a bit ────────────────────────────────────
    AMPERSAND    = auto()  # &
    PIPE         = auto()  # |
    CARET        = auto()  # ^
    LSHIFT       = auto()  # <<
    RSHIFT       = auto()  # >>
    AND_NOT      = auto()  # &^
    AMP_ASSIGN   = auto()  # &=
    PIPE_ASSIGN  = auto()  # |=
    CARET_ASSIGN = auto()  # ^=
    LSHIFT_ASSIGN= auto()  # <<=
    RSHIFT_ASSIGN= auto()  # >>=

    # ─── Delimitadores ───────────────────────────────────────────
    LPAREN    = auto()  # (
    RPAREN    = auto()  # )
    LBRACE    = auto()  # {
    RBRACE    = auto()  # }
    LBRACKET  = auto()  # [
    RBRACKET  = auto()  # ]
    SEMICOLON = auto()  # ;
    COLON     = auto()  # :
    COMMA     = auto()  # ,
    DOT       = auto()  # .
    ELLIPSIS  = auto()  # ...
    ARROW     = auto()  # <-

    # ─── Palabras clave de Go ────────────────────────────────────
    BREAK       = auto()
    CASE        = auto()
    CHAN        = auto()
    CONST       = auto()
    CONTINUE    = auto()
    DEFAULT     = auto()
    DEFER       = auto()
    ELSE        = auto()
    FALLTHROUGH = auto()
    FOR         = auto()
    FUNC        = auto()
    GO          = auto()
    GOTO        = auto()
    IF          = auto()
    IMPORT      = auto()
    INTERFACE   = auto()
    MAP         = auto()
    PACKAGE     = auto()
    RANGE       = auto()
    RETURN      = auto()
    SELECT      = auto()
    STRUCT      = auto()
    SWITCH      = auto()
    TYPE        = auto()
    VAR         = auto()

    # ─── Tipos primitivos de Go ──────────────────────────────────
    T_INT     = auto()  # int
    T_INT8    = auto()  # int8
    T_INT16   = auto()  # int16
    T_INT32   = auto()  # int32
    T_INT64   = auto()  # int64
    T_UINT    = auto()  # uint
    T_UINT8   = auto()  # uint8
    T_UINT16  = auto()  # uint16
    T_UINT32  = auto()  # uint32
    T_UINT64  = auto()  # uint64
    T_FLOAT32 = auto()  # float32
    T_FLOAT64 = auto()  # float64
    T_BOOL    = auto()  # bool
    T_STRING  = auto()  # string
    T_BYTE    = auto()  # byte
    T_RUNE    = auto()  # rune
    T_ERROR   = auto()  # error
    NIL       = auto()  # nil
    TRUE      = auto()  # true
    FALSE     = auto()  # false

    # ─── Comentarios ─────────────────────────────────────────────
    COMMENT        = auto()  # // comentario de línea
    BLOCK_COMMENT  = auto()  # /* comentario de bloque */


# ── Tabla de palabras clave → TokenType ──────────────────────────
KEYWORDS: dict[str, TokenType] = {
    "break":       TokenType.BREAK,
    "case":        TokenType.CASE,
    "chan":         TokenType.CHAN,
    "const":       TokenType.CONST,
    "continue":    TokenType.CONTINUE,
    "default":     TokenType.DEFAULT,
    "defer":       TokenType.DEFER,
    "else":        TokenType.ELSE,
    "fallthrough": TokenType.FALLTHROUGH,
    "for":         TokenType.FOR,
    "func":        TokenType.FUNC,
    "go":          TokenType.GO,
    "goto":        TokenType.GOTO,
    "if":          TokenType.IF,
    "import":      TokenType.IMPORT,
    "interface":   TokenType.INTERFACE,
    "map":         TokenType.MAP,
    "package":     TokenType.PACKAGE,
    "range":       TokenType.RANGE,
    "return":      TokenType.RETURN,
    "select":      TokenType.SELECT,
    "struct":      TokenType.STRUCT,
    "switch":      TokenType.SWITCH,
    "type":        TokenType.TYPE,
    "var":         TokenType.VAR,
    # tipos primitivos
    "int":         TokenType.T_INT,
    "int8":        TokenType.T_INT8,
    "int16":       TokenType.T_INT16,
    "int32":       TokenType.T_INT32,
    "int64":       TokenType.T_INT64,
    "uint":        TokenType.T_UINT,
    "uint8":       TokenType.T_UINT8,
    "uint16":      TokenType.T_UINT16,
    "uint32":      TokenType.T_UINT32,
    "uint64":      TokenType.T_UINT64,
    "float32":     TokenType.T_FLOAT32,
    "float64":     TokenType.T_FLOAT64,
    "bool":        TokenType.T_BOOL,
    "string":      TokenType.T_STRING,
    "byte":        TokenType.T_BYTE,
    "rune":        TokenType.T_RUNE,
    "error":       TokenType.T_ERROR,
    "nil":         TokenType.NIL,
    "true":        TokenType.TRUE,
    "false":       TokenType.FALSE,
}


def lookup_token_type(identifier: str) -> TokenType:
    """Distingue entre palabras reservadas de Go e identificadores del usuario."""
    return KEYWORDS.get(identifier, TokenType.IDENTIFIER)


class Token:
    """Estructura de datos que representa una unidad léxica."""

    __slots__ = ("token_type", "literal", "line", "column")

    def __init__(
        self,
        token_type: TokenType,
        literal: str,
        line: int = 0,
        column: int = 0,
    ) -> None:
        self.token_type = token_type
        self.literal    = literal
        self.line       = line
        self.column     = column

    def __repr__(self) -> str:
        return (
            f"Token({self.token_type.name}, "
            f"{self.literal!r}, "
            f"line={self.line}, col={self.column})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Token):
            return NotImplemented
        return self.token_type == other.token_type and self.literal == other.literal