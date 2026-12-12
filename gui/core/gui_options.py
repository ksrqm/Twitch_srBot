"""App-level GUI preferences (theme, later: font size, animations...)."""
from bot_files.SongRequest.options.options_store import JsonOptions
from bot_files.paths import app_dir

DEFAULT_GUI_OPTIONS = {"THEME": "Discord Dark", "AUTO_UPDATE_YTDLP": True}

gui_options = JsonOptions(app_dir() / "gui_options.json", DEFAULT_GUI_OPTIONS)
