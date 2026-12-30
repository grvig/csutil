"""Lists the lineup tools with what each one does.

python -m lineup_tools
"""

import ast
from pathlib import Path


def list_tools(folder: Path) -> dict[str, str]:
    """Returns the first line about each module that can be run as a command."""
    tools = {}
    for path in sorted(folder.glob("*.py")):
        source = path.read_text(encoding="utf-8")
        if path.stem.startswith("_") or '__name__ == "__main__"' not in source:
            continue
        text = ast.get_docstring(ast.parse(source)) or ""
        tools[path.stem] = text.split("\n\n")[0].replace("\n", " ")
    return tools


def main() -> None:
    print(
        "Run one with python -m lineup_tools.NAME, and add --help to see its options."
    )
    for name, text in list_tools(Path(__file__).parent).items():
        print(f"  {name:13} {text}")


if __name__ == "__main__":
    main()
