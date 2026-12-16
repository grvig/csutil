import re
from pathlib import Path

from cs2_companion.recording import read_recording
from cs2_companion.state import MatchState, is_me, next_state

FIXTURES = Path(__file__).parent / "fixtures"


def test_handwritten_match_from_menu_to_game_over() -> None:
    state = MatchState()
    seen = []
    for _, payload in read_recording(FIXTURES / "handwritten_mirage.jsonl"):
        state = next_state(state, payload)
        seen.append((state.side, state.phase, state.bomb, state.grenades))
    assert seen == [
        (None, None, None, {}),
        ("T", "warmup", None, {}),
        ("T", "freezetime", None, {}),
        ("T", "freezetime", None, {"smoke": 1, "flash": 2}),
        ("T", "live", None, {"smoke": 1, "flash": 2}),
        ("T", "live", None, {"flash": 2}),
        ("T", "live", None, {"flash": 2}),
        ("T", "live", None, {"flash": 2}),
        ("T", "live", "planted", {"flash": 2}),
        ("T", "over", "exploded", {"flash": 2}),
        ("T", "freezetime", None, {"smoke": 1}),
        ("T", "live", None, {"smoke": 1}),
        ("T", "over", None, {"smoke": 1}),
        ("T", "halftime", None, {"smoke": 1}),
        ("CT", "freezetime", None, {}),
        ("CT", "live", None, {}),
        ("CT", "gameover", None, {}),
        (None, None, None, {}),
    ]


def test_real_match_from_menu_to_game_over() -> None:
    state = MatchState()
    seen: list[tuple[str | None, str | None, str | None]] = []
    for _, payload in read_recording(FIXTURES / "bots_mirage.jsonl"):
        state = next_state(state, payload)
        step = (state.side, state.phase, state.bomb)
        if not seen or seen[-1] != step:
            seen.append(step)
    assert seen == [
        (None, None, None),
        (None, "warmup", None),
        ("T", "freezetime", None),
        ("T", "live", None),
        ("T", "over", None),
        ("T", "freezetime", None),
        ("T", "live", None),
        ("T", "halftime", None),
        ("CT", "freezetime", None),
        ("CT", "live", None),
        ("CT", "live", "planted"),
        ("CT", "over", "exploded"),
        ("CT", "freezetime", None),
        ("CT", "live", None),
        ("CT", "live", "planted"),
        ("CT", "gameover", "exploded"),
        (None, None, None),
    ]


def test_real_grenades_are_counted() -> None:
    bought = {"smoke": 1, "flash": 2, "molotov": 1}
    state = MatchState()
    counts = []
    for _, payload in read_recording(FIXTURES / "bots_mirage.jsonl"):
        state = next_state(state, payload)
        if state.grenades not in counts:
            counts.append(state.grenades)
    assert counts == [{}, bought]


def test_real_spectating_keeps_my_state() -> None:
    state = MatchState()
    spectated = 0
    for _, payload in read_recording(FIXTURES / "bots_mirage.jsonl"):
        before = state
        state = next_state(state, payload)
        if "team" in payload.get("player", {}) and not is_me(payload):
            spectated += 1
            assert state.side == before.side
            assert state.grenades == before.grenades
    assert spectated > 0


def test_recordings_hold_no_tokens_or_real_ids() -> None:
    for path in FIXTURES.glob("*.jsonl"):
        text = path.read_text(encoding="utf-8")
        assert '"auth"' not in text
        ids = re.findall(r"7656\d{13}", text)
        assert ids
        assert all(steamid.startswith("765611900000000") for steamid in ids)
