""".env.example must be a clean KEY=VALUE file with the settings the service needs."""

import re
from pathlib import Path

REQUIRED_KEYS = {
    "AI_ENV",
    "LOG_LEVEL",
    "MODEL_DIR",
    "DETECTION_MODEL_PATH",
    "RECOGNITION_MODEL_PATH",
    "ANTI_SPOOFING_MODEL_PATH",
    "ONNX_NUM_THREADS",
}


def _find_env_example() -> Path:
    for candidate in (Path(".env.example"), Path("/app/.env.example")):
        if candidate.exists():
            return candidate
    raise FileNotFoundError(".env.example not found")


def _settings_lines(path: Path) -> list:
    lines = [line.strip() for line in path.read_text().splitlines()]
    return [line for line in lines if line and not line.startswith("#")]


def test_env_example_has_required_keys():
    keys = {line.split("=", 1)[0] for line in _settings_lines(_find_env_example())}
    missing = REQUIRED_KEYS - keys
    assert not missing, f"Missing keys in .env.example: {sorted(missing)}"


def test_env_example_lines_are_key_value():
    for line in _settings_lines(_find_env_example()):
        assert re.match(r"^[A-Z][A-Z0-9_]*=.*$", line), f"Not a KEY=VALUE line: {line}"
