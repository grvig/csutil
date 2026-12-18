from pathlib import Path

import pytest

from lineup_tools.guides import read_click, read_guide, read_throw

HEADER = (
    "<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} "
    "format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} -->\n"
)


def node(number: int, kind: str, title: str, how: str, extra: str) -> str:
    return f"""
    MapAnnotationNode{number} =
    {{
        Type = "grenade"
        SubType = "{kind}"
        Position = [ {number}.5, -20.0, 30.0 ]
        Angles = [ -12.5, 170.0, 0.0 ]
        Title = {{ Text = "{title}" }}
        Desc = {{ Text = "{how}" }}
        {extra}
    }}"""


@pytest.fixture
def guide(tmp_path: Path) -> Path:
    nodes = [
        node(0, "main", "Window", "Stand", 'Id = "a"\nGrenadeType = "smoke"'),
        node(1, "aim_target", "", "Left  Click", 'Id = "b"\nMasterNodeId = "a"'),
        node(
            2,
            "destination",
            "",
            "",
            'Id = "c"\nMasterNodeId = "a"\nDistanceThreshold = 80.0',
        ),
        node(3, "main", "No aim", "Stand", 'Id = "d"\nGrenadeType = "flash"'),
    ]
    path = tmp_path / "guide.txt"
    text = f'{HEADER}{{\n    MapName = "de_fake"{"".join(nodes)}\n}}\n'
    path.write_text(text, encoding="utf-8")
    return path


def test_joins_the_parts_of_a_lineup(guide: Path) -> None:
    map_name, [lineup] = read_guide(guide)
    assert map_name == "de_fake"
    assert lineup.title == "Window"
    assert lineup.grenade == "smoke"
    assert lineup.position == (0.5, -20, 30)
    assert (lineup.pitch, lineup.yaw) == (-12.5, 170)
    assert lineup.how == "Left Click"
    assert lineup.landing == (2.5, -20, 30)
    assert lineup.within == 80


@pytest.mark.parametrize(
    ("how", "throw", "click"),
    [
        ("Left Click", "stand", "left"),
        ("Aim at the roof, Left Click + Jumpthrow", "jump", "left"),
        ("W + Left Click + Jumpthrow", "run jump", "left"),
        ("W + Left Click", "run", "left"),
        ("Aim here, crouch + Left Click", "crouch", "left"),
        ("Middle Click + Jumpthrow", "jump", "both"),
        ("Run until you reach the shadow, Left Click + Jumpthrow", None, "left"),
        ("Shift walk for half a second, Left Click + Jumpthrow", None, "left"),
        ("Aim while crouched, Left Click + Jumpthrow", None, "left"),
        ("", "stand", None),
    ],
)
def test_reads_how_it_is_thrown(how: str, throw: str | None, click: str | None) -> None:
    assert read_throw(how) == throw
    assert read_click(how) == click
