from typing import Any

from bot_files.logger import log_returns
from bot_files.SongRequest.options.options_store import JsonOptions
from bot_files.paths import app_dir

OPTIONS_PATH = app_dir() / "bot_files" / "SongRequest" / "options" / "song_request_options.json"

DEFAULT_SR_OPTIONS: dict[str, Any] = {
    "AUTO_PLAYLIST": False,
    "OSU_STATE": False,
    "OSU_SONGS_PATH": "",
    "LOCAL_PLAYLIST_PATH": "",
    "VOLUME": 20,
    "MAX_SONG_LENGTH": 480,   # seconds
    "BANNED_WORDS": ["nigga", "nigger", "niggas", "niggers"],
    "MAX_QUEUE_SIZE": 20,
    "SONGS_PER_USER": 1,
    "SONG_USER_COOLDOWN": 15,
    "SONG_GLOBAL_COOLDOWN": 3,
    "RASCAL_REPLY_COOLDOWN": 60,
}

sr_options = JsonOptions(OPTIONS_PATH, DEFAULT_SR_OPTIONS)


def ensure_files() -> None:
    sr_options.ensure_files()


def load_options_on_start() -> bool:
    sr_options.ensure_files()
    ok = sr_options.load()
    log_returns.log_load_options_on_start(ok)
    return ok