"""Трансформер, превращающий дерево разбора Lark в узлы программы.

``transform_program`` преобразует разобранное дерево в список
объектов Declaration: числа становятся NumberValue, массивы —
ArrayValue с сохранением вложенности, а выражения констант
остаются ExpressionNode для вычислителя (без вычислений здесь).
"""

from lark import Token, Transformer, Tree

from src.ast_nodes import (
    ArrayValue,
    Declaration,
    ExpressionNode,
    NameRef,
    NumberValue,
)


def _unwrap_expr(value):
    """Возвращает узел выражения, хранящийся в слоте операнда.

    Вложенное правило ``expr`` делит имя с псевдонимом значения,
    поэтому может прийти обёрнутым в одно или несколько
    промежуточных деревьев; обычные значения проходят без
    изменений.
    """
    while isinstance(value, Tree) and len(value.children) == 1:
        value = value.children[0]
    return value


class ProgramTransformer(Transformer):
    """Строит узлы объявлений из дерева разбора."""

    def number(self, items):
        """Преобразует токен NUMBER в узел литерала float."""
        token = items[0]
        return NumberValue(float(str(token)))

    def ref(self, items):
        """Преобразует токен операнда NAME в узел ссылки."""
        return NameRef(str(items[0]))

    def array(self, items):
        """Собирает дочерние значения в узел массива, сохраняя вложенность.

        Псевдоним правила значения внутри этого правила также
        называется ``array``, поэтому вызов-обёртка приходит с
        одним потомком и пропускает внутренний узел напрямую.
        """
        if len(items) == 1 and not isinstance(items[0], Token):
            return _unwrap_expr(items[0])
        values = tuple(
            item for item in items if not isinstance(item, Token)
        )
        return ArrayValue(values)

    def expr(self, items):
        """Строит невычисленный узел бинарного выражения.

        Псевдоним значения делит имя ``expr`` с правилом, поэтому
        этот обработчик также вызывается для узлов-обёрток с
        одним потомком; они просто пропускают внутренний узел.
        """
        if len(items) == 1:
            return _unwrap_expr(items[0])
        operator = str(items[0])
        left = _unwrap_expr(items[1])
        right = _unwrap_expr(items[2])
        return ExpressionNode(operator, left, right)

    def item(self, items):
        """Связывает объявленное имя с узлом его значения.

        Токен NAME несёт позицию объявления в исходнике, чтобы
        семантические ошибки могли указывать на неё.
        """
        token = items[0]
        name = str(token)
        value = items[1]
        return Declaration(name, value, token.line, token.column)

    def start(self, items):
        """Возвращает упорядоченный список объявлений."""
        return list(items)


def transform_program(tree: Tree):
    """Преобразует дерево разбора в список узлов Declaration.

    Args:
        tree: дерево Lark, созданное ``parse_source``.

    Returns:
        Список объектов Declaration в порядке исходника; значения
        выражений остаются невычисленными экземплярами
        ExpressionNode.
    """
    return ProgramTransformer().transform(tree)
