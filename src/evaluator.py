"""Semantic evaluation of transformed programs.

Walks declarations in source order, keeps a constant environment,
checks duplicate and unknown names plus operand types, and reduces
nested prefix expressions through the operation dispatch table.
Arithmetic failures become LanguageLevelError with position data.
"""

from src.ast_nodes import (
    ArrayValue,
    Declaration,
    ExpressionNode,
    NameRef,
    NumberValue,
)
from src.errors import LanguageLevelError
from src.operations import apply_operation


def _error(message: str, decl: Declaration) -> LanguageLevelError:
    """Build a semantic error pointing at the declaration site."""
    return LanguageLevelError(message, decl.line, decl.column,
                              decl.name)


def _number_of(value, decl: Declaration) -> float:
    """Return the float carried by a number node.

    Raises:
        LanguageLevelError: for arrays or any non-number value used
            as an arithmetic operand.
    """
    if isinstance(value, NumberValue):
        return value.value
    raise _error("arithmetic needs numbers, got an array", decl)


def _resolve_operand(operand, env: dict,
                     decl: Declaration) -> float:
    """Reduce one expression operand to a float value."""
    if isinstance(operand, ExpressionNode):
        return _eval_expression(operand, env, decl)
    if isinstance(operand, NameRef):
        if operand.name not in env:
            message = f"unknown constant '{operand.name}'"
            raise _error(message, decl)
        return _number_of(env[operand.name], decl)
    return _number_of(operand, decl)


def _eval_expression(node: ExpressionNode, env: dict,
                     decl: Declaration) -> float:
    """Evaluate a prefix binary expression recursively.

    Raises:
        LanguageLevelError: on unknown operators or arithmetic
            domain errors.
    """
    left = _resolve_operand(node.left, env, decl)
    right = _resolve_operand(node.right, env, decl)
    try:
        return apply_operation(node.operator, left, right)
    except KeyError as exc:
        raise _error(f"unknown operator {exc}", decl) from exc
    except ValueError as exc:
        raise _error(str(exc), decl) from exc


def _eval_value(value, env: dict, decl: Declaration):
    """Evaluate the value part of a declaration."""
    if isinstance(value, ExpressionNode):
        return NumberValue(_eval_expression(value, env, decl))
    if isinstance(value, ArrayValue):
        items = tuple(
            _eval_value(item, env, decl) for item in value.items
        )
        return ArrayValue(items)
    return value


def _check_declaration(decl: Declaration, env: dict) -> None:
    """Reject repeated constant names before evaluating them."""
    if decl.name in env:
        raise _error(
            f"constant '{decl.name}' is already declared", decl
        )


def evaluate_program(declarations):
    """Evaluate declarations and return the resolved program.

    Args:
        declarations: list of Declaration nodes from the transformer.

    Returns:
        A list of Declaration objects whose values contain only
        numbers and (possibly nested) arrays, in source order.

    Raises:
        LanguageLevelError: on duplicate names, unknown constants,
            type violations or arithmetic errors.
    """
    env: dict = {}
    result = []
    for decl in declarations:
        _check_declaration(decl, env)
        value = _eval_value(decl.value, env, decl)
        env[decl.name] = value
        result.append(Declaration(decl.name, value))
    return result
