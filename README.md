<p align="center">
  <img src="resources/Icons/PNG/SRBOT%20ICON%20256x256.png" alt="SR Bot logo" width="160">
</p>

<h1 align="center">Wabbitio</h1>

A Twitch bot with a desktop GUI. Viewers request YouTube songs from chat with `!song <link>`, and the bot plays them through VLC on your PC. When the queue is empty it can fall back to a random song from your osu! library or an MP3 folder.

![screenshot](resources/dc_vanitas.png)|![screenshot](resources/dc_xizumichi.png)

## Features

- YouTube song requests from Twitch chat (`youtube.com`, `youtu.be`, `music.youtube.com`, Shorts)
- Queue with limits: 20 songs max, 1 song per viewer (the streamer is exempt), 8-minute max length
- Per-viewer and global cooldowns so chat can't be spammed
- Basic filtering: banned words in titles, live streams and over-length videos are rejected
- Auto playlist when the queue is empty: random song from your osu! `Songs` folder or a folder of MP3s
- Chat controls for the streamer and trusted users (skip, pause, volume)
- Desktop GUI (PySide6) with a dashboard (now playing, seek, pause/skip, volume), a live console and an options page

## Requirements

- Windows
- Python 3.10+
- [VLC media player](https://www.videolan.org/) (64-bit VLC for 64-bit Python)
- A Twitch account for the bot and its OAuth token
- Recommended: a JavaScript runtime such as [Deno](https://deno.com/) (`winget install DenoLand.Deno`). Recent yt-dlp versions need one for reliable YouTube extraction.

## Installation

```bash
git clone -b GUI https://github.com/ksrqm/Twitch_srBot.git
cd Twitch_srBot

python -m venv .venv
.venv\Scripts\activate

pip install -r resources/requirements.txt
```

## Configuration

Copy `.env_example` to `.env` and fill it in:

| Variable | Description |
|---|---|
| `TWITCH_TOKEN` | OAuth token of the account the bot chats as. Keep the `oauth:` prefix. |
| `TWITCH_CHANNEL` | Channel to join (your channel name, e.g. `vaanitaass`). |
| `AUTO_PLAYLIST` | `TRUE` to play random songs when the queue is empty. |
| `OSU_STATE` | `TRUE` to play from your osu! songs folder. |
| `PLAYLIST_PATH_OSU` | Path to your osu! `Songs` folder. |
| `PLAYLIST_PATH` | Folder with `.mp3` files, used when `OSU_STATE` is not `TRUE`. |
| `USERS_WITH_PERMS` | Comma-separated Twitch names allowed to use `!skip` and `!pause`, e.g. `user1,user2`. |

Notes:

- `TRUE` is the only value treated as true; anything else counts as false.
- `.env_example` contains an example osu! path with a username in it, so change `PLAYLIST_PATH_OSU` to your own.
- Never share or commit your `.env`. It is already in `.gitignore`.

## Running

With the GUI:

```bash
python gui_main.py
```

Press start on the dashboard to connect to chat and start the player. The console page shows the bot's log.

Without the GUI:

```bash
python main.py
```

## Chat commands

| Command | Who | Description |
|---|---|---|
| `!song <youtube link>` | Everyone | Add a song to the queue |
| `!queue` | Everyone | Show the next songs in the queue |
| `!current` | Everyone | Show the song that is playing now |
| `!skip` | Streamer + `USERS_WITH_PERMS` | Skip the current song |
| `!pause` | Streamer + `USERS_WITH_PERMS` | Pause / resume |
| `!volume <0-100>` | Streamer only | Set the volume |

## Project structure

```
gui_main.py            GUI entry point
main.py                headless entry point
bot_files/
  SongRequest/                  queue, link checks, cooldowns, playlist, setup
    player/            VLC player, YouTube and local playback
    options/           options handling and example config
  events_and_commands/ Twitch events and chat commands
  logger/              logging helpers
gui/                   PySide6 app (shell, theme, features, bot runner)
resources/             icons, requirements, screenshots
```

New GUI features are registered in `gui/registry.py`.

## Troubleshooting

**YouTube link gives error 403**
Update yt-dlp (`pip install -U yt-dlp`), install a JavaScript runtime (see Requirements) and restart the bot. Check that the bot runs from the environment you updated.

**VLC errors or no sound**
Make sure VLC is installed and that its bitness matches your Python (64-bit with 64-bit).

**"TWITCH_TOKEN and TWITCH_CHANNEL must be set"**
Your `.env` is missing, empty or in the wrong folder. It must sit next to `main.py`.

## Credits

Huge thanks to **xizumichi** for making the logo!

- Twitch: https://www.twitch.tv/xizumichi
- Instagram: https://www.instagram.com/xizumichi
- VGen: https://vgen.co/xizumichi

## Contact

Questions or problems: ksrqm (Vanitas) on Discord.
