import logging
import sys
import threading
from logging.handlers import RotatingFileHandler

from bot_files.paths import app_dir

ROOT = "srbot"
_secrets: set[str] = set()
_configured = False
_lock = threading.Lock()


def add_secret(value: str) -> None:
    """Anything added here is replaced with *** in every log line (console and file)."""
    if value and len(value) >= 6:
        _secrets.add(value)


def redact(text: str) -> str:
    """Replace known secrets with *** (for text shown in the GUI)."""
    for secret in _secrets:
        text = text.replace(secret, "***")
    return text


class _StdoutHandler(logging.Handler):
    """Writes to whatever sys.stdout is *right now* (the GUI swaps it at runtime)."""
    def emit(self, record):
        stream = sys.stdout
        if stream is None:          # windowed exe before the GUI installs its stream
            return
        try:
            stream.write(self.format(record) + "\n")
            stream.flush()
        except Exception:
            self.handleError(record)


class _Formatter(logging.Formatter):
    def __init__(self, fmt, datefmt=None, traceback=True):
        super().__init__(fmt, datefmt)
        self._traceback = traceback

    def format(self, record):
        parts = record.name.split(".")
        tag = parts[1] if parts[0] == ROOT and len(parts) > 1 else parts[0]
        record.category = f"[{tag.upper()}]".ljust(9)

        saved = record.exc_info, record.exc_text
        if not self._traceback:                    # console: one line, traceback only in file
            record.exc_info = record.exc_text = None
        try:
            text = super().format(record)
        finally:
            record.exc_info, record.exc_text = saved

        for secret in _secrets:
            text = text.replace(secret, "***")
        return text


def _install_crash_hooks(log: logging.Logger) -> None:
    def excepthook(exc_type, exc, tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc, tb)
            return
        log.critical("Uncaught exception", exc_info=(exc_type, exc, tb))

    def thread_hook(args):
        name = args.thread.name if args.thread else "?"
        log.critical(
            "Uncaught exception in thread %s", name,
            exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
        )

    sys.excepthook = excepthook
    threading.excepthook = thread_hook


def _configure() -> None:
    global _configured
    with _lock:
        if _configured:
            return
        _configured = True

        root = logging.getLogger(ROOT)
        root.setLevel(logging.DEBUG)
        root.propagate = False

        console = _StdoutHandler()
        console.setLevel(logging.INFO)
        console.setFormatter(_Formatter(
            "[%(asctime)s] %(levelname)-7s %(category)s %(message)s", "%H:%M:%S", traceback=False
        ))
        root.addHandler(console)

        try:
            log_dir = app_dir() / "logs"
            log_dir.mkdir(exist_ok=True)
            file_handler = RotatingFileHandler(
                log_dir / "wabbitio.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(_Formatter(
                "%(asctime)s %(levelname)-7s %(category)s %(message)s"
            ))
            root.addHandler(file_handler)
        except OSError:
            root.warning("Couldn't create the logs folder, logging to console only")

        # twitchio's own warnings/errors (reconnects, auth problems) use the same handlers
        twitchio = logging.getLogger("twitchio")
        twitchio.setLevel(logging.WARNING)
        twitchio.propagate = False
        for handler in root.handlers:
            twitchio.addHandler(handler)

        _install_crash_hooks(root)


def get_logger(name: str) -> logging.Logger:
    _configure()
    return logging.getLogger(f"{ROOT}.{name}")