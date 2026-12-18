"""Throws the smokes from Workshop guides and shows which ones still work.

python -m lineup_tools.try_guide de_mirage

Needs the map loaded on a local server, in a CS2 started with
"-insecure -netconport 29000". The smokes that land are worth recording.
"""

import argparse
from collections.abc import Callable

from cs2_companion.steam import find_cs2, steam_path
from lineup_tools.aim import distance
from lineup_tools.game import Game, NotOffline
from lineup_tools.guides import (
    GuideLineup,
    describe,
    find_guides,
    read_click,
    read_throw,
)
from lineup_tools.throw import THROWS, Point, Throw, set_up, throw_smoke

# Guides save the exact floor height, and a player placed there can be stuck in it.
ABOVE_FLOOR = 4


def as_throw(lineup: GuideLineup) -> Throw | None:
    """Returns None for a lineup that cannot be thrown by script."""
    kind = read_throw(lineup.how)
    if lineup.grenade != "smoke" or lineup.landing is None or kind not in THROWS:
        return None
    x, y, z = lineup.position
    return Throw(
        (x, y, z + ABOVE_FLOOR),
        lineup.pitch,
        lineup.yaw,
        kind,
        read_click(lineup.how) or "left",
    )


def try_lineup(lineup: GuideLineup, thrower: Callable[[Throw], Point | None]) -> str:
    throw = as_throw(lineup)
    if throw is None or lineup.landing is None:
        return "try by hand"
    landing = thrower(throw)
    if landing is None:
        return "lost"
    miss = distance(landing, lineup.landing)
    if miss <= lineup.within:
        return f"works, {miss:.0f} units off"
    return f"misses by {miss:.0f} units"


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.try_guide")
    parser.add_argument("map", help="such as de_mirage")
    args = parser.parse_args()
    cs2_folder = find_cs2(steam_path())
    if cs2_folder is None:
        parser.error("CS2 was not found")
    guides = find_guides(cs2_folder, args.map)
    try:
        with Game() as game:
            set_up(game)
            for guide, lineups in guides.items():
                print(f"Workshop guide {guide}")
                for lineup in lineups:
                    result = try_lineup(lineup, lambda throw: throw_smoke(game, throw))
                    print(f"{describe(lineup)}\n    {result}")
    except (NotOffline, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
