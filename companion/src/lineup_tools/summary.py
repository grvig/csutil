"""Shows what a recording of the match data holds.

python -m lineup_tools.summary RECORDING.jsonl

Prints the maps and modes CS2 reported, how often it posted, and what the phone would
have shown at each moment. Useful for a mode that has not been recorded before.
"""

import argparse
from collections import Counter
from pathlib import Path
from typing import Any

from cs2_companion.recording import read_recording
from cs2_companion.state import MatchState, next_state


def describe_state(state: MatchState) -> str:
    if state.map is None:
        return "no match"
    bomb = None
    if state.bomb is not None:
        bomb = f"bomb {state.bomb}"
    grenades = [f"{count} {kind}" for kind, count in state.grenades.items()]
    parts = [state.map, state.mode, state.side, state.phase, bomb, *grenades]
    return ", ".join(part for part in parts if part)


def clock(seconds: float) -> str:
    minutes, rest = divmod(int(seconds), 60)
    return f"{minutes:3}:{rest:02}"


def summarize(entries: list[tuple[float, dict[str, Any]]]) -> list[str]:
    modes: Counter[tuple[str, str]] = Counter()
    changes = []
    state = MatchState()
    longest_gap = 0.0
    previous = 0.0
    for seconds, payload in entries:
        longest_gap = max(longest_gap, seconds - previous)
        previous = seconds
        after = next_state(state, payload)
        if after != state:
            changes.append(f"{clock(seconds)} {describe_state(after)}")
        state = after
        if state.map is not None:
            modes[state.map, str(state.mode)] += 1
    lines = [
        f"{len(entries)} posts in {clock(previous).strip()}, "
        f"at most {longest_gap:.1f} seconds apart"
    ]
    for (map_name, mode), count in modes.items():
        lines.append(f"{map_name}, mode {mode}: {count} posts")
    return lines + changes


def main() -> None:
    parser = argparse.ArgumentParser(prog="lineup_tools.summary")
    parser.add_argument("recording", type=Path)
    args = parser.parse_args()
    for line in summarize(read_recording(args.recording)):
        print(line)


if __name__ == "__main__":
    main()
