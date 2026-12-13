<p align="center">
  <img src="resources/Icons/PNG/SRBOT%20ICON%20256x256.png" alt="Wabbitio logo" width="160">
</p>

<h1 align="center">Wabbitio</h1>

A Twitch bot with a desktop GUI. Viewers request YouTube songs from chat with `!song <link>`, and the bot plays them through VLC on your PC. When the queue is empty it can fall back to a random song from your osu! library or an MP3 folder.

<p align="center">
  <img src="resources/dc_vanitas.png" alt="screenshot" width="48%">
</p>

## Features

- YouTube song requests from Twitch chat (`youtube.com`, `youtu.be`, `music.youtube.com`, Shorts)
- Queue with limits (by default 20 songs max, 1 song per viewer, 8-minute max length; the streamer is exempt from the per-viewer limit)
- Per-viewer and global cooldowns so chat can't be spammed
- Basic filtering: banned words in titles; live streams and over-length videos are rejected
- Auto playlist when the queue is empty: random song from your osu! `Songs` folder or a folder of MP3s
- Chat controls for the streamer and trusted users (skip, pause, volume)
- Desktop GUI (PySide6):
  - **Dashboard**: now playing, seek, pause/skip, volume
  - **Queue**: see what is queued (with thumbnails) and remove songs
  - **Console**: live log with export
  - **Options** and **Settings**: everything is configured in the app, no files to edit

## Requirements

- Windows
- [VLC media player](https://www.videolan.org/) (64-bit VLC for the 64-bit app)
- A Twitch account for the bot and its OAuth token
- Recommended: a JavaScript runtime such as [Deno](https://deno.com/) (`winget install DenoLand.Deno`). Recent yt-dlp versions need one for reliable YouTube extraction.
- Only when running from source: Python 3.10+

## Installation

### Option A: download a release (recommended)

1. Install [VLC](https://www.videolan.org/).
2. Download the latest `.zip` from the [Releases](../../releases) page and extract it somewhere you can write to (for example `Documents`, not `Program Files`).
3. Run the `.exe` inside the extracted folder.

Windows SmartScreen may warn about an unknown publisher because the app is not code-signed. Choose **More info → Run anyway**.

### Option B: run from source

```bash
git clone https://github.com/ksrqm/Twitch_srBot.git
cd Twitch_srBot

python -m venv .venv
.venv\Scripts\activate

pip install -r resources/requirements.txt
python gui_main.py
```

## First-time setup

1. Open **Settings** (bottom of the sidebar) and fill in the Twitch section, then save.
2. Open **Song Request → Options** and adjust the playlist, limits and cooldowns to your taste, then click **Save**.
3. Go to the **Dashboard** and press the start button. When the status turns online, the bot has joined your chat.
4. Type `!song <youtube link>` in chat to test it.

## Settings reference

### Settings page (Twitch)

| Setting | Format | Notes |
|---|---|---|
| Twitch Token | OAuth token of the account the bot chats as | Paste it with or without the `oauth:` prefix, the app removes it. Hidden by default (use **Show**). Needs a bot restart. |
| Twitch Channel | Channel name, e.g. `vaanitaass` | No `#` or `@`; it is lowercased automatically. Needs a bot restart. |
| Users with permissions | Comma-separated names, e.g. `user1, user2` | Allowed to use `!skip` and `!pause`. `@`/`#` and letter case are ignored. The streamer always has permission. |

The token needs permission to read and write chat (`chat:read` and `chat:edit`).

### Song Request → Options

| Group | Option | Format | Default |
|---|---|---|---|
| Playlist | Auto playlist | checkbox | off |
| Playlist | osu! integration | checkbox | off |
| Playlist | osu! Songs folder | folder path, e.g. `C:\Users\you\AppData\Local\osu!\Songs` | empty |
| Playlist | Local playlist folder | folder path with `.mp3` files directly inside it | empty |
| Playback | Volume | 0–100 | 20 |
| Playback | Max song length (s) | seconds, 1–36000 | 480 (8 min) |
| Chat & limits | Banned words | comma-separated, case-insensitive, e.g. `word1, word2` | a built-in list |
| Chat & limits | Max queue size | 1–1000 | 20 |
| Chat & limits | Songs per user | 1–100 | 1 |
| Chat & limits | User cooldown (s) | seconds, 0–86400 | 15 |
| Chat & limits | Global cooldown (s) | seconds, 0–86400 | 3 |
| Chat & limits | Rascal reply cooldown (s) | seconds, 0–86400 | 60 |

Details:

- **Paths**: type or paste a folder path, or use **Browse…**. The folder has to exist, otherwise the options are not saved.
- **Auto playlist** needs a folder: the osu! Songs folder when *osu! integration* is on, the Local playlist folder otherwise.
- **Banned words** are matched anywhere inside the song title.
- **Cooldowns**: `0` turns a cooldown off. The user cooldown is per viewer, the global one applies to everybody.
- **Rascal reply cooldown**: how often the bot answers a viewer who tries a command they are not allowed to use.
- **Save** applies cooldowns and limits to the next requests. **Reset to defaults** only fills the form; click **Save** to keep it.
- Changing the Twitch token or channel needs a bot restart.

### Where settings are stored

Settings are saved next to the app as JSON:

- `global_options.json` (Twitch token, channel, permitted users)
- `bot_files/SongRequest/options/song_request_options.json` (song request options)

Use the GUI to change them. If you edit a file by hand, do it while the bot is stopped. A value of the wrong type falls back to its default, and a file that cannot be parsed is copied to `.bak` and defaults are used.

> `global_options.json` contains your Twitch token in plain text. Never share it, commit it or send it in a screenshot.

## Chat commands

| Command | Who | Description |
|---|---|---|
| `!song <youtube link>` | Everyone | Add a song to the queue |
| `!queue` | Everyone | Show the next songs in the queue |
| `!current` | Everyone | Show the song that is playing now |
| `!skip` | Streamer + permitted users | Skip the current song |
| `!pause` | Streamer + permitted users | Pause / resume |
| `!volume <0-100>` | Streamer only | Set the volume |

## Logs and getting help

The **Console** page shows what the bot is doing: requests, rejected songs, errors, player events.

If something goes wrong:

1. Reproduce the problem once with the bot running.
2. Open **Song Request → Console** and click **Export**.
3. Save the file (a `.log` or `.txt`) and send it together with a short description of what you expected and what happened. See [Contact](#contact).

Notes:

- **Clear** empties the console view, so export before clearing.
- Export saves what is currently shown in the console (the most recent 5000 lines).
- A longer history is kept in the `logs` folder next to the app (`wabbitio.log`, rotated automatically).
- Your Twitch token is hidden in log lines, but still look through the file before posting it publicly.

## Troubleshooting

**YouTube link gives error 403 or "Couldn't load that video"**
Update yt-dlp (`pip install -U yt-dlp` when running from source, or download a newer release), install a JavaScript runtime (see Requirements) and restart the bot.

**VLC errors or no sound**
Make sure VLC is installed and that its bitness matches the app (64-bit with 64-bit).

**The bot does not start or says the token/channel must be set**
Fill in the Twitch section in **Settings** and save it, then start the bot again.

**The bot joins but does not answer in chat**
Check that the token belongs to the account you want the bot to chat as, that it has chat permissions, and that the channel name is correct.

**A song is rejected**
The console shows the reason: queue full, per-viewer limit, song too long (live streams count as too long), banned word, invalid link or a cooldown.

## Project structure

```
gui_main.py            GUI entry point
bot_files/
  SongRequest/         queue, link checks, cooldowns, playlist, setup
    player/            VLC player, YouTube and local playback
    options/           options handling
    widget/            now-playing overlay server
  events_and_commands/ Twitch events and chat commands
  logger/              logging
gui/                   PySide6 app (shell, theme, features, bot runner)
resources/             icons, requirements, screenshots
```

New GUI features are registered in `gui/registry.py`.

## Credits

Huge thanks to **izumichi** for making the logo!

<img src="resources/dc_xizumichi.png" alt="screenshot" width="48%">

- Twitch: https://www.twitch.tv/xizumichi
- Instagram: https://www.instagram.com/xizumichi
- VGen: https://vgen.co/xizumichi

## Contact

Questions or problems: ksrqm (Vanitas) on Discord, or open an [issue](../../issues) and attach your exported log.