from pathlib import Path

import lineup_tools
from lineup_tools.__main__ import list_tools

FOLDER = Path(lineup_tools.__file__).parent


def test_lists_every_command_with_a_description() -> None:
    tools = list_tools(FOLDER)
    assert {"record", "review", "validate"} <= tools.keys()
    assert tools.keys().isdisjoint({"throw", "__main__", "__init__"})
    assert all(text.endswith(".") for text in tools.values())
