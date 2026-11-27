from bot_files.logger import log_returns

import json

sr_options = {}

def load_options_on_start():
    global sr_options
    try:
        with open("options/sr_options.json", "r") as file:
            sr_options = json.loads(file.read())
            log_returns.log_load_options_on_start(True)
    except FileNotFoundError:
        log_returns.log_load_options_on_start(False)

def save_options():
    with open("options/sr_options.json", "w") as file:
        json.dump(sr_options, file)
##################################################????????????????????????????????

def change_volume(volume_input):
     global sr_options
     sr_options["volume"] = volume_input
     save_options()