from bot_files.SongRequest.options import global_options
from bot_files.logger import current_time
from bot_files.SongRequest import playlist_randomizer
from bot_files.SongRequest.options.options_handling import sr_options

song_queue = []


def is_full():
    max_size = sr_options.get_int("MAX_QUEUE_SIZE", lo=1)
    return len(song_queue) >= max_size


def user_can_add(ctx):
    name = ctx.author.name.lower()
    if name == global_options.channel():
        return True
    user_songs = sum(1 for queued in song_queue if queued["login"] == name)
    per_user_limit = sr_options.get_int("SONGS_PER_USER", lo=1)
    return user_songs < per_user_limit


def add_to_queue(song, ctx):
    if is_full() or not user_can_add(ctx):
        return False
    song_queue.append(song)

    current_time.log_time(
        f"Added: {song['title']}, duration: {song['duration']}, "
        f"user: {song['user']}, link: {song['link']}"
    )
    return True


def get_next_song():
    if song_queue:
        return song_queue.pop(0)
    elif playlist_randomizer.auto_playlist_enabled():
        return playlist_randomizer.get_random_song()
    return None


def get_queue():
    return song_queue.copy()