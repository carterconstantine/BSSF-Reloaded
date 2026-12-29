from src.bssf_reloaded.utils.leaderboard.curve_interpolator import CurveInterpolator

class ScoreSaber:
    star_multiplier = 42.117208413

    def __init__(self, api):
        self.api = api

    async def calculate(self, leaderboard_id, stars, accuracy):
        curve = await self.api.get(
            f"realms/2/pp-curve",
            params={
                "leaderboardId":str(leaderboard_id)
            }
        )
        curve = curve["curve"]
        curve.reverse()
        return stars * ScoreSaber.star_multiplier * CurveInterpolator.interpolate(accuracy, curve)
