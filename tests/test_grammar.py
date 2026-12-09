"""Grammar tests: valid constructions and one negative per rule."""

import pytest

from src.errors import LanguageLevelError
from src.parser import parse_source

EXPECTED_ONE_DECLARATION = 1
EXPECTED_TWO_DECLARATIONS = 2
EXPECTED_ERROR_LINE = 2
MIN_COLUMN = 0


def test_empty_program_is_valid():
    """An empty source parses to an empty program tree."""
    assert parse_source("").children == []


def test_number_declaration():
    """A float constant declaration parses into one item."""
    tree = parse_source("PI: 3.14")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_signed_numbers():
    """Numbers may carry an explicit sign."""
    tree = parse_source("A: -2.5\nB: +7.0")
    assert len(tree.children) == EXPECTED_TWO_DECLARATIONS


def test_array_declaration():
    """An array literal with space separated elements parses."""
    tree = parse_source("PTS: '( 1.0 2.0 3.0 )")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_empty_array_declaration():
    """The accepted decision allows an empty array literal."""
    tree = parse_source("E: '( )")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_nested_array_declaration():
    """Arrays nest and the inner structure is preserved."""
    tree = parse_source("M: '( 1.0 '( 2.0 3.0 ) )")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_expression_with_addition():
    """A prefix addition expression parses."""
    tree = parse_source("A: 1.0\nB: ^[+ A 2.0]")
    assert len(tree.children) == EXPECTED_TWO_DECLARATIONS


def test_expression_with_mod_and_pow():
    """mod() and pow() are valid binary operators."""
    tree = parse_source("C: ^[mod() 5.0 2.0]\nD: ^[pow() 2.0 8.0]")
    assert len(tree.children) == EXPECTED_TWO_DECLARATIONS


def test_nested_expression_operand():
    """Operands may be nested expressions."""
    tree = parse_source("E: ^[+ ^[mod() 4.0 2.0] 1.0]")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_line_comment():
    """NB. comments run to the end of the line."""
    tree = parse_source("NB. header\nA: 1.0 NB. trailing")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_block_comment():
    """Block comments span lines and are ignored."""
    tree = parse_source("<!-- start\nend -->\nA: 1.0")
    assert len(tree.children) == EXPECTED_ONE_DECLARATION


def test_integer_literal_is_rejected():
    """Bare integer literals like 1 are forbidden by the spec."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: 1")


def test_lowercase_name_is_rejected():
    """Names must be uppercase letters only."""
    with pytest.raises(LanguageLevelError):
        parse_source("pi: 3.14")


def test_unclosed_array_is_rejected():
    """An unterminated array literal is a syntax error."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: '( 1.0 2.0")


def test_unclosed_block_comment_is_rejected():
    """An unterminated block comment is a syntax error."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: 1.0 <!-- never closed")


def test_wrong_operand_count_is_rejected():
    """Expressions take exactly two operands."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: ^[+ 1.0]")


def test_unknown_operator_is_rejected():
    """Only the three listed operators exist."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: ^[/ 2.0 1.0]")


def test_string_value_is_rejected():
    """The language has no string values."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: 'hello'")


def test_semicolon_terminator_is_rejected():
    """Declarations do not end with a semicolon."""
    with pytest.raises(LanguageLevelError):
        parse_source("A: 1.0;")


def test_error_carries_position_and_snippet():
    """Parse errors report line, column and the bad fragment."""
    with pytest.raises(LanguageLevelError) as excinfo:
        parse_source("A: 1.0\nB: ;oops")
    error = excinfo.value
    assert error.line == EXPECTED_ERROR_LINE
    assert error.column > MIN_COLUMN
    assert ";" in error.snippet
