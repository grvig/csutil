"""Checks every map in lineups/. Run it after each edit."""

import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

LINEUPS = Path(__file__).parents[3] / "lineups"


def check_map(folder: Path, schema: dict[str, Any]) -> list[str]:
    try:
        data = json.loads((folder / "map.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return [f"map.json could not be read: {error}"]

    errors = [
        f"{error.json_path}: {error.message}"
        for error in Draft202012Validator(schema).iter_errors(data)
    ]
    if errors:
        return errors

    spawns = {}
    for side, details in data["sides"].items():
        numbers = [spawn["number"] for spawn in details["spawns"]]
        if len(numbers) != len(set(numbers)):
            errors.append(f"side {side}: a spawn number is used twice")
        spawns[side] = numbers

    ids = set()
    used_images = set()
    for lineup in data["lineups"]:
        name = lineup["id"]
        if name in ids:
            errors.append(f"{name}: id is used twice")
        ids.add(name)
        if lineup["map"] != data["map"]:
            errors.append(f"{name}: map should be {data['map']}")
        if lineup["side"] not in spawns:
            errors.append(f"{name}: side {lineup['side']} is not in sides")
        elif lineup["spawn"] is not None:
            if lineup["spawn"] not in spawns[lineup["side"]]:
                errors.append(f"{name}: spawn {lineup['spawn']} does not exist")
        for image in lineup["images"].values():
            used_images.add(image)
            if not (folder / image).is_file():
                errors.append(f"{name}: {image} is missing")

    for path in (folder / "images").glob("*.*"):
        if f"images/{path.name}" not in used_images:
            errors.append(f"images/{path.name} is not used by any lineup")
    return errors


def check_all(lineups: Path) -> list[str]:
    schema = json.loads((lineups / "schema.json").read_text(encoding="utf-8"))
    errors = []
    for folder in sorted(path for path in lineups.iterdir() if path.is_dir()):
        errors += [f"{folder.name}: {error}" for error in check_map(folder, schema)]
    return errors


def main() -> None:
    errors = check_all(LINEUPS)
    for error in errors:
        print(error)
    if errors:
        sys.exit(1)
    print("Lineup data is valid.")


if __name__ == "__main__":
    main()
