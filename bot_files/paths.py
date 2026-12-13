import os
import sys
from pathlib import Path

def resource_path(*parts) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    return base.joinpath(*parts)

def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parents[1]



def user_data_dir() -> Path:
    """Writable per-user folder (updated libraries live here, never in the install folder)."""
    override = os.getenv("SRBOT_DATA_DIR")          # tests
    if override:
        return Path(override)
    if sys.platform == "win32":
        return Path(os.getenv("APPDATA") or Path.home() / "AppData" / "Roaming") / "Wabbitio"
    return Path.home() / ".local" / "share" / "Wabbitio"
