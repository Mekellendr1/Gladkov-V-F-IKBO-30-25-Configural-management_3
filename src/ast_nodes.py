"""Data types for the intermediate representation of a program.

The transformer builds these nodes from the parse tree: literal
values (numbers and arrays) plus unevaluated expression nodes that
are resolved by the evaluator in a later stage.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class NumberValue:
    """A plain float literal."""

    value: float


@dataclass(frozen=True)
class ArrayValue:
    """An array literal with nested values preserved."""

    items: tuple = field(default_factory=tuple)


@dataclass(frozen=True)
class NameRef:
    """A reference to a constant declared earlier."""

    name: str


@dataclass(frozen=True)
class ExpressionNode:
    """An unevaluated prefix binary expression node."""

    operator: str
    left: object
    right: object


@dataclass(frozen=True)
class Declaration:
    """A single ``NAME: value`` statement of the program."""

    name: str
    value: object
    line: int = 1
    column: int = 1
