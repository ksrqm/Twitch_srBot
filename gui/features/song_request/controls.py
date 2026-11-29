from bot_files.SongRequest import playlist_randomizer, que
from bot_files.SongRequest.player import player_setup
from bot_files.logger import log_returns

NICK = "dashboard"   # shown in the console, like a chatter's name


def skip():
    player_setup.player.skip_song()
    log_returns.log_skip(False, NICK)


def toggle_pause():
    player = player_setup.player
    will_be_paused = not player.is_paused()
    player.pause()
    log_returns.log_pause(False, will_be_paused, NICK)


def is_paused() -> bool:
    return player_setup.player.is_paused()


def volume() -> int:
    return player_setup.player.volume


def set_volume(value: int):
    player_setup.player.set_volume(value, persist=False)   # called while dragging; saved in log_volume


def log_volume(value: int):
    player_setup.player.save_volume()
    log_returns.log_volume(False, value, NICK)


def next_up() -> str | None:
    """Title of the next song, a hint if it will be random, or None if nothing is queued."""
    queued = que.get_queue()
    if queued:
        return queued[0]["title"]
    if playlist_randomizer.auto_playlist_enabled():
        return "random song from playlist"
    return None


def current() -> str | None:
    song = player_setup.player.current_song
    if song is None:
        return None
    return song.title


def requested_by() -> str | None:
    """Who requested the current song (only set for YouTube requests)."""
    song = player_setup.player.current_song
    return song.requested_by if song else None


def duration() -> float:
    return player_setup.player.get_duration()


def elapsed() -> float:
    return player_setup.player.get_time()


def is_seekable() -> bool:
    return player_setup.player.is_seekable()


def seek_to(seconds: float) -> None:
    player_setup.player.seek_to(seconds)


def set_elapsed(seconds: float) -> None:
    seek_to(seconds)

def cover() -> str | None:
    song = player_setup.player.current_song
    return song.cover_path if song else None

def queue_items() -> list[dict]:
    items: list[dict] = []
    for song in que.get_queue():
        items.append(
            {
                "id": song.get("id"),
                "title": str(song.get("title") or ""),
                "user": str(song.get("user") or ""),
                "duration": song.get("duration"),
                "cover": song.get("cover"),
            }
        )
    return items


def remove_from_queue(song_id) -> bool:
    return que.remove_by_id(song_id)