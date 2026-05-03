
from abc import ABC, abstractmethod
from typing import List, Optional


# ─────────────────────────────────────────────────────────────────────────────
# CLASES BASE
# ─────────────────────────────────────────────────────────────────────────────

class Node(ABC):
    @abstractmethod
    def token_literal(self) -> str: pass
    @abstractmethod
    def __str__(self) -> str: pass


class Statement(Node):
    pass


class Expression(Node):
    pass


# ─────────────────────────────────────────────────────────────────────────────
# NODO RAÍZ
# ─────────────────────────────────────────────────────────────────────────────

class Program(Node):
    """Nodo raíz del AST. Representa el programa completo."""
    def __init__(self) -> None:
        self.statements: List[Statement] = []
    def token_literal(self) -> str:
        return self.statements[0].token_literal() if self.statements else ''
    def __str__(self) -> str:
        return '\n'.join(str(s) for s in self.statements)


# ─────────────────────────────────────────────────────────────────────────────
# SENTENCIAS
# ─────────────────────────────────────────────────────────────────────────────

class PackageStatement(Statement):
    """
    package <nombre>
    Ejemplo: package main
    """
    def __init__(self, token, name: 'Identifier') -> None:
        self.token = token
        self.name  = name
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'package {self.name}'


class ImportStatement(Statement):
    """
    import "<ruta>"
    Ejemplo: import "fmt"
    """
    def __init__(self, token, path: 'StringLiteral') -> None:
        self.token = token
        self.path  = path
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'import {self.path}'


class VarStatement(Statement):
    """
    var <nombre> <tipo> = <valor>
    Ejemplo: var x int = 10

    ┌───────────────────────────┐
    │ VarStatement              │
    │   name:  Identifier       │← 'x'
    │   type_: Identifier       │← 'int'
    │   value: Expression       │← IntegerLiteral(10)
    └───────────────────────────┘
    """
    def __init__(self, token, name: 'Identifier', type_: Optional['Identifier'], value: Optional[Expression]) -> None:
        self.token = token
        self.name  = name
        self.type_ = type_
        self.value = value
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str:
        type_str  = f' {self.type_}'  if self.type_  else ''
        value_str = f' = {self.value}' if self.value else ''
        return f'var {self.name}{type_str}{value_str}'


class ShortVarStatement(Statement):
    """
    <nombre> := <valor>
    Ejemplo: x := 10

    ┌───────────────────────────┐
    │ ShortVarStatement         │
    │   name:  Identifier       │← 'x'
    │   value: Expression       │← IntegerLiteral(10)
    └───────────────────────────┘
    """
    def __init__(self, token, name: 'Identifier', value: Expression) -> None:
        self.token = token
        self.name  = name
        self.value = value
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'{self.name} := {self.value}'


class AssignStatement(Statement):
    """
    <nombre> = <valor>   (reasignación, la variable ya existe)
    Ejemplo: x = x + 1
    """
    def __init__(self, token, name: 'Identifier', value: Expression) -> None:
        self.token = token
        self.name  = name
        self.value = value
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'{self.name} = {self.value}'


class ReturnStatement(Statement):
    """
    return <valor>
    Ejemplo: return x + 1
    """
    def __init__(self, token, return_value: Optional[Expression]) -> None:
        self.token        = token
        self.return_value = return_value
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str:
        value_str = f' {self.return_value}' if self.return_value else ''
        return f'return{value_str}'


class ExpressionStatement(Statement):
    """
    Expresión usada como sentencia completa.
    Ejemplo: fmt.Println("hola")
    """
    def __init__(self, token, expression: Optional[Expression] = None) -> None:
        self.token      = token
        self.expression = expression
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return str(self.expression) if self.expression else ''


class BlockStatement(Statement):
    """
    Bloque de sentencias: { stmt; stmt; ... }
    Se usa en if, for y func.
    """
    def __init__(self, token) -> None:
        self.token      = token
        self.statements: List[Statement] = []
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str:
        stmts = '\n'.join(f'  {s}' for s in self.statements)
        return f'{{\n{stmts}\n}}'


class IfStatement(Statement):
    """
    if <cond> { } else if <cond> { } else { }
    En Go NO se usan paréntesis en la condición.

    Ejemplo:
        if x > 0 {
            fmt.Println("positivo")
        } else if x == 0 {
            fmt.Println("cero")
        } else {
            fmt.Println("negativo")
        }

    ┌─────────────────────────────────────────┐
    │ IfStatement                             │
    │   condition:    Expression              │← x > 0
    │   consequence:  BlockStatement          │← { ... }
    │   alternatives: [(cond, block), ...]    │← ramas else if
    │   else_block:   BlockStatement          │← else { ... }
    └─────────────────────────────────────────┘
    """
    def __init__(self, token, condition: Expression, consequence: BlockStatement,
                 alternatives: Optional[List[tuple]] = None,
                 else_block: Optional[BlockStatement] = None) -> None:
        self.token        = token
        self.condition    = condition
        self.consequence  = consequence
        self.alternatives = alternatives or []
        self.else_block   = else_block
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str:
        result = f'if {self.condition} {self.consequence}'
        for cond, block in self.alternatives:
            result += f' else if {cond} {block}'
        if self.else_block:
            result += f' else {self.else_block}'
        return result


class ForStatement(Statement):
    """
    for <init>; <cond>; <update> { <body> }
    También actúa como while: for <cond> { }
    O bucle infinito:          for { }

    Ejemplo:
        for i := 0; i < 10; i++ {
            fmt.Println(i)
        }

    ┌──────────────────────────────┐
    │ ForStatement                 │
    │   init:      Statement       │← i := 0
    │   condition: Expression      │← i < 10
    │   update:    Statement       │← i++
    │   body:      BlockStatement  │← { fmt.Println(i) }
    └──────────────────────────────┘
    """
    def __init__(self, token, init: Optional[Statement], condition: Optional[Expression],
                 update: Optional[Statement], body: BlockStatement) -> None:
        self.token     = token
        self.init      = init
        self.condition = condition
        self.update    = update
        self.body      = body
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str:
        if self.init is None and self.update is None:
            cond = str(self.condition) if self.condition else ''
            return f'for {cond} {self.body}'
        return f'for {self.init}; {self.condition}; {self.update} {self.body}'


class ForRangeStatement(Statement):
    """
    for <key>, <value> := range <collection> { }
    Exclusivo de Go para iterar slices, arrays y maps.

    Ejemplo:
        for i, v := range nums {
            fmt.Println(i, v)
        }

    ┌──────────────────────────────────┐
    │ ForRangeStatement                │
    │   key:        Identifier         │← i
    │   value:      Identifier         │← v  (puede ser None con _)
    │   collection: Expression         │← nums
    │   body:       BlockStatement     │← { fmt.Println(i, v) }
    └──────────────────────────────────┘
    """
    def __init__(self, token, key: 'Identifier', value: Optional['Identifier'],
                 collection: Expression, body: BlockStatement) -> None:
        self.token      = token
        self.key        = key
        self.value      = value
        self.collection = collection
        self.body       = body
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str:
        vars_str = f'{self.key}, {self.value}' if self.value else str(self.key)
        return f'for {vars_str} := range {self.collection} {self.body}'


class BreakStatement(Statement):
    """
    break  — interrumpe el bucle más cercano.
    """
    def __init__(self, token) -> None:
        self.token = token
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return 'break'


class ContinueStatement(Statement):
    """
    continue  — salta al inicio de la siguiente iteración del bucle.
    """
    def __init__(self, token) -> None:
        self.token = token
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return 'continue'


class FuncStatement(Statement):
    """
    func <nombre>(<params>) <tipo_retorno> { <body> }

    Ejemplo:
        func suma(x int, y int) int {
            return x + y
        }

    ┌────────────────────────────────────────┐
    │ FuncStatement                          │
    │   name:        Identifier              │← 'suma'
    │   parameters:  [(Identifier, tipo)]    │← [('x','int'),('y','int')]
    │   return_type: Identifier              │← 'int'
    │   body:        BlockStatement          │← { return x + y }
    └────────────────────────────────────────┘
    """
    def __init__(self, token, name: 'Identifier', parameters: List[tuple],
                 return_type: Optional['Identifier'], body: BlockStatement) -> None:
        self.token       = token
        self.name        = name
        self.parameters  = parameters
        self.return_type = return_type
        self.body        = body
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str:
        params = ', '.join(f'{n} {t}' for n, t in self.parameters)
        ret    = f' {self.return_type}' if self.return_type else ''
        return f'func {self.name}({params}){ret} {self.body}'


class DeferStatement(Statement):
    """
    defer <expresión>
    Pospone la ejecución hasta que la función actual retorne.
    Ejemplo: defer file.Close()
    """
    def __init__(self, token, call: Expression) -> None:
        self.token = token
        self.call  = call
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'defer {self.call}'


# ─────────────────────────────────────────────────────────────────────────────
# EXPRESIONES
# ─────────────────────────────────────────────────────────────────────────────

class Identifier(Expression):
    """Nombre de variable, función o tipo. Ejemplo: x, resultado, int"""
    def __init__(self, token, value: str) -> None:
        self.token = token
        self.value = value
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return self.value


class IntegerLiteral(Expression):
    """Número entero. Ejemplo: 42, 0xFF, 0b1010"""
    def __init__(self, token, value: int) -> None:
        self.token = token
        self.value = value
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return str(self.value)


class FloatLiteral(Expression):
    """Número flotante. Ejemplo: 3.14, 1e10"""
    def __init__(self, token, value: float) -> None:
        self.token = token
        self.value = value
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return str(self.value)


class StringLiteral(Expression):
    """Cadena de texto. Ejemplo: "hola mundo" """
    def __init__(self, token, value: str) -> None:
        self.token = token
        self.value = value
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'"{self.value}"'


class BooleanLiteral(Expression):
    """Literal booleano: true o false."""
    def __init__(self, token, value: bool) -> None:
        self.token = token
        self.value = value
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return 'true' if self.value else 'false'


class NilLiteral(Expression):
    """
    Literal nil de Go.
    Representa ausencia de valor para punteros, interfaces, maps, etc.
    Ejemplo: return nil
    """
    def __init__(self, token) -> None:
        self.token = token
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return 'nil'


class PrefixExpression(Expression):
    """
    Operador PREFIJO: <operador><expresión>

    Ejemplos:
      !true  →  PrefixExpression(operator='!', right=BooleanLiteral(true))
      -5     →  PrefixExpression(operator='-', right=IntegerLiteral(5))
    """
    def __init__(self, token, operator: str, right: Optional[Expression] = None) -> None:
        self.token    = token
        self.operator = operator
        self.right    = right
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'({self.operator}{self.right})'


class InfixExpression(Expression):
    """
    Operador INFIJO: <izquierda> <operador> <derecha>

    Ejemplos:
      5 + 3   →  InfixExpression(left=5,  operator='+',  right=3)
      x == y  →  InfixExpression(left=x,  operator='==', right=y)
      a && b  →  InfixExpression(left=a,  operator='&&', right=b)
      x << 2  →  InfixExpression(left=x,  operator='<<', right=2)
    """
    def __init__(self, token, left: Expression, operator: str,
                 right: Optional[Expression] = None) -> None:
        self.token    = token
        self.left     = left
        self.operator = operator
        self.right    = right
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'({self.left} {self.operator} {self.right})'


class CallExpression(Expression):
    """
    Llamada a función: <función>(<argumentos>)

    Ejemplo:
        fmt.Println("hola")  →  CallExpression(function=SelectorExpression, args=[...])
        suma(x, y+1)         →  CallExpression(function=Identifier('suma'), args=[...])
    """
    def __init__(self, token, function: Expression, arguments: List[Expression]) -> None:
        self.token     = token
        self.function  = function
        self.arguments = arguments
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str:
        args = ', '.join(str(a) for a in self.arguments)
        return f'{self.function}({args})'


class IndexExpression(Expression):
    """
    Acceso por índice: <colección>[<índice>]

    Ejemplo:
        nums[0]      →  IndexExpression(left=nums,   index=0)
        matrix[i][j] →  IndexExpression(left=matrix[i], index=j)

    ┌──────────────────────────────┐
    │ IndexExpression              │
    │   left:  Expression          │← nums
    │   index: Expression          │← 0
    └──────────────────────────────┘
    """
    def __init__(self, token, left: Expression, index: Expression) -> None:
        self.token = token
        self.left  = left
        self.index = index
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'{self.left}[{self.index}]'


class SelectorExpression(Expression):
    """
    Acceso a campo o método con punto: <objeto>.<selector>

    Muy usado en Go para llamadas de paquetes y structs.

    Ejemplo:
        fmt.Println  →  SelectorExpression(left=fmt,  selector=Println)
        os.Exit      →  SelectorExpression(left=os,   selector=Exit)

    ┌──────────────────────────────────┐
    │ SelectorExpression               │
    │   left:     Identifier           │← fmt
    │   selector: Identifier           │← Println
    └──────────────────────────────────┘
    """
    def __init__(self, token, left: Expression, selector: 'Identifier') -> None:
        self.token    = token
        self.left     = left
        self.selector = selector
    def token_literal(self) -> str: return self.token.literal
    def __str__(self) -> str: return f'{self.left}.{self.selector}'