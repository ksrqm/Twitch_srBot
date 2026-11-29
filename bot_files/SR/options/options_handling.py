import json
import os
import threading
from pathlib import Path
from typing import Any

from bot_files.logger import log_returns
from bot_files.paths import app_dir

OPTIONS_PATH: Path = app_dir() / "bot_files" / "SR" / "options" / "song_request_options.json"

DEFAULT_SR_OPTIONS: dict[str, Any] = {
    "volume": 50,
}

_io_lock = threading.Lock()


def _read_all() -> dict[str, Any]:
    with _io_lock:
        try:
            with open(OPTIONS_PATH, "r", encoding="utf-8") as file:
                data = json.load(file)
            return data if isinstance(data, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError):
            return {}


def _write_all(data: dict[str, Any]) -> None:
    with _io_lock:
        OPTIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = OPTIONS_PATH.with_name(OPTIONS_PATH.name + ".tmp")
        with open(tmp_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
        os.replace(tmp_path, OPTIONS_PATH)


def load_options_on_start() -> bool:
    with _io_lock:
        try:
            with open(OPTIONS_PATH, "r", encoding="utf-8") as file:
                data = json.load(file)
            ok = isinstance(data, dict)
            log_returns.log_load_options_on_start(ok)
            return ok
        except (FileNotFoundError, json.JSONDecodeError):
            log_returns.log_load_options_on_start(False)
            return False


def get_option(key: str, default: Any = None) -> Any:
    data = _read_all()
    if key in data:
        return data[key]
    return DEFAULT_SR_OPTIONS.get(key, default)


def set_option(key: str, value: Any) -> None:
    data = _read_all()
    data[key] = value
    _write_all(data)


def get_volume() -> int:
    raw = get_option("volume", DEFAULT_SR_OPTIONS["volume"])
    try:
        return max(0, min(100, int(raw)))
    except (TypeError, ValueError):
        return DEFAULT_SR_OPTIONS["volume"]


def change_volume(volume_input: int | str) -> int:
    clamped = max(0, min(100, int(volume_input)))
    set_option("volume", clamped)
    return clamped

'''
def load_options_on_start():
    global sr_options
    try:
        with open(OPTIONS_PATH, "r", encoding="utf-8") as file:
            sr_options = json.load(file)
        log_returns.log_load_options_on_start(True)
    except (FileNotFoundError, json.JSONDecodeError):
        log_returns.log_load_options_on_start(False)

def save_options():
    # write to a temp file first so a crash can't leave a half-written config
    tmp_path = OPTIONS_PATH.with_name(OPTIONS_PATH.name + ".tmp")
    with open(tmp_path, "w", encoding="utf-8") as file:
        json.dump(sr_options, file, indent=2)
    os.replace(tmp_path, OPTIONS_PATH)

def change_volume(volume_input):
    sr_options["volume"] = max(0, min(100, int(volume_input)))
    save_options()


