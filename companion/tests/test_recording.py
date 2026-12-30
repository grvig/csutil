from pathlib import Path

from cs2_companion.recording import Recorder, read_recording
from cs2_companion.state import is_me
from tests.payloads import payload

REAL_ME = "76561198111111111"
REAL_FRIEND = "76561198222222222"


def test_recording_holds_nothing_private(tmp_path: Path) -> None:
    raw = payload(steamid=REAL_ME)
    raw["provider"]["steamid"] = REAL_ME
    raw["player"] |= {"name": "grvig", "clan": "my clan"}
    raw["map"]["team_ct"] = {"score": 3, "name": "team_grvig"}
    raw["auth"] = {"token": "secret"}
    raw["previously"] = {"player": {"steamid": REAL_FRIEND, "name": "friend"}}

    path = tmp_path / "data" / "match.jsonl"
    recorder = Recorder(path)
    recorder.record(raw)
    recorder.record(payload(steamid=REAL_FRIEND) | {"provider": raw["provider"]})
    recorder.close()

    text = path.read_text(encoding="utf-8")
    for private in (REAL_ME, REAL_FRIEND, "grvig", "my clan", "secret", "friend"):
        assert private not in text
    assert raw["auth"] == {"token": "secret"}

    playing, spectating = [entry[1] for entry in read_recording(path)]
    assert is_me(playing)
    assert not is_me(spectating)
