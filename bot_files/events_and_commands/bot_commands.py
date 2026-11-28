from bot_files.SR import cooldowns, link_check, que
from bot_files.SR.bot_setup import channel, users_with_perms
from bot_files.SR.player import player_setup
from bot_files.logger import log_returns

from twitchio.ext import commands

SONG_USER_COOLDOWN = 15      # seconds between !song from the same viewer
SONG_GLOBAL_COOLDOWN = 3     # seconds between !song from anyone
RASCAL_REPLY_COOLDOWN = 60   # reply to a denied viewer at most once a minute


async def reply(ctx, text):
    await ctx.send(text)
    log_returns.log_answer(text)


async def rascal(ctx):
    # don't let a viewer make the bot spam chat by hammering a mod command
    if cooldowns.allow((("rascal", ctx.author.name.lower()), RASCAL_REPLY_COOLDOWN)):
        await reply(ctx, "Nice try rascal")


def is_streamer(ctx):
    return ctx.author.name.lower() == channel


def has_perms(ctx):
    return ctx.author.name.lower() in users_with_perms


############################################################################
################################ FOR STREAMER ##############################
############################################################################
@commands.command()
async def volume(ctx):
    if not is_streamer(ctx):
        log_returns.log_volume(True, None, ctx.author.name)
        await rascal(ctx)
        return

    args = ctx.message.content.split()
    if len(args) < 2:
        return

    try:
        vol_arg = int(args[1])
    except ValueError:
        await reply(ctx, "Usage: !volume <0-100>")
        return

    vol_arg = max(0, min(100, vol_arg))
    player_setup.player.set_volume(vol_arg)
    log_returns.log_volume(False, vol_arg, ctx.author.name)
############################################################################
################################ FOR MODS ##################################
############################################################################
@commands.command()
async def pause(ctx):
    if has_perms(ctx):
        player_setup.player.pause()
        log_returns.log_pause(False, player_setup.player.is_playing(), ctx.author.name)
    else:
        log_returns.log_pause(True, player_setup.player.is_playing(), ctx.author.name)
        await rascal(ctx)


@commands.command()
async def skip(ctx):
    if has_perms(ctx):
        player_setup.player.skip_song()
        log_returns.log_skip(False, ctx.author.name)
    else:
        log_returns.log_skip(True, ctx.author.name)
        await rascal(ctx)
############################################################################
############################# FOR EVERYONE #################################
############################################################################
@commands.command()
async def song(ctx):
    login = ctx.author.name.lower()
    if not cooldowns.allow(
        (("song", login), SONG_USER_COOLDOWN),
        (("song", "*"), SONG_GLOBAL_COOLDOWN),
    ):
        return  # stay silent so chat isn't spammed

    # cheap checks first, before the slow yt-dlp lookup
    if que.is_full():
        await reply(ctx, "Queue is full, try again later")
        return
    if not que.user_can_add(ctx):
        await reply(ctx, "Song limit per user exceeded")
        return

    try:
        request = await link_check.handle_song(ctx)
    except ValueError:
        await reply(ctx, "Invalid link")
        return

    if not request:
        return  # handle_song already answered (filtered or lookup failed)

    # re-check: the queue may have changed while the lookup was running
    if not que.add_to_queue(request, ctx):
        await reply(ctx, "Song limit per user exceeded")
        return

    log_returns.log_song(request["title"], request["user"], request["link"])
    await reply(
        ctx,
        f"Added to queue: {request['title']} | "
        f"requested by {request['user']} | {request['link']}",
    )


@commands.command()
async def queue(ctx):
    log_returns.log_queue(ctx.author.name)
    songs = que.get_queue()

    if not songs:
        await reply(ctx, "Queue is empty")
        return

    text = " | ".join(s["title"] for s in songs[:3])
    if len(songs) > 3:
        text += f" | and {len(songs) - 3} more"
    await reply(ctx, f"Queue: {text}")


@commands.command()
async def current(ctx):
    log_returns.log_current(ctx.author.name)
    song = player_setup.player.current_song
    if song is None:
        await reply(ctx, "Nothing is playing right now.")
    else:
        await reply(ctx, f"Currently playing: {song.title}")