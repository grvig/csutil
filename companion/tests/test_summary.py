from cs2_companion.state import MatchState
from lineup_tools.summary import describe_state, summarize
from tests.payloads import payload, weapon


def test_lists_modes_gaps_and_changes() -> None:
    smoke = weapon("weapon_smokegrenade", "Grenade", ammo_reserve=1)
    entries = [
        (0.0, payload(map_name=None)),
        (5.0, payload(round_phase="freezetime")),
        (20.5, payload(round_phase="freezetime")),
        (65.0, payload(weapons=(smoke,))),
        (70.0, payload(weapons=(smoke,), bomb="planted")),
    ]
    assert summarize(entries) == [
        "5 posts in 1:10, at most 44.5 seconds apart",
        "de_mirage, mode competitive: 4 posts",
        "  0:05 de_mirage, competitive, T, freezetime",
        "  1:05 de_mirage, competitive, T, live, 1 smoke",
        "  1:10 de_mirage, competitive, T, live, bomb planted, 1 smoke",
    ]


def test_empty_recording() -> None:
    assert summarize([]) == ["0 posts in 0:00, at most 0.0 seconds apart"]
    assert describe_state(MatchState()) == "no match"
