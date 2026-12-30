"""Tray icon with status, address, start with Windows and quit."""

import asyncio
import ctypes
import logging
import os
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

import pystray
from PIL import Image, ImageDraw
from pystray import Menu, MenuItem

from cs2_companion import APP_NAME
from cs2_companion.discovery import Announcer
from cs2_companion.firewall import ask_to_fix, is_phone_allowed
from cs2_companion.log import LOG_FILE
from cs2_companion.recording import Recorder
from cs2_companion.server import CompanionServer
from cs2_companion.settings import SETTINGS_FILE
from cs2_companion.startup import set_start_with_windows, starts_with_windows

RECORDINGS = SETTINGS_FILE.parent / "recordings"
PHASES = {
    "warmup": "warmup",
    "freezetime": "freeze time",
    "live": "live",
    "over": "round over",
    "halftime": "half time",
    "gameover": "game over",
}


def match_text(server: CompanionServer) -> str:
    state = server.state
    if server.old_token:
        return "Restart CS2 once to connect"
    if server.last_post is None:
        return "Waiting for CS2"
    if state.map is None:
        return "CS2 is open, no match"
    parts = [state.map, state.side, PHASES.get(state.phase or "")]
    return ", ".join(part for part in parts if part)


def phone_text(server: CompanionServer) -> str:
    count = len(server.phones)
    if count == 0:
        return "No phone connected"
    if count == 1:
        return "1 phone connected"
    return f"{count} phones connected"


def address_text(announcer: Announcer) -> str:
    if not announcer.addresses:
        return "No network"
    return f"Address: {announcer.addresses[0]}"


def draw_icon() -> Image.Image:
    """A throw arc ending on a target, like the phone app's icon."""
    image = Image.new("RGBA", (256, 256))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, 255, 255), 56, fill="#141311")
    draw.arc((52, 70, 290, 330), 180, 285, fill="#EDB84C", width=26)
    draw.ellipse((36, 172, 94, 230), fill="#F4F0E8")
    draw.ellipse((150, 40, 226, 116), fill="#141311", outline="#F4F0E8", width=22)
    return image


def recording_path(folder: Path, now: datetime) -> Path:
    return folder / f"{now:%Y-%m-%d %H-%M-%S}.jsonl"


class Tray:
    def __init__(
        self,
        server: CompanionServer,
        announcer: Announcer,
        recorder: Recorder | None = None,
    ) -> None:
        self.server = server
        self.announcer = announcer
        self.phone_allowed = True
        self.recorder = recorder
        self.icon: Any = pystray.Icon(APP_NAME, draw_icon(), APP_NAME, self.menu())
        server.on_change = self.refresh

    def menu(self) -> Menu:
        return Menu(
            MenuItem(lambda _: match_text(self.server), None, enabled=False),
            MenuItem(lambda _: phone_text(self.server), None, enabled=False),
            MenuItem(lambda _: address_text(self.announcer), None, enabled=False),
            Menu.SEPARATOR,
            MenuItem(
                "Let the phone through Windows Firewall...",
                self.fix_firewall,
                visible=lambda _: not self.phone_allowed,
            ),
            MenuItem(
                "Record match data to a file",
                self.toggle_recording,
                checked=lambda _: self.recorder is not None,
            ),
            MenuItem(
                "Show recordings",
                lambda _: os.startfile(RECORDINGS),
                visible=lambda _: RECORDINGS.exists(),
            ),
            MenuItem(
                "Start with Windows",
                lambda _, item: set_start_with_windows(not item.checked),
                checked=lambda _: starts_with_windows(),
            ),
            MenuItem("Quit", lambda icon, _: icon.stop()),
        )

    def refresh(self) -> None:
        self.icon.title = f"{APP_NAME}\n{match_text(self.server)}"
        self.icon.update_menu()

    def toggle_recording(self) -> None:
        if self.recorder is None:
            self.recorder = Recorder(recording_path(RECORDINGS, datetime.now()))
            self.server.on_payload = self.recorder.record
        else:
            self.recorder.close()
            self.recorder = None
        self.refresh()

    def fix_firewall(self) -> None:
        ask_to_fix()
        # Checking again straight away would be too early, as the prompt is still open.
        threading.Timer(15, self.check_firewall).start()

    def check_firewall(self) -> None:
        self.phone_allowed = is_phone_allowed()
        self.refresh()

    def give_up(self, text: str) -> None:
        ctypes.windll.user32.MessageBoxW(None, text, APP_NAME, 0)
        self.icon.stop()

    def run(self, service: Any, notice: str | None) -> None:
        """Shows the icon until Quit, with the service running next to it."""
        loop = asyncio.new_event_loop()
        task = loop.create_task(service)

        def serve() -> None:
            try:
                loop.run_until_complete(task)
            except asyncio.CancelledError:
                pass
            except OSError as error:
                logging.exception("Could not start")
                self.give_up(f"Could not start. Is it already running?\n\n{error}")
            except Exception:
                # Without this the icon would stay and look fine with nothing behind it.
                logging.exception("Stopped working")
                self.give_up(f"Something went wrong. The details are in {LOG_FILE}")

        def setup(icon: Any) -> None:
            icon.visible = True
            self.check_firewall()
            if notice is not None:
                icon.notify(notice, APP_NAME)
            elif not self.phone_allowed:
                icon.notify(
                    "Windows Firewall blocks the phone. See the menu.", APP_NAME
                )

        thread = threading.Thread(target=serve)
        thread.start()
        self.icon.run(setup)
        loop.call_soon_threadsafe(task.cancel)
        thread.join()
