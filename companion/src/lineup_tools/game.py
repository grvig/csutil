"""Types console commands into CS2 on a local offline server.

Start CS2 with "-insecure -netconport 29000". CS2 cannot join a secured server in
that state, and every connection here also checks that the server is a local one.
"""

import socket
import struct
import subprocess
import time
from types import TracebackType
from typing import Self

PORT = 29000
PROTOCOL = 0x00D40000
HEADER = struct.Struct(">4sIHH")
# Convars arrive in one large packet that uses four bytes for its length.
LONG_PACKET = b"CVRB"
TEXT_START = 40
COMMAND_LINE = "(Get-CimInstance Win32_Process -Filter \"Name='cs2.exe'\").CommandLine"


class NotOffline(Exception):
    """CS2 is closed, or could be in an online match."""


def command_packet(command: str) -> bytes:
    body = command.encode() + b"\0"
    return HEADER.pack(b"CMND", PROTOCOL, HEADER.size + len(body), 0) + body


def split_packets(data: bytes) -> tuple[str, bytes]:
    """Returns the printed text and the bytes of a packet that is still arriving."""
    # CS2 resends its whole console on connecting, so cutting the bytes after each
    # packet would copy megabytes thousands of times.
    texts = []
    start = 0
    while len(data) - start >= HEADER.size:
        kind = data[start : start + 4]
        if kind == LONG_PACKET:
            length = int.from_bytes(data[start + 6 : start + 10], "big")
        else:
            length = int.from_bytes(data[start + 8 : start + 10], "big")
        if length < HEADER.size:
            raise ValueError(f"CS2 sent a packet that cannot be read: {kind!r}")
        if len(data) - start < length:
            break
        if kind == b"PRNT":
            text = data[start + TEXT_START : start + length].rstrip(b"\0")
            texts.append(text.decode("utf-8", "replace"))
        start += length
    return "".join(texts), data[start:]


def started_insecure() -> bool:
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", COMMAND_LINE],
        capture_output=True,
        text=True,
        check=False,
    )
    return "-insecure" in result.stdout.split()


class Game:
    def __init__(self) -> None:
        if not started_insecure():
            raise NotOffline("Start CS2 with -insecure -netconport 29000 first")
        self.socket = socket.create_connection(("127.0.0.1", PORT), timeout=5)
        self.waiting = b""
        # CS2 sends everything it knows before it listens to commands.
        self.read(2.5)
        if "[loopback:" not in self.run("status", wait=1):
            raise NotOffline("Load a map on a local server first")

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.socket.close()

    def read(self, seconds: float) -> str:
        """Collects what CS2 prints for a while."""
        self.socket.settimeout(0.05)
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            try:
                data = self.socket.recv(65536)
            except TimeoutError:
                continue
            if not data:
                raise ConnectionError("CS2 was closed")
            self.waiting += data
        text, self.waiting = split_packets(self.waiting)
        return text

    def run(self, *commands: str, wait: float = 0.3) -> str:
        for command in commands:
            self.socket.sendall(command_packet(command))
        return self.read(wait)
