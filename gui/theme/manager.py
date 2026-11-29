from PySide6.QtWidgets import QApplication

from gui.core.gui_options import gui_options
from gui.theme.palettes import DEFAULT_PRESET, PRESETS
from gui.theme.stylesheet import build_qss


def current_name() -> str:
    name = gui_options.get_str("THEME")
    return name if name in PRESETS else DEFAULT_PRESET


def apply_theme(name: str | None = None, save: bool = False) -> str:
    """Apply a preset to the whole app (None = the saved one)."""
    name = name if name in PRESETS else current_name()
    QApplication.instance().setStyleSheet(build_qss(PRESETS[name]))
    if save:
        try:
            gui_options.set("THEME", name)
        except OSError as exc:
            print(f"Could not save theme: {exc}")
    return name
