import json
from dataclasses import replace
from pathlib import Path

from lineup_tools.measure import Thrower, measure, measure_guides, middle_aim
from lineup_tools.throw import Point, Throw
from tests.test_try_guide import WINDOW

LANDING = (-990.0, 0.0, -168.0)


def lands_between(low: float, high: float, left: float, right: float) -> Thrower:
    """Smokes land only while the aim is inside this window around -20, 170."""

    def thrower(throw: Throw) -> Point | None:
        if low <= throw.pitch + 20 <= high and right <= throw.yaw - 170 <= left:
            return LANDING
        return (0.0, 0.0, 0.0)

    return thrower


def aim_after(low: float, high: float, left: float, right: float) -> tuple[float, ...]:
    throw = Throw((0, 0, 0), -20, 170, "jump")
    thrower = lands_between(low, high, left, right)
    aim = middle_aim(throw, thrower, LANDING)
    return aim.pitch, aim.yaw


def test_aims_at_the_middle_of_what_lands() -> None:
    assert aim_after(-1, 1, 1, -1) == (-20, 170)
    assert aim_after(-0.1, 1, 0.5, -0.1) == (-19.6, 170.2)
    assert aim_after(-1, 0.1, 0.1, -1) == (-20.4, 169.6)


def test_another_floor_is_another_place() -> None:
    throw = Throw((0, 0, 0), -20, 170, "jump")
    roof = (LANDING[0], LANDING[1], 100.0)
    landings = iter([LANDING, roof, *[LANDING] * 6])
    # Down reaches one step and up two, so the middle is a little higher.
    assert middle_aim(throw, lambda _: next(landings), LANDING).pitch == -20.2


def test_says_why_there_is_no_result() -> None:
    assert measure(replace(WINDOW, grenade="flash"), lambda _: None) == "try by hand"
    assert measure(WINDOW, lambda _: None) == "lost"
    assert measure(WINDOW, lambda _: (0, 0, -168)) == "misses by 1000 units"


def test_saves_each_smoke_once(tmp_path: Path) -> None:
    path = tmp_path / "measured" / "de_fake.jsonl"
    thrown: list[Throw] = []

    def thrower(throw: Throw) -> Point | None:
        thrown.append(throw)
        return LANDING

    guides = {"123": [WINDOW, replace(WINDOW, title="Flash", grenade="flash")]}
    measure_guides(guides, thrower, path)
    count = len(thrown)
    measure_guides(guides, thrower, path)
    assert len(thrown) == count
    [line] = path.read_text("utf-8").splitlines()
    saved = json.loads(line)
    assert saved["guide"] == "123"
    assert saved["angle"] == [-20, 170]
    assert saved["landing"] == list(LANDING)
