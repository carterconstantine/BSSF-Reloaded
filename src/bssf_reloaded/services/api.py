class APIClient:
    def __init__(self, session, base_url):
        self.session = session
        self.base_url = base_url

    async def get(self, endpoint, **kwargs):
        url = f"{self.base_url}{endpoint}"

        async with self.session.get(url, **kwargs) as response:
            response.raise_for_status()
            return await response.json()