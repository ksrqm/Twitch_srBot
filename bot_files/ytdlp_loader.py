"""Use a newer yt-dlp than the one shipped with the app.

updater.py stages an updated copy in <user data>/libs/ and records it in active.json.
activate() runs at startup, BEFORE anything imports yt_dlp, and puts that copy first on
sys.path. If the copy is broken it falls back to the previous one, then to the bundled one.
Only this module and paths.py are imported here, so it is safe to import first.
"""
import sys

from bot_files.paths import user_data_dir

KEY_CURRENT, KEY_PREVIOUS = "YT_DLP_CURRENT", "YT_DLP_PREVIOUS"

last_message = ""   # what activate() did; the updater logs it once logging is up


def libs_dir():
    return user_data_dir() / "libs"


def _state():
    from bot_files.SongRequest.options.options_store import JsonOptions   # stdlib only
    return JsonOptions(libs_dir() / "active.json", {KEY_CURRENT: "", KEY_PREVIOUS: ""})


def _purge_modules() -> None:
    for name in [m for m in sys.modules if m == "yt_dlp" or m.startswith("yt_dlp.")]:
        del sys.modules[name]


def _try_activate(folder) -> str | None:
    if not (folder / "yt_dlp" / "__init__.py").is_file():
        return None
    sys.path.insert(0, str(folder))
    try:
        from yt_dlp.version import __version__
        return __version__
    except Exception:
        if str(folder) in sys.path:
            sys.path.remove(str(folder))
        _purge_modules()
        return None


def activate() -> str | None:
    """Returns the version of the updated copy now in use, or None (bundled yt-dlp)."""
    global last_message
    try:
        state = _state()
        current, previous = state.get_str(KEY_CURRENT), state.get_str(KEY_PREVIOUS)
        if not current:
            return None
        version = _try_activate(libs_dir() / current)
        if version:
            last_message = f"Using updated yt-dlp {version}"
            return version
        # broken or missing: try the previous one, then give up on updates
        version = _try_activate(libs_dir() / previous) if previous else None
        state.update({KEY_CURRENT: previous if version else "", KEY_PREVIOUS: ""})
        last_message = (f"Updated yt-dlp ({current}) failed to load; using {previous}" if version
                        else f"Updated yt-dlp ({current}) failed to load; using the bundled one")
        return version
    except Exception as exc:   # never block the app from starting
        last_message = f"yt-dlp loader error: {type(exc).__name__}: {exc}"
        return None


def source() -> str:
    """Where the running yt_dlp was loaded from: 'updated copy', 'bundled / installed' or 'not loaded'."""
    mod = sys.modules.get("yt_dlp")
    path = getattr(mod, "__file__", None)
    if not path:
        return "not loaded"
    return "updated copy" if str(libs_dir()) in str(path) else "bundled / installed"
