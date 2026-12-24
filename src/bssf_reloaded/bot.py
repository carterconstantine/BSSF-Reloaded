import aiohttp
import discord
from discord.ext import commands
from src.bssf_reloaded.services.api import APIClient
from src.bssf_reloaded.services.websocket import WebsocketClient
from src.bssf_reloaded.utils.score_parser import ScoreParser
from src.bssf_reloaded.utils.embed_builder import EmbedBuilder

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
        self.score_parser = None

    async def init(self):
        print("Initializing Score Feed bot")
        self.session = aiohttp.ClientSession()
        self.scoresaber_api = APIClient(
            self.session,
            "https://scoresaber.com/api/v2/"
        )
        self.accsaber_api = APIClient(
            self.session,
            "https://api.accsaber.com/v1/"
        )
        self.score_parser = ScoreParser(
            self.scoresaber_api,
            self.accsaber_api
        )
        self.websocket = WebsocketClient(
            self.session,
            "wss://scoresaber.com/ws/scorefeed/",
            self.on_score
        )

    async def on_score(self, message):
        score_data = await self.score_parser.parse_response(message)
        if score_data:
            embed = await EmbedBuilder.build_embed(score_data)
            view = await EmbedBuilder.build_view(score_data)
            channel = self.get_channel(1520772239749025822)
            await channel.send(embed=embed, view=view)
            if score_data["ss_pp"] >= 500 or score_data["rank"] <= 10:
                channel = self.get_channel(1585390788445999104)
                await channel.send(embed=embed, view=view)

    async def on_interaction(self, interaction):
        custom_id = interaction.data.get("custom_id", "")

        if custom_id.startswith("more_stats:"):
            await interaction.response.defer()

            embed = interaction.message.embeds[0]
            view = interaction.message.components

            new_data = custom_id.split(":")

            try:
                mods = embed.fields[3].name
                embed.remove_field(3)
            except IndexError:
                mods = None

            embed.add_field(
                name=f"⚔️ L|R: {new_data[1]}",
                value="\u200b",
                inline=True
            )
            embed.add_field(
                name=f"🌟 FC Acc: {new_data[2]}",
                value="\u200b",
                inline=True
            )
            embed.add_field(
                name=f"✨ FC PP: {new_data[3]}",
                value="\u200b",
                inline=True
            )

            if mods:
                embed.add_field(
                    name=mods,
                    value="\u200b",
                    inline=True
                )

            new_view = discord.ui.View()

            for row in view:
                for component in row.children:
                    if component.custom_id != custom_id:
                        new_view.add_item(discord.ui.Button.from_component(component))

            await interaction.edit_original_response(embed=embed, view=new_view)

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

    async def close(self):
        if self.websocket:
            print("Shutting down websocket")
            await self.websocket.close()

        if self.session:
            print("Shutting down aiohttp session")
            await self.session.close()

        await super().close()