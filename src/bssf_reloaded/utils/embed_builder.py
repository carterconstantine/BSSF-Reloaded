import discord
import time
from src.bssf_reloaded.utils.leaderboard.accsaber import AccSaber

class EmbedBuilder:
    def __init__(self):
        pass

    @staticmethod
    async def build_embed(data, leaderboard):
        if leaderboard == "ss":
            main_line = (
                f"# <:scoresaber:1585140106098905159> **#{data['rank']}** "
                f"/ **{round(data['acc'] * 100, 2)}%** "
                f"/ **{round(data['ss_pp'], 2)}pp**"
            )
            author_url = f"https://scoresaber.com/u/{data['player_id']}"
            field_1 = f"⭐ Stars: {data["ss_stars"]}"
            field_2 = f"❌ Mistakes: {data["mistakes"]}"
        elif leaderboard == "acc":
            main_line = (
                f"# <:accsaber:1585750521313235124> **#{data['rank']}** "
                f"/ **{round(data['acc'] * 100, 2)}%** "
                f"/ **{round(data['acc_pp'], 2)}ap**"
            )
            author_url = f"https://accsaber.com/players/{data['player_id']}"
            field_1 = f"🧩 Complexity: {data["acc_stars"]}"
            field_2 = f"📈 115 Streak: {data["115_streak"]}"
        else:
            return None

        field_3 = (
            f"⚔️ Hit: {round(data["left_acc"], 2)}|{round(data['right_acc'], 2)}"
        )

        embed = discord.Embed(
            title=f"{data['player_name']} "
                  f"scored on {data['song_name']} [{data['difficulty_name']}]!",
            description=main_line,
            color=data["color"],
            url=f"https://beatsaver.com/maps/{data['beatsaver_id']}"
        )

        embed.set_thumbnail(
            url=data['cover_image']
        )

        embed.set_author(
            name=data["player_name"],
            icon_url=data["player_pfp"],
            url=author_url,
        )

        embed.add_field(
            name=field_1,
            value="\u200b",
            inline=True
        )
        embed.add_field(
            name=field_2,
            value="\u200b",
            inline=True
        )
        embed.add_field(
            name=field_3,
            value="\u200b",
            inline=True
        )

        if data["modifiers"]:
            embed.add_field(
                name=", ".join(data["modifiers"]),
                value="\u200b",
                inline=True
            )

        view = discord.ui.View()

        if leaderboard == "ss":
            view.add_item(
                discord.ui.Button(
                    label=f"View on ScoreSaber",
                    url=f"https://scoresaber.com/map/{data["map_id"]}"
                        f"/difficulty/{data["difficulty_id"]}"
                )
            )

            custom_id = (
                f"more_stats:"
                f"ss:"
                f"{round(data["time_paused"], 0)}:"
                f"{round(data["fc_acc"] * 100, 2)}:"
                f"{round(data["fc_pp"], 2)}"
            )

        elif leaderboard == "acc":
            view.add_item(
                discord.ui.Button(
                    label=f"View on AccSaber",
                    url=f"https://accsaber.com/maps/{data["beatsaver_id"]}"
                        f"?difficulty={data["acc_difficulty"]}"
                )
            )

            custom_id = (
                f"more_stats:"
                f"acc:"
                f"{round(data["time_paused"], 0)}:"
                f"{round(data["td_left"], 2)}:"
                f"{round(data["td_right"], 2)}:"
                f"{AccSaber.convert_category(data["acc_category"])}"
            )

        view.add_item(
            discord.ui.Button(
                label=f"Watch Replay",
                url=f"https://watch.scoresaber.com/?scoreId={data['score_id']}"
                    f"&autoPlay=true"
            )
        )

        view.add_item(
            discord.ui.Button(
                label=f"More Stats",
                custom_id=custom_id
            )
        )

        return embed, view

    @staticmethod
    async def add_more_stats(
        embed,
        view,
        more_stats
    ):
        try:
            mods = embed.fields[3].name
            embed.remove_field(3)
        except IndexError:
            mods = None

        embed.add_field(
            name=f"⏸️ Paused: "
                 f"{time.strftime(
                     "%M:%S", 
                     time.gmtime(
                         int(
                             float(
                                 more_stats[2]
                             )
                         )
                     )
                 )}",
            value="\u200b",
            inline=True
        )

        if more_stats[1] == "ss":
            embed.add_field(
                name=f"🌟 FC Acc: {more_stats[3]}%",
                value="\u200b",
                inline=True
            )
            embed.add_field(
                name=f"✨ FC PP: {more_stats[4]}",
                value="\u200b",
                inline=True
            )

        elif more_stats[1] == "acc":
            embed.add_field(
                name=f"⌚ TD: {more_stats[3]}|{more_stats[4]}",
                value="\u200b",
                inline=True
            )
            embed.add_field(
                name=f"🗃️ Category: {more_stats[5]}",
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

        for component in view.children:
            if (
                component.custom_id is None or not
                component.custom_id.startswith("more_stats:")
            ):
                new_view.add_item(discord.ui.Button.from_component(component))

        return embed, new_view