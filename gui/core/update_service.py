import threading

from PySide6.QtCore import QObject, Signal

from bot_files import updater, ytdlp_loader
from bot_files.logger import log_returns
from gui.core.gui_options import gui_options


class UpdateService(QObject):
    """Runs version checks (and the yt-dlp install) in a thread; pages just listen."""

    changed = Signal()   # rows / busy / message changed

    def __init__(self):
        super().__init__()
        self.rows: list[updater.Component] = []
        self.busy = False
        self.message = ""
        self._release: dict | None = None
        self._lock = threading.Lock()

    def check(self, auto_install: bool = False) -> None:
        """Compare versions. With auto_install, a yt-dlp update is installed as well,
        but only in the packaged app (from source you update with pip yourself)."""
        if not self._start("Checking for updates..."):
            return
        threading.Thread(target=self._check_work, args=(auto_install,), daemon=True, name="update-check").start()

    def install_ytdlp(self) -> None:
        if self._release is None or not self._start("Installing yt-dlp..."):
            return
        threading.Thread(target=self._install_work, daemon=True, name="ytdlp-install").start()

    # ---------- internals ----------
    def _start(self, message: str) -> bool:
        with self._lock:
            if self.busy:
                return False
            self.busy = True
        self.message = message
        self.changed.emit()
        return True

    def _finish(self, message: str) -> None:
        self.message = message
        self.busy = False
        self.changed.emit()

    def _refresh_rows(self) -> None:
        self.rows, self._release = updater.collect_status()

    def _check_work(self, auto_install: bool) -> None:
        try:
            if ytdlp_loader.last_message:
                log_returns.log_update_note(ytdlp_loader.last_message)
                ytdlp_loader.last_message = ""   # log it once
            self._refresh_rows()
            if self._release is not None:
                latest = self._release["info"]["version"]
                if auto_install and updater.is_frozen() and gui_options.get_bool("AUTO_UPDATE_YTDLP"):
                    if not self._install_work(finish=False):
                        return   # it already reported the failure
                else:
                    log_returns.log_ytdlp_outdated(updater.installed_ytdlp(), latest)
                    self._finish(f"yt-dlp {latest} is available")
                    return
            self._finish(self._summary())
        except Exception as exc:
            log_returns.log_ytdlp_check_failed(exc)
            self._finish("Could not check for updates")

    def _install_work(self, finish: bool = True) -> bool:
        try:
            version = updater.install_ytdlp(self._release)
            self._refresh_rows()
        except Exception as exc:
            log_returns.log_ytdlp_install_failed(exc)
            self._finish(f"yt-dlp update failed: {type(exc).__name__}")
            return False
        if finish:
            self._finish(self._summary())
        return True

    def _summary(self) -> str:
        for row in self.rows:
            if row.name == "yt-dlp" and row.state == "staged":
                return f"yt-dlp {row.latest} installed. Restart the app to use it"
        return "Everything is up to date"


_service: UpdateService | None = None


def get_service() -> UpdateService:
    global _service
    if _service is None:
        _service = UpdateService()
    return _service
