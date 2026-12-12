"""Every log line of the app is defined here, grouped by category.

Levels: INFO = normal events | WARNING = denied / rejected / recoverable
        ERROR = something broke | DEBUG = written to the file only
"""
from bot_files.logger.setup import get_logger

_bot = get_logger("bot")
_chat = get_logger("chat")
_queue = get_logger("queue")
_player = get_logger("player")
_options = get_logger("options")
_gui = get_logger("gui")
_update = get_logger("update")

def _error(logger, context, exc):
    detail = f"{type(exc).__name__}: {exc}" if str(exc) else type(exc).__name__
    logger.error("%s: %s", context, detail, exc_info=exc)   # traceback only goes to the file

########################################################################################
# BOT UPDATER                       (bot_files/updater)
########################################################################################
def log_ytdlp_ok(version):
    _update.info("yt-dlp %s is up to date", version)

def log_ytdlp_outdated(installed, latest):
    _update.warning(
        "yt-dlp %s is installed, %s is available. YouTube changes often: update if requests start failing.",
        installed, latest,
    )

def log_ytdlp_updated(version):
    _update.info("yt-dlp updated to %s. Restart the app to use it", version)

def log_ytdlp_install_failed(exc):
    _error(_update, "yt-dlp update failed", exc)

def log_app_update_failed(exc):
    _error(_update, "App update failed", exc)

def log_update_note(text):
    _update.info("%s", text)

def log_ytdlp_check_failed(exc):
    _update.debug("yt-dlp update check failed: %s: %s", type(exc).__name__, exc)   # file only


########################################################################################
# BOT lifecycle                       (gui/core/bot_runner.py, bot_events.py, bot_setup.py)
########################################################################################
def log_bot_starting():
    _bot.info("Starting bot...")

def log_event_ready(streamer_channel):
    _bot.info("Online, joined channel: %s", streamer_channel)

def log_bot_stopping():
    _bot.info("Stopping bot...")

def log_bot_offline():
    _bot.info("Bot offline")

def log_bot_stopped(exc):
    _error(_bot, "Bot stopped", exc)

def log_bot_error(context, exc):
    _error(_bot, context, exc)

def log_hook_failed(exc):
    _error(_bot, "Startup hook failed", exc)

def log_overlay_started(host, port):
    _bot.info("Overlay server: http://%s:%s", host, port)


########################################################################################
# CHAT commands                       (bot_commands.py, srbot_commands.py, controls.py)
########################################################################################
def log_answer(answer):
    _chat.info("Bot reply: %s", answer)

def log_volume(is_a_rascal, volume, nick):
    if is_a_rascal:
        _chat.warning("%s: Rascal tried to set volume to %s", nick, volume)
    else:
        _chat.info("%s: Volume set to %s", nick, volume)

def log_pause(is_a_rascal, now_paused, nick):
    if is_a_rascal:
        _chat.warning("%s: Rascal tried to pause song", nick)
    else:
        _chat.info("%s: Song %s", nick, "paused" if now_paused else "unpaused")

def log_skip(is_a_rascal, nick, title=None):
    if is_a_rascal:
        _chat.warning("%s: Rascal tried to skip song", nick)
    else:
        _chat.info("%s: Skipped %s", nick, title or "current song")

def log_queue(nick):
    _chat.info("%s: Asked for queue", nick)

def log_current(nick):
    _chat.info("%s: Asked for current", nick)

def log_cooldown(nick, command):
    _chat.debug("%s: !%s ignored (cooldown)", nick, command)      # file only


########################################################################################
# QUEUE and song requests             (que.py, link_check.py, srbot_commands.py)
########################################################################################
def log_lookup(link, nick):
    _queue.info("%s: Checking %s", nick, link)

def log_lookup_failed(link, exc):
    _error(_queue, f"Lookup failed for {link}", exc)

def log_rejected(nick, reason, detail=""):
    _queue.warning("%s: Request rejected (%s) %s", nick, reason, detail)

def log_queue_added(song, position):
    _queue.info(
        "Queued #%s (id %s): %s | %ss | requested by %s | %s",
        position, song.get("id"), song["title"], song.get("duration"), song["user"], song["link"],
    )

def log_queue_removed(song):
    _queue.info("Removed from queue: %s | requested by %s", song["title"], song["user"])


########################################################################################
# PLAYER                              (player*.py, playlist_randomizer.py, srbot_events.py)
########################################################################################
def log_play_youtube(link, title, user=None):
    _player.info("▶ YouTube: %s | %s%s", title, link, f" | requested by {user}" if user else "")

def log_play_local(path):
    _player.info("▶ Local: %s", path)

def log_song_end(title, reason):                   # "finished" | "skipped" | "vlc error" | "failed to start ..."
    level = _player.error if reason == "vlc error" or reason.startswith("failed") else _player.info
    level("■ %s (%s)", title, reason)

def log_play_retry(title, attempt, reason):
    _player.warning("Playback of %s did not start (attempt %s): %s", title, attempt, reason)

def log_player_error(exc):
    _error(_player, "Player error", exc)

def log_cover_failed(video_id, exc):
    _player.warning("Cover download failed for %s: %s", video_id, type(exc).__name__)

def log_playlist_loaded(count):
    _player.info("Local playlist loaded: %s songs", count)

def log_playlist_problem(message):
    _player.warning(message)

def log_playlist_failed(exc):
    _error(_player, "Playlist setup failed", exc)


########################################################################################
# OPTIONS                             (options_handling.py, options_store.py)
########################################################################################
def log_load_options_on_start(loaded):
    if loaded:
        _options.info("Options loaded")
    else:
        _options.warning("No options file found, using defaults")

def log_options_broken(path):
    _options.warning("Options file %s is broken, defaults used (copy saved as .bak)", path)


########################################################################################
# GUI                                 (gui/features/song_request/pages/console.py)
########################################################################################
def log_export(path, lines):
    _gui.info("Console exported: %s (%s lines)", path, lines)

def log_export_failed(exc):
    _error(_gui, "Console export failed", exc)


########################################################################################
# HHTP
########################################################################################
def log_overlay_failed(exc):
    _bot.warning("Overlay server not started (port busy?): %s", exc)

def log_http_port(port):
    _bot.info("Succesfuly connected to port: %s", port)