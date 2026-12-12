import asyncio

from bot_files import ytdlp_loader
ytdlp_loader.activate()   # before anything imports yt_dlp

from bot_files import vlc_setup
vlc_setup.setup()         # before anything imports vlc

from bot_files.SongRequest.bot_setup import create_bot

async def main():
    bot = create_bot()
    await bot.start()

asyncio.run(main())