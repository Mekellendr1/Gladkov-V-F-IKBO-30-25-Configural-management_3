"""Тесты грамматики: допустимые конструкции и один негативный на правило."""

import pytest

from src.errors import LanguageLevelError
from src.parser import parse_source

EXPECTED_ONE_DECLARATION = 1
EXPECTED_TWO_DECLARATIONS = 2
EXPECTED_ERROR_LINE = 2
MIN_COLUMN = 0


def test_empty_program_is_valid():
    """Пустой исходник разбирается в пустое дерево программы."""
    assert parse_source("").children == []


def test_number_declaration():
    """Объявление константы float разбирается в один элемент."""
    tree = parse_source("PI: 3.14")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_signed_numbers():
    """Числа могут иметь явный знак."""
    tree = parse_source("A: -2.5\nB: +7.0")
    assert len(tree.children) == EXPECTED_TWO_DECLARATIONS


def test_array_declaration():
    """Литерал массива с элементами через пробел разбирается."""
    tree = parse_source("PTS: '( 1.0 2.0 3.0 )")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_empty_array_declaration():
    """Принятое решение допускает пустой литерал массива."""
    tree = parse_source("E: '( )")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_nested_array_declaration():
    """Массивы вкладываются, внутренняя структура сохраняется."""
    tree = parse_source("M: '( 1.0 '( 2.0 3.0 ) )")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_expression_with_addition():
    """Префиксное выражение сложения разбирается."""
    tree = parse_source("A: 1.0\nB: ^[+ A 2.0]")
    assert len(tree.children) == EXPECTED_TWO_DECLARATIONS


def test_expression_with_mod_and_pow():
    """mod() и pow() — допустимые бинарные операторы."""
    tree = parse_source("C: ^[mod() 5.0 2.0]\nD: ^[pow() 2.0 8.0]")
    assert len(tree.children) == EXPECTED_TWO_DECLARATIONS


def test_nested_expression_operand():
    """Операндами могут быть вложенные выражения."""
    tree = parse_source("E: ^[+ ^[mod() 4.0 2.0] 1.0]")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_line_comment():
    """Комментарии NB. идут до конца строки."""
    tree = parse_source("NB. header\nA: 1.0 NB. trailing")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_block_comment():
    """Блочные комментарии занимают строки и игнорируются."""
    tree = parse_source("<!-- start\nend -->\nA: 1.0")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_integer_literal_is_rejected():
    """Голые целые литералы вроде 1 запрещены спецификацией."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: 1")


def test_lowercase_name_is_rejected():
    """Имена должны состоять только из заглавных букв."""
    with pytest.raises(LanguageLevelError):
        parse_source("pi: 3.14")


def test_unclosed_array_is_rejected():
    """Незакрытый литерал массива — синтаксическая ошибка."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: '( 1.0 2.0")


def test_unclosed_block_comment_is_rejected():
    """Незакрытый блочный комментарий — синтаксическая ошибка."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: 1.0 <!-- never closed")


def test_wrong_operand_count_is_rejected():
    """Выражения принимают ровно два операнда."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: ^[+ 1.0]")


def test_unknown_operator_is_rejected():
    """Существуют только три перечисленных оператора."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: ^[/ 2.0 1.0]")


def test_string_value_is_rejected():
    """В языке нет строковых значений."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: 'hello'")


def test_semicolon_terminator_is_rejected():
    """Объявления не заканчиваются точкой с запятой."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: 1.0;")


def test_error_carries_position_and_snippet():
    """Ошибки разбора сообщают строку, столбец и проблемный фрагмент."""
    with pytest.raises(LanguageLevelError) as excinfo:
        parse_source("A: 1.0\nB: ;oops")
    error = excinfo.value
    assert error.line == EXPECTED_ERROR_LINE
    assert error.column > MIN_COLUMN
    assert ";" in error.snippet
