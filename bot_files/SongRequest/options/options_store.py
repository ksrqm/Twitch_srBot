"""Tiny JSON-backed settings store, shared by global and per-feature options.

- defaults live in code; the file only overrides them
- every save is atomic (tmp file + replace) and lists all known keys
- a broken file is copied to <name>.bak instead of being silently overwritten
- the GUI later only needs: as_dict(), set(), update()
"""
import copy
import json
import os
import shutil
import threading
from pathlib import Path
from typing import Any

from bot_files.logger import log_returns


class JsonOptions:
    def __init__(self, path: Path, defaults: dict[str, Any]):
        self.path = Path(path)
        self.defaults = dict(defaults)
        self._lock = threading.RLock()
        self._data: dict[str, Any] = {}
        self.load()

    def load(self) -> bool:
        """Re-read the file. False = missing/broken, defaults are used."""
        with self._lock:
            self._data = {}
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
            except FileNotFoundError:
                return False
            except (OSError, ValueError):
                log_returns.log_options_broken(self.path)
                try:
                    shutil.copy2(self.path, self.path.with_name(self.path.name + ".bak"))
                except OSError:
                    pass
                return False
            if not isinstance(raw, dict):
                return False
            self._data = raw
            return True

    def save(self) -> None:
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_name(self.path.name + ".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({**self.defaults, **self._data}, f, indent=2, ensure_ascii=False)
            os.replace(tmp, self.path)

    def as_dict(self) -> dict[str, Any]:
        with self._lock:
            return copy.deepcopy({**self.defaults, **self._data})

    def get(self, key: str, default: Any = None) -> Any:
        with self._lock:
            if key in self._data:
                return copy.deepcopy(self._data[key])
            return copy.deepcopy(self.defaults.get(key, default))

    def set(self, key: str, value: Any, save: bool = True) -> None:
        with self._lock:
            self._data[key] = value
            if save:
                self.save()

    def update(self, values: dict[str, Any]) -> None:
        with self._lock:
            self._data.update(values)
            self.save()

    # typed getters: a hand-edited / wrong-typed value falls back to the default
    def get_int(self, key: str, lo: int | None = None, hi: int | None = None) -> int:
        try:
            value = int(self.get(key))
        except (TypeError, ValueError):
            value = int(self.defaults[key])
        if lo is not None:
            value = max(lo, value)
        if hi is not None:
            value = min(hi, value)
        return value

    def get_bool(self, key: str) -> bool:
        value = self.get(key)
        if isinstance(value, str):
            return value.strip().lower() in ("true", "1", "yes", "on")
        return bool(value)

    def get_str(self, key: str) -> str:
        return str(self.get(key) or "").strip()

    def get_list(self, key: str) -> list[str]:
        value = self.get(key)
        if isinstance(value, str):
            value = value.split(",")
        return [str(x).strip() for x in (value or []) if str(x).strip()]

    def ensure_files(self) -> None:
        """Create the JSON file with defaults if it does not exist yet."""
        with self._lock:
            if not self.path.exists():
                self.save()