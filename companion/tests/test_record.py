import json
import shutil
from pathlib import Path

import pytest
from PIL import Image

from lineup_tools.record import add_lineup, make_id, parse_getpos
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
