"""Именованные числовые константы и коды завершения процесса.

Все числа, используемые в сравнениях, проверках арифметики или
кодах возврата CLI, хранятся здесь; исходные модули не должны
содержать голые числовые литералы в логике.
"""

ZERO = 0.0
ONE = 1.0
MAX_SAFE_RESULT = 1e308

OPERATOR_ADD = "+"
OPERATOR_MOD = "mod()"
OPERATOR_POW = "pow()"

EXIT_OK = 0
EXIT_LANGUAGE_ERROR = 1
EXIT_IO_ERROR = 2

UNKNOWN_POSITION = 1
SNIPPET_MAX_LENGTH = 40
