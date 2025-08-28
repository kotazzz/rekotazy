import math
import operator

def populate_stdlib(scope):
    # Математические и логические операции
    scope.set('add', lambda *args: sum(args))
    scope.set('sub', lambda a, b: a - b)
    scope.set('mul', lambda *args: math.prod(args))
    scope.set('div', lambda a, b: a / b)
    scope.set('mod', lambda a, b: a % b)
    
    scope.set('eq', operator.eq)
    scope.set('neq', operator.ne)
    scope.set('lt', operator.lt)
    scope.set('gt', operator.gt)
    scope.set('lte', operator.le)
    scope.set('gte', operator.ge)

    # Ввод-вывод
    scope.set('out', lambda *args: print(*args))
    scope.set('in', lambda: float(input()))

    # Работа с последовательностями
    scope.set('rng', lambda n: list(range(int(n))))
    scope.set('list', lambda *args: list(args))
    scope.set('get', lambda lst, idx: lst[int(idx)])
    scope.set('append', lambda lst, val: lst.append(val))
    scope.set('len', lambda lst: len(lst))
