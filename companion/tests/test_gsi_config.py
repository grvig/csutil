from pathlib import Path

import pytest

from cs2_companion.gsi_config import CONFIG_NAME, write_config
from cs2_companion.settings import load_settings, save_settings
from cs2_companion.steam import CFG_FOLDER


@pytest.fixture
def cs2_folder(tmp_path: Path) -> Path:
    (tmp_path / CFG_FOLDER).mkdir(parents=True)
    return tmp_path


def test_writes_config_without_byte_order_mark(cs2_folder: Path) -> None:
    assert write_config(cs2_folder, "secret")
    content = (cs2_folder / CFG_FOLDER / CONFIG_NAME).read_bytes()
    assert content.startswith(b'"CS2 Utility Companion"\n{')
    assert b'"token" "secret"' in content
    assert b"http://127.0.0.1:" in content
    assert content.count(b"{") == content.count(b"}") == 3


def test_only_reports_a_change_when_the_file_differs(cs2_folder: Path) -> None:
    assert write_config(cs2_folder, "one")
    assert not write_config(cs2_folder, "one")
    assert write_config(cs2_folder, "two")


def test_settings_keep_their_token(tmp_path: Path) -> None:
    path = tmp_path / "app" / "settings.json"
    settings = load_settings(path)
    assert len(settings.token) == 32
    settings.cs2_folder = "D:/CS2"
    save_settings(settings, path)
    assert load_settings(path) == settings


def test_broken_settings_are_replaced(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text("not json", encoding="utf-8")
    assert load_settings(path).token
