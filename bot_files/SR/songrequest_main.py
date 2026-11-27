# importing these modules registers the bot's events and commands
from bot_files.events_and_commands import bot_events, bot_commands  # noqa: F401
from bot_files.SR.bot_setup import bot

if __name__ == "__main__":
    bot.run()
