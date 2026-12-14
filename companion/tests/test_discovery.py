import ipaddress

import pytest
from zeroconf.asyncio import AsyncZeroconf

from cs2_companion import discovery
from cs2_companion.discovery import SERVICE_TYPE, Announcer, local_addresses


def test_only_lists_private_addresses() -> None:
    for address in local_addresses():
        ip = ipaddress.ip_address(address)
        assert ip.is_private
        assert not ip.is_loopback


async def test_announces_and_notices_new_addresses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Loopback keeps the test off the real network.
    monkeypatch.setattr(discovery, "local_addresses", lambda: ["127.0.0.1"])
    monkeypatch.setattr("socket.gethostname", lambda: "test-laptop")
    announcer = Announcer(47801)
    assert await announcer.refresh()
    assert not await announcer.refresh()

    searcher = AsyncZeroconf(interfaces=["127.0.0.1"])
    name = f"test-laptop.{SERVICE_TYPE}"
    info = await searcher.async_get_service_info(SERVICE_TYPE, name, 3000)
    await searcher.async_close()
    assert info is not None
    assert info.port == 47801
    assert info.parsed_addresses() == ["127.0.0.1"]

    monkeypatch.setattr(discovery, "local_addresses", list)
    assert await announcer.refresh()
    assert announcer.zeroconf is None
