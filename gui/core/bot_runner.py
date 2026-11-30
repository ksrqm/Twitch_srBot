import asyncio
import socket
import threading

import aiohttp
from PySide6.QtCore import QObject, Signal
from twitchio.errors import AuthenticationError

from bot_files.SongRequest.bot_setup import create_bot
from bot_files.SongRequest.events_commands import srbot_events
from bot_files.logger import log_returns
from bot_files.logger.setup import redact
from bot_files import updater

def describe_start_error(exc: BaseException) -> str:
    """Short reason for the user, shown under the Start button (details stay in the console)."""
    text = str(exc)
    if isinstance(exc, ValueError):   # our own messages, e.g. missing token / channel
        return redact(text) or "Invalid settings."
    lowered = text.lower()
    if isinstance(exc, AuthenticationError) or "authentication" in lowered or "unauthorized" in lowered:
        return "Twitch rejected the token. Check it in Settings → Secrets."
    if isinstance(exc, (aiohttp.ClientError, ConnectionError, socket.gaierror, TimeoutError)):
        return "Can't reach Twitch. Check your internet connection."
    return redact(f"{type(exc).__name__}: {text}")[:200]


class BotRunner(QObject):
    status = Signal(str)
    error = Signal(str)   # reason the bot failed to start / stopped; "" clears it

    def __init__(self):
        super().__init__()
        self._thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._bot = None
        self._task: asyncio.Task | None = None

    def start(self):
        if self._thread is not None and self._thread.is_alive():
            return

        self.error.emit("")
        self.status.emit("connecting")
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        log_returns.log_bot_starting()
        updater.check_in_background()

    def stop(self):
        loop = self._loop
        if loop is None or loop.is_closed():
            return

        try:
            asyncio.run_coroutine_threadsafe(self._stop(), loop)
        except RuntimeError:  # loop closed in between
            return

        self.status.emit("stopping")

    async def _on_ready(self):
        self.status.emit("online")

    async def _stop(self):
        log_returns.log_bot_stopping()
        try:
            await srbot_events.stop_player()
            if self._bot is not None and getattr(self._bot, "_closing", None) is not None:
                await asyncio.wait_for(self._bot.close(), timeout=3.0)
        except Exception as e:
            log_returns.log_bot_error("Stop error", e)

        await asyncio.sleep(0.1)
        if self._task is not None and not self._task.done():
            self._task.cancel()

    def _run(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self._loop = loop

        try:
            self._bot = create_bot()
            self._bot.add_event(self._on_ready, "event_ready")
            self._task = loop.create_task(self._bot.start())
            loop.run_until_complete(self._task)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            log_returns.log_bot_stopped(e)
            self.error.emit(describe_start_error(e))
        finally:
            try:
                self._drain(loop)
            except Exception as e:
                log_returns.log_bot_error("Shutdown error", e)
            self._bot = None
            self._task = None
            self._loop = None
            loop.close()
            log_returns.log_bot_offline()
            self.status.emit("offline")

    @staticmethod
    def _drain(loop: asyncio.AbstractEventLoop, timeout: float = 4.0):
        """Let shutdown coroutines (like _stop) finish before the loop is closed,
        then cancel whatever is left."""
        pending = [t for t in asyncio.all_tasks(loop) if not t.done()]
        if pending:
            loop.run_until_complete(asyncio.wait(pending, timeout=timeout))
        leftovers = [t for t in asyncio.all_tasks(loop) if not t.done()]
        for task in leftovers:
            task.cancel()
        if leftovers:
            loop.run_until_complete(asyncio.gather(*leftovers, return_exceptions=True))
        loop.run_until_complete(loop.shutdown_asyncgens())

    def shutdown(self, timeout: float = 5.0):
        self.stop()
        thread = self._thread
        if thread is not None and thread.is_alive():
            thread.join(timeout=timeout)