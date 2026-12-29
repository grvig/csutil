import json
import shutil
from argparse import Namespace
from pathlib import Path
from typing import Self

import pytest
from PIL import Image

from lineup_tools import record
from lineup_tools.record import add_lineup, make_id, parse_getpos, read_game
from lineup_tools.validate import LINEUPS, check_all
from tests.test_validate import fake_map


def test_reads_getpos_output() -> None:
    line = "] getpos\nsetpos 1.5 -20.25 64.0;setang -12.75 179.5 0.0\n"
    assert parse_getpos(line) == ([1.5, -20.25, 64.0], [-12.75, 179.5])
    with pytest.raises(ValueError):
        parse_getpos("setpos 1 2 3")


def test_makes_readable_ids() -> None:
    assert make_id("de_fake", "T", "Top mid!", None) == "fake-t-top-mid"
    assert make_id("de_fake", "T", "Window", 3) == "fake-t-window-spawn-3"


def test_saved_lineup_is_valid_and_replaces_the_old_one(tmp_path: Path) -> None:
    shutil.copy(LINEUPS / "schema.json", tmp_path)
    folder = tmp_path / "fake"
    folder.mkdir()
    data = fake_map()
    [lineup] = data["lineups"]
    data["lineups"] = []
    (folder / "map.json").write_text(json.dumps(data), encoding="utf-8")
    screenshot = tmp_path / "screenshot.png"
    Image.new("RGB", (2560, 1440)).save(screenshot)

    for _ in range(2):
        add_lineup(folder, lineup | {"images": {}}, screenshot, screenshot)

    saved = json.loads((folder / "map.json").read_text(encoding="utf-8"))
    assert len(saved["lineups"]) == 1
    assert check_all(tmp_path) == []
    with Image.open(folder / saved["lineups"][0]["images"]["aim"]) as image:
        assert image.size == (1280, 720)


class FakeGame:
    def __enter__(self) -> Self:
        return self

    def __exit__(self, *error: object) -> None:
        pass

    def run(self, *commands: str) -> str:
        assert commands == ("getpos",)
        return "setpos 1 2 3;setang 4 5 0\n"


def test_missing_parts_come_from_the_game(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("lineup_tools.record.Game", FakeGame)
    picture = Image.new("RGB", (1280, 720))
    monkeypatch.setattr(
        "lineup_tools.record.take_pictures", lambda *_: (picture, picture)
    )
    mine = tmp_path / "mine.png"
    args = Namespace(getpos=None, stand=mine, aim=None, throw="jump", turn=0)
    position, angle, stand, aim = read_game(args, tmp_path)
    assert (position, angle) == ([1, 2, 3], [4, 5])
    assert stand == mine
    assert aim.is_file()


def test_given_parts_do_not_need_the_game(tmp_path: Path) -> None:
    mine = tmp_path / "mine.png"
    args = Namespace(getpos="setpos 1 2 3;setang 4 5 0", stand=mine, aim=mine)
    assert read_game(args, tmp_path) == ([1, 2, 3], [4, 5], mine, mine)


def test_command_saves_everything_it_is_told(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    folder = tmp_path / "fake"
    folder.mkdir()
    shutil.copy(LINEUPS / "schema.json", tmp_path)
    data = fake_map()
    data["lineups"] = []
    (folder / "map.json").write_text(json.dumps(data), encoding="utf-8")
    picture = tmp_path / "picture.png"
    Image.new("RGB", (1280, 720)).save(picture)
    command = "record de_fake T Stairs --area A --throw jump --text Test"
    command += f" --stand {picture} --aim {picture} --getpos"
    monkeypatch.setattr(record, "LINEUPS", tmp_path)
    monkeypatch.setattr("sys.argv", [*command.split(), "setpos 1 2 3;setang 4 5 0"])
    record.main()
    data = json.loads((folder / "map.json").read_text(encoding="utf-8"))
    [saved] = data["lineups"]
    assert saved["area"] == "A"
    assert saved["position"] == [1, 2, 3]
    assert saved["verified"] is False
    assert check_all(tmp_path) == []
