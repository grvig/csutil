"""Adds a lineup shared from the phone to the lineups folder.

python -m lineup_tools.add_own own-1766384121000.zip

It is saved as unverified, like a recorded lineup, even if it was marked as working
on the phone.
"""

import argparse
import json
import tempfile
import zipfile
from pathlib import Path
from typing import Any

from lineup_tools.record import add_lineup, make_id
from lineup_tools.validate import LINEUPS, check_all

COPIED = ["side", "grenade", "target", "spawn", "position", "angle", "throw", "click"]


def to_entry(shared: dict[str, Any], lineup_id: str | None) -> dict[str, Any]:
    """Turns the phone's copy into a map.json entry."""
    lineup = shared["lineup"]
    entry = {"map": shared["map"]}
    for field in COPIED:
        entry[field] = lineup.get(field)
    if lineup.get("area") is not None:
        entry["area"] = lineup["area"]
    if lineup_id is None:
        lineup_id = make_id(
            shared["map"], lineup["side"], lineup["target"], lineup["spawn"]
        )
    entry["id"] = lineup_id
    entry["instructions"] = lineup["instructions"]
    entry["images"] = {}
    entry["postPlant"] = lineup.get("postPlant", False)
    entry["source"] = None
    entry["verified"] = False
    return entry


def taken_ids(folder: Path) -> set[str]:
    data = json.loads((folder / "map.json").read_text(encoding="utf-8"))
    return {lineup["id"] for lineup in data["lineups"]}


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.add_own")
    parser.add_argument("file", type=Path, help="the zip shared from the phone")
    parser.add_argument("--id", help="needed when the made-up id is already taken")
    args = parser.parse_args()

    with zipfile.ZipFile(args.file) as shared, tempfile.TemporaryDirectory() as temp:
        entry = to_entry(json.loads(shared.read("lineup.json")), args.id)
        folder = LINEUPS / entry["map"].split("_", 1)[1]
        if entry["id"] in taken_ids(folder):
            parser.exit(1, f"{entry['id']} is already taken. Pick another with --id.\n")
        stand = Path(shared.extract("stand.jpg", temp))
        aim = Path(shared.extract("aim.jpg", temp))
        add_lineup(folder, entry, stand, aim)
    print(f"Saved {entry['id']} as unverified")
    for mistake in check_all(LINEUPS):
        print(mistake)


if __name__ == "__main__":
    main()
