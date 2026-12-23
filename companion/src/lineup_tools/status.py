"""Shows how far every map is: lineups, tested ones and spawns without one.

python -m lineup_tools.status
"""

import json
from typing import Any

from lineup_tools.validate import LINEUPS


def describe_side(data: dict[str, Any], side: str) -> str:
    lineups = [lineup for lineup in data["lineups"] if lineup["side"] == side]
    verified = [lineup for lineup in lineups if lineup["verified"]]
    text = f"{side}: {len(lineups)} lineups, {len(verified)} verified"
    target = data["sides"][side]["spawnTarget"]
    if target is None:
        return text
    done = {lineup["spawn"] for lineup in verified if lineup["target"] == target}
    missing = [
        str(spawn["number"])
        for spawn in data["sides"][side]["spawns"]
        # CS2 never uses the others in a match, so the app does not show them.
        if spawn["priority"] == 0 and spawn["number"] not in done
    ]
    if missing:
        text += f", no verified {target} from spawn {', '.join(missing)}"
    return text


def main() -> None:
    for path in sorted(LINEUPS.glob("*/map.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        print(data["name"])
        for side in data["sides"]:
            print(f"  {describe_side(data, side)}")


if __name__ == "__main__":
    main()
