

from kotazy.stdlib import populate_stdlib

from kotazy.parser import Parser
from kotazy.tokenizer import Tokenizer
from kotazy.tokens import BlockNode, NameNode

# Сигнал для реализации `ret`
class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value

class Scope:
    """Представляет область видимости (глобальную или локальную)"""
    def __init__(self, parent=None):
        self.parent = parent
        self.variables = {}

    def get(self, name):
        if name in self.variables:
            return self.variables[name]
        if self.parent:
            return self.parent.get(name)
        raise NameError(f"Имя '{name}' не определено")

    def set(self, name, value):
        # Если переменная уже есть в текущей или внешней области, обновить её там
        if name in self.variables:
            self.variables[name] = value
        elif self.parent:
            self.parent.set(name, value)
        else:
            # Если нигде не найдено — создать в текущей области
            self.variables[name] = value


class UserDefinedFunction:
    """Представляет функцию, определённую пользователем через `def`"""
    def __init__(self, name, param_names, body_node, definition_scope):
        self.name = name
        self.param_names = param_names
        self.body = body_node
        self.definition_scope = definition_scope

    def __call__(self, interpreter, args):
        if len(args) != len(self.param_names):
            raise TypeError(f"{self.name} ожидает {len(self.param_names)} аргументов, получено {len(args)}")

        # Создаем новую область видимости для вызова функции
        call_scope = Scope(parent=self.definition_scope)
        for name, value in zip(self.param_names, args):
            call_scope.set(name, value)
        
        try:
            # Выполняем тело функции в ее новой области видимости
            interpreter.visit(self.body, call_scope)
        except ReturnSignal as ret:
            return ret.value
        
        return None # Если нет явного ret

class Interpreter:
    def __init__(self):
        self.global_scope = Scope()
        populate_stdlib(self.global_scope)


    def visit(self, node, scope):
        """Основной метод обхода дерева"""
        method_name = f'visit_{type(node).__name__}'
        method = getattr(self, method_name, self.no_visit_method)
        return method(node, scope)

    def no_visit_method(self, node, scope):
        raise Exception(f'Нет метода visit_{type(node).__name__}')
        
    def visit_NumberNode(self, node, scope):
        return node.value

    def visit_StringNode(self, node, scope):
        return node.value

    def visit_NameNode(self, node, scope):
        return scope.get(node.name)

    def visit_BlockNode(self, node, scope):
        result = None
        for statement in node.statements:
            result = self.visit(statement, scope)
        return result

    def visit_CallNode(self, node, scope):
        callee_name = node.callee.name

        # --- Обработка специальных форм (не вычисляют все аргументы сразу) ---
        if callee_name == 'set':
            var_name_node = node.args[0]
            if not isinstance(var_name_node, NameNode):
                raise TypeError("Первый аргумент 'set' должен быть именем")
            value = self.visit(node.args[1], scope)
            scope.set(var_name_node.name, value)
            return value

        if callee_name == 'def':
            func_name_node = node.args[0]
            if not isinstance(func_name_node, NameNode):
                raise TypeError("Первый аргумент 'def' должен быть именем функции")
            
            param_nodes = node.args[1:-1]
            param_names = []
            for p_node in param_nodes:
                if not isinstance(p_node, NameNode):
                    raise TypeError("Параметры функции должны быть именами")
                param_names.append(p_node.name)
            
            body_node = node.args[-1]
            if not isinstance(body_node, BlockNode):
                raise TypeError("Тело функции должно быть блоком кода {...}")

            func = UserDefinedFunction(func_name_node.name, param_names, body_node, scope)
            scope.set(func_name_node.name, func)
            return None

        if callee_name == 'if':
            condition = self.visit(node.args[0], scope)
            if condition:
                return self.visit(node.args[1], scope)
            return None

        if callee_name == 'while':
            condition_node = node.args[0]
            body_node = node.args[1]
            while self.visit(condition_node, scope):
                self.visit(body_node, scope)
            return None

        if callee_name == 'for':
            var_name_node = node.args[0]
            if not isinstance(var_name_node, NameNode):
                 raise TypeError("Первый аргумент 'for' должен быть именем переменной")
            
            iterable = self.visit(node.args[1], scope)
            body_node = node.args[2]

            for item in iterable:
                loop_scope = Scope(parent=scope)
                loop_scope.set(var_name_node.name, item)
                self.visit(body_node, loop_scope)
            return None

        if callee_name == 'ret':
            value = self.visit(node.args[0], scope) if node.args else None
            raise ReturnSignal(value)

        # --- Обычный вызов функции ---
        callee = self.visit(node.callee, scope)
        args = [self.visit(arg, scope) for arg in node.args]

        if callable(callee):
            if isinstance(callee, UserDefinedFunction):
                return callee(self, args)
            else: # Встроенная python-функция
                return callee(*args)
        else:
            raise TypeError(f"'{callee_name}' не является функцией")

    def interpret(self, ast):
        if ast is None:
            return
        return self.visit(ast, self.global_scope)


def run(code):
    """Полный цикл: токенизация -> парсинг -> интерпретация"""
    # print("--- ЗАПУСК КОДА ---")
    try:
        # 1. Токенизация
        tokenizer = Tokenizer(code)
        tokens = tokenizer.tokenize()
        # print("Токены:", tokens)

        # 2. Парсинг
        parser = Parser(tokens)
        ast = parser.parse()
        # print("AST:", ast)
        
        # 3. Интерпретация
        interpreter = Interpreter()
        interpreter.interpret(ast)
    except (Exception, NameError, TypeError) as e:
        print(f"ОШИБКА ВЫПОЛНЕНИЯ: {e}")
    # print("--- КОНЕЦ ВЫПОЛНЕНИЯ ---\n")
