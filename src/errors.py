"""Типы ошибок транспилятора nb2toml.

LanguageLevelError возбуждается при синтаксических и семантических
проблемах в исходном языке конфигураций. Он несёт позицию
проблемного фрагмента, чтобы сообщения указывали строку и столбец.
"""


class LanguageLevelError(Exception):
    """Ошибка в исходном языке с информацией о позиции."""

    def __init__(self, message: str, line: int, column: int,
                 snippet: str) -> None:
        """Сохраняет сообщение и позицию проблемного фрагмента."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column
        self.snippet = snippet

    def format(self) -> str:
        """Возвращает читаемое сообщение с позицией и фрагментом."""
        return (
            f"{self.message} "
            f"(line {self.line}, column {self.column}): "
            f"-> {self.snippet}"
        )
