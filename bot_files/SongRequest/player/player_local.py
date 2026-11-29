import re
import asyncio
import vlc

from pathlib import Path

from bot_files.SongRequest.options.options_handling import sr_options
from bot_files.SongRequest.player import player_setup
from bot_files.logger import log_returns


def find_osu_background(folder: Path):
    for osu_file in folder.glob("*.osu"):
        text = osu_file.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r'^0,0,"([^"]+)"', text, re.MULTILINE)
        if m and (folder / m.group(1)).is_file():
            return str(folder / m.group(1))
    return None

async def play_local(path):
    if sr_options.get_bool("OSU_STATE"):
        cover_path = find_osu_background(Path(path).parent)
        name = Path(path).parent.name
        name = re.sub(r"^\d+\s*", "", name)
        source = "osu"
    else:
        cover_path = None
        name = Path(path).stem
        source = "local"

    log_returns.log_play_local(path)
    player_setup.player.play_media(path)
    player_setup.player.set_current_song(
        player_setup.CurrentSong(title=name, source=source, cover_path=cover_path)
    )

    await asyncio.sleep(1)
    while True:
        if player_setup.player.skip:
            log_returns.log_song_end(name, "skipped")
            break
        state = player_setup.player.vlc_player.get_state()
        if state == vlc.State.Ended:
            log_returns.log_song_end(name, "finished")
            break
        if state == vlc.State.Error:
            log_returns.log_song_end(name, "vlc error")
            break
        await asyncio.sleep(1)