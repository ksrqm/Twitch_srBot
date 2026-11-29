from bot_files.SongRequest.options import global_options
from bot_files.SongRequest import cooldowns
from bot_files.logger import log_returns


async def reply(ctx, text):
    await ctx.send(text)
    log_returns.log_answer(text)


async def rascal(ctx, cooldown: int = 60):
    # don't let a viewer make the bot spam chat by hammering a mod command
    if cooldowns.allow((("rascal", ctx.author.name.lower()), cooldown)):
        await reply(ctx, "Nice try rascal")


def is_streamer(ctx):
    return ctx.author.name.lower() == global_options.channel()


def has_perms(ctx):
    return ctx.author.name.lower() in global_options.users_with_perms()

# Commands that work for every feature go below this line.
# Song request commands live in bot_files/SongRequest/events_commands/srbot_commands.py
