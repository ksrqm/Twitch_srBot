import re
import threading

import requests

from bot_files.logger import log_returns

PYPI_URL = "https://pypi.org/pypi/yt-dlp/json"


def _parse(version: str) -> tuple[int, ...]:
    # "2026.11.28" or "2026.11.28.232859" (hotfix) -> comparable tuple
    return tuple(int(n) for n in re.findall(r"\d+", version)[:4])


def installed_version() -> str | None:
    try:
        from yt_dlp.version import __version__
        return __version__
    except Exception:
        return None


def latest_version() -> str:
    r = requests.get(PYPI_URL, timeout=5)
    r.raise_for_status()
    return r.json()["info"]["version"]          # latest stable release


def check_for_update() -> None:
    try:
        installed = installed_version()
        latest = latest_version()
        if installed and _parse(installed) < _parse(latest):
            log_returns.log_ytdlp_outdated(installed, latest)
        else:
            log_returns.log_ytdlp_ok(installed or "unknown")
    except Exception as e:      # offline, PyPI down, ...: must never affect the bot
        log_returns.log_ytdlp_check_failed(e)


def check_in_background() -> None:
    threading.Thread(target=check_for_update, daemon=True, name="ytdlp-check").start()