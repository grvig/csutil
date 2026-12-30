import json
from pathlib import Path

import pytest

from lineup_tools import verify
from lineup_tools.verify import set_verified
from tests.test_validate import fake_map

LINEUP = "fake-t-window-spawn-1"


@pytest.fixture
def map_file(tmp_path: Path) -> Path:
    path = tmp_path / "fake" / "map.json"
    path.parent.mkdir()
    path.write_text(json.dumps(fake_map()), encoding="utf-8")
    return path


def is_verified(map_file: Path) -> bool:
    [lineup] = json.loads(map_file.read_text(encoding="utf-8"))["lineups"]
    return lineup["verified"] is True


def test_marks_one_lineup(map_file: Path) -> None:
    lineups = map_file.parents[1]
    assert set_verified(lineups, LINEUP, verified=True)
    assert is_verified(map_file)
    assert set_verified(lineups, LINEUP, verified=False)
    assert not is_verified(map_file)
    assert not set_verified(lineups, "unknown", verified=True)


def test_asks_first(map_file: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(verify, "LINEUPS", map_file.parents[1])
    monkeypatch.setattr("sys.argv", ["verify", LINEUP])
    monkeypatch.setattr("builtins.input", lambda _: "n")
    with pytest.raises(SystemExit):
        verify.main()
    assert not is_verified(map_file)
    monkeypatch.setattr("builtins.input", lambda _: "y")
    verify.main()
    assert is_verified(map_file)


def test_a_wrong_id_does_not_stop_the_others(
    map_file: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(verify, "LINEUPS", map_file.parents[1])
    monkeypatch.setattr("sys.argv", ["verify", "unknown", LINEUP])
    monkeypatch.setattr("builtins.input", lambda _: "y")
    with pytest.raises(SystemExit):
        verify.main()
    assert is_verified(map_file)
    assert "There is no lineup unknown" in capsys.readouterr().err
