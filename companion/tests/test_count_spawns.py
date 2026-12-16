from collections import Counter
from typing import cast

import pytest

from lineup_tools.count_spawns import count_spawns, spawn_at
from lineup_tools.game import Game

SPAWNS = [{"number": 1, "x": 1136, "y": 32}, {"number": 2, "x": 1296, "y": 32}]


class FakeGame:
    def __init__(self, places: list[str]) -> None:
        self.places = iter(places)

    def run(self, *commands: str, wait: float = 0) -> str:
        if commands == ("getpos_exact",):
            return next(self.places)
        return ""


def place(x: float, y: float) -> str:
    return f"setpos_exact {x:.6f} {y:.6f} -163.968750;setang_exact 0.0 180.0 0.0\n"


def test_finds_the_spawn_under_the_player() -> None:
    assert spawn_at(SPAWNS, 1296.4, 31.2) == 2
    assert spawn_at(SPAWNS, 1216, 32) is None


def test_counts_every_round() -> None:
    game = FakeGame([place(1136, 32), place(1296, 32), place(1136, 32), place(0, 0)])
    counts = count_spawns(cast(Game, game), SPAWNS, rounds=4)
    assert counts == Counter({1: 2, 2: 1, None: 1})


def test_stops_when_there_is_no_position() -> None:
    with pytest.raises(ValueError, match="position"):
        count_spawns(cast(Game, FakeGame([""])), SPAWNS, rounds=1)
