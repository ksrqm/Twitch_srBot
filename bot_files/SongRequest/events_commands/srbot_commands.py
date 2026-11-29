from bot_files.SongRequest import cooldowns, link_check, que
from bot_files.SongRequest.options.options_handling import sr_options
from bot_files.SongRequest.player import player_setup
from bot_files.logger import log_returns
from bot_files.events_and_commands.bot_commands import reply, rascal, is_streamer, has_perms
from twitchio.ext import commands


async def deny(ctx):
    await rascal(ctx, sr_options.get_int("RASCAL_REPLY_COOLDOWN", 0))

############################################################################
################################ FOR STREAMER ##############################
############################################################################
@commands.command()
async def volume(ctx):
    if not is_streamer(ctx):
        log_returns.log_volume(True, None, ctx.author.name)
        await deny(ctx)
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
    player_setup.player.set_volume(vol_arg)   # also saved to the options file
    log_returns.log_volume(False, vol_arg, ctx.author.name)
############################################################################
################################ FOR MODS ##################################
############################################################################
@commands.command()
async def pause(ctx):
    if has_perms(ctx):
        will_be_paused = not player_setup.player.is_paused()   # read BEFORE toggling (vlc is async)
        player_setup.player.pause()
        log_returns.log_pause(False, will_be_paused, ctx.author.name)
    else:
        log_returns.log_pause(True, False, ctx.author.name)
        await deny(ctx)


@commands.command()
async def skip(ctx):
    if has_perms(ctx):
        current = player_setup.player.current_song
        player_setup.player.skip_song()
        log_returns.log_skip(False, ctx.author.name, current.title if current else None)
    else:
        log_returns.log_skip(True, ctx.author.name)
        await deny(ctx)
############################################################################
############################# FOR EVERYONE #################################
############################################################################
@commands.command()
async def song(ctx):
    login = ctx.author.name.lower()
    if not cooldowns.allow(
        (("song", login), sr_options.get_int("SONG_USER_COOLDOWN", 0)),
        (("song", "*"), sr_options.get_int("SONG_GLOBAL_COOLDOWN", 0)),
    ):
        log_returns.log_cooldown(ctx.author.name, "song")
        return  # stay silent so chat isn't spammed

    if que.is_full():
        log_returns.log_rejected(ctx.author.name, "queue full")
        await reply(ctx, "Queue is full, try again later")
        return
    if not que.user_can_add(ctx):
        log_returns.log_rejected(ctx.author.name, "per-user limit")
        await reply(ctx, "Song limit per user exceeded")
        return

    try:
        request = await link_check.handle_song(ctx)
    except ValueError as e:
        log_returns.log_rejected(ctx.author.name, "invalid link", str(e))
        await reply(ctx, "Invalid link")
        return

    if not request:
        return  # handle_song already answered (filtered or lookup failed)

    # re-check: the queue may have changed while the lookup was running
    if not que.add_to_queue(request, ctx):
        log_returns.log_rejected(ctx.author.name, "queue changed during lookup", request["title"])
        await reply(ctx, "Song limit per user exceeded")
        return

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