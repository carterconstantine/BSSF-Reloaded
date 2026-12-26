import os
import asyncio
from dotenv import load_dotenv
from src.bssf_reloaded.bot import ScoreFeed

async def main():
    load_dotenv()
    token = os.getenv("BOT_TOKEN")

    if token is None:
        raise RuntimeError("BOT_TOKEN not set in .env")

    bot = ScoreFeed()

    try:
        await bot.init()
        await bot.start(token)
    finally:
        await bot.close()

try:
    asyncio.run(main())
except KeyboardInterrupt:
    print("Score Feed shut down!")