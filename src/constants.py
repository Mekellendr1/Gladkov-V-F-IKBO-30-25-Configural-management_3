"""Named numeric constants and process exit codes.

Every number used in comparisons, arithmetic guards or CLI return
codes lives here; source modules must not carry bare numeric
literals in logic.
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
