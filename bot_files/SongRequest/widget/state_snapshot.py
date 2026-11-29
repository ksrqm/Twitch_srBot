from pathlib import Path
from typing import Any
from bot_files.SongRequest.player import player_setup


def get_now_playing_snapshot() -> dict[str, Any]:
    player = player_setup.player
    song = player.current_song

    if song is None:
        return {
            "active": False,
            "title": None,
            "source": None,
            "requested_by": None,
            "elapsed": 0.0,
            "duration": 0.0,
            "is_playing": False,
            "is_paused": False,
            "has_cover": False,
        }

    duration = float(player.get_duration())
    elapsed = float(player.get_time())
    if duration > 0.0:
        elapsed = min(max(0.0, elapsed), duration)
    else:
        elapsed = max(0.0, elapsed)

    cover_path = Path(song.cover_path) if song.cover_path else None
    has_cover = bool(cover_path and cover_path.is_file())

    return {
        "active": True,
        "title": song.title,
        "source": song.source,
        "requested_by": song.requested_by,
        "elapsed": elapsed,
        "duration": duration,
        "is_playing": bool(player.is_playing()),
        "is_paused": bool(player.is_paused()),
        "has_cover": has_cover,
    }