import re
from pathlib import Path

from cs2_companion.recording import read_recording
from cs2_companion.state import MatchState, next_state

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


def test_recordings_hold_no_tokens_or_real_ids() -> None:
    for path in FIXTURES.glob("*.jsonl"):
        text = path.read_text(encoding="utf-8")
        assert '"auth"' not in text
        ids = re.findall(r"7656\d{13}", text)
        assert ids
        assert all(steamid.startswith("765611900000000") for steamid in ids)
