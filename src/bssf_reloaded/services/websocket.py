import asyncio

import aiohttp

class WebsocketClient:
    def __init__(self, session, socket_url, on_message):
        self.session = session
        self.socket_url = socket_url
        self.on_message = on_message
        self.websocket = None
        self.websocket_task = None
        self.stopped = False
        self.reconnect_delay = 1
        self.max_reconnect_delay = 30

    async def connect(self):
        self.stopped = False
        self.websocket_task = asyncio.create_task(
            self.connection_loop()
        )

    async def connection_loop(self):
        while not self.stopped:
            try:
                async with self.session.ws_connect(
                        self.socket_url,
                        heartbeat=30
                ) as websocket:
                    self.websocket = websocket
                    self.reconnect_delay = 1

                    await self.listen()


            except Exception as e:
                print(e)

            finally:
                self.websocket = None

            if not self.stopped:
                await asyncio.sleep(self.reconnect_delay)
                self.reconnect_delay = min(
                    self.reconnect_delay * 2,
                    self.max_reconnect_delay
                )

    async def listen(self):
        async for response in self.websocket:
            if response.type == aiohttp.WSMsgType.TEXT:
                try:
                    await self.on_message(response.data)
                except Exception as e:
                    print(e)
            elif response.type == aiohttp.WSMsgType.CLOSED:
                print(f"Connection to {self.socket_url} closed")
                break
            elif response.type == aiohttp.WSMsgType.ERROR:
                print(f"Error received from {self.socket_url}")
                break

    async def close(self):
        self.stopped = True

        task = self.websocket_task

        if task and not task.done():
            task.cancel()

            try:
                await task
            except asyncio.CancelledError:
                pass

        self.websocket_task = None
        self.websocket = None

        print("Websocket client shut down")