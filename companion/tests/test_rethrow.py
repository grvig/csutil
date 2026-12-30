import json
from pathlib import Path
from typing import Any

import pytest

from lineup_tools.rethrow import as_throw, check, measure, run
from lineup_tools.throw import Point, Throw
from tests.test_validate import fake_map


def fake_lineup(**changes: Any) -> dict[str, Any]:
    [lineup] = fake_map(landing=[100, 0, -166], **changes)["lineups"]
    result: dict[str, Any] = lineup
    return result


def test_throws_from_the_saved_position() -> None:
    throw = Throw((1, 2, 3), -10.5, 90, "jump", "left", from_getpos=True)
    assert as_throw(fake_lineup()) == throw
    assert as_throw(fake_lineup(grenade="molotov")) is None
    assert as_throw(fake_lineup(throw="walk")) is None


def test_compares_with_the_saved_landing_place() -> None:
    lineup = fake_lineup()
    assert check(lineup, lambda _: (130, 40, -160)) == "lands, 50 units off"
    assert check(lineup, lambda _: (300, 0, -166)) == "MISSES by 200 units"
    assert check(lineup, lambda _: None) == "LOST"
    del lineup["landing"]
    assert check(lineup, lambda _: None) == "no landing place saved"


def test_two_throws_have_to_agree() -> None:
    places: list[Point | None] = [(0, 0, 0), (10, 0, 0), (0, 0, 0), (90, 0, 0), None]
    throws = iter([*places, (0, 0, 0)])
    assert measure(fake_lineup(), lambda _: next(throws)) == (0, 0, 0)
    assert measure(fake_lineup(), lambda _: next(throws)) is None
    assert measure(fake_lineup(), lambda _: next(throws)) is None


def test_saves_only_missing_places_when_asked(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "fake" / "map.json"
    path.parent.mkdir()
    data = fake_map()
    data["lineups"].append(fake_lineup(id="fake-t-measured"))
    path.write_text(json.dumps(data), encoding="utf-8")

    run(path, lambda _: (5, 6, 7), save=False)
    assert json.loads(path.read_text(encoding="utf-8")) == data
    run(path, lambda _: (5, 6, 7), save=True)
    first, second = json.loads(path.read_text(encoding="utf-8"))["lineups"]
    assert first["landing"] == [5, 6, 7]
    assert first["verified"] is False
    assert second["landing"] == [100, 0, -166]
    assert "MISSES by 95 units" in capsys.readouterr().out
