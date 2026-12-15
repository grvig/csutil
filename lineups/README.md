# Lineup data

Each map has a folder with a `map.json` and an `images` folder. The phone app
reads every folder here when it is built, so a new map needs no code changes.

Check the data after every edit:

```powershell
cd companion
.venv\Scripts\python -m lineup_tools.validate
```

## map.json

| Field | Meaning |
| --- | --- |
| `map` | Name CS2 uses, such as `de_mirage` |
| `name` | Name shown in the app |
| `sides` | `T`, `CT` or both. The app treats a missing side as unsupported. |
| `lineups` | List of lineups, see below |

Each side has:

| Field | Meaning |
| --- | --- |
| `spawnTarget` | Target shown when a spawn is tapped, such as `Window` |
| `spawnSource` | How the spawns were confirmed |
| `spawns` | `number`, `x`, `y`, `z`, `yaw` and `priority` for each spawn |

Spawn numbers are our own labels. CS2 does not number spawns. They go by
priority first, then from the top of the map down, and left to right.
`priority` comes from the game files.

## Lineups

| Field | Meaning |
| --- | --- |
| `id` | Unique, lower case with dashes: `mirage-t-window-spawn-3` |
| `map`, `side` | Same values as above |
| `grenade` | `smoke`, `flash`, `he`, `molotov` or `decoy` |
| `target` | Where it lands, short enough for a button |
| `spawn` | Spawn number, or `null` if it is not thrown from spawn |
| `position` | `x`, `y` and `z` from `getpos` |
| `angle` | Pitch and yaw from `getpos` |
| `throw` | `stand`, `crouch`, `walk`, `run`, `jump` or `run jump` |
| `click` | `left`, `right` or `both` mouse buttons |
| `instructions` | One or two short sentences, at most 140 characters |
| `images` | `stand` shows where to stand and `aim` shows the crosshair |
| `source` | Guide that showed the lineup exists, or `null` |
| `verified` | `true` only after the lineup was tested by hand in the game |

Positions, descriptions and screenshots are always our own. A guide can tell us
that a lineup exists and is credited in `source`, but nothing is copied from it.

## Recording a lineup

Record on a local offline server with CS2 started with `-insecure`, and take that
launch option away afterwards.

1. Stand at the lineup and aim. Type `getpos` in the console and copy the line.
2. Take one screenshot of where to stand and one of the crosshair.
3. Save both from the `companion` folder:

```powershell
.venv\Scripts\python -m lineup_tools.record de_mirage T Window --spawn SPAWN --getpos "GETPOS LINE" --stand STAND.png --aim AIM.png --throw jump --text "SHORT INSTRUCTIONS"
```

It is saved with `verified` set to `false`. Debug builds of the app show it marked
as not verified, so it can be tested. Set `verified` to `true` after that.

For a new map, read its spawns first:

```powershell
.venv\Scripts\python -m lineup_tools.spawns de_mirage T --target Window
```
