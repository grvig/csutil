"""Settings kept between runs."""

import json
import os
import secrets
from dataclasses import asdict, dataclass, field
from pathlib import Path

from cs2_companion import APP_NAME

SETTINGS_FILE = Path(os.environ["LOCALAPPDATA"]) / APP_NAME / "settings.json"


@dataclass
class Settings:
    token: str = field(default_factory=lambda: secrets.token_hex(16))
    cs2_folder: str = ""


def load_settings(path: Path = SETTINGS_FILE) -> Settings:
    """Loads the settings, creating them with a new token on first run."""
    try:
        return Settings(**json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        settings = Settings()
        save_settings(settings, path)
        return settings


def save_settings(settings: Settings, path: Path = SETTINGS_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
