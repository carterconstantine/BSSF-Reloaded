import asyncio
import json

import aiohttp

class WebsocketClient:
    def __init__(self, session, socket_url, on_message):
        self.session = session
        self.socket_url = socket_url
        self.on_message = on_message
        self.websocket = None
        self.websocket_task = None
        self.stopped = False

    async def connect(self):
        self.stopped = False
        self.websocket_task = asyncio.create_task(
            self.connection_loop()
        )

    async def connection_loop(self):
        while not self.stopped:
            self.websocket = await self.session.ws_connect(
                self.socket_url,
                heartbeat=30
            )

            await self.listen()

            if self.stopped:
                break

    async def listen(self):
        async for response in self.websocket:
            if response.type == aiohttp.WSMsgType.TEXT:
                await self.on_message(response.data)
            elif response.type == aiohttp.WSMsgType.CLOSED:
                print(f"Connection to {self.socket_url} closed")
            elif response.type == aiohttp.WSMsgType.ERROR:
                print(f"Error received from {self.socket_url}")

    async def close(self):
        self.stopped = True

        if self.websocket and not self.websocket.closed:
            await self.websocket.close()

        if self.websocket_task:
            await self.websocket_task