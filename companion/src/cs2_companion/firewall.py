"""Checks whether Windows Firewall lets the phone in, and can add the rule."""

import ctypes
import subprocess
import sys
import winreg

from cs2_companion import APP_NAME

POLICY = r"SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy"
TCP = "6"


def program_path() -> str:
    # In a virtual environment python.exe only starts the real one.
    base: str = getattr(sys, "_base_executable", sys.executable)
    return base


def read_rules() -> list[str]:
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, rf"{POLICY}\FirewallRules") as key:
        count = winreg.QueryInfoKey(key)[1]
        return [str(winreg.EnumValue(key, index)[1]) for index in range(count)]


def network_profiles() -> set[str]:
    """Returns the Windows profiles in use, such as Public or Private."""
    result = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "(Get-NetConnectionProfile).NetworkCategory",
        ],
        capture_output=True,
        text=True,
        check=False,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    names = set(result.stdout.split())
    if "DomainAuthenticated" in names:
        names.add("Domain")
    return names


def phone_is_allowed(rules: list[str], program: str, profiles: set[str]) -> bool:
    """Looks for our own rules. A block rule beats any allow rule, as in Windows."""
    allowed = False
    for rule in rules:
        parts = [part.partition("=") for part in rule.split("|")]
        values = {name: value for name, _, value in parts}
        rule_profiles = {value for name, _, value in parts if name == "Profile"}
        if values.get("App", "").lower() != program.lower():
            continue
        if values.get("Dir") != "In" or values.get("Active") != "TRUE":
            continue
        if values.get("Protocol", TCP) != TCP:
            continue
        if rule_profiles and not rule_profiles & profiles:
            continue
        if values.get("Action") == "Block":
            return False
        allowed = True
    return allowed


def is_phone_allowed() -> bool:
    return phone_is_allowed(read_rules(), program_path(), network_profiles())


def fix_command(program: str) -> str:
    """Replaces our rules with one that lets the local network in, and nothing else."""
    firewall = "netsh advfirewall firewall"
    remove = f'{firewall} delete rule name=all dir=in program="{program}"'
    add = (
        f'{firewall} add rule name="{APP_NAME}" dir=in action=allow '
        f'program="{program}" profile=any remoteip=localsubnet'
    )
    return f"{remove} & {add}"


def ask_to_fix() -> None:
    """Opens the Windows admin prompt. Nothing changes unless it is accepted."""
    command = f"/c {fix_command(program_path())}"
    ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", command, None, 0)
