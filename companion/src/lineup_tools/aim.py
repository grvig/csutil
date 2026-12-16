"""Finds an aim by throwing, looking at where it landed and correcting."""

import math
from collections.abc import Callable
from dataclasses import replace

from lineup_tools.throw import Point, Throw

FIRST_STEP = 2.0
LARGEST_STEP = 8.0
STEEPEST = -88.0

Thrower = Callable[[Throw], Point | None]
Spot = tuple[float, float]


def distance(start: Point | Spot, end: Point | Spot) -> float:
    return math.hypot(end[0] - start[0], end[1] - start[1])


def bearing(start: Point | Spot, end: Point | Spot) -> float:
    return math.degrees(math.atan2(end[1] - start[1], end[0] - start[0]))


def turn(angle: float) -> float:
    """Keeps an angle between -180 and 180, the way getpos prints it."""
    return (angle + 180) % 360 - 180


def next_pitch(tried: list[tuple[float, float]], wanted: float) -> float:
    """Picks a pitch from the (pitch, distance) pairs tried so far."""
    pitch, reached = tried[-1]
    step = FIRST_STEP
    if len(tried) > 1 and reached != tried[-2][1] and pitch != tried[-2][0]:
        slope = (reached - tried[-2][1]) / (pitch - tried[-2][0])
        step = (wanted - reached) / slope
    step = max(-LARGEST_STEP, min(LARGEST_STEP, step))
    return max(STEEPEST, min(0.0, pitch + step))


def find_aim(
    thrower: Thrower, first: Throw, target: Spot, within: float, tries: int = 10
) -> Throw | None:
    """Corrects the first throw until it lands close enough to the target."""
    throw = replace(first, yaw=bearing(first.position, target))
    tried: list[tuple[float, float]] = []
    for _ in range(tries):
        landing = thrower(throw)
        if landing is None:
            return None
        if distance(landing, target) <= within:
            return throw
        off = bearing(throw.position, target) - bearing(throw.position, landing)
        tried.append((throw.pitch, distance(throw.position, landing)))
        throw = replace(
            throw,
            pitch=round(next_pitch(tried, distance(throw.position, target)), 2),
            yaw=round(turn(throw.yaw + turn(off)), 2),
        )
    return None


def worst_miss(
    thrower: Thrower, throw: Throw, target: Spot, error: float
) -> float | None:
    """Aims slightly wrong in four directions, the way a person would."""
    misses = []
    for pitch, yaw in ((error, 0), (-error, 0), (0, error), (0, -error)):
        landing = thrower(
            replace(throw, pitch=throw.pitch + pitch, yaw=throw.yaw + yaw)
        )
        if landing is None:
            return None
        misses.append(distance(landing, target))
    return max(misses)
