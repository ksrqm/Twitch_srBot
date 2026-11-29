import yt_dlp
import asyncio
import vlc

from bot_files.SongRequest.player import player_setup
from bot_files.logger import log_returns

import tempfile
from pathlib import Path
import requests

COVER_CACHE = Path(tempfile.gettempdir()) / "srbot_covers"

def download_cover(video_id):
    try:
        COVER_CACHE.mkdir(exist_ok=True)
        dest = COVER_CACHE / f"{video_id}.jpg"
        if not dest.exists():
            r = requests.get(f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg", timeout=10)
            r.raise_for_status()
            dest.write_bytes(r.content)
        return str(dest)
    except Exception as e:
        log_returns.log_cover_failed(video_id, e)
        return None   # no cover is fine, never break playback



def get_audio_url(link):
    options = {
        "format": "bestaudio",
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(link, download=False)

    return info["url"]


async def play(song):
    # yt-dlp is blocking; keep it off the event loop so chat keeps working
    video_id = song["link"].split("v=")[-1]
    cover = song.get("cover") or await asyncio.to_thread(download_cover, video_id)

    audio_url = await asyncio.to_thread(get_audio_url, song["link"])

    log_returns.log_play_youtube(song["link"], song["title"], song.get("user"))
    player_setup.player.play_media(audio_url)
    player_setup.player.set_current_song(
        player_setup.CurrentSong(
            title=song["title"],
            source="youtube",
            duration_hint=song.get("duration"),
            requested_by=song.get("user"),
            cover_path=cover,
        )
    )

    await asyncio.sleep(3)
    while True:
        if player_setup.player.skip:
            log_returns.log_song_end(song["title"], "skipped")
            break
        state = player_setup.player.vlc_player.get_state()
        if state == vlc.State.Ended:
            log_returns.log_song_end(song["title"], "finished")
            break
        if state == vlc.State.Error:
            log_returns.log_song_end(song["title"], "vlc error")
            break
        await asyncio.sleep(1)