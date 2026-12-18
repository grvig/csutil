from dataclasses import replace

from lineup_tools.guides import GuideLineup
from lineup_tools.throw import Throw
from lineup_tools.try_guide import as_throw, try_lineup

WINDOW = GuideLineup(
    title="Window",
    grenade="smoke",
    position=(0, 0, -168),
    pitch=-20,
    yaw=170,
    how="Left Click + Jumpthrow",
    landing=(-1000, 0, -168),
    within=80,
)


def test_smoke_becomes_a_throw_just_above_the_floor() -> None:
    assert as_throw(WINDOW) == Throw((0, 0, -164), -20, 170, "jump", "left")


def test_other_grenades_and_run_ups_are_left_for_a_person() -> None:
    assert as_throw(replace(WINDOW, grenade="flash")) is None
    assert as_throw(replace(WINDOW, landing=None)) is None
    assert as_throw(replace(WINDOW, how="Run to the box, Left Click")) is None
    assert try_lineup(replace(WINDOW, grenade="flash"), lambda _: None) == "try by hand"


def test_landing_is_compared_with_the_guide() -> None:
    assert try_lineup(WINDOW, lambda _: (-970, 40, -166)) == "works, 50 units off"
    assert try_lineup(WINDOW, lambda _: (-800, 0, -166)) == "misses by 200 units"
    assert try_lineup(WINDOW, lambda _: None) == "lost"
