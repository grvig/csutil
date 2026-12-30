from typing import Any, cast

import pytest

from lineup_tools import throw
from lineup_tools.game import Game
from lineup_tools.throw import Throw, throw_smoke

LANDING = (
    'L 12/16/2026 - 15:32:41: "me<0><[U:1:1]><TERRORIST>" '
    "threw smokegrenade [-1190 -620 -166]\n"
)


class FakeGame:
    """Keeps each group of commands that was sent together."""

    def __init__(self, log: str = LANDING) -> None:
        self.log = log
        self.sent: list[tuple[str, ...]] = []

    def run(self, *commands: str, wait: float = 0) -> str:
        self.sent.append(commands)
        return ""

    def read(self, seconds: float) -> str:
        return self.log


def smoke(game: FakeGame, kind: str, click: str = "left") -> Any:
    position = (1216, -211, -160)
    return throw_smoke(cast(Game, game), Throw(position, -60, -170.4, kind, click))


def test_reads_the_landing_from_the_server_log() -> None:
    game = FakeGame()
    assert smoke(game, "stand") == (-1190, -620, -166)
    assert ("setpos_exact 1216 -211 -160", "setang -60 -170.4 0") in game.sent


def test_turns_noclip_off_before_every_throw() -> None:
    game = FakeGame()
    smoke(game, "stand")
    teleport = ("setpos_exact 1216 -211 -160", "setang -60 -170.4 0")
    assert game.sent.index(("noclip 0",)) < game.sent.index(teleport)


def test_jump_and_release_are_sent_apart() -> None:
    game = FakeGame()
    smoke(game, "run jump")
    start = game.sent.index(("+attack",))
    assert game.sent[start:] == [
        ("+attack",),
        ("+forward",),
        ("+jump",),
        ("-attack",),
        ("-jump", "-forward", "-duck"),
    ]


def test_crouch_throw_with_both_buttons() -> None:
    game = FakeGame()
    smoke(game, "crouch", "both")
    start = game.sent.index(("+duck",))
    assert game.sent[start:] == [
        ("+duck",),
        ("+attack", "+attack2"),
        ("-attack", "-attack2"),
        ("-jump", "-forward", "-duck"),
    ]


def test_lost_smoke_is_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(throw, "FLIGHT_LIMIT", 0.01)
    assert smoke(FakeGame(log="nothing here"), "jump") is None


def test_refuses_a_throw_it_cannot_repeat() -> None:
    with pytest.raises(ValueError, match="walk"):
        smoke(FakeGame(), "walk")


def test_position_from_getpos_uses_the_command_getpos_prints() -> None:
    game = FakeGame()
    place = Throw((1216, -211, -100), -60, -170.4, "stand", from_getpos=True)
    throw_smoke(cast(Game, game), place)
    assert ("setpos 1216 -211 -100", "setang -60 -170.4 0") in game.sent
