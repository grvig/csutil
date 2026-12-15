"""Builds dist/CS2 Utility Companion.exe. Needs the "build" extra installed."""

from pathlib import Path

import PyInstaller.__main__

from cs2_companion import APP_NAME
from cs2_companion.tray import draw_icon

ROOT = Path(__file__).parent
BUILD = ROOT / "build"


def main() -> None:
    BUILD.mkdir(exist_ok=True)
    icon = BUILD / "icon.ico"
    draw_icon().save(icon, sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
    PyInstaller.__main__.run(
        [
            str(ROOT / "src/cs2_companion/__main__.py"),
            f"--name={APP_NAME}",
            f"--icon={icon}",
            "--onefile",
            "--windowed",
            "--noconfirm",
            f"--distpath={ROOT / 'dist'}",
            f"--workpath={BUILD}",
            f"--specpath={BUILD}",
        ]
    )


if __name__ == "__main__":
    main()
