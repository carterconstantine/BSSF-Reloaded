import json

class ScoreParser:
    def __init__(self, scoresaber_api, accsaber_api):
        self.scoresaber_api = scoresaber_api
        self.accsaber_api = accsaber_api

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

        ss_data = await self.scoresaber_api.get(f"scores/{score_id}")

        # Unfinished, will aggregate more ScoreSaber and AccSaber data!
        return {
            "score_id": score_id,
            "pp": ss_data["score"]["pp"],
            "accuracy": ss_data["score"]["accuracy"]
        }