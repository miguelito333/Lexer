from lexer import Lexer
from tokens import TokenType

source = """
let x = 10 + 20;
"""

lexer = Lexer(source)

while True:

    tok = lexer.next_token()

    print(tok.token_type, tok.literal)

    if tok.token_type == TokenType.EOF:
        break