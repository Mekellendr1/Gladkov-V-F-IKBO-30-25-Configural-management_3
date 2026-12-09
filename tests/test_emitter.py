"""Тесты эмиттера TOML: цикл туда-обратно, порядок и вложенность."""

import tomllib

import pytest

from src.ast_nodes import (
    ArrayValue,
    Declaration,
    ExpressionNode,
    NumberValue,
)
from src.emitter import emit_toml, to_document
from src.evaluator import evaluate_program
from src.parser import parse_source
from src.transformer import transform_program

EXPECTED_SIMPLE = {"PI": 3.14, "NEG": -2.5}
EXPECTED_EMPTY_ARRAY: dict[str, list] = {"E": []}
EXPECTED_NESTED = {"M": [1.0, [2.0, 3.0], []]}
EXPECTED_DEEP = {"D": [[1.0], [2.0, [3.0]]]}
EXPECTED_EVALUATED = {"A": 2.0, "B": 8.0, "C": 2.0, "D": 10.0}
EXPECTED_ARRAY_EXPR = {"A": [1.0, 5.0, [4.0]]}
EXPECTED_HAND_BUILT = {"B": [1.0], "A": 2.0}
EXPECTED_ORDER = ["ZULU", "ALPHA", "MIKE"]
EXPECTED_HAND_BUILT_ORDER = ["B", "A"]
EXPECTED_EMPTY_DOCUMENT: dict[str, object] = {}
EXPECTED_TEXT_LINES = 3
EXPECTED_ASSIGNMENT = "PI = 3.14"
EXPECTED_FLOAT_ASSIGNMENT = "A = 2.0"
EMPTY_TEXT = ""

SIMPLE_SOURCE = "PI: 3.14\nNEG: -2.5"
EMPTY_ARRAY_SOURCE = "E: '( )"
NESTED_SOURCE = "M: '( 1.0 '( 2.0 3.0 ) '( ) )"
DEEP_SOURCE = "D: '( '( 1.0 ) '( 2.0 '( 3.0 ) ) )"
ARRAY_EXPR_SOURCE = "A: '( 1.0 ^[+ 2.0 3.0] '( 4.0 ) )"
ORDER_SOURCE = "ZULU: 1.0\nALPHA: 2.0\nMIKE: 3.0"
COMMENTS_ONLY_SOURCE = "NB. header\n<!-- block -->\n"
EVALUATED_SOURCE = (
    "A: 2.0\n"
    "B: ^[pow() A 3.0]\n"
    "C: ^[mod() B 3.0]\n"
    "D: ^[+ A B]"
)


def resolve(source: str):
    """Разбирает, преобразует и вычисляет исходник в объявления."""
    return evaluate_program(transform_program(parse_source(source)))


def round_trip(source: str) -> dict:
    """Сериализует исходник в TOML и читает обратно через tomllib."""
    return tomllib.loads(emit_toml(resolve(source)))


def test_plain_numbers_round_trip():
    """Знаковые литералы float переживают цикл TOML туда-обратно."""
    assert round_trip(SIMPLE_SOURCE) == EXPECTED_SIMPLE


def test_empty_array_round_trip():
    """Пустой массив становится пустым массивом TOML."""
    assert round_trip(EMPTY_ARRAY_SOURCE) == EXPECTED_EMPTY_ARRAY


def test_nested_arrays_round_trip():
    """Вложенность и внутренние пустые массивы сохраняются."""
    assert round_trip(NESTED_SOURCE) == EXPECTED_NESTED


def test_deeply_nested_arrays_round_trip():
    """Три уровня вложенности массивов остаются целыми."""
    assert round_trip(DEEP_SOURCE) == EXPECTED_DEEP


def test_expressions_are_resolved_before_emit():
    """Все три операции свёртываются до сериализации."""
    assert round_trip(EVALUATED_SOURCE) == EXPECTED_EVALUATED


def test_array_with_expression_round_trip():
    """Выражения внутри массивов сериализуются как их результаты."""
    assert round_trip(ARRAY_EXPR_SOURCE) == EXPECTED_ARRAY_EXPR


def test_declaration_order_is_preserved():
    """Имена следуют порядку исходника, а не алфавитному."""
    assert list(to_document(resolve(ORDER_SOURCE))) == EXPECTED_ORDER


def test_round_trip_keeps_declaration_order():
    """Сериализованный текст сохраняет тот же порядок объявлений."""
    assert list(round_trip(ORDER_SOURCE)) == EXPECTED_ORDER


def test_hand_built_declarations_emit_in_order():
    """Эмиттер работает и без парсера в конвейере."""
    declarations = [
        Declaration("B", ArrayValue((NumberValue(1.0),))),
        Declaration("A", NumberValue(2.0)),
    ]
    text = emit_toml(declarations)
    assert tomllib.loads(text) == EXPECTED_HAND_BUILT
    assert list(tomllib.loads(text)) == EXPECTED_HAND_BUILT_ORDER


def test_empty_program_emits_empty_text():
    """Отсутствие объявлений даёт пустой документ TOML."""
    assert emit_toml([]) == EMPTY_TEXT


def test_comments_only_program_round_trips_to_empty():
    """Программа только из комментариев даёт пустой документ."""
    assert round_trip(COMMENTS_ONLY_SOURCE) == EXPECTED_EMPTY_DOCUMENT


def test_to_document_uses_plain_python_types():
    """Массивы становятся списками, а не кортежами или узлами."""
    document = to_document(resolve(NESTED_SOURCE))
    assert isinstance(document["M"], list)
    assert document == EXPECTED_NESTED


def test_unresolved_expression_is_rejected():
    """Невычисленный узел выражения не может быть сериализован."""
    node = ExpressionNode("+", NumberValue(1.0), NumberValue(2.0))
    with pytest.raises(TypeError):
        emit_toml([Declaration("A", node)])


def test_emitted_text_has_one_line_per_declaration():
    """Каждое объявление становится ровно одной строкой присваивания."""
    text = emit_toml(resolve(ORDER_SOURCE))
    assert len(text.splitlines()) == EXPECTED_TEXT_LINES


def test_assignment_uses_toml_syntax():
    """Объявление становится присваиванием с голым заглавным ключом."""
    assert EXPECTED_ASSIGNMENT in emit_toml(resolve(SIMPLE_SOURCE))


def test_float_values_keep_fractional_part():
    """Целые float остаются float в TOML, а не становятся целыми."""
    text = emit_toml(resolve(EVALUATED_SOURCE))
    assert EXPECTED_FLOAT_ASSIGNMENT in text
