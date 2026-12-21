"""Plays quick bot rounds and counts which spawns CS2 really uses.

python -m lineup_tools.count_spawns de_mirage --rounds 30

Needs the map loaded on a local server, in a CS2 started with
"-insecure -netconport 29000". CS2 only shuffles the spawns after a round that counts,
so restarting the same round would show the same spawn every time.
"""

import argparse
import json
import math
import re
import time
from collections import Counter
from typing import Any

from lineup_tools.game import Game, NotOffline
from lineup_tools.validate import LINEUPS

POSITION = re.compile(r"setpos_exact (-?[\d.]+) (-?[\d.]+) ")
DIED = re.compile(
    r"<BOT><(TERRORIST|CT)>\" \[(-?\d+) (-?\d+) -?\d+\] committed suicide"
)
SIDES = {"TERRORIST": "T", "CT": "CT"}
MATCH = [
    "sv_cheats 1",
    "log on",
    "sv_logecho 1",
    "mp_autokick 0",
    "mp_freezetime 3",
    "mp_round_restart_delay 1",
    "mp_ignore_round_win_conditions 0",
    "mp_maxrounds 400",
    "mp_halftime 0",
    "mp_match_can_clinch 0",
    "mp_autoteambalance 0",
    "mp_limitteams 0",
    # The round does not end while the player holds the bomb.
    "mp_give_player_c4 0",
    "bot_stop 1",
    "bot_quota_mode normal",
    "jointeam 2 1",
    "bot_quota 9",
    "mp_warmup_end",
]
BOTS = 9
# Players are placed right on a spawn, so more than this means they moved.
CLOSE = 8
ROUND_LIMIT = 25
# Round_Start is logged before the players are back on their spawns.
RESPAWN = 1.2

Spawns = dict[str, list[dict[str, Any]]]


def spawn_at(spawns: list[dict[str, Any]], x: float, y: float) -> int | None:
    for spawn in spawns:
        if math.hypot(x - spawn["x"], y - spawn["y"]) <= CLOSE:
            number: int = spawn["number"]
            return number
    return None


def next_round_started(text: str) -> bool:
    """A Round_Start before the Round_End is left over from the round before."""
    _, ended, after = text.partition('"Round_End"')
    return bool(ended) and '"Round_Start"' in after


def read_round(game: Game) -> list[tuple[str, float, float]]:
    """Returns the side and place of everyone. Killing the bots ends the round."""
    match = POSITION.search(game.run("getpos_exact"))
    if match is None:
        raise ValueError("CS2 did not print a position")
    places = [("T", float(match[1]), float(match[2]))]
    text = game.run(*["bot_kill all"] * (BOTS + 1), wait=0.5)
    for side, x, y in DIED.findall(text):
        places.append((SIDES[side], float(x), float(y)))
    end = time.monotonic() + ROUND_LIMIT
    while not next_round_started(text) and time.monotonic() < end:
        text += game.read(0.3)
    game.read(RESPAWN)
    return places


def count_spawns(
    game: Game, spawns: Spawns, rounds: int
) -> Counter[tuple[str, int | None]]:
    """Counts None for a place that is not one of the known spawns."""
    counts: Counter[tuple[str, int | None]] = Counter()
    for _ in range(rounds):
        for side, x, y in read_round(game):
            counts[side, spawn_at(spawns[side], x, y)] += 1
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.count_spawns")
    parser.add_argument("map", help="such as de_mirage")
    parser.add_argument("--rounds", type=int, default=30)
    args = parser.parse_args()

    path = LINEUPS / args.map.split("_", 1)[1] / "map.json"
    sides = json.loads(path.read_text(encoding="utf-8"))["sides"]
    spawns = {side: details["spawns"] for side, details in sides.items()}
    try:
        with Game() as game:
            game.run(*MATCH, wait=2)
            game.run("mp_restartgame 1", wait=4)
            counts = count_spawns(game, spawns, args.rounds)
    except (NotOffline, OSError) as error:
        parser.exit(1, f"{error}\n")
    for side in spawns:
        for spawn in spawns[side]:
            number = spawn["number"]
            count = counts[side, number]
            print(f"{side} spawn {number}, priority {spawn['priority']}: {count}")
        print(f"{side} somewhere else: {counts[side, None]}")


if __name__ == "__main__":
    main()
