"""Сериализация вычисленной программы в текст TOML.

Эмиттер принимает объекты Declaration, значения которых уже
сведены к числам и массивам, преобразует их в обычные данные
Python и записывает через tomli-w. Порядок объявлений и
вложенность массивов сохраняются; вычисления здесь не выполняются.
"""

import tomli_w

from src.ast_nodes import ArrayValue, Declaration, NumberValue


def _plain_value(value):
    """Преобразует один узел вычисленного значения в данные Python.

    Args:
        value: NumberValue или ArrayValue, созданный вычислителем.

    Returns:
        Float для числа и список для массива; вложенные массивы
        преобразуются рекурсивно.

    Raises:
        TypeError: если значение не является вычисленным литералом.
    """
    if isinstance(value, NumberValue):
        return value.value
    if isinstance(value, ArrayValue):
        return [_plain_value(item) for item in value.items]
    name = type(value).__name__
    raise TypeError(f"cannot emit unresolved value of type {name}")


def to_document(declarations: list[Declaration]) -> dict:
    """Сопоставляет имена объявлений значениям в порядке исходника.

    Args:
        declarations: вычисленные объявления от вычислителя.

    Returns:
        Словарь, порядок вставки которого совпадает с порядком
        исходного текста.
    """
    document: dict = {}
    for decl in declarations:
        document[decl.name] = _plain_value(decl.value)
    return document


def emit_toml(declarations: list[Declaration]) -> str:
    """Сериализует вычисленную программу в текст TOML.

    Args:
        declarations: вычисленные объявления от вычислителя.

    Returns:
        Текст TOML с одним присваиванием на объявление в порядке
        исходника и сохранённой вложенностью массивов.

    Raises:
        TypeError: если объявление всё ещё содержит невычисленный узел.
    """
    return tomli_w.dumps(to_document(declarations))
