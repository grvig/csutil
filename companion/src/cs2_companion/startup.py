"""The "start with Windows" setting, for this Windows user only."""

import sys
import winreg
from pathlib import Path

from cs2_companion import APP_NAME

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def start_command() -> str:
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    # pythonw runs without a console window.
    python = Path(sys.executable).with_name("pythonw.exe")
    return f'"{python}" -m cs2_companion'


def starts_with_windows() -> bool:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
        try:
            value, _ = winreg.QueryValueEx(key, APP_NAME)
        except FileNotFoundError:
            return False
    return bool(value == start_command())


def set_start_with_windows(enabled: bool) -> None:
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
        if enabled:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, start_command())
        else:
            winreg.DeleteValue(key, APP_NAME)
