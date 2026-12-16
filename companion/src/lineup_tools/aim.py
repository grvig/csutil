"""Finds an aim by throwing, looking at where it landed and correcting.

python -m lineup_tools.aim de_mirage T --spawn 7 --land X Y --throw jump

Needs a map loaded on a local server, in a CS2 started with
"-insecure -netconport 29000".
"""

import argparse
import json
import math
from collections.abc import Callable
from dataclasses import replace

from lineup_tools.game import Game, NotOffline
from lineup_tools.throw import THROWS, Point, Throw, set_up, throw_smoke
from lineup_tools.validate import LINEUPS

FIRST_STEP = 2.0
LARGEST_STEP = 8.0
AIM_ERROR = 0.3
STEEPEST = -88.0

Thrower = Callable[[Throw], Point | None]
Spot = tuple[float, float]


def distance(start: Point | Spot, end: Point | Spot) -> float:
    return math.hypot(end[0] - start[0], end[1] - start[1])


def bearing(start: Point | Spot, end: Point | Spot) -> float:
    return math.degrees(math.atan2(end[1] - start[1], end[0] - start[0]))


def turn(angle: float) -> float:
    """Keeps an angle between -180 and 180, the way getpos prints it."""
    return (angle + 180) % 360 - 180


def next_pitch(tried: list[tuple[float, float]], wanted: float) -> float:
    """Picks a pitch from the (pitch, distance) pairs tried so far."""
    pitch, reached = tried[-1]
    step = FIRST_STEP
    if len(tried) > 1 and reached != tried[-2][1] and pitch != tried[-2][0]:
        slope = (reached - tried[-2][1]) / (pitch - tried[-2][0])
        step = (wanted - reached) / slope
    step = max(-LARGEST_STEP, min(LARGEST_STEP, step))
    return max(STEEPEST, min(0.0, pitch + step))


def find_aim(
    thrower: Thrower, first: Throw, target: Spot, within: float, tries: int = 10
) -> Throw | None:
    """Corrects the first throw until it lands close enough to the target."""
    throw = replace(first, yaw=bearing(first.position, target))
    tried: list[tuple[float, float]] = []
    for _ in range(tries):
        landing = thrower(throw)
        if landing is None:
            return None
        if distance(landing, target) <= within:
            return throw
        off = bearing(throw.position, target) - bearing(throw.position, landing)
        tried.append((throw.pitch, distance(throw.position, landing)))
        throw = replace(
            throw,
            pitch=round(next_pitch(tried, distance(throw.position, target)), 2),
            yaw=round(turn(throw.yaw + turn(off)), 2),
        )
    return None


def worst_miss(
    thrower: Thrower, throw: Throw, target: Spot, error: float
) -> float | None:
    """Aims slightly wrong in four directions, the way a person would."""
    misses = []
    for pitch, yaw in ((error, 0), (-error, 0), (0, error), (0, -error)):
        landing = thrower(
            replace(throw, pitch=throw.pitch + pitch, yaw=throw.yaw + yaw)
        )
        if landing is None:
            return None
        misses.append(distance(landing, target))
    return max(misses)


def spawn_position(map_name: str, side: str, number: int) -> Point:
    path = LINEUPS / map_name.split("_", 1)[1] / "map.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for spawn in data["sides"][side]["spawns"]:
        if spawn["number"] == number:
            return spawn["x"], spawn["y"], spawn["z"]
    raise ValueError(f"{map_name} has no {side} spawn {number}")


def search(game: Game, args: argparse.Namespace) -> None:
    def thrower(throw: Throw) -> Point | None:
        landing = throw_smoke(game, throw)
        print(f"  pitch {throw.pitch:.2f} yaw {throw.yaw:.2f} landed at {landing}")
        return landing

    target = (args.land[0], args.land[1])
    position = spawn_position(args.map, args.side, args.spawn)
    for pitch in args.pitch:
        print(f"Starting at pitch {pitch}")
        first = Throw(position, pitch, 0, args.throw)
        found = find_aim(thrower, first, target, args.within)
        if found is None:
            print("  No aim found")
            continue
        miss = worst_miss(thrower, found, target, AIM_ERROR)
        print(f"Found: setang {found.pitch} {found.yaw} 0")
        if miss is None:
            print("A slightly wrong aim loses the smoke")
        else:
            print(f"An aim {AIM_ERROR} degrees off misses by up to {miss:.0f} units")


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.aim")
    parser.add_argument("map", help="such as de_mirage")
    parser.add_argument("side", choices=["T", "CT"])
    parser.add_argument("--spawn", type=int, required=True)
    parser.add_argument(
        "--land", type=float, nargs=2, required=True, metavar=("X", "Y")
    )
    parser.add_argument("--throw", choices=THROWS, default="jump")
    parser.add_argument("--within", type=float, default=40, help="units")
    parser.add_argument(
        "--pitch", type=float, nargs="+", default=[-50, -65], help="first tries"
    )
    args = parser.parse_args()
    try:
        with Game() as game:
            set_up(game)
            search(game, args)
    except (NotOffline, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
