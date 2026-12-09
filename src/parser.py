"""Thin wrapper around the Lark parser for the config language.

Loads src/grammar.lark, parses source text and converts every
lark exception into LanguageLevelError carrying line, column and
the offending source fragment.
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
    """Build the Lark parser from the grammar file next to this module."""
    grammar_path = Path(__file__).parent / GRAMMAR_FILENAME
    return Lark(grammar_path.read_text(encoding="utf-8"), parser="lalr")


def _source_line(source: str, line: int) -> str:
    """Return the text of the given one-based source line."""
    lines = source.splitlines()
    if 0 < line <= len(lines):
        return lines[line - 1]
    return ""


def _snippet_for(error: UnexpectedInput, source: str) -> str:
    """Extract a short fragment around the error position."""
    position = getattr(error, "pos_in_stream", None)
    if position is None or not (0 <= position < len(source)):
        return _source_line(source, getattr(error, "line", UNKNOWN_POSITION))
    end = min(position + SNIPPET_MAX_LENGTH, len(source))
    return source[position:end].splitlines()[0]


def _to_language_error(
    error: UnexpectedInput, source: str
) -> LanguageLevelError:
    """Convert a lark parse error into our LanguageLevelError."""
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
    """Parse source text and return the syntax tree.

    Args:
        source: configuration text in the teaching language.

    Returns:
        The Lark parse tree for the whole program.

    Raises:
        LanguageLevelError: on any syntax error, with line, column
            and the offending fragment in the message.
    """
    try:
        return _load_parser().parse(source)
    except UnexpectedInput as error:
        raise _to_language_error(error, source) from error
