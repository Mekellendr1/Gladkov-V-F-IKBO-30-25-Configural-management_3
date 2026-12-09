"""Tests for arithmetic operations and the program evaluator."""

import pytest

from src.ast_nodes import ArrayValue, NumberValue
from src.errors import LanguageLevelError
from src.evaluator import evaluate_program
from src.operations import add, apply_operation, mod, power
from src.parser import parse_source
from src.transformer import transform_program

EXPECTED_SUM = 7.0
EXPECTED_NEGATIVE_SUM = -3.5
EXPECTED_MOD_POSITIVE = 1.0
EXPECTED_MOD_NEGATIVE_DIVIDEND = -2.0
EXPECTED_POWER = 8.0
EXPECTED_ZERO = 0.0
EXPECTED_SIGNED_SUM = -1.5
EXPECTED_PLAIN_FIRST = 1.5
EXPECTED_PLAIN_SECOND = -2.5
EXPECTED_REFERENCE_SUM = 8.0
EXPECTED_REFERENCE_MOD = 2.0
EXPECTED_NESTED_VALUES = (1.0, 5.0, (4.0,))
EXPECTED_ERROR_LINE = 2
EXPECTED_ERROR_COLUMN = 1
HUNDRED = 100.0
BIG_OPERAND = 1e308
OVERFLOW_BASE = 10.0
OVERFLOW_EXPONENT = 400.0
ADD_OVERFLOW_SOURCE = "A: ^[+ 1e307 1e307]"
MOD_BY_ZERO_SOURCE = "A: ^[mod() 5.0 0.0]"
POW_DOMAIN_SOURCE = "A: ^[pow() -4.0 0.5]"
POW_OVERFLOW_SOURCE = "A: ^[pow() 10.0 400.0]"
DUP_DECLARATION_SOURCE = "A: 1.0\nA: 2.0"
UNKNOWN_CONST_SOURCE = "B: 1.0\nA: ^[+ C 1.0]"
FORWARD_REF_SOURCE = "A: ^[+ B 1.0]\nB: 2.0"
ARRAY_IN_MATH_SOURCE = "A: '( 1.0 2.0)\nB: ^[+ A 1.0]"
NESTED_ARRAY_MATH_SOURCE = "B: '( '( 1.0 ))\nA: ^[mod() B 2.0]"
NESTED_EXPR_SOURCE = """
X: 2.0
Y: ^[+ X ^[pow() X 3.0]]
Z: ^[mod() Y ^[+ X 1.0]]
"""
EXPECTED_X = 2.0
EXPECTED_Y = 10.0
EXPECTED_Z = 1.0
EXPONENT_THREE = 3.0


def evaluate(source: str):
    """Parse, transform and evaluate a program in one call."""
    declarations = transform_program(parse_source(source))
    return evaluate_result(declarations)


def evaluate_result(declarations):
    """Run the evaluator on already transformed declarations."""
    return evaluate_program(declarations)


def value_of(result, index: int):
    """Return the plain Python value of the given declaration."""
    return unwrap(result[index].value)


def unwrap(node):
    """Convert value nodes back to plain Python structures."""
    if isinstance(node, NumberValue):
        return node.value
    if isinstance(node, ArrayValue):
        return tuple(unwrap(item) for item in node.items)
    return node


def test_add_returns_float_sum():
    """Addition of two floats returns their sum."""
    assert add(EXPECTED_SUM - HUNDRED, HUNDRED) == EXPECTED_SUM


def test_add_handles_negative_operands():
    """Addition works with signed operands."""
    assert add(EXPECTED_NEGATIVE_SUM, 2.0) == EXPECTED_SIGNED_SUM


def test_mod_follows_sign_of_dividend():
    """Modulo is math.fmod: sign follows the dividend."""
    assert mod(HUNDRED + 1.0, HUNDRED) == EXPECTED_MOD_POSITIVE
    assert mod(-(HUNDRED + 2.0), HUNDRED) == (
        EXPECTED_MOD_NEGATIVE_DIVIDEND
    )


def test_mod_by_zero_is_error():
    """Division by zero in modulo raises ValueError."""
    with pytest.raises(ValueError):
        mod(EXPECTED_SUM, EXPECTED_ZERO)


def test_power_matches_math_pow():
    """Power returns the float exponentiation result."""
    assert power(EXPECTED_X, EXPONENT_THREE) == EXPECTED_POWER


def test_power_domain_error_is_reported():
    """Negative base with fractional exponent raises ValueError."""
    with pytest.raises(ValueError):
        power(-4.0, 0.5)


def test_power_overflow_is_reported():
    """Huge results are rejected instead of becoming infinity."""
    with pytest.raises(ValueError):
        power(OVERFLOW_BASE, OVERFLOW_EXPONENT)


def test_apply_operation_dispatches_all_three():
    """The dispatch table routes every registered operator."""
    assert apply_operation("+", 2.0, 5.0) == EXPECTED_SUM
    assert apply_operation("mod()", 101.0, 100.0) == (
        EXPECTED_MOD_POSITIVE
    )
    assert apply_operation("pow()", 2.0, 3.0) == EXPECTED_POWER


def test_evaluate_plain_numbers():
    """Declarations without expressions keep their values."""
    result = evaluate("A: 1.5\nB: -2.5")
    assert value_of(result, 0) == EXPECTED_PLAIN_FIRST
    assert value_of(result, 1) == EXPECTED_PLAIN_SECOND


def test_evaluate_all_operators():
    """Each operator computes its documented result."""
    result = evaluate(
        "S: ^[+ 2.0 5.0]\nM: ^[mod() 101.0 100.0]\n"
        "P: ^[pow() 2.0 3.0]"
    )
    assert value_of(result, 0) == EXPECTED_SUM
    assert value_of(result, 1) == EXPECTED_MOD_POSITIVE
    assert value_of(result, 2) == EXPECTED_POWER


def test_evaluate_nested_expressions():
    """Nested prefix expressions reduce innermost first."""
    result = evaluate(NESTED_EXPR_SOURCE)
    assert value_of(result, 0) == EXPECTED_X
    assert value_of(result, 1) == EXPECTED_Y
    assert value_of(result, 2) == EXPECTED_Z


def test_add_overflow_is_rejected():
    """Sum beyond the safe range raises a ValueError."""
    with pytest.raises(ValueError):
        add(BIG_OPERAND, BIG_OPERAND)


def test_evaluate_constant_references():
    """Operands may reference previously declared constants."""
    result = evaluate("X: 4.0\nY: ^[+ X X]\nZ: ^[mod() Y 3.0]")
    assert value_of(result, 1) == EXPECTED_REFERENCE_SUM
    assert value_of(result, 2) == EXPECTED_REFERENCE_MOD


def test_evaluate_arrays_with_expressions_inside():
    """Expressions inside arrays are evaluated, nesting kept."""
    result = evaluate("A: '( 1.0 ^[+ 2.0 3.0] '( 4.0))")
    assert value_of(result, 0) == EXPECTED_NESTED_VALUES


def test_duplicate_declaration_is_error():
    """Redeclaring a constant name is rejected."""
    with pytest.raises(LanguageLevelError) as info:
        evaluate(DUP_DECLARATION_SOURCE)
    assert "already declared" in info.value.message


def test_unknown_constant_is_error():
    """Referencing an undeclared name is rejected."""
    with pytest.raises(LanguageLevelError) as info:
        evaluate(UNKNOWN_CONST_SOURCE)
    assert "unknown constant 'C'" in info.value.message


def test_forward_reference_is_error():
    """Constants must be declared before they are used."""
    with pytest.raises(LanguageLevelError) as info:
        evaluate(FORWARD_REF_SOURCE)
    assert "unknown constant 'B'" in info.value.message


def test_array_in_arithmetic_is_type_error():
    """A constant holding an array cannot be an operand."""
    with pytest.raises(LanguageLevelError) as info:
        evaluate(ARRAY_IN_MATH_SOURCE)
    assert "needs numbers" in info.value.message


def test_nested_array_in_arithmetic_is_type_error():
    """The array type check also covers nested array values."""
    with pytest.raises(LanguageLevelError) as info:
        evaluate(NESTED_ARRAY_MATH_SOURCE)
    assert "needs numbers" in info.value.message


def test_mod_by_zero_reported_as_language_error():
    """Arithmetic failure becomes LanguageLevelError."""
    with pytest.raises(LanguageLevelError) as info:
        evaluate(MOD_BY_ZERO_SOURCE)
    assert "modulo by zero" in info.value.message


def test_pow_domain_error_reported_as_language_error():
    """Domain errors of pow surface as LanguageLevelError."""
    with pytest.raises(LanguageLevelError) as info:
        evaluate(POW_DOMAIN_SOURCE)
    assert "domain error" in info.value.message


def test_pow_overflow_reported_as_language_error():
    """Overflow of pow surfaces as LanguageLevelError."""
    with pytest.raises(LanguageLevelError) as info:
        evaluate(POW_OVERFLOW_SOURCE)
    assert "overflows" in info.value.message


def test_semantic_error_carries_position():
    """Semantic errors point at the line of the declaration."""
    with pytest.raises(LanguageLevelError) as info:
        evaluate(UNKNOWN_CONST_SOURCE)
    assert info.value.line == EXPECTED_ERROR_LINE
    assert info.value.column == EXPECTED_ERROR_COLUMN
