"""Saves GSI payloads with everything private taken out."""

import json
import threading
import time
from pathlib import Path
from typing import Any, TextIO

FIRST_FAKE_ID = 76561190000000001


class Recorder:
    """Writes one line per payload: seconds since the first one, then the payload."""

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.file: TextIO = path.open("w", encoding="utf-8", newline="\n")
        self.started: float | None = None
        self.fake_ids: dict[str, str] = {}
        # The tray closes the file from another thread than the one that writes it.
        self.lock = threading.Lock()

    def record(self, payload: dict[str, Any]) -> None:
        now = time.monotonic()
        if self.started is None:
            self.started = now
        line = {
            "seconds": round(now - self.started, 2),
            "payload": self.scrub(payload),
        }
        with self.lock:
            if not self.file.closed:
                self.file.write(json.dumps(line) + "\n")
                self.file.flush()

    def scrub(self, payload: dict[str, Any]) -> dict[str, Any]:
        clean: dict[str, Any] = json.loads(json.dumps(payload))
        clean.pop("auth", None)
        # CS2 repeats old values here, and nothing in this project reads them.
        clean.pop("previously", None)
        clean.pop("added", None)
        for name in ("provider", "player"):
            part = clean.get(name)
            if isinstance(part, dict) and "steamid" in part:
                part["steamid"] = self.fake_id(part["steamid"])
        # Some matches name a team after one of its players.
        for name in ("team_ct", "team_t"):
            team = clean.get("map", {}).get(name)
            if isinstance(team, dict):
                team.pop("name", None)
        player = clean.get("player")
        if isinstance(player, dict):
            player.pop("clan", None)
            if "name" in player:
                player["name"] = "Player"
        return clean

    def fake_id(self, steamid: str) -> str:
        """Gives each real ID its own fake one, so spectating still shows."""
        if steamid not in self.fake_ids:
            self.fake_ids[steamid] = str(FIRST_FAKE_ID + len(self.fake_ids))
        return self.fake_ids[steamid]

    def close(self) -> None:
        with self.lock:
            self.file.close()


def read_recording(path: Path) -> list[tuple[float, dict[str, Any]]]:
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        entries.append((entry["seconds"], entry["payload"]))
    return entries
