import json
from pathlib import Path

FUNCTIONS_DIR = Path("functions_data")
FUNCTIONS_DIR.mkdir(exist_ok=True)


def save_function(function_id: str, data: dict):
    """Сохраняет функцию в JSON-файл."""
    file_path = FUNCTIONS_DIR / f"{function_id}.json"
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_function(function_id: str) -> dict | None:
    """Загружает функцию из JSON-файла."""
    file_path = FUNCTIONS_DIR / f"{function_id}.json"
    if not file_path.exists():
        return None
    with open(file_path, encoding='utf-8') as f:
        return json.load(f)


def list_all_functions() -> list[str]:
    """Возвращает список всех ID функций."""
    return [f.stem for f in FUNCTIONS_DIR.glob("*.json")]
