"""Marks a lineup as verified after it was thrown by hand in the game.

python -m lineup_tools.verify mirage-t-window-spawn-3 mirage-t-ct-from-fence

Only use it for lineups you have landed yourself. --undo takes it back.
"""

import argparse
import json
from pathlib import Path
from typing import Any

from lineup_tools.validate import LINEUPS


def change_lineup(lineups: Path, lineup_id: str, changes: dict[str, Any]) -> bool:
    """Returns False when no map has a lineup with this id."""
    for path in lineups.glob("*/map.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        for lineup in data["lineups"]:
            if lineup["id"] == lineup_id:
                lineup.update(changes)
                text = json.dumps(data, indent=2, ensure_ascii=False)
                path.write_text(text + "\n", encoding="utf-8", newline="\n")
                return True
    return False


def set_verified(lineups: Path, lineup_id: str, verified: bool) -> bool:
    return change_lineup(lineups, lineup_id, {"verified": verified})


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.verify")
    parser.add_argument("id", nargs="+", help="such as mirage-t-window-spawn-3")
    parser.add_argument("--undo", action="store_true", help="mark as not verified")
    args = parser.parse_args()
    if not args.undo:
        for lineup_id in args.id:
            print(lineup_id)
        answer = input("Did you throw each one yourself and see it land? (y/n) ")
        if answer.strip().lower() != "y":
            parser.exit(1, "Nothing changed\n")
    unknown = []
    for lineup_id in args.id:
        if not set_verified(LINEUPS, lineup_id, verified=not args.undo):
            unknown.append(lineup_id)
    print(f"Saved {len(args.id) - len(unknown)}")
    if unknown:
        parser.error(f"There is no lineup {', '.join(unknown)}")


if __name__ == "__main__":
    main()
