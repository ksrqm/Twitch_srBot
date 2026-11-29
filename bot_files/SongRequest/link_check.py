import asyncio
import re

import yt_dlp

from urllib.parse import urlparse, parse_qs

from bot_files.SongRequest.options.options_handling import sr_options
from bot_files.logger import log_returns
from bot_files.SongRequest.player.player_youtube import download_cover


supported_hostnames = {
    "www.youtube.com",
    "youtube.com",
    "youtu.be",
    "music.youtube.com",
    "m.youtube.com",
}

MAX_TITLE_LENGTH = 100
LOOKUP_TIMEOUT_SECONDS = 30

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")

YDL_OPTIONS = {
    "quiet": True,
    "no_warnings": True,
    "noplaylist": True,
}


def safe_text(text, limit=MAX_TITLE_LENGTH):
    """Make a viewer-controlled string safe to echo into chat: drop control
    characters, drop leading ! / . (so it can't act as a command), and cap length."""
    text = re.sub(r"[\x00-\x1f\x7f]", "", str(text or "unknown"))
    text = text.strip().lstrip("!/.").strip()
    return text[:limit] or "unknown"


def extract_video_id(raw):
    """Return the 11-character YouTube video id, or raise ValueError.
    Only single-video links on known YouTube hosts are accepted (no playlists,
    channels or other paths)."""
    if "://" not in raw:
        raw = "https://" + raw

    parsed = urlparse(raw)
    if parsed.scheme not in ("http", "https") or parsed.hostname not in supported_hostnames:
        raise ValueError("unsupported link")

    if parsed.hostname == "youtu.be":
        video_id = parsed.path.strip("/")
    elif parsed.path == "/watch":
        video_id = parse_qs(parsed.query).get("v", [""])[0]
    elif parsed.path.startswith("/shorts/"):
        video_id = parsed.path[len("/shorts/"):].strip("/")
    else:
        raise ValueError("unsupported path")

    if not VIDEO_ID.match(video_id):
        raise ValueError("bad video id")
    return video_id


def _extract(link):
    with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
        return ydl.extract_info(link, download=False)


async def handle_song(ctx):
    args = ctx.message.content.split()
    if len(args) < 2:
        raise ValueError("missing link")

    video_id = extract_video_id(args[1])
    link = f"https://www.youtube.com/watch?v={video_id}"
    log_returns.log_lookup(link, ctx.author.name)

    try:
        # yt-dlp is blocking, so run it in a worker thread (and give up after a while)
        info = await asyncio.wait_for(
            asyncio.to_thread(_extract, link),
            timeout=LOOKUP_TIMEOUT_SECONDS,
        )
        if not info:
            raise RuntimeError("no info returned")
    except Exception as e:
        log_returns.log_lookup_failed(link, e)
        await ctx.send("Couldn't load that video")
        return False

    song_info = {
        "title": safe_text(info.get("title")),
        "duration": info.get("duration"),
        "link": link,
        "user": safe_text(ctx.author.display_name, 40),
        "login": ctx.author.name.lower(),
    }
    answer = filter_song(song_info)

    if answer:
        await ctx.send(answer)
        log_returns.log_answer(answer)
        return False

    # thumbnail for the GUI queue (cached on disk, None if it failed)
    song_info["cover"] = await asyncio.to_thread(download_cover, video_id)
    return song_info


def filter_song(song_info):
    duration = song_info["duration"]
    max_seconds = sr_options.get_int("MAX_SONG_LENGTH", 1)

    # no duration usually means a live stream, which would never end
    if duration is None or duration > max_seconds:
        log_returns.log_rejected(song_info["user"], "too long", f"{song_info['title']} ({duration}s > {max_seconds}s)")
        return f"Song longer than {max_seconds // 60} minutes | {song_info['title']}"

    title = song_info["title"].lower()
    for word in sr_options.get_list("BANNED_WORDS"):
        if word.lower() in title:
            log_returns.log_rejected(song_info["user"], "banned word", f"'{word}' in {song_info['title']}")
            return "Song filtered"

    return None
