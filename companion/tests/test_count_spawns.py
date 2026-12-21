from collections import Counter
from typing import cast

import pytest

from lineup_tools.count_spawns import count_spawns, next_round_started, spawn_at
from lineup_tools.game import Game

SPAWNS = [{"number": 1, "x": 1136, "y": 32}, {"number": 2, "x": 1296, "y": 32}]
# The player is in these lines too, but has no <BOT>.
DEATHS = (
    '"Ann<2><BOT><TERRORIST>" [1296 32 -143] committed suicide with "world"\n'
    '"Bo<3><BOT><CT>" [-1720 -1896 -268] committed suicide with "world"\n'
)


class FakeGame:
    def __init__(self, places: list[str]) -> None:
        self.places = iter(places)

    def run(self, *commands: str, wait: float = 0) -> str:
        if commands == ("getpos_exact",):
            return next(self.places)
        return DEATHS

    def read(self, seconds: float) -> str:
        return 'World triggered "Round_End"\nWorld triggered "Round_Start"'


def place(x: float, y: float) -> str:
    return f"setpos_exact {x:.6f} {y:.6f} -163.968750;setang_exact 0.0 180.0 0.0\n"


def test_finds_the_spawn_under_the_player() -> None:
    assert spawn_at(SPAWNS, 1296.4, 31.2) == 2
    assert spawn_at(SPAWNS, 1216, 32) is None


def test_counts_the_player_and_the_bots() -> None:
    game = FakeGame([place(1136, 32), place(0, 0)])
    ct = [{"number": 4, "x": -1720, "y": -1896}]
    counts = count_spawns(cast(Game, game), {"T": SPAWNS, "CT": ct}, rounds=2)
    assert counts == Counter({("T", 1): 1, ("T", 2): 2, ("T", None): 1, ("CT", 4): 2})


def test_stops_when_there_is_no_position() -> None:
    with pytest.raises(ValueError, match="position"):
        count_spawns(cast(Game, FakeGame([""])), {"T": SPAWNS}, rounds=1)


def test_waits_for_the_round_after_the_end() -> None:
    assert not next_round_started('"Round_Start"\n"Round_End"\n')
    assert next_round_started('"Round_Start"\n"Round_End"\n"Round_Start"\n')
