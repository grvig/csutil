from pathlib import Path

import pytest

from lineup_tools import start_game
from lineup_tools.start_game import read_settings, restore_settings, wait_for_cs2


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


def test_waits_for_cs2_to_start(monkeypatch: pytest.MonkeyPatch) -> None:
    answers = iter([False, False, True])
    monkeypatch.setattr(start_game, "is_cs2_running", lambda: next(answers))
    monkeypatch.setattr("time.sleep", lambda _: None)
    assert wait_for_cs2(running=True, limit=10)
    assert not wait_for_cs2(running=True, limit=0)
