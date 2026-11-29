import asyncio

from bot_files.SongRequest.player import player_local, player_youtube, player_setup
from bot_files.SongRequest import que
from bot_files.logger import log_returns


async def player_loop():
    while True:
        try:
            song = que.get_next_song()
            if song:
                try:
                    if isinstance(song, dict):
                        await player_youtube.play(song)
                    else:
                        await player_local.play_local(song)
                finally:
                    player_setup.player.clear_current_song()
            else:
                await asyncio.sleep(5)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            # one bad song must not kill the player for the rest of the stream
            log_returns.log_answer(f"Player error: {e}")
            await asyncio.sleep(2)