import json
import discord

from aiohttp import ClientResponseError

from src.bssf_reloaded.utils.leaderboard.scoresaber import ScoreSaber
from src.bssf_reloaded.utils.leaderboard.accsaber import AccSaber


class ScoreParser:
    def __init__(self, scoresaber_api, accsaber_api):
        self.ss_api = scoresaber_api
        self.acc_api = accsaber_api
        self.ss_utils = ScoreSaber(self.ss_api)
        self.acc_utils = AccSaber()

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
        ss_data = await self.ss_api.get(f"scores/{score_id}?realmId=2")

        map_hash = ss_data["leaderboard"]["map"]["hash"]
        map_diff_num = ss_data["leaderboard"]["difficulty"]["difficulty"]
        acc_difficulty = AccSaber.convert_difficulty(map_diff_num)
        acc = ss_data["score"]["accuracy"]
        try:
            acc_data = await self.acc_api.get(
                f"maps/hash/{map_hash}"
                f"?difficulty={acc_difficulty}"
            )
            try:
                acc_stars = acc_data["difficulties"][0].get("complexity", 0)
                category_id = acc_data["difficulties"][0].get("categoryId")
            except IndexError:
                acc_stars = 0
                category_id = ""
            acc_pp = self.acc_utils.calculate(acc_stars, acc)
        except ClientResponseError:
            acc_stars = 0
            acc_pp = 0
            category_id = ""


        leaderboards = []
        if ss_data["score"]["pp"]:
            leaderboards.append("ss")
        if acc_stars:
            leaderboards.append("acc")

        if not leaderboards:
            return None

        raw_difficulty = ss_data["leaderboard"]["difficulty"]["rawDifficulty"]
        split_raw_difficulty = raw_difficulty.split("_")
        difficulty_name = split_raw_difficulty[1]

        fc_acc = ss_data["scoreStats"]["fcAcc"]
        leaderboard_id = ss_data["leaderboard"]["id"]
        ss_stars = ss_data["leaderboard"].get("realm", {}).get("stars", 0)

        if "ss" in leaderboards:
            fc_pp = await self.ss_utils.calculate(
                leaderboard_id,
                ss_stars,
                fc_acc
            )
        else:
            fc_pp = 0


        rank = ss_data["score"]["rank"]
        if rank == 1:
            color = discord.Color.red()
        elif rank <= 10:
            color = discord.Color.purple()
        elif rank <= 25:
            color = discord.Color(0x17A2B8)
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
            "acc": acc,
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
            "fc_pp": fc_pp,
            "115_streak": ss_data["scoreStats"]["max115Streak"],
            "acc_stars": acc_stars,
            "acc_pp": acc_pp,
            "leaderboards": leaderboards,
            "acc_category": category_id,
            "time_paused": ss_data["scoreStats"].get("pauseTotalDurationSeconds", 0),
            "td_left": ss_data["scoreStats"]["leftTimeDependence"],
            "td_right": ss_data["scoreStats"]["rightTimeDependence"],
            "acc_difficulty": acc_difficulty
        }