"""Turns raw GSI payloads into the small state the phone needs."""

from dataclasses import dataclass, field, replace
from typing import Any

GRENADES = {
    "weapon_smokegrenade": "smoke",
    "weapon_flashbang": "flash",
    "weapon_hegrenade": "he",
    "weapon_molotov": "molotov",
    "weapon_incgrenade": "molotov",
    "weapon_decoy": "decoy",
}

# These map phases matter more than whatever round phase is sent with them.
MAP_PHASES = {
    "warmup": "warmup",
    "intermission": "halftime",
    "gameover": "gameover",
}


@dataclass(frozen=True)
class MatchState:
    map: str | None = None
    mode: str | None = None
    side: str | None = None
    phase: str | None = None
    bomb: str | None = None
    grenades: dict[str, int] = field(default_factory=dict)


def section(payload: dict[str, Any], name: str) -> dict[str, Any]:
    value = payload.get(name)
    if isinstance(value, dict):
        return value
    return {}


def read_phase(payload: dict[str, Any]) -> str | None:
    map_phase = section(payload, "map").get("phase")
    if map_phase in MAP_PHASES:
        return MAP_PHASES[map_phase]
    return section(payload, "round").get("phase")


def read_grenades(player: dict[str, Any]) -> dict[str, int]:
    grenades: dict[str, int] = {}
    for weapon in section(player, "weapons").values():
        kind = GRENADES.get(weapon.get("name"))
        count = int(weapon.get("ammo_reserve", 1))
        # The grenade being thrown shows 0 until it leaves the hand.
        if kind is not None and count > 0:
            grenades[kind] = grenades.get(kind, 0) + count
    return grenades


def is_me(payload: dict[str, Any]) -> bool:
    """False while spectating, when the player section describes a teammate."""
    my_id = section(payload, "provider").get("steamid")
    return my_id is not None and section(payload, "player").get("steamid") == my_id


def next_state(previous: MatchState, payload: dict[str, Any]) -> MatchState:
    match = section(payload, "map")
    name = match.get("name")
    if name is None:
        return MatchState()
    if name != previous.map:
        previous = MatchState()
    state = replace(
        previous,
        map=name,
        mode=match.get("mode"),
        phase=read_phase(payload),
        bomb=section(payload, "round").get("bomb"),
    )
    if not is_me(payload):
        return state
    player = section(payload, "player")
    side = player.get("team", previous.side)
    return replace(state, side=side, grenades=read_grenades(player))
