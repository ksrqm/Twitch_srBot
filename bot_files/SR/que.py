import os

from dotenv import load_dotenv

from bot_files.SR import playlist_randomizer
from bot_files.logger import current_time

from bot_files.paths import app_dir, resource_path

load_dotenv(app_dir() / ".env")
song_queue = []
songs_per_user = 1
MAX_QUEUE_SIZE = 20


def is_full():
    return len(song_queue) >= MAX_QUEUE_SIZE


def user_can_add(ctx):
    name = ctx.author.name.lower()
    if name == (os.getenv("TWITCH_CHANNEL") or "").strip().lower():
        return True
    user_songs = sum(1 for queued in song_queue if queued["login"] == name)
    return user_songs < songs_per_user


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
    elif playlist_randomizer.AUTO_PLAYLIST == "TRUE":
        return playlist_randomizer.get_random_song()
    return None

def get_queue():
    return song_queue.copy()
