"""Use the VLC that ships with the app (<app folder>/vlc), if there is one.

Must run before anything imports `vlc` (python-vlc looks for libvlc at import time).
Without the folder nothing changes: python-vlc finds an installed VLC as before.
"""
import os
import sys
from pathlib import Path

from bot_files.paths import app_dir


def setup() -> Path | None:
    folder = app_dir() / "vlc"
    lib = folder / ("libvlc.dll" if sys.platform == "win32" else "libvlc.so")
    if not lib.is_file():
        return None
    os.environ["PYTHON_VLC_LIB_PATH"] = str(lib)
    os.environ["VLC_PLUGIN_PATH"] = str(folder / "plugins")
    if hasattr(os, "add_dll_directory"):
        os.add_dll_directory(str(folder))
    return folder
