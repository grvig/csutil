"""Throws smokes on a local offline server and reads where they land."""

import re
import time
from dataclasses import dataclass

from lineup_tools.game import Game

# The server log has one line per smoke, with the place where it went off.
LANDED = re.compile(r"threw smokegrenade \[(-?\d+) (-?\d+) (-?\d+)\]")
PRACTICE = [
    "sv_cheats 1",
    "cl_allow_multi_input_binds 1",
    "bot_kick",
    "mp_freezetime 0",
    "mp_roundtime 60",
    "mp_roundtime_defuse 60",
    "mp_ignore_round_win_conditions 1",
    "log on",
    "sv_logecho 1",
    "mp_logdetail_items 1",
    "mp_warmup_end",
]
THROWS = ["stand", "crouch", "jump", "run jump"]
BUTTONS = {"left": ["attack"], "right": ["attack2"], "both": ["attack", "attack2"]}
# Seconds between key presses. CS2 ignores a throw when the jump and the release
# arrive together, because it takes them for a banned bind.
KEY_GAP = 0.05
PIN_PULLED = 0.8
FLIGHT_LIMIT = 15

Point = tuple[float, float, float]


@dataclass(frozen=True)
class Throw:
    # Where the feet are, or with from_getpos what getpos printed, which is higher up.
    # A position below the floor leaves the player stuck.
    position: Point
    pitch: float
    yaw: float
    kind: str
    click: str = "left"
    from_getpos: bool = False


def set_up(game: Game) -> None:
    game.run(*PRACTICE, wait=6)


def release(game: Game, throw: Throw) -> None:
    if throw.kind == "run jump":
        game.run("+forward", wait=KEY_GAP)
    if "jump" in throw.kind:
        game.run("+jump", wait=KEY_GAP)
    game.run(*(f"-{button}" for button in BUTTONS[throw.click]), wait=0.2)
    game.run("-jump", "-forward", "-duck", wait=0)


def read_landing(game: Game) -> Point | None:
    text = ""
    end = time.monotonic() + FLIGHT_LIMIT
    while time.monotonic() < end:
        text += game.read(0.1)
        match = LANDED.search(text)
        if match is not None:
            x, y, z = match.groups()
            return float(x), float(y), float(z)
    return None


def throw_smoke(game: Game, throw: Throw) -> Point | None:
    """Returns where the smoke went off, or None if it never did."""
    if throw.kind not in THROWS:
        raise ValueError(f"Cannot throw with {throw.kind}")
    x, y, z = throw.position
    setpos = "setpos_exact"
    if throw.from_getpos:
        setpos = "setpos"
    game.run("give weapon_smokegrenade", wait=0.3)
    game.run("slot8", wait=0.9)
    # CS2 turns noclip on for a player placed inside a wall, and leaves it on.
    game.run("noclip 0", wait=0)
    game.run(f"{setpos} {x} {y} {z}", f"setang {throw.pitch} {throw.yaw} 0", wait=0.6)
    if throw.kind == "crouch":
        game.run("+duck", wait=0.5)
    game.run(*(f"+{button}" for button in BUTTONS[throw.click]), wait=PIN_PULLED)
    release(game, throw)
    return read_landing(game)
