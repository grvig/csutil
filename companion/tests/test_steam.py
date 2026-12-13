from pathlib import Path

from cs2_companion.steam import CFG_FOLDER, CS2_FOLDER, find_cs2, library_folders


def make_steam(tmp_path: Path, *libraries: Path) -> Path:
    steam = tmp_path / "Steam"
    (steam / "steamapps").mkdir(parents=True)
    lines = ['"libraryfolders"', "{"]
    for index, library in enumerate([steam, *libraries]):
        escaped = str(library).replace("\\", "\\\\")
        lines += [f'\t"{index}"', "\t{", f'\t\t"path"\t\t"{escaped}"', "\t}"]
    lines.append("}")
    vdf = steam / "steamapps/libraryfolders.vdf"
    vdf.write_text("\n".join(lines), encoding="utf-8")
    return steam


def test_reads_every_library_once(tmp_path: Path) -> None:
    other = tmp_path / "Games" / "SteamLibrary"
    steam = make_steam(tmp_path, other)
    assert library_folders(steam) == [steam, other]


def test_finds_cs2_in_another_library(tmp_path: Path) -> None:
    other = tmp_path / "SteamLibrary"
    (other / CS2_FOLDER / CFG_FOLDER).mkdir(parents=True)
    steam = make_steam(tmp_path, other)
    assert find_cs2(steam) == other / CS2_FOLDER


def test_returns_none_when_cs2_is_missing(tmp_path: Path) -> None:
    assert find_cs2(make_steam(tmp_path)) is None


def test_survives_a_missing_library_file(tmp_path: Path) -> None:
    assert library_folders(tmp_path) == [tmp_path]
    assert find_cs2(None) is None
