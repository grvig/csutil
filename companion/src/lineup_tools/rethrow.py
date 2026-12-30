"""Throws the saved smokes of a map again, to see whether they still land.

python -m lineup_tools.rethrow de_mirage

Run it after a CS2 update. It needs the map loaded on a local server, in a CS2
started with "-insecure -netconport 29000". With --save, a smoke without a landing
place gets the one it reaches twice in a row. It never marks a lineup as verified.
"""

import argparse
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from lineup_tools.aim import distance
from lineup_tools.game import Game, NotOffline
from lineup_tools.throw import THROWS, Point, Throw, set_up, throw_smoke
from lineup_tools.validate import LINEUPS
from lineup_tools.verify import change_lineup

# A smoke this close to its place still covers the same gap.
CLOSE = 60

Thrower = Callable[[Throw], Point | None]


def as_throw(lineup: dict[str, Any]) -> Throw | None:
    """Returns None for a lineup that cannot be thrown by script."""
    if lineup["grenade"] != "smoke" or lineup["throw"] not in THROWS:
        return None
    x, y, z = lineup["position"]
    pitch, yaw = lineup["angle"]
    return Throw(
        (x, y, z), pitch, yaw, lineup["throw"], lineup["click"], from_getpos=True
    )


def check(lineup: dict[str, Any], thrower: Thrower) -> str:
    throw = as_throw(lineup)
    if throw is None:
        return "try by hand"
    wanted = lineup.get("landing")
    if wanted is None:
        return "no landing place saved"
    landing = thrower(throw)
    if landing is None:
        return "LOST"
    miss = distance(landing, (wanted[0], wanted[1]))
    if miss > CLOSE:
        return f"MISSES by {miss:.0f} units"
    return f"lands, {miss:.0f} units off"


def measure(lineup: dict[str, Any], thrower: Thrower) -> Point | None:
    """Returns the landing place if two throws agree on it."""
    throw = as_throw(lineup)
    if throw is None:
        return None
    first = thrower(throw)
    second = thrower(throw)
    if first is None or second is None or distance(first, second) > CLOSE:
        return None
    return first


def run(path: Path, thrower: Thrower, save: bool) -> None:
    for lineup in json.loads(path.read_text(encoding="utf-8"))["lineups"]:
        result = check(lineup, thrower)
        if save and "landing" not in lineup:
            landing = measure(lineup, thrower)
            if landing is not None:
                change_lineup(path.parents[1], lineup["id"], {"landing": landing})
                result = f"saved the landing place {landing}"
        print(f"{lineup['id']}: {result}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.rethrow")
    parser.add_argument("map", help="such as de_mirage")
    parser.add_argument("--save", action="store_true", help="save new landing places")
    args = parser.parse_args()
    path = LINEUPS / args.map.split("_", 1)[1] / "map.json"
    try:
        with Game() as game:
            set_up(game)
            run(path, lambda throw: throw_smoke(game, throw), args.save)
    except (NotOffline, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
