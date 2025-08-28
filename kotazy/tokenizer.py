from kotazy.tokens import T_RPAREN, T_LPAREN, T_LBRACE, T_RBRACE, T_COMMA, T_SEMICOLON, T_EOF, T_NAME, T_NUMBER, T_STRING, Token



class Tokenizer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.current_char = self.text[self.pos] if self.pos < len(self.text) else None

    def advance(self):
        """Перемещает указатель на следующий символ"""
        self.pos += 1
        if self.pos < len(self.text):
            self.current_char = self.text[self.pos]
        else:
            self.current_char = None

    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def skip_comment(self):
        # Пропускает однострочный комментарий //
        if self.current_char == '/' and self.pos + 1 < len(self.text) and self.text[self.pos + 1] == '/':
            while self.current_char is not None and self.current_char != '\n':
                self.advance()
            # Пропускаем и сам символ новой строки
            self.skip_whitespace()


    def get_number(self):
        result = ''
        if self.current_char == '-':
            result += '-'
            self.advance()
            
        while self.current_char is not None and self.current_char.isdigit():
            result += self.current_char
            self.advance()
            
        if self.current_char == '.':
            result += '.'
            self.advance()
            while self.current_char is not None and self.current_char.isdigit():
                result += self.current_char
                self.advance()
            return Token(T_NUMBER, float(result))
        else:
            return Token(T_NUMBER, int(result))

    def get_string(self):
        quote_char = self.current_char
        self.advance() # Пропускаем открывающую кавычку
        result = ''
        while self.current_char is not None and self.current_char != quote_char:
            result += self.current_char
            self.advance()
        self.advance() # Пропускаем закрывающую кавычку
        return Token(T_STRING, result)

    def get_name(self):
        result = ''
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()
        return Token(T_NAME, result)


    def get_next_token(self):
        """Основной метод, который разбирает текст и возвращает следующий токен"""
        while self.current_char is not None:
            self.skip_whitespace()
            self.skip_comment()

            if self.current_char is None:
                break
                
            if self.current_char.isspace():
                self.skip_whitespace()
                continue
                
            if self.current_char in ('"', "'"):
                return self.get_string()

            if self.current_char.isdigit() or (self.current_char == '-' and self.pos + 1 < len(self.text) and self.text[self.pos+1].isdigit()):
                return self.get_number()

            if self.current_char.isalnum() or self.current_char == '_':
                return self.get_name()
            
            # Односимвольные токены
            char_map = {
                '(': T_LPAREN, ')': T_RPAREN,
                '{': T_LBRACE, '}': T_RBRACE,
                ',': T_COMMA, ';': T_SEMICOLON
            }
            if self.current_char in char_map:
                token_type = char_map[self.current_char]
                self.advance()
                return Token(token_type)

            raise Exception(f"Неизвестный символ: '{self.current_char}'")

        return Token(T_EOF)
    
    def tokenize(self):
        """Возвращает список всех токенов из исходного кода"""
        tokens = []
        token = self.get_next_token()
        while token.type != T_EOF:
            tokens.append(token)
            token = self.get_next_token()
        tokens.append(token) # Добавляем EOF в конец
        return tokens