"""Reads a map's spawn points from the local CS2 install into its map.json.

python -m lineup_tools.spawns de_mirage T --target Window

After a CS2 update, --check compares the saved spawns with the game files instead. A
spawn that was added or moved can shift the numbers that lineups refer to.
"""

import argparse
import enum
import io
import json
import struct
from pathlib import Path
from typing import Any

import keyvalues3
import vpk
from keyvalues3 import binaryreader

from cs2_companion.steam import find_cs2, steam_path
from lineup_tools.validate import LINEUPS

ENTITY_FILE = "maps/{map}/entities/default_ents.vents_c"
SPAWN_CLASS = {"T": "info_player_terrorist", "CT": "info_player_counterterrorist"}

# CS2 now stores the unsigned numbers 0 and 1 as types of their own, which
# keyvalues3 0.7 does not know yet.
NEW_TYPES = {"uint32_zero": (26, 0), "uint32_one": (27, 1)}


def add_new_types() -> None:
    known = {member.name: member.value for member in binaryreader.BinaryType}
    for name, (number, value) in NEW_TYPES.items():
        if number in known.values():
            continue
        known[name] = number
        binaryreader._kv3_readers[number] = lambda _, value=value: value
    make_enum: Any = enum.IntEnum
    binaryreader.BinaryType = make_enum("BinaryType", known)


def data_block(resource: bytes) -> bytes:
    """Finds the DATA block inside a compiled Source 2 resource."""
    table, count = struct.unpack_from("<II", resource, 8)
    for index in range(count):
        entry = 8 + table + index * 12
        name = resource[entry : entry + 4]
        offset, size = struct.unpack_from("<II", resource, entry + 4)
        if name == b"DATA":
            start = entry + 4 + offset
            return resource[start : start + size]
    raise ValueError("The file has no DATA block")


def read_entities(package: Path, map_name: str) -> list[dict[str, Any]]:
    with vpk.open(str(package))[ENTITY_FILE.format(map=map_name)] as file:
        block = data_block(file.read())
    add_new_types()
    lump = keyvalues3.read(io.BytesIO(block)).value
    return [entity["keyValues3Data"]["values"] for entity in lump["m_entityKeyValues"]]


def list_spawns(entities: list[dict[str, Any]], side: str) -> list[dict[str, Any]]:
    """Numbers the spawns by priority, then top to bottom, then left to right."""
    spawns = []
    for entity in entities:
        if entity.get("classname") != SPAWN_CLASS[side] or not entity["enabled"]:
            continue
        x, y, z = entity["origin"]
        spawns.append(
            {
                "x": x,
                "y": y,
                "z": z,
                "yaw": entity["angles"][1],
                "priority": entity["priority"],
            }
        )
    spawns.sort(key=lambda spawn: (spawn["priority"], -spawn["y"], spawn["x"]))
    return [{"number": number} | spawn for number, spawn in enumerate(spawns, 1)]


def compare_spawns(
    saved: list[dict[str, Any]], current: list[dict[str, Any]]
) -> list[str]:
    """Lists every spawn number that no longer means the same spawn."""
    old = {spawn["number"]: spawn for spawn in saved}
    new = {spawn["number"]: spawn for spawn in current}
    changes = []
    for number in sorted(old.keys() | new.keys()):
        if number not in new:
            changes.append(f"spawn {number} is gone")
        elif number not in old:
            changes.append(f"spawn {number} is new")
        elif old[number] != new[number]:
            changes.append(f"spawn {number} changed")
    return changes


def check_map(cs2_folder: Path, path: Path) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    package = cs2_folder / f"game/csgo/maps/{data['map']}.vpk"
    entities = read_entities(package, data["map"])
    changes = []
    for side, saved in data["sides"].items():
        for change in compare_spawns(saved["spawns"], list_spawns(entities, side)):
            changes.append(f"{data['map']} {side} {change}")
    return changes


def check_all_maps(cs2_folder: Path) -> list[str]:
    changes = []
    for path in sorted(LINEUPS.glob("*/map.json")):
        changes += check_map(cs2_folder, path)
    return changes


def build_id(cs2_folder: Path) -> str:
    """Returns the installed CS2 build, so the source can be traced."""
    manifest = cs2_folder.parents[1] / "appmanifest_730.acf"
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if '"buildid"' in line:
            return line.split('"')[3]
    return "unknown"


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.spawns")
    parser.add_argument("map", nargs="?", help="such as de_mirage")
    parser.add_argument("side", nargs="?", choices=["T", "CT"])
    parser.add_argument("--target", help="target shown for a spawn")
    parser.add_argument("--check", action="store_true", help="only compare every map")
    args = parser.parse_args()
    if not args.check and args.side is None:
        parser.error("Give a map and a side, or --check")

    cs2_folder = find_cs2(steam_path())
    if cs2_folder is None:
        parser.error("CS2 was not found")
    if args.check:
        changes = check_all_maps(cs2_folder)
        parser.exit(len(changes) > 0, "\n".join(changes or ["Nothing changed"]) + "\n")
    package = cs2_folder / f"game/csgo/maps/{args.map}.vpk"
    spawns = list_spawns(read_entities(package, args.map), args.side)

    short_name = args.map.split("_", 1)[1]
    path = LINEUPS / short_name / "map.json"
    target = args.target
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
    else:
        data = {"map": args.map, "name": short_name.title(), "sides": {}, "lineups": []}
    if target is None and args.side in data["sides"]:
        target = data["sides"][args.side]["spawnTarget"]
    entity_file = ENTITY_FILE.format(map=args.map)
    data["sides"][args.side] = {
        "spawnTarget": target,
        "spawnSource": (
            f"Enabled {SPAWN_CLASS[args.side]} entities in {entity_file} "
            f"from {args.map}.vpk, CS2 build {build_id(cs2_folder)}"
        ),
        "spawns": spawns,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Saved {len(spawns)} spawns to {path}")


if __name__ == "__main__":
    main()
