"""Checks every map in lineups/. Run it after each edit."""

import json
import math
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

LINEUPS = Path(__file__).parents[3] / "lineups"


def check_spawn(lineup: dict[str, Any], spawns: list[dict[str, Any]]) -> list[str]:
    if lineup["spawn"] not in [spawn["number"] for spawn in spawns]:
        return [f"{lineup['id']}: spawn {lineup['spawn']} does not exist"]
    x, y, _ = lineup["position"]
    nearest = min(spawns, key=lambda spawn: math.hypot(x - spawn["x"], y - spawn["y"]))
    if nearest["number"] != lineup["spawn"]:
        return [f"{lineup['id']}: position is closer to spawn {nearest['number']}"]
    return []


def check_executes(data: dict[str, Any]) -> list[str]:
    errors = []
    sides = {lineup["id"]: lineup["side"] for lineup in data["lineups"]}
    names = set()
    for execute in data.get("executes", []):
        name = f"{execute['side']} execute {execute['name']}"
        if name in names:
            errors.append(f"{name}: name is used twice")
        names.add(name)
        for lineup in execute["lineups"]:
            if sides.get(lineup) != execute["side"]:
                errors.append(f"{name}: there is no {execute['side']} lineup {lineup}")
    return errors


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

    sides = data["sides"]
    for side, details in sides.items():
        numbers = [spawn["number"] for spawn in details["spawns"]]
        if len(numbers) != len(set(numbers)):
            errors.append(f"side {side}: a spawn number is used twice")

    ids = set()
    used_images = set()
    for lineup in data["lineups"]:
        name = lineup["id"]
        if name in ids:
            errors.append(f"{name}: id is used twice")
        ids.add(name)
        if lineup["map"] != data["map"]:
            errors.append(f"{name}: map should be {data['map']}")
        if lineup["side"] not in sides:
            errors.append(f"{name}: side {lineup['side']} is not in sides")
        elif lineup["spawn"] is not None:
            errors += check_spawn(lineup, sides[lineup["side"]]["spawns"])
        for image in lineup["images"].values():
            used_images.add(image)
            if not (folder / image).is_file():
                errors.append(f"{name}: {image} is missing")

    errors += check_executes(data)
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
