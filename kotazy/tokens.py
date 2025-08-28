# 1. БАЗОВЫЕ СТРУКТУРЫ

# Типы токенов
T_NAME, T_NUMBER, T_STRING = 'NAME', 'NUMBER', 'STRING'
T_LPAREN, T_RPAREN, T_LBRACE, T_RBRACE = 'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE'
T_COMMA, T_SEMICOLON = 'COMMA', 'SEMICOLON'
T_EOF = 'EOF' # End of File

class Token:
    """Представляет один токен в коде"""
    def __init__(self, type, value=None):
        self.type = type
        self.value = value

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)})"

# --- Узлы AST (Абстрактное синтаксическое дерево) ---
# Каждый узел представляет собой конструкцию языка.

class NumberNode:
    def __init__(self, token):
        self.value = token.value

class StringNode:
    def __init__(self, token):
        self.value = token.value

class NameNode:
    def __init__(self, token):
        self.name = token.value

class BlockNode:
    """Представляет блок кода в фигурных скобках {}"""
    def __init__(self, statements):
        self.statements = statements

class CallNode:
    """Представляет вызов функции: name(arg1, arg2, ...)"""
    def __init__(self, callee_node, arg_nodes):
        self.callee = callee_node
        self.args = arg_nodes