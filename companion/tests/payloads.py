"""Hand-written payloads for unit tests, shaped like the ones CS2 sends."""

from typing import Any

ME = "76561190000000001"
TEAMMATE = "76561190000000002"


def weapon(name: str, kind: str, **extra: Any) -> dict[str, Any]:
    return {"name": name, "paintkit": "default", "type": kind, **extra}


def payload(
    *,
    steamid: str | None = ME,
    team: str = "T",
    map_phase: str = "live",
    round_phase: str | None = "live",
    bomb: str | None = None,
    weapons: tuple[dict[str, Any], ...] = (),
    map_name: str | None = "de_mirage",
) -> dict[str, Any]:
    data: dict[str, Any] = {"provider": {"appid": 730, "steamid": ME}}
    if map_name is not None:
        data["map"] = {"mode": "competitive", "name": map_name, "phase": map_phase}
    if round_phase is not None:
        data["round"] = {"phase": round_phase}
        if bomb is not None:
            data["round"]["bomb"] = bomb
    if steamid is not None:
        data["player"] = {
            "steamid": steamid,
            "team": team,
            "activity": "playing",
            "weapons": {f"weapon_{i}": item for i, item in enumerate(weapons)},
        }
    return data
