from cs2_companion.discovery import Announcer
from cs2_companion.server import CompanionServer
from cs2_companion.state import MatchState
from cs2_companion.tray import address_text, draw_icon, match_text, phone_text


def test_status_texts() -> None:
    server = CompanionServer("token")
    assert match_text(server) == "Waiting for CS2"
    assert phone_text(server) == "No phone connected"
    server.last_post = 0.0
    assert match_text(server) == "CS2 is open, no match"
    server.state = MatchState("de_mirage", "competitive", "T", "freezetime")
    assert match_text(server) == "de_mirage, T, freeze time"
    server.state = MatchState("de_mirage", "competitive")
    assert match_text(server) == "de_mirage"


def test_address_text() -> None:
    announcer = Announcer(47801)
    assert address_text(announcer) == "No network"
    announcer.addresses = ["192.168.0.9", "10.0.0.2"]
    assert address_text(announcer) == "Address: 192.168.0.9"


def test_icon_is_drawn() -> None:
    assert draw_icon().getbbox() == (0, 0, 256, 256)
