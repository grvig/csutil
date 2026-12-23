from lineup_tools.status import describe_side
from tests.test_validate import fake_map


def test_lists_spawns_without_a_verified_lineup() -> None:
    data = fake_map()
    spawn = data["sides"]["T"]["spawns"][0]
    unused = spawn | {"number": 12, "priority": 1}
    data["sides"]["T"]["spawns"] = [spawn, spawn | {"number": 9}, unused]
    data["sides"]["T"]["spawnTarget"] = data["lineups"][0]["target"]
    data["lineups"][0]["verified"] = False
    target = data["lineups"][0]["target"]
    missing = f"no verified {target} from spawn"
    expected = f"T: 1 lineups, 0 verified, {missing} {spawn['number']}, 9"
    assert describe_side(data, "T") == expected
    data["lineups"][0]["verified"] = True
    assert describe_side(data, "T") == f"T: 1 lineups, 1 verified, {missing} 9"


def test_side_without_a_spawn_target() -> None:
    data = fake_map()
    data["sides"]["T"]["spawnTarget"] = None
    data["lineups"] = []
    assert describe_side(data, "T") == "T: 0 lineups, 0 verified"
