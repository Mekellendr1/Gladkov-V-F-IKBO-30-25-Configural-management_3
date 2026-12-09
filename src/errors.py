"""Error types for the nb2toml transpiler.

LanguageLevelError is raised for syntax and semantic problems in
the source configuration language. It carries the position of the
offending fragment so messages can point at line and column.
"""


class LanguageLevelError(Exception):
    """Error in the source language with position information."""

    def __init__(self, message: str, line: int, column: int,
                 snippet: str) -> None:
        """Store the message and the position of the bad fragment."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column
        self.snippet = snippet

    def format(self) -> str:
        """Return a human-readable message with position and snippet."""
        return (
            f"{self.message} "
            f"(line {self.line}, column {self.column}): "
            f"-> {self.snippet}"
        )
