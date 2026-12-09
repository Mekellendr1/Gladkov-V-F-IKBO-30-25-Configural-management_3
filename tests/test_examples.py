"""Тесты примеров: прогон .conf через CLI и сверка TOML."""

import subprocess
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = REPO_ROOT / "examples"

EXPECTED_OK = 0
EXPECTED_FILE_COUNT = 3

EXPECTED_RENDER = {
    "WIDTH": 1920.0,
    "HEIGHT": 1080.0,
    "PIXELS": 3000.0,
    "GAMMA": 4.0,
    "EXPOSURE": 2.0,
    "CHANNELS": [1.0, 0.0, [0.5, 0.25]],
    "RESOLUTIONS": [[1920.0, 1080.0], [1280.0, 720.0]],
    "LAYERS": [],
    "OFFSET": 20.0,
    "BRIGHTNESS": 22.0,
}

EXPECTED_PHYSICS = {
    "GRAVITY": 9.0,
    "MASS": 2.0,
    "FRICTION": 0.5,
    "FORCE": 11.0,
    "VELOCITY": 2.0,
    "ACCEL": 8.0,
    "VECTORS": [[1.0, 2.0], [3.0, 4.0]],
    "DEEP": [[[5.0]]],
    "HISTORY": [],
    "IMPACT": 10.0,
}

EXPECTED_BALANCE = {
    "HP": 100.0,
    "LEVEL": 10.0,
    "STRENGTH": 5.0,
    "BONUS": 110.0,
    "HPMOD": 5.0,
    "CRIT": 25.0,
    "SKILLS": [[1.0, 2.0], [3.0]],
    "STATS": [[1.0], [2.0, [3.0]]],
    "ITEMS": [],
    "FINAL": 30.0,
}


def transpile_example(name: str, tmp_path: Path) -> dict:
    """Прогоняет example через CLI и возвращает разобранный TOML."""
    source = EXAMPLES_DIR / name
    output = tmp_path / (name + ".toml")
    result = subprocess.run(
        [sys.executable, "-m", "src",
         "-i", str(source), "-o", str(output)],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )
    assert result.returncode == EXPECTED_OK, result.stderr
    return tomllib.loads(output.read_text(encoding="utf-8"))


def test_render_example_round_trip(tmp_path):
    """render.conf даёт ожидаемый TOML с вложенностью и операциями."""
    assert transpile_example("render.conf", tmp_path) == EXPECTED_RENDER


def test_physics_example_round_trip(tmp_path):
    """physics.conf проходит конвейер и сохраняет глубокий массив."""
    assert transpile_example("physics.conf", tmp_path) == EXPECTED_PHYSICS


def test_balance_example_round_trip(tmp_path):
    """balance.conf вычисляет финальные характеристики персонажа."""
    assert transpile_example("balance.conf", tmp_path) == EXPECTED_BALANCE


def test_examples_directory_lists_all_three():
    """В папке examples ровно три файла конфигураций."""
    names = sorted(p.name for p in EXAMPLES_DIR.glob("*.conf"))
    expected = ["balance.conf", "physics.conf", "render.conf"]
    assert names == expected
    assert len(names) == EXPECTED_FILE_COUNT
