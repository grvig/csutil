import logging
import sys
import threading
from collections.abc import Iterator
from pathlib import Path

import pytest

from cs2_companion.log import start_log


@pytest.fixture
def log_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """Starts the log and puts everything it changed back afterwards."""
    monkeypatch.setattr(sys, "excepthook", sys.excepthook)
    monkeypatch.setattr(threading, "excepthook", threading.excepthook)
    root = logging.getLogger()
    level = root.level
    path = tmp_path / "new" / "log.txt"
    start_log(path)
    yield path
    handler = root.handlers[-1]
    root.removeHandler(handler)
    root.setLevel(level)
    handler.close()


def test_logs_messages(log_file: Path) -> None:
    logging.info("Phone connected")
    assert "INFO Phone connected" in log_file.read_text("utf-8")


def test_logs_a_crash_in_another_thread(log_file: Path) -> None:
    thread = threading.Thread(target=int, args=("not a number",))
    thread.start()
    thread.join()
    text = log_file.read_text("utf-8")
    assert "CRITICAL Crashed" in text
    assert "ValueError" in text
