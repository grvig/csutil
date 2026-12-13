"""Finds the CS2 install through Steam's library folders."""

import re
import winreg
from pathlib import Path

CS2_FOLDER = Path("steamapps/common/Counter-Strike Global Offensive")
CFG_FOLDER = Path("game/csgo/cfg")


def steam_path() -> Path | None:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            value, _ = winreg.QueryValueEx(key, "SteamPath")
    except OSError:
        return None
    return Path(value)


def library_folders(steam: Path) -> list[Path]:
    """Returns every Steam library, including ones on other drives."""
    libraries = [steam]
    try:
        text = (steam / "steamapps/libraryfolders.vdf").read_text(encoding="utf-8")
    except OSError:
        return libraries
    for match in re.finditer(r'"path"\s+"([^"]+)"', text):
        library = Path(match.group(1).replace("\\\\", "\\"))
        if library not in libraries:
            libraries.append(library)
    return libraries


def is_cs2_folder(folder: Path) -> bool:
    return (folder / CFG_FOLDER).is_dir()


def find_cs2(steam: Path | None) -> Path | None:
    if steam is None:
        return None
    for library in library_folders(steam):
        folder = library / CS2_FOLDER
        if is_cs2_folder(folder):
            return folder
    return None
