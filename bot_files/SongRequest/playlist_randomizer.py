import random

from pathlib import Path

from bot_files.SongRequest.options.options_handling import sr_options
from bot_files.logger import log_returns

local_playlist = []


def auto_playlist_enabled() -> bool:
    return sr_options.get_bool("AUTO_PLAYLIST")


def setup_local_playlist():
    global local_playlist

    if not auto_playlist_enabled() or sr_options.get_bool("OSU_STATE"):
        return

    folder = sr_options.get_str("LOCAL_PLAYLIST_PATH")
    if not folder:
        log_returns.log_playlist_problem("LOCAL_PLAYLIST_PATH is empty, no local playlist")
        return
    path = Path(folder)

    local_playlist = [
        file
        for file in path.iterdir()
        if file.is_file()
        and file.suffix.lower() == ".mp3"
    ]

    log_returns.log_playlist_loaded(len(local_playlist))


def get_random_song():
    if sr_options.get_bool("OSU_STATE"):
        return get_osu_song()
    return random.choice(local_playlist)


def get_osu_song():
    path = Path(sr_options.get_str("OSU_SONGS_PATH"))
    folders = [
        folder
        for folder in path.iterdir()
        if folder.is_dir()
    ]
    while True:
        folder = random.choice(folders)

        mp3_files = [
            file
            for file in folder.iterdir()
            if file.is_file()
            and file.suffix.lower() == ".mp3"
        ]

        if mp3_files:
            return random.choice(mp3_files)