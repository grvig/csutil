"""Goes through the unverified lineups of a map, so you can throw each one by hand.

python -m lineup_tools.review de_mirage

Needs the map loaded on a local server, in a CS2 started with
"-insecure -netconport 29000". You are placed at a lineup with the grenade in hand.
Throw it yourself. For a smoke that was measured, the chat says how far from that place
it landed. Then answer in the game chat:

y  it landed, mark the lineup as verified
n  it did not land, leave it and go on
r  go back to the spot and try again
q  stop
"""

import argparse
import json
import re
from pathlib import Path
from typing import Any

from lineup_tools.aim import distance
from lineup_tools.game import Game, NotOffline
from lineup_tools.throw import LANDED, set_up
from lineup_tools.validate import LINEUPS
from lineup_tools.verify import set_verified

ANSWER = re.compile(r'" say(?:_team)? "([ynrq])"', re.IGNORECASE)
# Shows where the grenade goes in a small picture, and its path for a few seconds.
CAMERA = [
    "sv_grenade_trajectory_prac_pipreview 1",
    "sv_grenade_trajectory_prac_trailtime 8",
]
# The console name of each grenade and the key that takes it in hand.
GRENADES = {
    "smoke": ("weapon_smokegrenade", "slot8"),
    "flash": ("weapon_flashbang", "slot7"),
    "he": ("weapon_hegrenade", "slot6"),
    "molotov": ("weapon_molotov", "slot10"),
    "decoy": ("weapon_decoy", "slot9"),
}


def unverified(path: Path, side: str | None) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    found = []
    for lineup in data["lineups"]:
        if not lineup["verified"] and side in (None, lineup["side"]):
            found.append(lineup)
    return found


def place(game: Game, lineup: dict[str, Any]) -> None:
    """Stands the player at the lineup with only the aim still to be checked."""
    weapon, slot = GRENADES[lineup["grenade"]]
    x, y, z = lineup["position"]
    pitch, yaw = lineup["angle"]
    game.run(f"give {weapon}", wait=0.3)
    game.run(slot, "noclip 0", f"setpos {x} {y} {z}", f"setang {pitch} {yaw} 0")


def ask(game: Game, landing: list[float] | None = None) -> str:
    """Waits for an answer in the chat, and says how far off each smoke landed."""
    text = ""
    told = 0
    while True:
        text += game.read(0.5)
        smokes = LANDED.findall(text)
        if landing is not None and len(smokes) > told:
            told = len(smokes)
            x, y, _ = smokes[-1]
            miss = distance((float(x), float(y)), (landing[0], landing[1]))
            game.run(f'say "Landed {miss:.0f} units from the measured place"')
        match = ANSWER.search(text)
        if match is not None:
            return match[1].lower()


def review(game: Game, lineups: list[dict[str, Any]], folder: Path) -> list[str]:
    """Returns the ids that were marked as verified."""
    landed = []
    for number, lineup in enumerate(lineups, start=1):
        print(f"{number}/{len(lineups)} {lineup['id']}\n    {lineup['instructions']}")
        game.run(f'say "{number}/{len(lineups)} {lineup["target"]}, {lineup["throw"]}"')
        game.run(f'say "{lineup["instructions"]}"')
        answer = "r"
        while answer == "r":
            place(game, lineup)
            answer = ask(game, lineup.get("landing"))
        if answer == "q":
            break
        if answer == "y":
            set_verified(folder, lineup["id"], verified=True)
            landed.append(lineup["id"])
    return landed


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.review")
    parser.add_argument("map", help="such as de_mirage")
    parser.add_argument("--side", choices=["T", "CT"])
    args = parser.parse_args()
    path = LINEUPS / args.map.split("_", 1)[1] / "map.json"
    lineups = unverified(path, args.side)
    if not lineups:
        parser.exit(0, "Every lineup is verified\n")
    try:
        with Game() as game:
            set_up(game)
            game.run(*CAMERA)
            print("Throw it, then type y, n, r or q in the game chat")
            game.run('say "y = landed, n = missed, r = retry, q = quit"')
            landed = review(game, lineups, LINEUPS)
    except (NotOffline, OSError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Marked {len(landed)} of {len(lineups)} as verified")


if __name__ == "__main__":
    main()
