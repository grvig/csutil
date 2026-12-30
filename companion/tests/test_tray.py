from datetime import datetime
from pathlib import Path

import pytest

from cs2_companion import tray
from cs2_companion.discovery import Announcer
from cs2_companion.recording import read_recording
from cs2_companion.server import CompanionServer
from cs2_companion.state import MatchState
from cs2_companion.tray import (
    Tray,
    address_text,
    draw_icon,
    match_text,
    phone_text,
    recording_path,
)
from tests.payloads import payload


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


def test_recording_is_named_after_the_time() -> None:
    path = recording_path(Path("folder"), datetime(2026, 12, 30, 20, 5, 9))
    assert path == Path("folder/2026-12-30 20-05-09.jsonl")


def test_records_between_two_clicks(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(tray, "RECORDINGS", tmp_path / "recordings")
    server = CompanionServer("token")
    menu = Tray(server, Announcer(47801))
    server.on_payload(payload())
    menu.toggle_recording()
    server.on_payload(payload())
    menu.toggle_recording()
    server.on_payload(payload())
    assert menu.recorder is None
    [path] = (tmp_path / "recordings").iterdir()
    assert len(read_recording(path)) == 1
