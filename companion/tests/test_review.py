import json
from pathlib import Path
from typing import cast

from lineup_tools.game import Game
from lineup_tools.review import ask, review, unverified
from tests.test_validate import fake_map


class FakeGame:
    """Answers in the chat with one letter after another."""

    def __init__(self, answers: str) -> None:
        self.answers = iter(answers)
        self.sent: list[str] = []

    def run(self, *commands: str, wait: float = 0) -> str:
        self.sent += commands
        return ""

    def read(self, seconds: float) -> str:
        return f'"Me<0><[U:1:1]><TERRORIST>" say "{next(self.answers)}"\n'


def save_map(folder: Path) -> Path:
    data = fake_map()
    [first] = data["lineups"]
    data["lineups"].append(first | {"id": "fake-ct-window", "side": "CT"})
    data["lineups"].append(first | {"id": "fake-t-done", "verified": True})
    path = folder / "fake" / "map.json"
    path.parent.mkdir()
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_lists_only_what_is_left(tmp_path: Path) -> None:
    path = save_map(tmp_path)
    ids = [lineup["id"] for lineup in unverified(path, None)]
    assert ids == ["fake-t-window-spawn-1", "fake-ct-window"]
    assert len(unverified(path, "CT")) == 1


def test_marks_only_what_landed(tmp_path: Path) -> None:
    path = save_map(tmp_path)
    game = FakeGame("rny")
    landed = review(cast(Game, game), unverified(path, None), tmp_path)
    assert landed == ["fake-ct-window"]
    left = [lineup["id"] for lineup in unverified(path, None)]
    assert left == ["fake-t-window-spawn-1"]
    assert game.sent.count("setpos 1 2 3") == 3


def test_stops_when_asked(tmp_path: Path) -> None:
    path = save_map(tmp_path)
    assert review(cast(Game, FakeGame("q")), unverified(path, None), tmp_path) == []
    assert len(unverified(path, None)) == 2


def test_other_chat_is_not_an_answer() -> None:
    game = FakeGame(["yes, maybe", "Y"])  # type: ignore[arg-type]
    assert ask(cast(Game, game)) == "y"


class FakeThrows(FakeGame):
    def __init__(self, *lines: str) -> None:
        super().__init__("")
        self.lines = iter(lines)

    def read(self, seconds: float) -> str:
        return next(self.lines)


def test_says_how_far_off_each_smoke_landed() -> None:
    game = FakeThrows(
        '"Me<0>" threw smokegrenade [130 40 -166]\n',
        "nothing new",
        '"Me<0>" threw smokegrenade [100 0 -166]\n"Me<0>" say "y"\n',
    )
    assert ask(cast(Game, game), [100, 0, -166]) == "y"
    assert game.sent == [
        'say "Landed 50 units from the measured place"',
        'say "Landed 0 units from the measured place"',
    ]
