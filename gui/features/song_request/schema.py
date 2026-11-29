from pathlib import Path
from typing import Any

from bot_files.SongRequest.options.global_options import DEFAULT_GLOBAL_OPTIONS as G
from bot_files.SongRequest.options.options_handling import DEFAULT_SR_OPTIONS as SR
from gui.core.options_schema import OptionFieldSpec


def _login(text: str) -> str:
    return text.lstrip("#@").lower()


def _lower(text: str) -> str:
    return text.lower()


def _g(key, label, ftype, **kw):
    return OptionFieldSpec(key, label, ftype, "global", default=G[key], **kw)


def _sr(key, label, ftype, **kw):
    return OptionFieldSpec(key, label, ftype, "sr", default=SR[key], **kw)


GLOBAL_FIELDS: tuple[OptionFieldSpec, ...] = (
    _g("TWITCH_TOKEN", "Twitch Token", "secret", requires_restart=True, group="Twitch"),
    _g("TWITCH_CHANNEL", "Twitch Channel", "str", requires_restart=True, normalize=_login, group="Twitch"),
    _g("USERS_WITH_PERMS", "Users with permissions", "list", normalize=_login, group="Permissions"),
)

SR_FIELDS: tuple[OptionFieldSpec, ...] = (
    _sr("AUTO_PLAYLIST", "Auto playlist", "bool", group="Playlist"),
    _sr("OSU_STATE", "osu! integration", "bool", group="Playlist"),
    _sr("OSU_SONGS_PATH", "osu! Songs folder", "path", group="Playlist"),
    _sr("LOCAL_PLAYLIST_PATH", "Local playlist folder", "path", group="Playlist"),
    _sr("VOLUME", "Volume", "int", min_val=0, max_val=100, group="Playback"),
    _sr("MAX_SONG_LENGTH", "Max song length (s)", "int", min_val=1, max_val=36000, group="Playback"),
    _sr("BANNED_WORDS", "Banned words", "list", normalize=_lower, group="Chat & limits"),
    _sr("SONG_USER_COOLDOWN", "User cooldown (s)", "int", min_val=0, max_val=86400, group="Chat & limits"),
    _sr("SONG_GLOBAL_COOLDOWN", "Global cooldown (s)", "int", min_val=0, max_val=86400, group="Chat & limits"),
    _sr("RASCAL_REPLY_COOLDOWN", "Rascal reply cooldown (s)", "int", min_val=0, max_val=86400, group="Chat & limits"),
)


def validate_sr(values: dict[str, Any]) -> str | None:
    """Error text for the first problem, or None. Empty paths are fine unless a feature needs them."""
    for spec in SR_FIELDS:
        path = values.get(spec.key)
        if spec.field_type == "path" and path and not Path(path).is_dir():
            return f"{spec.label}: folder does not exist"
    if values.get("AUTO_PLAYLIST"):
        if values.get("OSU_STATE") and not values.get("OSU_SONGS_PATH"):
            return "osu! integration needs the osu! Songs folder"
        if not values.get("OSU_STATE") and not values.get("LOCAL_PLAYLIST_PATH"):
            return "Auto playlist needs the Local playlist folder"
    return None
