"""Инструмент командной строки транспилятора nb2toml.

Читает файл конфигурации, транспилирует его в TOML и записывает
результат в выходной файл. Выход создаётся только после успешной
генерации TOML в памяти; ошибки выводятся в stderr.
"""

import argparse
import sys
from pathlib import Path

from src.constants import EXIT_IO_ERROR, EXIT_LANGUAGE_ERROR, EXIT_OK
from src.emitter import emit_toml
from src.errors import LanguageLevelError
from src.evaluator import evaluate_program
from src.parser import parse_source
from src.transformer import transform_program


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает обязательные ключи -i/--input и -o/--output.

    Args:
        argv: аргументы командной строки без имени программы.

    Returns:
        Пространство имён argparse с полями input и output.
    """
    parser = argparse.ArgumentParser(
        prog="nb2toml",
        description="Транспиляция учебного языка конфигураций в TOML.",
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="путь к входному файлу конфигурации",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="путь к выходному файлу TOML",
    )
    return parser.parse_args(argv)


def _read_input(path: str) -> str:
    """Читает исходный текст конфигурации из файла.

    Args:
        path: путь к входному файлу.

    Returns:
        Содержимое файла как текст UTF-8.

    Raises:
        OSError: если файл не существует или не читается.
    """
    return Path(path).read_text(encoding="utf-8")


def _transpile(text: str) -> str:
    """Прогоняет текст через весь конвейер до строки TOML.

    Args:
        text: исходный текст на учебном языке конфигураций.

    Returns:
        Готовый текст TOML, вычисленный в памяти.

    Raises:
        LanguageLevelError: при синтаксической или семантической
            ошибке исходника.
    """
    tree = parse_source(text)
    declarations = transform_program(tree)
    resolved = evaluate_program(declarations)
    return emit_toml(resolved)


def _write_output(path: str, text: str) -> None:
    """Записывает готовый TOML в выходной файл.

    Args:
        path: путь к выходному файлу.
        text: сериализованный текст TOML.

    Raises:
        OSError: если файл не удаётся создать или записать.
    """
    Path(path).write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI: читает, транспилирует, записывает.

    Args:
        argv: аргументы командной строки без имени программы.

    Returns:
        EXIT_OK при успехе; ошибки завершают процесс с кодами
        EXIT_LANGUAGE_ERROR или EXIT_IO_ERROR.
    """
    args = _parse_args(argv)
    try:
        source = _read_input(args.input)
        document = _transpile(source)
        _write_output(args.output, document)
    except LanguageLevelError as error:
        print(error.format(), file=sys.stderr)
        sys.exit(EXIT_LANGUAGE_ERROR)
    except OSError as error:
        print(str(error), file=sys.stderr)
        sys.exit(EXIT_IO_ERROR)
    return EXIT_OK
