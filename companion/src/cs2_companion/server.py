"""Receives GSI posts from CS2 and sends the match state to phones."""

import json
import logging
import secrets
import time
from collections.abc import Callable
from dataclasses import asdict
from typing import Any

from aiohttp import WSMsgType, web

from cs2_companion.gsi_config import GSI_PORT, HEARTBEAT_SECONDS
from cs2_companion.state import MatchState, next_state

PHONE_PORT = 47801
# CS2 posts at least once per heartbeat, so a longer silence means it was closed.
SILENCE_LIMIT_SECONDS = HEARTBEAT_SECONDS * 3.5


class CompanionServer:
    def __init__(
        self,
        token: str,
        on_change: Callable[[], None] = lambda: None,
        on_payload: Callable[[dict[str, Any]], None] = lambda payload: None,
    ) -> None:
        self.token = token
        self.on_change = on_change
        self.on_payload = on_payload
        self.state = MatchState()
        self.phones: set[web.WebSocketResponse] = set()
        self.last_post: float | None = None
        # CS2 reads its config only when it starts, so it can still use an old token.
        self.old_token = False
        self.runners: list[web.AppRunner] = []

    async def start(
        self, gsi_port: int = GSI_PORT, phone_port: int = PHONE_PORT
    ) -> None:
        gsi = web.Application()
        gsi.router.add_post("/", self.receive_gsi)
        await self.listen(gsi, "127.0.0.1", gsi_port)
        phone = web.Application()
        phone.router.add_get("/", self.serve_phone)
        await self.listen(phone, "0.0.0.0", phone_port)

    async def listen(self, app: web.Application, host: str, port: int) -> None:
        runner = web.AppRunner(app, access_log=None)
        await runner.setup()
        self.runners.append(runner)
        await web.TCPSite(runner, host, port).start()

    async def stop(self) -> None:
        for phone in list(self.phones):
            await phone.close()
        for runner in self.runners:
            await runner.cleanup()

    async def receive_gsi(self, request: web.Request) -> web.Response:
        try:
            payload = await request.json()
            token = str(payload["auth"]["token"])
        except (ValueError, KeyError, TypeError):
            return web.Response(status=400)
        if not secrets.compare_digest(token.encode(), self.token.encode()):
            if not self.old_token:
                logging.warning("CS2 uses an old token")
                self.old_token = True
                self.on_change()
            return web.Response(status=401)
        started = self.last_post is None or self.old_token
        self.old_token = False
        self.last_post = time.monotonic()
        self.on_payload(payload)
        await self.set_state(next_state(self.state, payload))
        if started:
            # The state stays the same in the main menu, but the tray text does not.
            logging.info("CS2 started sending")
            self.on_change()
        return web.Response()

    async def check_silence(self) -> None:
        """Clears the match once CS2 has stopped posting."""
        if self.last_post is None:
            return
        if time.monotonic() - self.last_post > SILENCE_LIMIT_SECONDS:
            logging.info("CS2 stopped sending")
            self.last_post = None
            await self.set_state(MatchState())
            self.on_change()

    async def set_state(self, state: MatchState) -> None:
        if state == self.state:
            return
        self.state = state
        for phone in list(self.phones):
            await self.send(phone)
        self.on_change()

    async def send(self, phone: web.WebSocketResponse) -> None:
        try:
            await phone.send_str(json.dumps(asdict(self.state)))
        except ConnectionError:
            self.phones.discard(phone)

    async def serve_phone(self, request: web.Request) -> web.StreamResponse:
        # Browsers always send Origin. Refusing it keeps websites from connecting.
        if "Origin" in request.headers:
            return web.Response(status=403)
        phone = web.WebSocketResponse(heartbeat=15, max_msg_size=1024)
        await phone.prepare(request)
        self.phones.add(phone)
        logging.info("Phone connected")
        self.on_change()
        try:
            await self.send(phone)
            # Reading keeps the connection alive. Anything a phone sends is ignored.
            async for message in phone:
                if message.type == WSMsgType.ERROR:
                    break
        finally:
            self.phones.discard(phone)
            logging.info("Phone disconnected")
            self.on_change()
        return phone
