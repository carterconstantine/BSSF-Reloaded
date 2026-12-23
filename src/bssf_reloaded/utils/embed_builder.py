import discord
class EmbedBuilder:
    def __init__(self):
        pass

    @staticmethod
    async def build_embed(data):
        embed = discord.Embed(
            title=f"{data['player_name']} "
                  f"scored on {data['song_name']} [{data['difficulty_name']}]!",
            description=f"# <:scoresaber:1585140106098905159> **#{data['rank']}** "
                        f"/ **{round(data['acc'] * 100, 2)}%** "
                        f"/ **{round(data['ss_pp'], 2)}pp**",
            color=data["color"],
            url=f"https://beatsaver.com/maps/{data['beatsaver_id']}",
        )

        embed.set_thumbnail(
            url=data['cover_image']
        )

        embed.set_author(
            name=data["player_name"],
            icon_url=data["player_pfp"],
            url=f"https://scoresaber.com/u/{data['player_id']}",
        )

        embed.add_field(
            name=f"Stars ⭐ {data["ss_stars"]}",
            value="\u200b",
            inline=True
        )
        embed.add_field(
            name=f"Combo 📈 {data["max_combo"]}",
            value="\u200b",
            inline=True
        )
        embed.add_field(
            name=f"Mistakes ❌ {data["mistakes"]}",
            value="\u200b",
            inline=True
        )

        if data["modifiers"]:
            embed.add_field(
                name=", ".join(data["modifiers"]),
                value="\u200b",
                inline=True
            )

        return embed

    @staticmethod
    async def build_view(data):
        view = discord.ui.View()

        view.add_item(
            discord.ui.Button(
                label=f"View Map on ScoreSaber",
                url=f"https://scoresaber.com/map/{data["map_id"]}"
                    f"/difficulty/{data["difficulty_id"]}"
            )
        )

        view.add_item(
            discord.ui.Button(
                label=f"Watch Replay",
                url=f"https://watch.scoresaber.com/?scoreId={data['score_id']}"
                    f"&autoPlay=true"
            )
        )

        return view