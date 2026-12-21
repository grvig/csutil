import pytest

from cs2_companion.state import MatchState, next_state
from tests.payloads import ME, TEAMMATE, payload, weapon

SMOKE = weapon("weapon_smokegrenade", "Grenade", ammo_reserve=1)
FLASHES = weapon("weapon_flashbang", "Grenade", ammo_reserve=2)
GLOCK = weapon("weapon_glock", "Pistol", ammo_clip=20, ammo_reserve=120)


def test_reads_a_freeze_time_payload() -> None:
    raw = payload(round_phase="freezetime", weapons=(GLOCK, SMOKE, FLASHES))
    assert next_state(MatchState(), raw) == MatchState(
        map="de_mirage",
        mode="competitive",
        side="T",
        phase="freezetime",
        grenades={"smoke": 1, "flash": 2},
    )


def test_grenade_being_thrown_is_not_carried() -> None:
    thrown = weapon("weapon_smokegrenade", "Grenade", ammo_reserve=0)
    raw = payload(weapons=(GLOCK, thrown, FLASHES))
    assert next_state(MatchState(), raw).grenades == {"flash": 2}


@pytest.mark.parametrize(
    ("map_phase", "expected"),
    [("warmup", "warmup"), ("intermission", "halftime"), ("gameover", "gameover")],
)
def test_map_phase_wins_over_round_phase(map_phase: str, expected: str) -> None:
    raw = payload(map_phase=map_phase, round_phase="over")
    assert next_state(MatchState(), raw).phase == expected


def test_spectated_teammate_does_not_change_my_state() -> None:
    alive = next_state(MatchState(), payload(weapons=(SMOKE,)))
    raw = payload(steamid=TEAMMATE, team="CT", weapons=(FLASHES,), bomb="planted")
    dead = next_state(alive, raw)
    assert dead.side == "T"
    assert dead.grenades == {"smoke": 1}
    assert dead.bomb == "planted"


def test_missing_player_keeps_my_side() -> None:
    alive = next_state(MatchState(), payload(team="CT"))
    assert next_state(alive, payload(steamid=None)).side == "CT"


def test_side_changes_after_halftime() -> None:
    first = next_state(MatchState(), payload(team="T"))
    half = next_state(first, payload(steamid=None, map_phase="intermission"))
    second = next_state(half, payload(steamid=ME, team="CT"))
    assert (half.side, second.side) == ("T", "CT")


def test_main_menu_and_new_map_clear_the_match() -> None:
    mirage = next_state(MatchState(), payload(team="T"))
    assert next_state(mirage, payload(map_name=None)) == MatchState()
    other = next_state(mirage, payload(map_name="de_nuke", steamid=None))
    assert other.side is None


def test_planted_bomb_clears_next_round() -> None:
    planted = next_state(MatchState(), payload(bomb="planted"))
    assert planted.bomb == "planted"
    assert next_state(planted, payload(round_phase="freezetime")).bomb is None
