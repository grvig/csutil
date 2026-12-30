import argparse
import asyncio
import logging
import tkinter
from pathlib import Path
from tkinter import filedialog, messagebox

from cs2_companion import APP_NAME
from cs2_companion.discovery import Announcer
from cs2_companion.gsi_config import is_cs2_running, write_config
from cs2_companion.log import start_log
from cs2_companion.recording import Recorder
from cs2_companion.server import PHONE_PORT, CompanionServer
from cs2_companion.settings import Settings, load_settings, save_settings
from cs2_companion.steam import find_cs2, is_cs2_folder, steam_path
from cs2_companion.tray import Tray, address_text, match_text, phone_text

CHECK_SECONDS = 5


async def run(server: CompanionServer, announcer: Announcer) -> None:
    """Runs until cancelled, following network changes and noticing when CS2 closes."""
    await server.start()
    try:
        while True:
            if await announcer.refresh():
                server.on_change()
            await server.check_silence()
            await asyncio.sleep(CHECK_SECONDS)
    finally:
        await announcer.stop()
        await server.stop()


def locate_cs2(settings: Settings) -> Path | None:
    saved = Path(settings.cs2_folder)
    if settings.cs2_folder and is_cs2_folder(saved):
        return saved
    return find_cs2(steam_path())


def ask_for_cs2() -> Path | None:
    """Asks for the folder until it is right or the dialog is closed."""
    window = tkinter.Tk()
    window.withdraw()
    try:
        while True:
            title = "Choose the Counter-Strike Global Offensive folder"
            answer = filedialog.askdirectory(title=title)
            if not answer:
                return None
            if is_cs2_folder(Path(answer)):
                return Path(answer)
            messagebox.showerror(APP_NAME, "There is no game/csgo/cfg in that folder.")
    finally:
        window.destroy()


def print_status(server: CompanionServer, announcer: Announcer) -> None:
    print(
        match_text(server),
        server.state.grenades,
        phone_text(server),
        address_text(announcer),
        sep=" | ",
    )


def main() -> None:
    parser = argparse.ArgumentParser(prog="cs2_companion")
    parser.add_argument("--console", action="store_true", help="run without the tray")
    parser.add_argument("--record", type=Path, help="save payloads to this file")
    args = parser.parse_args()

    start_log()
    logging.info("Started")
    settings = load_settings()
    folder = locate_cs2(settings) or ask_for_cs2()
    if folder is None:
        logging.warning("No CS2 folder was chosen")
        return
    settings.cs2_folder = str(folder)
    save_settings(settings)
    notice = None
    if write_config(folder, settings.token):
        logging.info("Wrote the CS2 config")
        if is_cs2_running():
            notice = "Restart CS2 once so it starts sending match data."

    announcer = Announcer(PHONE_PORT)
    server = CompanionServer(settings.token)
    recorder = None
    if args.record is not None:
        recorder = Recorder(args.record)
        server.on_payload = recorder.record
    service = run(server, announcer)
    if not args.console:
        Tray(server, announcer, recorder).run(service, notice)
        return

    server.on_change = lambda: print_status(server, announcer)
    if notice is not None:
        print(notice)
    try:
        asyncio.run(service)
    except KeyboardInterrupt:
        print("Stopped.")


if __name__ == "__main__":
    main()
