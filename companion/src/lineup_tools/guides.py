"""Reads the map guides players share on the Steam Workshop.

A guide tells us which lineups exist. It is only a list to test: every lineup is
thrown, photographed and described again by us, and the guide is credited.

python -m lineup_tools.guides de_mirage

lists what the subscribed Workshop guides have for a map. With --workshop it reads the
guides from another folder, such as the one SteamCMD downloads to.
"""

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import keyvalues3

from cs2_companion.steam import find_cs2, steam_path

WORKSHOP = "workshop/content/730"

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


def plain_words(how: str) -> str:
    """Writes short forms out, such as JT. One guide spells crouch as croutch."""
    words = how.lower().replace("croutch", "crouch")
    words = re.sub(r"\b(left|right|middle)click", r"\1 click", words)
    words = re.sub(r"\bw jt\b", "w + jumpthrow", words)
    words = re.sub(r"\+forward\b", "w +", words)
    return re.sub(r"\bjt\b", "jumpthrow", words)


def read_click(how: str) -> str | None:
    """Returns None when the guide does not say which button to use."""
    words = plain_words(how)
    if "middle click" in words or "both click" in words:
        return "both"
    if "right click" in words:
        return "right"
    if "left click" in words:
        return "left"
    return None


def read_throw(how: str) -> str | None:
    """Returns None for a throw that needs more than one step, such as a run-up."""
    words = plain_words(how)
    if words.count("jumpthrow") > 1 or ("crouch" in words and "stand up" in words):
        return None
    jump = "jump" in words
    crouch = "crouch" in words
    walk = "walk" in words
    if "run" in words or "later than" in words or (jump and (crouch or walk)):
        return None
    if re.search(r"\bw \+", words):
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


def find_guides(workshop: Path, map_name: str) -> dict[str, list[GuideLineup]]:
    """Returns the lineups of each guide for the map, by Workshop id."""
    guides = {}
    for path in sorted(workshop.glob("*/*.txt")):
        if "MapAnnotationNode" not in path.read_text(encoding="utf-8"):
            continue
        guide_map, lineups = read_guide(path)
        if guide_map == map_name:
            guides[path.parent.name] = lineups
    return guides


def read_arguments(name: str) -> tuple[str, dict[str, list[GuideLineup]]]:
    """Reads the command line of a tool that works with guides."""
    parser = argparse.ArgumentParser(prog=f"lineup_tools.{name}")
    parser.add_argument("map", help="such as de_mirage")
    parser.add_argument("--workshop", type=Path, help="folder with a folder per guide")
    args = parser.parse_args()
    workshop = args.workshop
    if workshop is None:
        cs2_folder = find_cs2(steam_path())
        if cs2_folder is None:
            parser.error("CS2 was not found")
        workshop = cs2_folder.parents[1] / WORKSHOP
    guides = find_guides(workshop, args.map)
    if not guides:
        parser.exit(1, f"There is no guide for {args.map} in {workshop}\n")
    return args.map, guides


def describe(lineup: GuideLineup) -> str:
    x, y, z = lineup.position
    throw = read_throw(lineup.how) or "by hand"
    return (
        f"{lineup.grenade:8} {throw:9} {lineup.title or 'No title'}\n"
        f"    setpos_exact {x:.2f} {y:.2f} {z:.2f};"
        f"setang {lineup.pitch:.2f} {lineup.yaw:.2f} 0"
    )


def main() -> None:
    _, guides = read_arguments("guides")
    for guide, lineups in guides.items():
        print(f"Workshop guide {guide}, {len(lineups)} lineups")
        for lineup in lineups:
            print(describe(lineup))


if __name__ == "__main__":
    main()
