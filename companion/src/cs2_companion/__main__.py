import argparse
import asyncio
from pathlib import Path

from cs2_companion.discovery import Announcer
from cs2_companion.gsi_config import is_cs2_running, write_config
from cs2_companion.recording import Recorder
from cs2_companion.server import PHONE_PORT, CompanionServer
from cs2_companion.settings import Settings, load_settings, save_settings
from cs2_companion.steam import find_cs2, is_cs2_folder, steam_path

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


def ask_in_console() -> Path | None:
    answer = input("CS2 was not found. Path to its folder: ").strip().strip('"')
    if is_cs2_folder(Path(answer)):
        return Path(answer)
    print("That folder has no game/csgo/cfg in it.")
    return None


def print_status(server: CompanionServer, announcer: Announcer) -> None:
    addresses = ", ".join(announcer.addresses) or "no network"
    print(f"{server.state}  phones: {len(server.phones)}  address: {addresses}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="cs2_companion")
    parser.add_argument("--record", type=Path, help="save payloads to this file")
    args = parser.parse_args()

    settings = load_settings()
    folder = locate_cs2(settings) or ask_in_console()
    if folder is None:
        return
    settings.cs2_folder = str(folder)
    save_settings(settings)
    if write_config(folder, settings.token) and is_cs2_running():
        print("The GSI config changed. Restart CS2 so it loads it.")

    announcer = Announcer(PHONE_PORT)
    server = CompanionServer(settings.token)
    server.on_change = lambda: print_status(server, announcer)
    if args.record is not None:
        server.on_payload = Recorder(args.record).record
    try:
        asyncio.run(run(server, announcer))
    except KeyboardInterrupt:
        print("Stopped.")


if __name__ == "__main__":
    main()
