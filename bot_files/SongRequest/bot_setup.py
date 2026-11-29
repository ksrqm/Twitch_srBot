from twitchio.ext import commands

from bot_files.SongRequest.options import global_options


def _register_commands(bot: commands.Bot, module) -> None:
    for obj in vars(module).values():
        if isinstance(obj, commands.Command):
            bot.add_command(obj)


def create_bot() -> commands.Bot:
    # re-read the option files on every start so changes made in the GUI apply
    global_options.ensure_files()
    global_options.reload()
    from bot_files.SongRequest.options import options_handling
    options_handling.load_options_on_start()

    token, channel = global_options.token(), global_options.channel()

    if not token or not channel:
        raise ValueError("Set TWITCH_TOKEN and TWITCH_CHANNEL in global_options.json")

    from bot_files.events_and_commands import bot_commands, bot_events
    from bot_files.SongRequest.events_commands import srbot_commands, srbot_events
    from bot_files.SongRequest.widget.http_server import ensure_overlay_server_started

    ensure_overlay_server_started()
    bot_events.add_ready_hook(srbot_events.on_ready)

    bot = commands.Bot(
        token=token,
        prefix="!",
        initial_channels=[channel],
    )

    bot.event()(bot_events.event_ready)

    _register_commands(bot, bot_commands)      # generic commands
    _register_commands(bot, srbot_commands)    # song request commands

    return bot
