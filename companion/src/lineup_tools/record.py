"""Turns getpos output and two screenshots into a lineup in map.json.

Every lineup is saved as unverified. Set "verified" to true by hand once it has been
tested in the game. See lineups/README.md for an example.
"""

import argparse
import json
import math
import re
from pathlib import Path
from typing import Any

from PIL import Image

from lineup_tools.validate import LINEUPS, check_all

NUMBER = r"(-?\d+(?:\.\d+)?)"
GETPOS = re.compile(
    rf"setpos(?:_exact)?\s+{NUMBER}\s+{NUMBER}\s+{NUMBER}\s*;\s*"
    rf"setang(?:_exact)?\s+{NUMBER}\s+{NUMBER}"
)
IMAGE_WIDTH = 1280


def parse_getpos(text: str) -> tuple[list[float], list[float]]:
    """Returns the position and the pitch and yaw."""
    match = GETPOS.search(text)
    if match is None:
        raise ValueError("That is not getpos output: expected setpos ...;setang ...")
    values = [float(value) for value in match.groups()]
    return values[:3], values[3:]


def make_id(map_name: str, side: str, target: str, spawn: int | None) -> str:
    text = f"{map_name.split('_', 1)[1]} {side} {target}"
    if spawn is not None:
        text += f" spawn {spawn}"
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def save_image(source: Path, target: Path) -> None:
    with Image.open(source) as image:
        picture = image.convert("RGB")
    picture.thumbnail((IMAGE_WIDTH, IMAGE_WIDTH))
    target.parent.mkdir(parents=True, exist_ok=True)
    picture.save(target, "WEBP", quality=85)


def distance_to_spawn(data: dict[str, Any], lineup: dict[str, Any]) -> float | None:
    for spawn in data["sides"][lineup["side"]]["spawns"]:
        if spawn["number"] == lineup["spawn"]:
            x, y, _ = lineup["position"]
            return math.hypot(x - spawn["x"], y - spawn["y"])
    return None


def add_lineup(folder: Path, lineup: dict[str, Any], stand: Path, aim: Path) -> None:
    """Saves the lineup, replacing an older one with the same id."""
    path = folder / "map.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for name, screenshot in (("stand", stand), ("aim", aim)):
        image = f"images/{lineup['id']}-{name}.webp"
        save_image(screenshot, folder / image)
        lineup["images"][name] = image
    others = [item for item in data["lineups"] if item["id"] != lineup["id"]]
    data["lineups"] = [*others, lineup]
    text = json.dumps(data, indent=2, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8", newline="\n")

    distance = distance_to_spawn(data, lineup)
    if distance is not None:
        print(f"{distance:.0f} units from spawn {lineup['spawn']}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.record")
    parser.add_argument("map", help="such as de_mirage")
    parser.add_argument("side", choices=["T", "CT"])
    parser.add_argument("target", help="where it lands, such as Window")
    parser.add_argument("--getpos", required=True, help="the line CS2 printed")
    parser.add_argument("--stand", type=Path, required=True, help="screenshot")
    parser.add_argument("--aim", type=Path, required=True, help="screenshot")
    parser.add_argument("--throw", required=True)
    parser.add_argument("--click", default="left")
    parser.add_argument("--text", required=True, help="short instructions")
    parser.add_argument("--spawn", type=int)
    parser.add_argument("--grenade", default="smoke")
    parser.add_argument("--source", help="guide that showed the lineup exists")
    parser.add_argument("--id", help="needed when two lineups share a target")
    args = parser.parse_args()

    position, angle = parse_getpos(args.getpos)
    lineup = {
        "id": args.id or make_id(args.map, args.side, args.target, args.spawn),
        "map": args.map,
        "side": args.side,
        "grenade": args.grenade,
        "target": args.target,
        "spawn": args.spawn,
        "position": position,
        "angle": angle,
        "throw": args.throw,
        "click": args.click,
        "instructions": args.text,
        "images": {},
        "source": args.source,
        "verified": False,
    }
    add_lineup(LINEUPS / args.map.split("_", 1)[1], lineup, args.stand, args.aim)
    print(f"Saved {lineup['id']} as unverified")
    for error in check_all(LINEUPS):
        print(error)


if __name__ == "__main__":
    main()
