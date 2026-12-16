"""Saves what the CS2 window shows, for lineup pictures.

python -m lineup_tools.capture aim.png

Only for a local offline server. CS2 has to be visible and not covered.
"""

import argparse
import ctypes
import time
from ctypes import wintypes
from pathlib import Path

from PIL import Image, ImageGrab

from lineup_tools.game import Game, NotOffline

TITLE = "Counter-Strike 2"
RESTORE = 9


def window_box() -> tuple[int, int, int, int]:
    """Returns the picture area of the window, without its title bar."""
    user32 = ctypes.windll.user32
    user32.SetProcessDPIAware()
    window = user32.FindWindowW(None, TITLE)
    if not window:
        raise NotOffline("CS2 is not open")
    if user32.IsIconic(window):
        user32.ShowWindow(window, RESTORE)
        time.sleep(1)
    size = wintypes.RECT()
    user32.GetClientRect(window, ctypes.byref(size))
    corner = wintypes.POINT(0, 0)
    user32.ClientToScreen(window, ctypes.byref(corner))
    return corner.x, corner.y, corner.x + size.right, corner.y + size.bottom


def capture() -> Image.Image:
    return ImageGrab.grab(window_box(), all_screens=True)


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.capture")
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        with Game() as game:
            print(game.run("getpos").strip())
            capture().save(args.file)
    except (NotOffline, OSError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Saved {args.file}")


if __name__ == "__main__":
    main()
