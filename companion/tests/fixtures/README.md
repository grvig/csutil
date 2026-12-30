# GSI recordings

Each line holds the seconds since the recording started and one payload.

| File | Source |
| --- | --- |
| `bots_mirage.jsonl` | Recorded on 16 December 2026 from CS2 1.42.0.1. A four-round Competitive match against bots on an offline server: menu, warmup, freeze time with grenades, dying and spectating, halftime, bomb planted and exploded, game over. |
| `handwritten_mirage.jsonl` | Written by hand before the recording existed. Covers a grenade leaving the inventory round by round. |

The recording showed that:

- `ammo_reserve` holds the number of grenades carried
- `player` describes the spectated teammate after dying, under their own Steam ID
- `player` is missing for a moment between rounds, and at the start of warmup
- the round phase is already `freezetime` at `gameover`, so the map phase decides

Still not known: the `mode` value Premier sends.

Real recordings are made from the tray menu, or with
`python -m cs2_companion --record FILE`. Steam IDs, names and the token are removed as
they are written. `python -m lineup_tools.summary FILE` shows what one holds.
