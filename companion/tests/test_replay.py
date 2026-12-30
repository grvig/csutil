from pathlib import Path

from cs2_companion.replay import replay
from cs2_companion.server import CompanionServer

RECORDING = Path(__file__).parent / "fixtures" / "handwritten_mirage.jsonl"


async def test_replay_drives_the_server() -> None:
    server = CompanionServer("token")
    phases: list[str | None] = []
    server.on_change = lambda: phases.append(server.state.phase)
    await server.start(gsi_port=0, phone_port=0)
    gsi_port = server.runners[0].addresses[0][1]
    await replay(RECORDING, "token", speed=1000, port=gsi_port)
    await server.stop()
    assert phases[:2] == [None, "warmup"]
    assert phases.count("freezetime") == 4
    assert "halftime" in phases
    assert phases[-1] is None
