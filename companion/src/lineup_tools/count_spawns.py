"""Restarts a round many times and counts which spawns CS2 really uses.

python -m lineup_tools.count_spawns de_mirage T --rounds 50

Needs the map loaded on a local server, in a CS2 started with
"-insecure -netconport 29000". Keep the bots, so the team is full like in a match.
"""

import argparse
import json
import math
import re
from collections import Counter
from typing import Any

from lineup_tools.game import Game, NotOffline
from lineup_tools.validate import LINEUPS

POSITION = re.compile(r"setpos_exact (-?[\d.]+) (-?[\d.]+) ")
TEAM = {"T": 2, "CT": 3}
# Players are placed right on a spawn, so more than this means they moved.
CLOSE = 8
RESTART_TIME = 3


def spawn_at(spawns: list[dict[str, Any]], x: float, y: float) -> int | None:
    for spawn in spawns:
        if math.hypot(x - spawn["x"], y - spawn["y"]) <= CLOSE:
            number: int = spawn["number"]
            return number
    return None


def count_spawns(
    game: Game, spawns: list[dict[str, Any]], rounds: int
) -> Counter[int | None]:
    """Counts None for a place that is not one of the known spawns."""
    counts: Counter[int | None] = Counter()
    for _ in range(rounds):
        game.run("mp_restartgame 1", wait=RESTART_TIME)
        match = POSITION.search(game.run("getpos_exact"))
        if match is None:
            raise ValueError("CS2 did not print a position")
        x, y = match.groups()
        counts[spawn_at(spawns, float(x), float(y))] += 1
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.count_spawns")
    parser.add_argument("map", help="such as de_mirage")
    parser.add_argument("side", choices=["T", "CT"])
    parser.add_argument("--rounds", type=int, default=50)
    args = parser.parse_args()

    path = LINEUPS / args.map.split("_", 1)[1] / "map.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    spawns = data["sides"][args.side]["spawns"]
    try:
        with Game() as game:
            game.run("sv_cheats 1", f"jointeam {TEAM[args.side]} 1", wait=1)
            counts = count_spawns(game, spawns, args.rounds)
    except (NotOffline, OSError) as error:
        parser.exit(1, f"{error}\n")
    for spawn in spawns:
        number = spawn["number"]
        print(f"spawn {number}, priority {spawn['priority']}: {counts[number]}")
    print(f"somewhere else: {counts[None]}")


if __name__ == "__main__":
    main()
