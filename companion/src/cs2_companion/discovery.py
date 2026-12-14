"""Announces the laptop on the local network so the phone can find it."""

import ipaddress
import socket

import ifaddr
from zeroconf.asyncio import AsyncServiceInfo, AsyncZeroconf

SERVICE_TYPE = "_cs2companion._tcp.local."


def local_addresses() -> list[str]:
    """Returns this laptop's private IPv4 addresses, the one in use first."""
    found = []
    for adapter in ifaddr.get_adapters():
        for ip in adapter.ips:
            if not ip.is_IPv4:
                continue
            address = ipaddress.IPv4Address(ip.ip)
            if address.is_loopback or address.is_link_local or not address.is_private:
                continue
            found.append(str(address))
    main = address_in_use()
    return sorted(found, key=lambda address: address != main)


def address_in_use() -> str | None:
    """Asks Windows which address it would send from. Nothing is sent."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("192.0.2.1", 9))
        except OSError:
            return None
        address: str = probe.getsockname()[0]
        return address


class Announcer:
    def __init__(self, port: int) -> None:
        self.port = port
        self.addresses: list[str] = []
        self.zeroconf: AsyncZeroconf | None = None

    async def refresh(self) -> bool:
        """Announces again if the laptop's addresses changed. Returns True if so."""
        addresses = local_addresses()
        if addresses == self.addresses:
            return False
        await self.stop()
        self.addresses = addresses
        if addresses:
            self.zeroconf = AsyncZeroconf(interfaces=addresses)
            info = service_info(socket.gethostname(), addresses, self.port)
            await self.zeroconf.async_register_service(info, allow_name_change=True)
        return True

    async def stop(self) -> None:
        if self.zeroconf is not None:
            await self.zeroconf.async_unregister_all_services()
            await self.zeroconf.async_close()
            self.zeroconf = None


def service_info(host: str, addresses: list[str], port: int) -> AsyncServiceInfo:
    return AsyncServiceInfo(
        SERVICE_TYPE,
        f"{host}.{SERVICE_TYPE}",
        port=port,
        parsed_addresses=addresses,
        server=f"{host}.local.",
    )
