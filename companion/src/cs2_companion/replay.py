"""Sends a saved recording to the laptop program, as if CS2 was running.

python -m cs2_companion.replay tests/fixtures/handwritten_mirage.jsonl
"""

import argparse
import asyncio
from pathlib import Path

from aiohttp import ClientSession

from cs2_companion.gsi_config import GSI_PORT
from cs2_companion.recording import read_recording
from cs2_companion.settings import load_settings


async def replay(
    path: Path, token: str, speed: float = 1.0, port: int = GSI_PORT
) -> None:
    previous = 0.0
    async with ClientSession() as session:
        for seconds, payload in read_recording(path):
            await asyncio.sleep((seconds - previous) / speed)
            previous = seconds
            body = payload | {"auth": {"token": token}}
            async with session.post(f"http://127.0.0.1:{port}/", json=body) as reply:
                reply.raise_for_status()
            game_map = payload.get("map", {})
            game_round = payload.get("round", {})
            print(f"{seconds:7.1f}s", game_map.get("phase"), game_round.get("phase"))


def main() -> None:
    parser = argparse.ArgumentParser(prog="cs2_companion.replay")
    parser.add_argument("recording", type=Path)
    parser.add_argument("--speed", type=float, default=1.0, help="2 is twice as fast")
    args = parser.parse_args()
    asyncio.run(replay(args.recording, load_settings().token, args.speed))


if __name__ == "__main__":
    main()
