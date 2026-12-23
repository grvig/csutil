from pathlib import Path

import pytest
from PIL import Image

from lineup_tools import capture
from lineup_tools.game import NotOffline


def test_no_window_is_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(capture, "TITLE", "A window that does not exist")
    with pytest.raises(NotOffline):
        capture.window_box()


def test_only_the_window_is_captured(monkeypatch: pytest.MonkeyPatch) -> None:
    boxes = []

    def grab(box: tuple[int, int, int, int], all_screens: bool) -> Image.Image:
        boxes.append(box)
        return Image.new("RGB", (box[2] - box[0], box[3] - box[1]))

    monkeypatch.setattr(capture, "window_box", lambda: (10, 20, 1290, 740))
    monkeypatch.setattr("lineup_tools.capture.ImageGrab.grab", grab)
    assert capture.capture().size == (1280, 720)
    assert boxes == [(10, 20, 1290, 740)]


def test_nothing_is_saved_without_an_offline_game(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("lineup_tools.game.started_insecure", lambda: False)
    monkeypatch.setattr("sys.argv", ["capture", str(tmp_path / "aim.png")])
    with pytest.raises(SystemExit):
        capture.main()
    assert list(tmp_path.iterdir()) == []


def test_widescreen_keeps_the_middle() -> None:
    picture = Image.new("RGB", (1280, 960))
    picture.putpixel((640, 480), (255, 0, 0))
    cut = capture.widescreen(picture)
    assert cut.size == (1280, 720)
    assert cut.getpixel((640, 360)) == (255, 0, 0)


def test_the_spot_is_seen_from_a_few_steps_away() -> None:
    place, look = capture.view_of_spot([100, 200, 64], 0)
    assert place == "setpos 250.00 200.00 26.00"
    assert look == "setang 30.96 -180.00 0"
