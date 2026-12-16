import math

import pytest

from lineup_tools.aim import (
    distance,
    find_aim,
    spawn_position,
    turn,
    worst_miss,
)
from lineup_tools.throw import Point, Throw

SPAWN = (1216.0, -211.0, -144.0)
WINDOW = (-1190.0, -620.0)


class OpenField:
    """Throws without walls or bounces, pulled a little to one side."""

    def __init__(self, pull: float = 3) -> None:
        self.pull = pull
        self.thrown = 0

    def __call__(self, throw: Throw) -> Point:
        self.thrown += 1
        pitch = math.radians(-throw.pitch)
        yaw = math.radians(throw.yaw + self.pull)
        up = 675 * math.sin(pitch) + 376
        reach = 675 * math.cos(pitch) * 2 * up / 320
        x, y, z = throw.position
        return x + reach * math.cos(yaw), y + reach * math.sin(yaw), z


def lost(throw: Throw) -> None:
    return None


@pytest.mark.parametrize("pitch", [-15, -55, -70])
def test_finds_an_aim_that_lands_on_the_target(pitch: float) -> None:
    field = OpenField()
    target = (-700.0, -540.0)
    found = find_aim(field, Throw(SPAWN, pitch, 0, "jump"), target, within=10)
    assert found is not None
    assert distance(field(found), target) <= 10
    assert field.thrown < 10


def test_gives_up_on_a_target_out_of_reach() -> None:
    field = OpenField()
    first = Throw(SPAWN, -45, 0, "jump")
    assert find_aim(field, first, (-9000, -600), within=10, tries=6) is None
    assert field.thrown == 6


def test_gives_up_when_the_smoke_is_lost() -> None:
    first = Throw(SPAWN, -45, 0, "jump")
    assert find_aim(lost, first, WINDOW, within=10) is None
    assert worst_miss(lost, first, WINDOW, error=0.5) is None


def test_worst_miss_grows_with_a_worse_aim() -> None:
    field = OpenField(pull=0)
    throw = Throw(SPAWN, -60, 180, "jump")
    target = field(throw)[:2]
    small = worst_miss(field, throw, target, error=0.2)
    large = worst_miss(field, throw, target, error=1)
    assert small is not None
    assert large is not None
    assert 0 < small < large


def test_angles_stay_in_the_range_getpos_uses() -> None:
    assert turn(190) == -170
    assert turn(-181) == 179
    assert turn(90) == 90


def test_spawn_position_comes_from_the_map_data() -> None:
    assert spawn_position("de_mirage", "T", 10) == (1296, -352, -144)
    with pytest.raises(ValueError, match="99"):
        spawn_position("de_mirage", "T", 99)
