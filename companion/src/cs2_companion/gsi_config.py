"""Writes the file that tells CS2 to send us match data."""

import subprocess
from pathlib import Path

from cs2_companion.steam import CFG_FOLDER

# CS2 only loads files that start with gamestate_integration_.
CONFIG_NAME = "gamestate_integration_utilitycompanion.cfg"
GSI_PORT = 47800
HEARTBEAT_SECONDS = 10

TEMPLATE = """\
"CS2 Utility Companion"
{{
    "uri"       "http://127.0.0.1:{port}/"
    "timeout"   "5.0"
    "buffer"    "0.1"
    "throttle"  "0.1"
    "heartbeat" "{heartbeat}.0"
    "auth"
    {{
        "token" "{token}"
    }}
    "data"
    {{
        "provider"       "1"
        "map"            "1"
        "round"          "1"
        "player_id"      "1"
        "player_state"   "1"
        "player_weapons" "1"
    }}
}}
"""


def write_config(cs2_folder: Path, token: str) -> bool:
    """Writes the config and returns True if the file changed."""
    path = cs2_folder / CFG_FOLDER / CONFIG_NAME
    text = TEMPLATE.format(port=GSI_PORT, heartbeat=HEARTBEAT_SECONDS, token=token)
    # Bytes, so Windows adds neither a byte order mark nor different line endings.
    content = text.encode("utf-8")
    if path.is_file() and path.read_bytes() == content:
        return False
    path.write_bytes(content)
    return True


def is_cs2_running() -> bool:
    result = subprocess.run(
        ["tasklist", "/FI", "IMAGENAME eq cs2.exe", "/NH"],
        capture_output=True,
        text=True,
        check=False,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    return "cs2.exe" in result.stdout
