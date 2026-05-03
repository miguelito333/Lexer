"""
REPL simple para probar el Lexer de Go
"""

# Importa el lexer
from lexer import Lexer

# Importa tokens
from tokens import (
    Token,
    TokenType
)

# Token EOF para detener el bucle
EOF_TOKEN: Token = Token(TokenType.EOF, '')


def start_repl() -> None:
    """
    REPL simple:

    1. Lee código desde consola
    2. Lo envía al lexer
    3. Imprime los tokens
    """

    print("══════════════════════════════")
    print("      GO LEXER REPL")
    print(" Escribe salir() para cerrar")
    print("══════════════════════════════\n")

    # Loop principal
    while (source := input(">> ")) != "salir()":


        # Crear lexer
        lexer: Lexer = Lexer(source)

        print("\nTOKENS:\n")

        # Obtener tokens
        while (token := lexer.next_token()) != EOF_TOKEN:

            print(
                f"Tipo: {token.token_type.name:<20}"
                f" Literal: {token.literal}"
            )

        print()


# Ejecutar REPL
if __name__ == "__main__":
    start_repl()