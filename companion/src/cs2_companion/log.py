"""Keeps a small log file, because the tray program has no window to print to."""

import logging
import sys
import threading
from logging.handlers import RotatingFileHandler
from pathlib import Path
from types import TracebackType

from cs2_companion.settings import SETTINGS_FILE

LOG_FILE = SETTINGS_FILE.parent / "log.txt"
LARGEST_LOG = 500_000


def start_log(path: Path = LOG_FILE) -> None:
    """Logs to the file, and also what would otherwise crash without a trace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        path, maxBytes=LARGEST_LOG, backupCount=1, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    root = logging.getLogger()
    root.addHandler(handler)
    root.setLevel(logging.INFO)
    sys.excepthook = log_crash
    threading.excepthook = log_thread_crash


def log_crash(
    kind: type[BaseException],
    error: BaseException,
    trace: TracebackType | None,
) -> None:
    logging.critical("Crashed", exc_info=(kind, error, trace))
    sys.__excepthook__(kind, error, trace)


def log_thread_crash(crash: threading.ExceptHookArgs) -> None:
    if crash.exc_value is not None:
        log_crash(crash.exc_type, crash.exc_value, crash.exc_traceback)
