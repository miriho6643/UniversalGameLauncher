import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
CONFIG.mkdir(exist_ok=True)

def load_json(name, default):
    path = CONFIG / name
    if not path.exists():
        save_json(name, default)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default

def save_json(name, data):
    (CONFIG / name).write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )
