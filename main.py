from bot_files.events_and_commands.bot_events import bot
from bot_files.events_and_commands.bot_commands import bot as bot_events_and_commands


if __name__ == "__main__":
    bot.run()
    bot_events_and_commands.run()