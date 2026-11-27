import asyncio
from bot_files.SR import playlist_randomizer
from bot_files.SR.bot_setup import channel
from bot_files.SR.player import player, player_setup
from bot_files.logger import log_returns

_player_task = None


async def event_ready():
    global _player_task
    log_returns.log_event_ready(channel)

    # event_ready fires again after a reconnect; never start a second player
    if _player_task is not None and not _player_task.done():
        return

    try:
        playlist_randomizer.setup_local_playlist()
    except Exception as e:
        log_returns.log_answer(f"Playlist setup failed: {e}")

    _player_task = asyncio.create_task(player.player_loop())

async def stop_player():
    global _player_task

    player_setup.player.vlc_player.stop()
    player_setup.player.current_song = None

    if _player_task is not None and not _player_task.done():
        _player_task.cancel()
        try:
            await _player_task
        except asyncio.CancelledError:
            pass

    _player_task = None