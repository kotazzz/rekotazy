from kotazy.tokens import (
    T_LBRACE, T_RBRACE, T_NUMBER, T_STRING, T_NAME, T_LPAREN, T_RPAREN, T_COMMA, T_SEMICOLON, T_EOF,
    BlockNode, NameNode, NumberNode, StringNode, CallNode
)


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos]

    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]

    def consume(self, token_type):
        """Проверяет тип текущего токена и переходит к следующему"""
        if self.current_token.type == token_type:
            self.advance()
        else:
            raise Exception(f"Ошибка синтаксиса: ожидался {token_type}, но получен {self.current_token.type}")

    def parse_primary(self):
        """Разбирает базовые выражения: числа, строки, имена, блоки кода"""
        token = self.current_token
        if token.type == T_NUMBER:
            self.advance()
            return NumberNode(token)
        elif token.type == T_STRING:
            self.advance()
            return StringNode(token)
        elif token.type == T_NAME:
            self.advance()
            return NameNode(token)
        elif token.type == T_LBRACE:
            return self.parse_block()
        else:
            raise Exception(f"Неожиданный токен: {token}")

    def parse_call(self, callee_node):
        """Разбирает вызов функции, когда имя функции уже известно"""
        self.consume(T_LPAREN)
        arg_nodes = []
        if self.current_token.type != T_RPAREN:
            arg_nodes.append(self.parse_statement())
            while self.current_token.type == T_COMMA:
                self.consume(T_COMMA)
                # Позволяет последней запятой быть висячей: out(1,)
                if self.current_token.type == T_RPAREN:
                    break
                arg_nodes.append(self.parse_statement())

        self.consume(T_RPAREN)
        return CallNode(callee_node, arg_nodes)

    def parse_statement(self):
        """Разбирает только вызов функции (имя(...))"""
        node = self.parse_primary()
        if self.current_token.type == T_LPAREN:
            if not isinstance(node, NameNode):
                raise Exception("Синтаксическая ошибка: вызов возможен только для имени")
            return self.parse_call(node)
        else:
            raise Exception("Внутри блока {} разрешены только вызовы функций (name(...))")
        
    def parse_block(self):
        """Разбирает блок кода {...} с обязательным ; или , между вызовами"""
        self.consume(T_LBRACE)
        statements = []
        first = True
        while self.current_token.type != T_RBRACE and self.current_token.type != T_EOF:
            if not first:
                # Требуем обязательный разделитель между вызовами
                if self.current_token.type not in (T_COMMA, T_SEMICOLON):
                    raise Exception("Ожидался обязательный разделитель ';' или ',' между вызовами внутри блока")
                self.advance()
            statements.append(self.parse_statement())
            first = False
        self.consume(T_RBRACE)
        return BlockNode(statements)

    def parse(self):
        """Главный метод парсера"""
        # Весь код должен быть обернут в блок, как указано в задании
        if self.current_token.type == T_LBRACE:
            return self.parse_block()
        else:
            raise Exception("Код должен начинаться с '{'")
