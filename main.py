import asyncio
from bot_files.SongRequest.bot_setup import create_bot

async def main():
    bot = create_bot()
    await bot.start()

asyncio.run(main())