"""Options shared by every feature (global_options.json in the app folder).

.env still works and wins when a value is set there, so the token can stay
out of the JSON file.
"""
import os
from bot_files.SongRequest.options import options_handling
from bot_files.SongRequest.options.options_store import JsonOptions
from bot_files.paths import app_dir

DEFAULT_GLOBAL_OPTIONS = {
    "TWITCH_TOKEN": "",
    "TWITCH_CHANNEL": "",
    "USERS_WITH_PERMS": [],
}

options = JsonOptions(app_dir() / "global_options.json", DEFAULT_GLOBAL_OPTIONS)


def reload() -> bool:
    return options_handling.load_options_on_start()


def _pick(key: str) -> str:
    return (os.getenv(key) or "").strip() or options.get_str(key)


def token() -> str:
    return _pick("TWITCH_TOKEN")


def channel() -> str:
    return _pick("TWITCH_CHANNEL").lower()


def users_with_perms() -> set[str]:
    """Lowercase logins; the streamer can always use mod commands."""
    raw = (os.getenv("USERS_WITH_PERMS") or "").split(",") + options.get_list("USERS_WITH_PERMS")
    names = {n.strip().lstrip("@").lower() for n in raw if n.strip()}
    names.add(channel())
    return names
