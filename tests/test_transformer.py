"""Тесты трансформера дерева разбора в объявления."""

from src.ast_nodes import (
    ArrayValue,
    Declaration,
    ExpressionNode,
    NameRef,
    NumberValue,
)
from src.parser import parse_source
from src.transformer import transform_program

EXPECTED_ONE = 1.0
EXPECTED_TWO = 2.0
EXPECTED_THREE = 3.0
EXPECTED_NEGATIVE = -2.5
FIRST_ELEMENT = 0
SECOND_ELEMENT = 1
THIRD_ELEMENT = 2
SINGLE_ELEMENT_LENGTH = 1


def number(value: float) -> NumberValue:
    """Возвращает узел NumberValue с заданным значением float."""
    return NumberValue(value)


def array(*items) -> ArrayValue:
    """Возвращает узел ArrayValue с заданными дочерними узлами."""
    return ArrayValue(tuple(items))


def ref(name: str) -> NameRef:
    """Возвращает узел NameRef, указывающий на заданное имя константы."""
    return NameRef(name)


def expr(operator: str, left, right) -> ExpressionNode:
    """Возвращает невычисленный узел бинарного выражения."""
    return ExpressionNode(operator, left, right)


def declarations(source: str):
    """Разбирает и преобразует исходный текст в объекты объявлений."""
    return transform_program(parse_source(source))


def single(source: str) -> Declaration:
    """Преобразует однострочную программу и возвращает её объявление."""
    items = declarations(source)
    assert len(items) == SINGLE_ELEMENT_LENGTH
    return items[0]


def test_number_declaration():
    """Обычный литерал float становится узлом NumberValue."""
    assert single("A: 1.0").value == number(EXPECTED_ONE)


def test_signed_number_declaration():
    """Знаки в числовых литералах сохраняются при преобразовании."""
    assert single("A: -2.5").value == number(EXPECTED_NEGATIVE)


def test_empty_array_is_allowed():
    """Принятое решение допускает '( ) как пустой массив."""
    assert single("A: '( )").value == array()


def test_flat_array():
    """Плоский массив сохраняет порядок элементов и значения чисел."""
    expected = array(number(EXPECTED_ONE), number(EXPECTED_TWO))
    assert single("A: '( 1.0 2.0 )").value == expected


def test_nested_array():
    """Вложенные массивы сохраняют структуру вложенности."""
    inner = array(number(EXPECTED_THREE))
    outer = array(number(EXPECTED_ONE), inner)
    assert single("A: '( 1.0 '( 3.0 ) )").value == outer


def test_deeply_nested_arrays():
    """Несколько уровней вложенности массивов остаются целыми."""
    deepest = array()
    middle = array(deepest)
    top = array(middle, number(EXPECTED_TWO))
    assert single("A: '( '( '( ) ) 2.0 )").value == top


def test_array_of_empty_arrays():
    """Несколько пустых вложенных массивов остаются раздельными."""
    first_empty = array()
    second_empty = array()
    expected = array(first_empty, second_empty)
    assert single("A: '( '( ) '( ) )").value == expected


def test_expression_stays_unevaluated():
    """Значение-выражение становится ExpressionNode, а не числом."""
    expected = expr("+", number(EXPECTED_ONE), number(EXPECTED_TWO))
    assert single("A: ^[+ 1.0 2.0]").value == expected


def test_expression_with_name_reference():
    """Операнд NAME становится узлом NameRef внутри выражения."""
    expected = expr("+", ref("B"), number(EXPECTED_ONE))
    assert single("A: ^[+ B 1.0]").value == expected


def test_nested_expression_operand():
    """Вложенное выражение используется напрямую как узел-операнд."""
    inner = expr("mod()", number(EXPECTED_TWO), number(EXPECTED_ONE))
    outer = expr("+", ref("B"), inner)
    assert single("A: ^[+ B ^[mod() 2.0 1.0]]").value == outer


def test_multiple_declarations_keep_order():
    """Объявления выходят в порядке исходника со своими именами."""
    items = declarations("A: 1.0\nB: '( )\n")
    names = [item.name for item in items]
    assert names == ["A", "B"]


def test_line_comment_between_items():
    """Комментарий NB. между объявлениями не создаёт элементов."""
    items = declarations("NB. header\nA: 1.0\nNB. footer\n")
    assert len(items) == SINGLE_ELEMENT_LENGTH


def test_comment_inside_array():
    """Комментарии внутри литерала массива игнорируются парсером."""
    source = "A: '( 1.0 NB. mid\n2.0 ) <!-- tail -->"
    expected = array(number(EXPECTED_ONE), number(EXPECTED_TWO))
    assert single(source).value == expected


def test_block_comment_split_across_lines():
    """Блочный комментарий на несколько строк допустим везде, где пробелы."""
    source = "A: <!-- one\ntwo --> '( 1.0 )\n"
    assert single(source).value == array(number(EXPECTED_ONE))


def test_comment_before_and_after_expression():
    """Комментарии вокруг выражения не меняют его форму."""
    source = "NB. lead\nA: ^[pow() 2.0 3.0] NB. trail\n"
    expected = expr(
        "pow()", number(EXPECTED_TWO), number(EXPECTED_THREE)
    )
    assert single(source).value == expected


def test_empty_program_has_no_declarations():
    """Программа только из комментариев даёт пустой список объявлений."""
    assert declarations("NB. nothing\n<!-- here -->\n") == []


def test_declaration_names_are_preserved():
    """Имена констант переживают преобразование без изменений."""
    assert single("LONGNAME: 1.0").name == "LONGNAME"


def test_array_length_matches_elements():
    """В преобразованном массиве ровно столько элементов, сколько записано."""
    value = single("A: '( 1.0 2.0 3.0 )").value
    assert len(value.items) == THIRD_ELEMENT + SINGLE_ELEMENT_LENGTH


def test_nested_array_element_positions():
    """Элементы сохраняют позиции после разбора вложенного массива."""
    value = single("A: '( 1.0 '( 2.0 ) 3.0 )").value
    assert value.items[FIRST_ELEMENT] == number(EXPECTED_ONE)
    assert value.items[SECOND_ELEMENT] == array(number(EXPECTED_TWO))
    assert value.items[THIRD_ELEMENT] == number(EXPECTED_THREE)


def test_empty_array_inside_expression_free_program():
    """Пустые массивы не на верхнем уровне тоже остаются пустыми."""
    value = single("A: '( '( ) )").value
    assert len(value.items) == SINGLE_ELEMENT_LENGTH
    assert value.items[FIRST_ELEMENT].items == ()
