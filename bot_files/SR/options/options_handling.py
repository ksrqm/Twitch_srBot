from bot_files.logger import log_returns

import json
import os
from bot_files.paths import app_dir

# next to this file, no matter which folder the bot is started from
OPTIONS_PATH = app_dir() / "song_request_options.json"

sr_options = {}

def load_options_on_start():
    global sr_options
    try:
        with open(OPTIONS_PATH, "r", encoding="utf-8") as file:
            sr_options = json.load(file)
        log_returns.log_load_options_on_start(True)
    except (FileNotFoundError, json.JSONDecodeError):
        log_returns.log_load_options_on_start(False)

def save_options():
    # write to a temp file first so a crash can't leave a half-written config
    tmp_path = OPTIONS_PATH.with_name(OPTIONS_PATH.name + ".tmp")
    with open(tmp_path, "w", encoding="utf-8") as file:
        json.dump(sr_options, file, indent=2)
    os.replace(tmp_path, OPTIONS_PATH)

def change_volume(volume_input):
    sr_options["volume"] = max(0, min(100, int(volume_input)))
    save_options()
