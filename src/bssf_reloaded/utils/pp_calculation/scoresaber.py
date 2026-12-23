from src.bssf_reloaded.utils.pp_calculation.curve_interpolator import CurveInterpolator

class ScoreSaberPP:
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
        return stars * 42.11 * await CurveInterpolator.interpolate(accuracy, curve)
