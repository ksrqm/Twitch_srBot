import os
import sys

from dotenv import load_dotenv
from twitchio.ext import commands

load_dotenv()

token = (os.getenv("TWITCH_TOKEN") or "").strip()
channel = (os.getenv("TWITCH_CHANNEL") or "").strip().lower()

if not token or not channel:
    sys.exit("TWITCH_TOKEN and TWITCH_CHANNEL must be set in your .env file")

bot = commands.Bot(
    token=token,
    prefix="!",
    initial_channels=[channel],
)

# lowercase, trimmed, no empty entries; the streamer can always use mod commands
users_with_perms = {
    name.strip().lstrip("@").lower()
    for name in (os.getenv("USERS_WITH_PERMS") or "").split(",")
    if name.strip()
}
users_with_perms.add(channel)
