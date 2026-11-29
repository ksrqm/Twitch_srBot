import copy
import itertools
import threading

from bot_files.SongRequest.options import global_options
from bot_files.logger import current_time
from bot_files.SongRequest import playlist_randomizer
from bot_files.SongRequest.options.options_handling import sr_options

song_queue = []
_id_counter = itertools.count(1)
_queue_lock = threading.Lock()


def _is_full_locked() -> bool:
    max_size = sr_options.get_int("MAX_QUEUE_SIZE", lo=1)
    return len(song_queue) >= max_size


def _user_can_add_locked(ctx) -> bool:
    name = ctx.author.name.lower()
    if name == global_options.channel():
        return True
    user_songs = sum(1 for queued in song_queue if queued["login"] == name)
    per_user_limit = sr_options.get_int("SONGS_PER_USER", lo=1)
    return user_songs < per_user_limit


def is_full() -> bool:
    with _queue_lock:
        return _is_full_locked()


def user_can_add(ctx) -> bool:
    with _queue_lock:
        return _user_can_add_locked(ctx)


def add_to_queue(song, ctx) -> bool:
    with _queue_lock:
        if _is_full_locked() or not _user_can_add_locked(ctx):
            return False
        song["id"] = next(_id_counter)
        song_queue.append(song)

    current_time.log_time(
        f"Added: {song['title']}, duration: {song['duration']}, "
        f"user: {song['user']}, link: {song['link']}"
    )
    return True


def get_next_song():
    with _queue_lock:
        if song_queue:
            return song_queue.pop(0)
    if playlist_randomizer.auto_playlist_enabled():
        return playlist_randomizer.get_random_song()
    return None


def get_queue() -> list[dict]:
    with _queue_lock:
        return copy.deepcopy(song_queue)


def remove_by_id(song_id) -> bool:
    """False if the song is already gone (the player took it first)."""
    with _queue_lock:
        for index, queued in enumerate(song_queue):
            if queued.get("id") == song_id:
                removed = song_queue.pop(index)
                break
        else:
            return False

    current_time.log_time(
        f"Removed from queue: {removed['title']} | requested by {removed['user']}"
    )
    return True