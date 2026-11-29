"""Options shared by every feature (global_options.json in the app folder)."""

from bot_files.paths import app_dir
from bot_files.SongRequest.options.options_store import JsonOptions

DEFAULT_GLOBAL_OPTIONS = {
    "TWITCH_TOKEN": "",
    "TWITCH_CHANNEL": "",
    "USERS_WITH_PERMS": [],
}

options = JsonOptions(app_dir() / "global_options.json", DEFAULT_GLOBAL_OPTIONS)


def ensure_files() -> None:
    options.ensure_files()


def reload() -> bool:
    return options.load()


def token() -> str:
    return "oauth:"+options.get_str("TWITCH_TOKEN")


def channel() -> str:
    return options.get_str("TWITCH_CHANNEL").lower()


def users_with_perms() -> set[str]:
    """Lowercase logins; the streamer can always use mod commands."""
    names = {
        n.strip().lstrip("@").lower()
        for n in options.get_list("USERS_WITH_PERMS")
        if n.strip()
    }
    ch = channel()
    if ch:
        names.add(ch)
    return names