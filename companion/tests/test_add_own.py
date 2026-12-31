import json
import shutil
import sys
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any, cast

import pytest
from PIL import Image

from lineup_tools import add_own
from lineup_tools.validate import LINEUPS, check_all
from tests.test_validate import fake_map

# What the phone writes: a Lineup without a map, inside an OwnLineup.
PHONE = {
    "map": "de_fake",
    "lineup": {
        "id": "own-1766384121000",
        "side": "T",
        "grenade": "smoke",
        "target": "Window",
        "spawn": 1,
        "throw": "jump",
        "click": "left",
        "instructions": "Fake lineup for tests.",
        "images": {"stand": "/data/own-stand.jpg", "aim": "/data/own-aim.jpg"},
        "verified": True,
        "position": [1.0, 2.0, 3.0],
        "angle": [-10.5, 90.0],
    },
}


def shared_zip(path: Path) -> Path:
    picture = BytesIO()
    Image.new("RGB", (64, 36)).save(picture, "JPEG")
    with zipfile.ZipFile(path, "w") as shared:
        shared.writestr("lineup.json", json.dumps(PHONE))
        shared.writestr("stand.jpg", picture.getvalue())
        shared.writestr("aim.jpg", picture.getvalue())
    return path


def test_starts_unverified_with_a_readable_id() -> None:
    entry = add_own.to_entry(PHONE, None)
    assert entry["id"] == "fake-t-window-spawn-1"
    assert entry["verified"] is False
    assert entry["postPlant"] is False
    assert entry["source"] is None


def test_keeps_the_part_of_the_map_if_there_is_one() -> None:
    assert "area" not in add_own.to_entry(PHONE, None)
    lineup = cast(dict[str, Any], PHONE["lineup"]) | {"area": "Mid"}
    assert add_own.to_entry(PHONE | {"lineup": lineup}, None)["area"] == "Mid"


def test_adds_the_shared_lineup(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.copy(LINEUPS / "schema.json", tmp_path)
    folder = tmp_path / "fake"
    folder.mkdir()
    data = fake_map()
    data["lineups"] = []
    (folder / "map.json").write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(add_own, "LINEUPS", tmp_path)
    file = str(shared_zip(tmp_path / "own.zip"))

    monkeypatch.setattr(sys, "argv", ["add_own", file])
    add_own.main()
    assert "Saved fake-t-window-spawn-1" in capsys.readouterr().out
    assert check_all(tmp_path) == []

    with pytest.raises(SystemExit):
        add_own.main()
    assert "already taken" in capsys.readouterr().err
