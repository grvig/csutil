from collections.abc import AsyncIterator
from typing import Any

import pytest
from aiohttp import ClientSession, ClientWebSocketResponse, WSServerHandshakeError

from cs2_companion import server as server_module
from cs2_companion.server import CompanionServer
from cs2_companion.tray import match_text
from tests.payloads import payload

TOKEN = "test-token"


@pytest.fixture
async def server() -> AsyncIterator[CompanionServer]:
    server = CompanionServer(TOKEN)
    await server.start(gsi_port=0, phone_port=0)
    yield server
    await server.stop()


@pytest.fixture
async def client() -> AsyncIterator[ClientSession]:
    async with ClientSession() as session:
        yield session


def port(server: CompanionServer, index: int) -> int:
    address: tuple[str, int] = server.runners[index].addresses[0]
    return address[1]


async def post(client: ClientSession, server: CompanionServer, body: Any) -> int:
    url = f"http://127.0.0.1:{port(server, 0)}/"
    async with client.post(url, json=body) as response:
        return response.status


async def connect(
    client: ClientSession, server: CompanionServer, **kwargs: Any
) -> ClientWebSocketResponse:
    url = f"ws://127.0.0.1:{port(server, 1)}/"
    phone: ClientWebSocketResponse = await client.ws_connect(url, **kwargs)
    return phone


def signed(body: dict[str, Any], token: str = TOKEN) -> dict[str, Any]:
    return body | {"auth": {"token": token}}


async def test_gsi_only_listens_on_this_laptop(server: CompanionServer) -> None:
    assert server.runners[0].addresses[0][0] == "127.0.0.1"


async def test_rejects_bad_tokens_and_bodies(
    server: CompanionServer, client: ClientSession
) -> None:
    assert await post(client, server, signed(payload(), "wrong")) == 401
    assert await post(client, server, payload()) == 400
    assert await post(client, server, ["not", "a", "payload"]) == 400
    assert server.state.map is None


async def test_tray_hears_about_cs2_in_the_main_menu(
    server: CompanionServer, client: ClientSession, monkeypatch: pytest.MonkeyPatch
) -> None:
    texts: list[str] = []
    server.on_change = lambda: texts.append(match_text(server))
    menu = payload(map_name=None, round_phase=None)
    await post(client, server, signed(menu, "from before"))
    await post(client, server, signed(menu, "from before"))
    await post(client, server, signed(menu))
    await post(client, server, signed(menu))
    monkeypatch.setattr("cs2_companion.server.SILENCE_LIMIT_SECONDS", -1)
    await server.check_silence()
    assert texts == [
        "Restart CS2 once to connect",
        "CS2 is open, no match",
        "Waiting for CS2",
    ]


async def test_phone_gets_state_on_connect_and_on_change(
    server: CompanionServer, client: ClientSession
) -> None:
    async with await connect(client, server) as phone:
        assert (await phone.receive_json())["map"] is None
        freeze = signed(payload(round_phase="freezetime"))
        assert await post(client, server, freeze) == 200
        assert await post(client, server, freeze) == 200
        assert await post(client, server, signed(payload())) == 200
        assert await phone.receive_json() == {
            "map": "de_mirage",
            "mode": "competitive",
            "side": "T",
            "phase": "freezetime",
            "bomb": None,
            "grenades": {},
        }
        # The repeated post was not sent again.
        assert (await phone.receive_json())["phase"] == "live"
    async with await connect(client, server) as phone:
        assert (await phone.receive_json())["phase"] == "live"


async def test_ignores_phone_messages_and_refuses_websites(
    server: CompanionServer, client: ClientSession
) -> None:
    async with await connect(client, server) as phone:
        await phone.receive_json()
        await phone.send_str('{"map": "de_nuke"}')
        await post(client, server, signed(payload()))
        assert (await phone.receive_json())["map"] == "de_mirage"
    with pytest.raises(WSServerHandshakeError):
        await connect(client, server, origin="http://example.com")


async def test_silence_clears_the_match(
    server: CompanionServer, client: ClientSession, monkeypatch: pytest.MonkeyPatch
) -> None:
    await post(client, server, signed(payload()))
    await server.check_silence()
    assert server.state.map == "de_mirage"
    monkeypatch.setattr(server_module, "SILENCE_LIMIT_SECONDS", -1)
    await server.check_silence()
    assert server.state.map is None
