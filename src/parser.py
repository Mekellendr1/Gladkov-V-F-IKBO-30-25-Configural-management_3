"""Тонкая обёртка над парсером Lark для языка конфигураций.

Загружает src/grammar.lark, разбирает исходный текст и превращает
каждое исключение lark в LanguageLevelError с номером строки,
столбца и проблемным фрагментом исходника.
"""

from functools import lru_cache
from pathlib import Path

from lark import Lark, Tree
from lark.exceptions import (
    UnexpectedCharacters,
    UnexpectedInput,
    UnexpectedToken,
)

from src.constants import SNIPPET_MAX_LENGTH, UNKNOWN_POSITION
from src.errors import LanguageLevelError

GRAMMAR_FILENAME = "grammar.lark"


@lru_cache(maxsize=None)
def _load_parser() -> Lark:
    """Создаёт парсер Lark из файла грамматики рядом с этим модулем."""
    grammar_path = Path(__file__).parent / GRAMMAR_FILENAME
    return Lark(grammar_path.read_text(encoding="utf-8"), parser="lalr")


def _source_line(source: str, line: int) -> str:
    """Возвращает текст указанной строки исходника (нумерация с 1)."""
    lines = source.splitlines()
    if 0 < line <= len(lines):
        return lines[line - 1]
    return ""


def _snippet_for(error: UnexpectedInput, source: str) -> str:
    """Извлекает короткий фрагмент вокруг позиции ошибки."""
    position = getattr(error, "pos_in_stream", None)
    if position is None or not (0 <= position < len(source)):
        return _source_line(source, getattr(error, "line", UNKNOWN_POSITION))
    end = min(position + SNIPPET_MAX_LENGTH, len(source))
    return source[position:end].splitlines()[0]


def _to_language_error(
    error: UnexpectedInput, source: str
) -> LanguageLevelError:
    """Преобразует ошибку разбора lark в наш LanguageLevelError."""
    line = getattr(error, "line", UNKNOWN_POSITION) or UNKNOWN_POSITION
    column = getattr(error, "column", UNKNOWN_POSITION) or UNKNOWN_POSITION
    snippet = _snippet_for(error, source)
    if isinstance(error, UnexpectedCharacters):
        message = f"Unexpected character {error.char!r}"
    elif isinstance(error, UnexpectedToken):
        expected = ", ".join(sorted(error.expected))
        message = (
            f"Unexpected token {error.token!r}; "
            f"expected one of: {expected}"
        )
    else:
        message = "Syntax error"
    return LanguageLevelError(message, line, column, snippet)


def parse_source(source: str) -> Tree:
    """Разбирает исходный текст и возвращает синтаксическое дерево.

    Args:
        source: текст конфигурации на учебном языке.

    Returns:
        Дерево разбора Lark для всей программы.

    Raises:
        LanguageLevelError: при любой синтаксической ошибке, со
            строкой, столбцом и проблемным фрагментом в сообщении.
    """
    try:
        return _load_parser().parse(source)
    except UnexpectedInput as error:
        raise _to_language_error(error, source) from error
