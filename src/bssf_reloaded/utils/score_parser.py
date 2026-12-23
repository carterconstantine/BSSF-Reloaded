import json
import discord

from src.bssf_reloaded.utils.pp_calculation.scoresaber import ScoreSaberPP


class ScoreParser:
    def __init__(self, scoresaber_api, accsaber_api):
        self.scoresaber_api = scoresaber_api
        self.accsaber_api = accsaber_api
        self.scoresaber_pp_calculator = ScoreSaberPP(self.scoresaber_api)

    @staticmethod
    async def get_json(response):
        try:
            response_json = json.loads(response)
            return response_json
        except json.decoder.JSONDecodeError:
            return None

    async def parse_response(self, response):
        response_json = await self.get_json(response)
        if not response_json:
            return None

        try:
            score_id = response_json["commandData"]["score"]["id"]
        except (KeyError, TypeError):
            return None

        return await self.data_from_score_id(score_id)

    async def data_from_score_id(self, score_id):
        ss_data = await self.scoresaber_api.get(
            f"scores/{score_id}",
            params={
                "realmId": 2
            }
        )
        if ss_data["score"]["pp"] == 0:
            return None

        # Unfinished, will aggregate more ScoreSaber and AccSaber data!
        raw_difficulty = ss_data["leaderboard"]["difficulty"]["rawDifficulty"]
        split_raw_difficulty = raw_difficulty.split("_")
        difficulty_name = split_raw_difficulty[1]

        fc_acc = ss_data["scoreStats"]["fcAcc"]
        ss_stars = ss_data["leaderboard"].get("realm", {}).get("stars", 0)
        leaderboard_id = ss_data["leaderboard"]["id"]
        fc_pp = await self.scoresaber_pp_calculator.calculate(leaderboard_id, ss_stars, fc_acc)


        rank = ss_data["score"]["rank"]
        if rank == 1:
            color = discord.Color.red()
        elif rank <= 10:
            color = discord.Color.purple()
        elif rank <= 25:
            color = discord.Color(0x00FFFF)
        elif rank <= 50:
            color = discord.Color.green()
        elif rank <= 100:
            color = discord.Color.yellow()
        else:
            color = None

        return {
            "player_name": ss_data["score"]["player"]["name"],
            "player_pfp": ss_data["score"]["player"]["avatar"],
            "player_id": ss_data["score"]["player"]["id"],
            "song_name": ss_data["leaderboard"]["map"]["songName"],
            "difficulty_name": difficulty_name,
            "rank": ss_data["score"]["rank"],
            "acc": ss_data["score"]["accuracy"],
            "ss_pp": ss_data["score"]["pp"],
            "ss_stars": ss_stars,
            "score_id": score_id,
            "color": color,
            "beatsaver_id": ss_data["leaderboard"]["map"]["bsid"],
            "max_combo": ss_data["score"]["maxCombo"],
            "misses": ss_data["score"]["missedNotes"],
            "bad_cuts": ss_data["score"]["badCuts"],
            "mistakes": ss_data["score"]["missedNotes"] + ss_data["score"]["badCuts"],
            "map_id": ss_data["leaderboard"]["map"]["id"],
            "difficulty_id": ss_data["leaderboard"]["difficulty"]["id"],
            "leaderboard_id": leaderboard_id,
            "cover_image": ss_data["leaderboard"]["map"]["coverUrl"],
            "modifiers": ss_data["score"]["mods"],
            "right_acc": ss_data["scoreStats"]["accRight"],
            "left_acc": ss_data["scoreStats"]["accLeft"],
            "fc_acc": fc_acc,
            "fc_pp": fc_pp
        }