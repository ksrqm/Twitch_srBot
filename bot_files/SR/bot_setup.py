import os

from dotenv import load_dotenv
from twitchio.ext import commands

from bot_files.paths import app_dir, resource_path

load_dotenv(app_dir() / ".env")

token = (os.getenv("TWITCH_TOKEN") or "").strip()
channel = (os.getenv("TWITCH_CHANNEL") or "").strip().lower()

# lowercase, trimmed, no empty entries; the streamer can always use mod commands
users_with_perms = {
    name.strip().lstrip("@").lower()
    for name in (os.getenv("USERS_WITH_PERMS") or "").split(",")
    if name.strip()
}
users_with_perms.add(channel)

def create_bot() -> commands.Bot:
    if not token or not channel:
        raise ValueError("TWITCH_TOKEN and TWITCH_CHANNEL must be set in your .env file")

    from bot_files.events_and_commands import bot_commands, bot_events
    from bot_files.SR.widget.http_server import ensure_overlay_server_started

    ensure_overlay_server_started()

    bot = commands.Bot(
        token=token,
        prefix="!",
        initial_channels=[channel],
    )

    bot.event()(bot_events.event_ready)

    for obj in vars(bot_commands).values():
        if isinstance(obj, commands.Command):
            bot.add_command(obj)

    return bot