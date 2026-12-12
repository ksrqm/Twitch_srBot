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



START_TIMEOUT = 7   # seconds VLC gets to start a stream before the attempt counts as failed
MAX_ATTEMPTS = 2     # a fresh stream URL is fetched for each attempt


def get_audio_url(link):
    options = {
        # plain https streams first: VLC is the least reliable with manifests (HLS/DASH)
        "format": "bestaudio[protocol^=http]/bestaudio/best",
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(link, download=False)

    stream = f"{info.get('format_id')} {info.get('ext')} {info.get('protocol')}"
    return info["url"], stream


async def _play_once(song, cover):
    """One playback attempt. Returns "finished", "skipped", "vlc error" or "failed to start (...)".

    VLC reports `Ended` both for a song that finished and for a stream it could not
    open (expired / rejected URL). The difference: a real song reaches `Playing` first.
    """
    audio_url, stream = await asyncio.to_thread(get_audio_url, song["link"])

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

    await asyncio.sleep(1)   # the state may still be the previous song's right after play()
    started = False
    waited = 1.0
    while True:
        if player_setup.player.skip:
            return "skipped"
        state = player_setup.player.vlc_player.get_state()
        if state in (vlc.State.Playing, vlc.State.Paused):
            started = True
        elif state in (vlc.State.Ended, vlc.State.Error):
            if started:
                return "finished" if state == vlc.State.Ended else "vlc error"
            return f"failed to start (VLC state {state}, stream: {stream})"
        elif not started and waited >= START_TIMEOUT:
            return f"failed to start (no playback after {START_TIMEOUT}s, stream: {stream})"
        await asyncio.sleep(0.5)
        waited += 0.5


async def play(song):
    # yt-dlp is blocking; keep it off the event loop so chat keeps working
    video_id = song["link"].split("v=")[-1]
    cover = song.get("cover") or await asyncio.to_thread(download_cover, video_id)

    result = ""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        result = await _play_once(song, cover)
        if not result.startswith("failed to start"):
            break
        player_setup.player.vlc_player.stop()
        if attempt < MAX_ATTEMPTS:
            log_returns.log_play_retry(song["title"], attempt, result)
    log_returns.log_song_end(song["title"], result)
