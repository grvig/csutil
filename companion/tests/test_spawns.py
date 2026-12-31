import json
import struct
from pathlib import Path
from typing import Any

import pytest
from keyvalues3 import binaryreader

from lineup_tools import spawns
from lineup_tools.spawns import (
    add_new_types,
    compare_spawns,
    data_block,
    list_spawns,
)


def entity(x: float, y: float, **changes: Any) -> dict[str, Any]:
    values = {
        "classname": "info_player_terrorist",
        "enabled": True,
        "priority": 0,
        "origin": [x, y, 64.0],
        "angles": [0.0, 90.0, 0.0],
    }
    return values | changes


def test_numbers_by_priority_then_reading_order() -> None:
    entities = [
        entity(0, 300, priority=1),
        entity(200, 100),
        entity(100, 100),
        entity(0, 200),
        entity(0, 0, enabled=False),
        entity(0, 0, classname="info_player_counterterrorist"),
    ]
    spawns = list_spawns(entities, "T")
    assert [(s["number"], s["x"], s["y"]) for s in spawns] == [
        (1, 0, 200),
        (2, 100, 100),
        (3, 200, 100),
        (4, 0, 300),
    ]
    assert len(list_spawns(entities, "CT")) == 1


def test_check_names_the_spawns_that_changed() -> None:
    before = list_spawns([entity(0, 200), entity(0, 100)], "T")
    assert compare_spawns(before, before) == []
    after = list_spawns([entity(0, 200), entity(0, 150), entity(0, 100)], "T")
    assert compare_spawns(before, after) == ["spawn 2 changed", "spawn 3 is new"]
    assert compare_spawns(after, before) == ["spawn 2 changed", "spawn 3 is gone"]


def test_check_looks_at_both_sides_of_a_map(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sides = {side: {"spawns": list_spawns([entity(0, 0)], "T")} for side in ("T", "CT")}
    path = tmp_path / "map.json"
    path.write_text(json.dumps({"map": "de_fake", "sides": sides}), encoding="utf-8")
    monkeypatch.setattr(spawns, "read_entities", lambda *_: [entity(0, 0)])
    assert spawns.check_map(tmp_path, path) == ["de_fake CT spawn 1 is gone"]


def test_finds_the_data_block() -> None:
    header = struct.pack("<IHHII", 0, 12, 1, 8, 2)
    blocks = struct.pack("<4sII", b"RED2", 20, 2) + struct.pack("<4sII", b"DATA", 10, 3)
    resource = header + blocks + b"xx" + b"abc"
    assert data_block(resource) == b"abc"
    with pytest.raises(ValueError):
        data_block(header[:12] + struct.pack("<I", 0))


def test_new_number_types_are_readable() -> None:
    for _ in range(2):
        add_new_types()
        assert binaryreader._kv3_readers[binaryreader.BinaryType(26)](None) == 0
        assert binaryreader._kv3_readers[binaryreader.BinaryType(27)](None) == 1
