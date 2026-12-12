import nextcord
from nextcord.ext import commands
import os
from dotenv import load_dotenv

load_dotenv()
token = str(os.getenv("BOT_TOKEN"))

intents = nextcord.Intents.default()
bot = commands.Bot(intents=intents)

@bot.event
async def on_ready():
    print("Bot is ready.")

bot.run(token)