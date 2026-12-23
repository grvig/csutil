"""Starts CS2 for scripted work offline and puts its settings back afterwards.

python -m lineup_tools.start_game

The options only count for this launch, so there is nothing to take out of Steam
later. Leave the program running until CS2 is closed.
"""

import argparse
import subprocess
import time
from pathlib import Path

from cs2_companion.firewall import read_rules
from cs2_companion.gsi_config import is_cs2_running
from cs2_companion.steam import steam_path
from lineup_tools.game import PORT

OPTIONS = ["-applaunch", "730", "-insecure", "-netconport", str(PORT)]
SETTINGS = ["cs2_video.txt", "cs2_user_convars_0_slot0.vcfg"]
START_LIMIT = 120
BLOCK_RULE = (
    'netsh advfirewall firewall add rule name="CS2 console" '
    f"dir=in action=block protocol=TCP localport={PORT}"
)


def console_is_blocked(rules: list[str]) -> bool:
    """Looks for a firewall rule like BLOCK_RULE, which covers every program."""
    wanted = {"Action=Block", "Active=TRUE", "Dir=In", "Protocol=6", f"LPort={PORT}"}
    for rule in rules:
        parts = rule.split("|")
        limits = ("App=", "Profile=", "RA4=")
        if wanted <= set(parts) and not any(p.startswith(limits) for p in parts):
            return True
    return False


def read_settings(steam: Path) -> dict[Path, bytes]:
    """Returns the video and player settings of every account on this laptop."""
    settings = {}
    for folder in (steam / "userdata").glob("*/730/local/cfg"):
        for name in SETTINGS:
            path = folder / name
            if path.is_file():
                settings[path] = path.read_bytes()
    return settings


def restore_settings(settings: dict[Path, bytes]) -> list[Path]:
    """Writes back what changed and returns those files."""
    changed = []
    for path, content in settings.items():
        if not path.is_file() or path.read_bytes() != content:
            path.write_bytes(content)
            changed.append(path)
    return changed


def wait_for_cs2(running: bool, limit: float) -> bool:
    end = time.monotonic() + limit
    while time.monotonic() < end:
        if is_cs2_running() == running:
            return True
        time.sleep(1)
    return False


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.start_game")
    parser.parse_args()
    steam = steam_path()
    if steam is None:
        parser.error("Steam was not found")
    if is_cs2_running():
        parser.error("Close CS2 first")
    if not console_is_blocked(read_rules()):
        # Steam lets the whole network reach CS2, and the console has no password.
        print("Other devices on this network can type into the CS2 console while it")
        print("runs like this. Block them once, in a terminal opened as administrator:")
        print(f"    {BLOCK_RULE}")
    settings = read_settings(steam)
    subprocess.Popen([str(steam / "steam.exe"), *OPTIONS])
    if not wait_for_cs2(running=True, limit=START_LIMIT):
        parser.exit(1, "CS2 did not start\n")
    print("CS2 is running offline. Its settings are put back when it closes.")
    wait_for_cs2(running=False, limit=float("inf"))
    for path in restore_settings(settings):
        print(f"Put back {path.name}")


if __name__ == "__main__":
    main()
