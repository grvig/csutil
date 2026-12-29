import json
import shutil
from pathlib import Path
from typing import Any

import pytest

from lineup_tools.validate import LINEUPS, check_all


@pytest.fixture
def lineups(tmp_path: Path) -> Path:
    shutil.copy(LINEUPS / "schema.json", tmp_path)
    (tmp_path / "fake" / "images").mkdir(parents=True)
    for name in ("stand", "aim"):
        (tmp_path / "fake" / "images" / f"{name}.png").touch()
    save(tmp_path, fake_map())
    return tmp_path


def save(lineups: Path, data: dict[str, Any]) -> None:
    (lineups / "fake" / "map.json").write_text(json.dumps(data), encoding="utf-8")


def fake_map(**changes: Any) -> dict[str, Any]:
    spawn = {"number": 1, "x": 0, "y": 0, "z": 0, "yaw": 0, "priority": 0}
    lineup = {
        "id": "fake-t-window-spawn-1",
        "map": "de_fake",
        "side": "T",
        "grenade": "smoke",
        "target": "Window",
        "spawn": 1,
        "position": [1, 2, 3],
        "angle": [-10.5, 90],
        "throw": "jump",
        "click": "left",
        "instructions": "Fake lineup for tests.",
        "images": {"stand": "images/stand.png", "aim": "images/aim.png"},
        "source": None,
        "verified": False,
    }
    side = {"spawnTarget": "Window", "spawnSource": "Made up", "spawns": [spawn]}
    return {
        "map": "de_fake",
        "name": "Fake",
        "sides": {"T": side},
        "lineups": [lineup | changes],
    }


def test_accepts_a_complete_map(lineups: Path) -> None:
    assert check_all(lineups) == []


def test_accepts_a_side_without_a_spawn_target(lineups: Path) -> None:
    data = fake_map()
    data["sides"]["T"]["spawnTarget"] = None
    save(lineups, data)
    assert check_all(lineups) == []


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({"throw": "moonwalk"}, "'moonwalk' is not one of"),
        ({"position": [1, 2]}, "is too short"),
        ({"postPlant": "B"}, "is not of type 'boolean'"),
        ({"landing": [1, 2]}, "is too short"),
        ({"area": "Behind the bombsite"}, "is too long"),
        ({"verified": "yes"}, "is not of type 'boolean'"),
        ({"map": "de_other"}, "map should be de_fake"),
        ({"side": "CT"}, "side CT is not in sides"),
        ({"spawn": 9}, "spawn 9 does not exist"),
        (
            {"images": {"stand": "images/stand.png", "aim": "images/gone.png"}},
            "images/gone.png is missing",
        ),
    ],
)
def test_reports_mistakes(
    lineups: Path, changes: dict[str, Any], expected: str
) -> None:
    save(lineups, fake_map(**changes))
    assert expected in "\n".join(check_all(lineups))


def test_reports_a_position_at_another_spawn(lineups: Path) -> None:
    data = fake_map(position=[90, 2, 3])
    [spawn] = data["sides"]["T"]["spawns"]
    data["sides"]["T"]["spawns"].append(spawn | {"number": 2, "x": 100})
    save(lineups, data)
    assert check_all(lineups) == [
        "fake: fake-t-window-spawn-1: position is closer to spawn 2"
    ]


def test_reports_repeats_and_unused_images(lineups: Path) -> None:
    data = fake_map()
    data["lineups"] *= 2
    (lineups / "fake" / "images" / "old.png").touch()
    save(lineups, data)
    assert check_all(lineups) == [
        "fake: fake-t-window-spawn-1: id is used twice",
        "fake: images/old.png is not used by any lineup",
    ]


def test_execute_groups_lineups_of_its_side(lineups: Path) -> None:
    data = fake_map()
    [window] = data["lineups"]
    data["lineups"].append(window | {"id": "fake-t-stairs"})
    execute: dict[str, Any] = {"name": "A hit", "side": "T"}
    execute["lineups"] = [window["id"], "fake-t-stairs"]
    data["executes"] = [execute]
    save(lineups, data)
    assert check_all(lineups) == []

    execute["lineups"] = [window["id"], "fake-t-jungle"]
    data["executes"] = [execute, execute | {"lineups": [window["id"], "fake-t-stairs"]}]
    save(lineups, data)
    assert check_all(lineups) == [
        "fake: T execute A hit: there is no T lineup fake-t-jungle",
        "fake: T execute A hit: name is used twice",
    ]


def test_real_data_is_valid() -> None:
    assert check_all(LINEUPS) == []
