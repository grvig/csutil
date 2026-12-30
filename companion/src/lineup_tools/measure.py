"""Finds our own aim for the smokes of the Workshop guides.

python -m lineup_tools.measure de_mirage

Throws each smoke with the aim a little higher, lower, left and right, and picks the
middle of what still lands. That forgives more than the aim of the guide does. Needs
the map loaded on a local server, in a CS2 started with "-insecure -netconport 29000".

The results are added to data/measured/MAP.jsonl, and a smoke that is already there is
skipped. Each one still needs our own pictures and wording from lineup_tools.record.
"""

import argparse
import json
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Any

from cs2_companion.steam import find_cs2, steam_path
from lineup_tools.aim import distance
from lineup_tools.game import Game, NotOffline
from lineup_tools.guides import GuideLineup, find_guides
from lineup_tools.throw import Point, Throw, set_up, throw_smoke
from lineup_tools.try_guide import as_throw
from lineup_tools.validate import LINEUPS

RESULTS = LINEUPS.parent / "data" / "measured"
# How far the smoke may move, in units, before it no longer covers the same place.
CLOSE = 60
SAME_FLOOR = 40
# Degrees the aim is moved to each side.
STEPS = (0.4, 0.8)

Thrower = Callable[[Throw], Point | None]


def is_same_place(landing: Point | None, wanted: Point) -> bool:
    if landing is None:
        return False
    same_floor = abs(landing[2] - wanted[2]) < SAME_FLOOR
    return same_floor and distance(landing, wanted) <= CLOSE


def reach(aims: list[Throw], thrower: Thrower, wanted: Point) -> int:
    """Counts how many of the aims land, stopping at the first that does not."""
    for number, aim in enumerate(aims):
        if not is_same_place(thrower(aim), wanted):
            return number
    return len(aims)


def middle_aim(throw: Throw, thrower: Thrower, wanted: Point) -> Throw:
    """Moves the aim to the middle of what lands, up and down and to the sides."""
    steps = (0.0, *STEPS)
    up = [replace(throw, pitch=throw.pitch - step) for step in STEPS]
    down = [replace(throw, pitch=throw.pitch + step) for step in STEPS]
    left = [replace(throw, yaw=throw.yaw + step) for step in STEPS]
    right = [replace(throw, yaw=throw.yaw - step) for step in STEPS]
    pitch = steps[reach(down, thrower, wanted)] - steps[reach(up, thrower, wanted)]
    yaw = steps[reach(left, thrower, wanted)] - steps[reach(right, thrower, wanted)]
    return replace(
        throw,
        pitch=round(throw.pitch + pitch / 2, 2),
        yaw=round(throw.yaw + yaw / 2, 2),
    )


def measure(lineup: GuideLineup, thrower: Thrower) -> dict[str, Any] | str:
    """Returns the result, or why there is none."""
    throw = as_throw(lineup)
    if throw is None or lineup.landing is None:
        return "try by hand"
    first = thrower(throw)
    if first is None:
        return "lost"
    miss = distance(first, lineup.landing)
    if miss > max(lineup.within, CLOSE):
        return f"misses by {miss:.0f} units"
    aim = middle_aim(throw, thrower, first)
    landing = thrower(aim)
    if landing is None or not is_same_place(landing, first):
        return "the middle aim does not land"
    return {
        "title": lineup.title,
        "position": aim.position,
        "angle": [aim.pitch, aim.yaw],
        "landing": landing,
        "throw": aim.kind,
        "click": aim.click,
    }


def measured_titles(path: Path) -> set[tuple[str, str]]:
    if not path.exists():
        return set()
    rows = [json.loads(line) for line in path.read_text("utf-8").splitlines()]
    return {(row["guide"], row["title"]) for row in rows}


def measure_guides(
    guides: dict[str, list[GuideLineup]], thrower: Thrower, path: Path
) -> None:
    """Saves after every smoke, so a stopped run can be continued."""
    done = measured_titles(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    for guide, lineups in guides.items():
        for lineup in lineups:
            if (guide, lineup.title) in done:
                continue
            result = measure(lineup, thrower)
            if isinstance(result, str):
                print(f"{lineup.title}: {result}")
                continue
            with path.open("a", encoding="utf-8", newline="\n") as file:
                file.write(json.dumps({"guide": guide} | result) + "\n")
            x, y, z = result["position"]
            pitch, yaw = result["angle"]
            print(
                f"{lineup.title}: setpos_exact {x:.2f} {y:.2f} {z:.2f};"
                f"setang {pitch} {yaw} 0"
            )


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.measure")
    parser.add_argument("map", help="such as de_mirage")
    args = parser.parse_args()
    cs2_folder = find_cs2(steam_path())
    if cs2_folder is None:
        parser.error("CS2 was not found")
    guides = find_guides(cs2_folder, args.map)
    try:
        with Game() as game:
            set_up(game)
            path = RESULTS / f"{args.map}.jsonl"
            measure_guides(guides, lambda throw: throw_smoke(game, throw), path)
    except (NotOffline, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
