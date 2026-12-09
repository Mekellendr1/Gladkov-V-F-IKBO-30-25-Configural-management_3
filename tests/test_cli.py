"""Тесты CLI: коды возврата, stderr и сохранность выхода."""

import subprocess
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

EXPECTED_OK = 0
EXPECTED_LANGUAGE_ERROR = 1
EXPECTED_IO_ERROR = 2
EXPECTED_USAGE = "usage"
EXPECTED_POSITION = "line"
EXPECTED_DOCUMENT = {"A": 1.5, "B": 4.0, "C": [1.0, [2.0]]}
EXPECTED_SENTINEL = "an existing output must survive"
EMPTY_STDERR = ""

VALID_SOURCE = "A: 1.5\nB: ^[+ A 2.5]\nC: '( 1.0 '( 2.0 ) )\n"
SYNTAX_ERROR_SOURCE = "A: 1\n"
SEMANTIC_ERROR_SOURCE = "A: ^[+ B 1.0]\nB: 2.0\n"


def run_cli(args: list[str]) -> subprocess.CompletedProcess:
    """Запускает python -m src с аргументами из корня репозитория."""
    return subprocess.run(
        [sys.executable, "-m", "src", *args],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )


def write_source(tmp_path, name: str, text: str) -> Path:
    """Создаёт входной файл в tmp_path и возвращает его путь."""
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_successful_run_creates_output(tmp_path):
    """Успешный прогон: код 0, файл создан, содержимое верно."""
    source = write_source(tmp_path, "in.conf", VALID_SOURCE)
    output = tmp_path / "out.toml"
    result = run_cli(["-i", str(source), "-o", str(output)])
    assert result.returncode == EXPECTED_OK
    assert output.exists()
    document = tomllib.loads(output.read_text(encoding="utf-8"))
    assert document == EXPECTED_DOCUMENT


def test_missing_input_file_is_io_error(tmp_path):
    """Несуществующий вход: код 2, выходной файл не создан."""
    missing = tmp_path / "missing.conf"
    output = tmp_path / "out.toml"
    result = run_cli(["-i", str(missing), "-o", str(output)])
    assert result.returncode == EXPECTED_IO_ERROR
    assert result.stderr != EMPTY_STDERR
    assert not output.exists()


def test_syntax_error_reports_position(tmp_path):
    """Синтаксическая ошибка: код 1, stderr с позицией, нет выхода."""
    source = write_source(tmp_path, "bad.conf", SYNTAX_ERROR_SOURCE)
    output = tmp_path / "out.toml"
    result = run_cli(["-i", str(source), "-o", str(output)])
    assert result.returncode == EXPECTED_LANGUAGE_ERROR
    assert EXPECTED_POSITION in result.stderr
    assert not output.exists()


def test_semantic_error_is_language_error(tmp_path):
    """Семантическая ошибка: код 1 и сообщение в stderr."""
    source = write_source(tmp_path, "sem.conf", SEMANTIC_ERROR_SOURCE)
    output = tmp_path / "out.toml"
    result = run_cli(["-i", str(source), "-o", str(output)])
    assert result.returncode == EXPECTED_LANGUAGE_ERROR
    assert result.stderr != EMPTY_STDERR
    assert not output.exists()


def test_failure_keeps_existing_output(tmp_path):
    """При ошибке языка уже существующий выход не портится."""
    source = write_source(tmp_path, "bad.conf", SYNTAX_ERROR_SOURCE)
    output = tmp_path / "out.toml"
    output.write_text(EXPECTED_SENTINEL, encoding="utf-8")
    result = run_cli(["-i", str(source), "-o", str(output)])
    assert result.returncode == EXPECTED_LANGUAGE_ERROR
    assert output.read_text(encoding="utf-8") == EXPECTED_SENTINEL


def test_missing_keys_fail():
    """Пропущенные обязательные ключи дают ненулевой код."""
    result = run_cli([])
    assert result.returncode != EXPECTED_OK


def test_help_prints_usage():
    """--help: код 0 и usage в stdout."""
    result = run_cli(["--help"])
    assert result.returncode == EXPECTED_OK
    assert EXPECTED_USAGE in result.stdout
