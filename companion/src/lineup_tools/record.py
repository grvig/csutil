"""Turns getpos output and two screenshots into a lineup in map.json.

Every lineup is saved as unverified. Set "verified" to true by hand once it has been
tested in the game. See lineups/README.md for an example.

Without --getpos, --stand or --aim, they are taken from a CS2 running on a local server.
"""

import argparse
import json
import math
import re
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image

from lineup_tools.capture import take_pictures
from lineup_tools.game import Game, NotOffline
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


def read_game(
    args: argparse.Namespace, folder: Path
) -> tuple[list[float], list[float], Path, Path]:
    """Fills in whatever was not given from the running game."""
    if args.getpos and args.stand and args.aim:
        position, angle = parse_getpos(args.getpos)
        return position, angle, args.stand, args.aim
    with Game() as game:
        position, angle = parse_getpos(args.getpos or game.run("getpos"))
        crouch = args.throw == "crouch"
        pictures = take_pictures(game, position, angle, args.turn, crouch)
    stand = folder / "stand.png"
    aim = folder / "aim.png"
    pictures[0].save(stand)
    pictures[1].save(aim)
    return position, angle, args.stand or stand, args.aim or aim


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.record")
    parser.add_argument("map", help="such as de_mirage")
    parser.add_argument("side", choices=["T", "CT"])
    parser.add_argument("target", help="where it lands, such as Window")
    parser.add_argument("--getpos", help="the line CS2 printed")
    parser.add_argument("--stand", type=Path, help="screenshot")
    parser.add_argument("--aim", type=Path, help="screenshot")
    parser.add_argument(
        "--turn",
        type=int,
        default=0,
        help="where the picture of the spot is taken from, in degrees off the aim",
    )
    parser.add_argument("--throw", required=True)
    parser.add_argument("--click", default="left")
    parser.add_argument("--text", required=True, help="short instructions")
    parser.add_argument("--spawn", type=int)
    parser.add_argument("--grenade", default="smoke")
    parser.add_argument("--area", help="part of the map, such as A, Mid or B")
    parser.add_argument("--post-plant", action="store_true", help="for a planted bomb")
    parser.add_argument("--source", help="guide that showed the lineup exists")
    parser.add_argument("--id", help="needed when two lineups share a target")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as folder:
        try:
            position, angle, stand, aim = read_game(args, Path(folder))
        except (NotOffline, OSError) as error:
            parser.exit(1, f"{error}\n")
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
            "postPlant": args.post_plant,
            "source": args.source,
            "verified": False,
        }
        if args.area is not None:
            lineup["area"] = args.area
        add_lineup(LINEUPS / args.map.split("_", 1)[1], lineup, stand, aim)
    print(f"Saved {lineup['id']} as unverified")
    for mistake in check_all(LINEUPS):
        print(mistake)


if __name__ == "__main__":
    main()
