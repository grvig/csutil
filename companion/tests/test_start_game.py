from pathlib import Path

import pytest

from lineup_tools import start_game
from lineup_tools.start_game import (
    console_is_blocked,
    read_settings,
    restore_settings,
    wait_for_cs2,
)

BLOCKED = (
    "v2.33|Action=Block|Active=TRUE|Dir=In|Protocol=6|LPort=29000|Name=CS2 console|"
)


def test_changed_settings_are_put_back(tmp_path: Path) -> None:
    folder = tmp_path / "userdata/123/730/local/cfg"
    folder.mkdir(parents=True)
    video = folder / "cs2_video.txt"
    player = folder / "cs2_user_convars_0_slot0.vcfg"
    video.write_text("960")
    player.write_text("crosshair")

    settings = read_settings(tmp_path)
    video.write_text("720")
    assert restore_settings(settings) == [video]
    assert video.read_text() == "960"
    assert restore_settings(settings) == []


def test_only_a_rule_for_everyone_blocks_the_console() -> None:
    assert console_is_blocked(["v2.33|Action=Allow|Active=TRUE|Dir=In|", BLOCKED])
    assert not console_is_blocked([])
    assert not console_is_blocked([BLOCKED.replace("TRUE", "FALSE")])
    assert not console_is_blocked([BLOCKED + r"App=C:\other.exe|"])
    assert not console_is_blocked([BLOCKED + "Profile=Private|"])


def test_waits_for_cs2_to_start(monkeypatch: pytest.MonkeyPatch) -> None:
    answers = iter([False, False, True])
    monkeypatch.setattr(start_game, "is_cs2_running", lambda: next(answers))
    monkeypatch.setattr("time.sleep", lambda _: None)
    assert wait_for_cs2(running=True, limit=10)
    assert not wait_for_cs2(running=True, limit=0)
