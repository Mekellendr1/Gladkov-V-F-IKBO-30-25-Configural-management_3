"""Transformer turning the Lark parse tree into program nodes.

``transform_program`` converts a parsed tree into a list of
Declaration objects: numbers become NumberValue, arrays become
ArrayValue with nesting preserved, and constant expressions stay
as ExpressionNode for the evaluator (no computation here).
"""

from lark import Token, Transformer, Tree

from src.ast_nodes import (
    ArrayValue,
    Declaration,
    ExpressionNode,
    NameRef,
    NumberValue,
)


def _unwrap_expr(value):
    """Return the expression node carried by an operand slot.

    A nested ``expr`` rule shares its name with the value alias, so
    it may arrive wrapped in one or more intermediate trees; plain
    values pass through unchanged.
    """
    while isinstance(value, Tree) and len(value.children) == 1:
        value = value.children[0]
    return value


class ProgramTransformer(Transformer):
    """Build declaration nodes from the parse tree."""

    def number(self, items):
        """Convert a NUMBER token into a float literal node."""
        token = items[0]
        return NumberValue(float(str(token)))

    def ref(self, items):
        """Convert a NAME operand token into a reference node."""
        return NameRef(str(items[0]))

    def array(self, items):
        """Collect child values into an array node, keep nesting.

        The alias of the value rule inside this rule is also named
        ``array``, so a wrapper call arrives with a single child and
        passes the inner node straight through.
        """
        if len(items) == 1 and not isinstance(items[0], Token):
            return _unwrap_expr(items[0])
        values = tuple(
            item for item in items if not isinstance(item, Token)
        )
        return ArrayValue(values)

    def expr(self, items):
        """Build an unevaluated binary expression node.

        The value alias shares the ``expr`` name with the rule, so
        this callback also runs for single-child wrapper nodes;
        those just pass the inner node through.
        """
        if len(items) == 1:
            return _unwrap_expr(items[0])
        operator = str(items[0])
        left = _unwrap_expr(items[1])
        right = _unwrap_expr(items[2])
        return ExpressionNode(operator, left, right)

    def item(self, items):
        """Pair a declared name with its value node.

        The NAME token carries the source position of the
        declaration so semantic errors can point at it.
        """
        token = items[0]
        name = str(token)
        value = items[1]
        return Declaration(name, value, token.line, token.column)

    def start(self, items):
        """Return the ordered list of declarations."""
        return list(items)


def transform_program(tree: Tree):
    """Transform a parse tree into a list of Declaration nodes.

    Args:
        tree: the Lark tree produced by ``parse_source``.

    Returns:
        A list of Declaration objects in source order; expression
        values remain unevaluated ExpressionNode instances.
    """
    return ProgramTransformer().transform(tree)
