import socket
import threading
from collections.abc import Iterator

import pytest

from lineup_tools import game
from lineup_tools.game import Game, NotOffline, command_packet, split_packets


def printed(text: str) -> bytes:
    body = b"\0" * (game.TEXT_START - game.HEADER.size) + text.encode() + b"\0"
    size = game.HEADER.size + len(body)
    return game.HEADER.pack(b"PRNT", game.PROTOCOL, size, 0) + body


def long_packet(size: int) -> bytes:
    body = b"x" * size
    return b"CVRB" + b"\0\2" + (12 + size).to_bytes(4, "big") + b"\0\0" + body


class FakeGame:
    """Answers "status" the way CS2 does and keeps every command."""

    def __init__(self, status: str) -> None:
        self.status = status
        self.commands: list[str] = []
        self.server = socket.create_server(("127.0.0.1", 0))
        self.port = self.server.getsockname()[1]
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self) -> None:
        connection, _ = self.server.accept()
        with connection:
            while data := connection.recv(4096):
                while data:
                    length = int.from_bytes(data[8:10], "big")
                    command = data[12:length].rstrip(b"\0").decode()
                    self.commands.append(command)
                    if command == "status":
                        connection.sendall(printed(self.status))
                    data = data[length:]


@pytest.fixture
def local_game(monkeypatch: pytest.MonkeyPatch) -> Iterator[FakeGame]:
    fake = FakeGame("Client:  Connected [loopback:1]")
    monkeypatch.setattr("lineup_tools.game.started_insecure", lambda: True)
    monkeypatch.setattr("lineup_tools.game.PORT", fake.port)
    yield fake
    fake.server.close()


def test_packet_holds_the_command() -> None:
    packet = command_packet("getpos")
    assert packet[:4] == b"CMND"
    assert packet[8:10] == (19).to_bytes(2, "big")
    assert packet[12:] == b"getpos\0"


def test_text_is_read_around_other_packets() -> None:
    data = printed("one\n") + long_packet(70_000) + printed("two\n")
    assert split_packets(data) == ("one\ntwo\n", b"")


def test_half_a_packet_waits_for_the_rest() -> None:
    data = printed("one\n") + printed("two\n")
    text, rest = split_packets(data[:-3])
    assert text == "one\n"
    assert split_packets(rest + data[-3:]) == ("two\n", b"")


def test_commands_reach_a_local_game(local_game: FakeGame) -> None:
    with Game() as running:
        running.run("sv_cheats 1", "getpos", wait=0.2)
    assert local_game.commands == ["status", "sv_cheats 1", "getpos"]


def test_refuses_an_online_server(local_game: FakeGame) -> None:
    local_game.status = "Client:  Connected [10.1.2.3:27015]"
    with pytest.raises(NotOffline):
        Game()


def test_refuses_cs2_without_insecure(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("lineup_tools.game.started_insecure", lambda: False)
    with pytest.raises(NotOffline):
        Game()
