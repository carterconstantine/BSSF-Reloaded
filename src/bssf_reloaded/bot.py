import aiohttp
import discord
from discord.ext import commands
from src.bssf_reloaded.services.api import APIClient
from src.bssf_reloaded.services.websocket import WebsocketClient

class ScoreFeed(commands.Bot):
    def __init__(self):
        super().__init__(
            intents = discord.Intents.default()
        )

        self.session = None
        self.scoresaber_api = None
        self.accsaber_api = None
        self.websocket = None
        self.websocket_initialized = False
        self.websocket_url = "wss://scoresaber.com/ws/scorefeed/"

    async def init(self):
        print("Initializing Score Feed bot")
        self.session = aiohttp.ClientSession()
        self.scoresaber_api = APIClient(
            self.session,
            "https://scoresaber.com/api/v2/"
        )
        self.accsaber_api = APIClient(
            self.session,
            "https://api.accsaber.com/"
        )
        self.websocket = WebsocketClient(
            self.session,
            self.websocket_url,
            self.print_websocket_response
        )

    async def on_ready(self):
        # This boilerplate is here so PyCharm doesn't try to fight me.
        # IDK why just checking self.user directly or using an assertion
        # doesn't work
        user = self.user
        if user is None:
            return

        print(f"Logged in as {user.name}")

        if not self.websocket_initialized:
            await self.websocket.connect()
            self.websocket_initialized = True

    # Temp function for showing websocket outputs
    async def print_websocket_response(self, response):
        print(response)

    async def close(self):
        if self.websocket:
            print("Shutting down websocket")
            await self.websocket.close()

        if self.session:
            print("Shutting down aiohttp session")
            await self.session.close()

        await super().close()