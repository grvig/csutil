"""Saves what the CS2 window shows, for lineup pictures.

python -m lineup_tools.capture aim.png

Only for a local offline server. CS2 has to be visible and not covered.
"""

import argparse
import ctypes
import math
import time
from ctypes import wintypes
from pathlib import Path

from PIL import Image, ImageDraw, ImageGrab

from lineup_tools.game import Game, NotOffline

TITLE = "Counter-Strike 2"
RESTORE = 9
# Only the map and the crosshair. The player's name and picture do not belong in it.
CLEAN = [
    "cl_draw_only_deathnotices 1",
    "r_drawviewmodel 0",
    "sv_grenade_trajectory_prac_pipreview 0",
    "sv_grenade_trajectory_prac_trailtime 0",
]
NORMAL = ["noclip 0", "r_drawviewmodel 1", "cl_draw_only_deathnotices 0"]
EYE_HEIGHT = 64
# Where the picture of the standing spot is taken from, in units from the feet.
AWAY = 150
ABOVE = 90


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


def widescreen(picture: Image.Image) -> Image.Image:
    """Cuts off the top and bottom, where CS2 prints its version and frame rate."""
    height = picture.width * 9 // 16
    top = max(0, (picture.height - height) // 2)
    return picture.convert("RGB").crop((0, top, picture.width, top + height))


def mark_middle(picture: Image.Image) -> None:
    x = picture.width / 2
    y = picture.height / 2
    draw = ImageDraw.Draw(picture)
    draw.ellipse((x - 90, y - 45, x + 90, y + 45), outline="#141311", width=16)
    draw.ellipse((x - 86, y - 41, x + 86, y + 41), outline="#EDB84C", width=8)


def view_of_spot(position: list[float], direction: float) -> tuple[str, str]:
    """Returns the commands that look at the feet from a few steps away."""
    x, y, z = position
    angle = math.radians(direction)
    camera_x = x + AWAY * math.cos(angle)
    camera_y = y + AWAY * math.sin(angle)
    # getpos gives the height of the eyes, but setpos takes that of the feet.
    camera_z = z - EYE_HEIGHT + ABOVE - EYE_HEIGHT
    pitch = math.degrees(math.atan2(ABOVE, AWAY))
    yaw = direction % 360 - 180
    return (
        f"setpos {camera_x:.2f} {camera_y:.2f} {camera_z:.2f}",
        f"setang {pitch:.2f} {yaw:.2f} 0",
    )


def take_pictures(
    game: Game, position: list[float], angle: list[float], turn: float, crouch: bool
) -> tuple[Image.Image, Image.Image]:
    """Returns the spot, seen from [turn] degrees off the aim, and the aim."""
    x, y, z = position
    pitch, yaw = angle
    game.run(*CLEAN, "noclip 0", wait=0.3)
    game.run(f"setpos {x} {y} {z}", f"setang {pitch} {yaw} 0", wait=1)
    if crouch:
        game.run("+duck", wait=0.6)
    aim = widescreen(capture())
    # Flying, or the camera would fall to the floor.
    game.run("-duck", "noclip 1", *view_of_spot(position, yaw + turn), wait=1)
    stand = widescreen(capture())
    mark_middle(stand)
    game.run(f"setpos {x} {y} {z}", f"setang {pitch} {yaw} 0", *NORMAL)
    return stand, aim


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
