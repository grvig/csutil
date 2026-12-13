# GSI recordings

Each line holds the seconds since the recording started and one payload.

| File | Source |
| --- | --- |
| `handwritten_mirage.jsonl` | Written by hand. One short Mirage match from menu to game over. |

The hand-written file follows the shape of CS2 payloads but is not a capture.
These parts are still guesses until a real match has been recorded:

- `ammo_reserve` holding the number of grenades carried
- what `player` contains while spectating
- the `mode` value for Premier

Real recordings are made with `python -m cs2_companion --record FILE`. Steam IDs,
names and the token are removed as they are written.
