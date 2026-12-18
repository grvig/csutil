"""Reads the map guides players share on the Steam Workshop.

A guide tells us which lineups exist. It is only a list to test: every lineup is
thrown, photographed and described again by us, and the guide is credited.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import keyvalues3

Point = tuple[float, float, float]


@dataclass(frozen=True)
class GuideLineup:
    title: str
    grenade: str
    position: Point
    pitch: float
    yaw: float
    how: str
    landing: Point | None
    # How far from the landing place the guide still counts as a hit.
    within: float


def read_click(how: str) -> str | None:
    """Returns None when the guide does not say which button to use."""
    words = how.lower()
    if "middle click" in words or "both click" in words:
        return "both"
    if "right click" in words:
        return "right"
    if "left click" in words:
        return "left"
    return None


def read_throw(how: str) -> str | None:
    """Returns None for a throw that needs more than one step, such as a run-up."""
    words = how.lower()
    jump = "jump" in words
    crouch = "crouch" in words
    walk = "walk" in words
    if "run" in words or "later than" in words or (jump and (crouch or walk)):
        return None
    if "w + " in words:
        if jump:
            return "run jump"
        return "run"
    if jump:
        return "jump"
    if crouch:
        return "crouch"
    if walk:
        return "walk"
    return "stand"


def text_of(node: dict[str, Any], name: str) -> str:
    return " ".join(str(node[name]["Text"]).split())


def point(values: list[float]) -> Point:
    x, y, z = values
    return x, y, z


def read_guide(path: Path) -> tuple[str, list[GuideLineup]]:
    """Returns the map name and the lineups.

    A lineup is spread over a place to stand, an aim and usually a landing place.
    The last two name the first one as their master.
    """
    data = keyvalues3.read(str(path)).value
    parts: dict[tuple[str, str], dict[str, Any]] = {}
    places = []
    for node in data.values():
        if not isinstance(node, dict) or node.get("Type") != "grenade":
            continue
        if node["SubType"] == "main":
            places.append(node)
        else:
            parts[node["SubType"], node["MasterNodeId"]] = node

    lineups = []
    for place in places:
        aim = parts.get(("aim_target", place["Id"]))
        if aim is None:
            continue
        landing = None
        within = 0.0
        destination = parts.get(("destination", place["Id"]))
        if destination is not None:
            landing = point(destination["Position"])
            within = destination["DistanceThreshold"]
        lineups.append(
            GuideLineup(
                title=text_of(aim, "Title") or text_of(place, "Title"),
                grenade=place["GrenadeType"],
                position=point(place["Position"]),
                pitch=aim["Angles"][0],
                yaw=aim["Angles"][1],
                how=text_of(aim, "Desc"),
                landing=landing,
                within=within,
            )
        )
    return data["MapName"], lineups
