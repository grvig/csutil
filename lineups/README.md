# Lineup data

Each map has a folder with a `map.json` and an `images` folder. The phone app
reads every folder here when it is built, so a new map needs no code changes.

Check the data after every edit:

```powershell
cd companion
.venv\Scripts\python -m lineup_tools.validate
```

List all the tools described below:

```powershell
.venv\Scripts\python -m lineup_tools
```

See how far each map is, with the spawns that still need a lineup:

```powershell
.venv\Scripts\python -m lineup_tools.status
```

## map.json

| Field | Meaning |
| --- | --- |
| `map` | Name CS2 uses, such as `de_mirage` |
| `name` | Name shown in the app |
| `sides` | `T`, `CT` or both. The app treats a missing side as unsupported. |
| `lineups` | List of lineups, see below |
| `executes` | Groups of lineups thrown together, see below. Can be left out. |

Each side has:

| Field | Meaning |
| --- | --- |
| `spawnTarget` | Target shown when a spawn is tapped, such as `Window`. With `null` the app opens on the list of lineups instead of the spawn picture. |
| `spawnSource` | How the spawns were confirmed |
| `spawns` | `number`, `x`, `y`, `z`, `yaw` and `priority` for each spawn |

Spawn numbers are our own labels. CS2 does not number spawns. They go by
priority first, then from the top of the map down, and left to right.
`priority` comes from the game files. The app only shows priority 0 spawns: over 30
bot rounds on every map, CS2 never used the others in a 5 v 5 match.

## Lineups

| Field | Meaning |
| --- | --- |
| `id` | Unique, lower case with dashes: `mirage-t-window-spawn-3` |
| `map`, `side` | Same values as above |
| `grenade` | `smoke`, `flash`, `he`, `molotov` or `decoy` |
| `target` | Where it lands, short enough for a button |
| `area` | Part of the map it is for, such as `A`, `Mid` or `B`. The app groups its lists by it. Can be left out. |
| `spawn` | Spawn number, or `null` if it is not thrown from spawn |
| `position` | `x`, `y` and `z` from `getpos` |
| `angle` | Pitch and yaw from `getpos` |
| `landing` | `x`, `y` and `z` of the place where the smoke went off when it was measured. Can be left out. |
| `throw` | `stand`, `crouch`, `walk`, `run`, `jump` or `run jump` |
| `click` | `left`, `right` or `both` mouse buttons |
| `instructions` | One or two short sentences, at most 140 characters |
| `images` | `stand` shows where to stand and `aim` shows the crosshair |
| `postPlant` | `true` for a lineup that is only useful once the bomb is planted. Can be left out. |
| `source` | Guide that showed the lineup exists, or `null` |
| `verified` | `true` only after the lineup was tested by hand in the game |

Positions, descriptions and screenshots are always our own. A guide can tell us
that a lineup exists and is credited in `source`, but nothing is copied from it.

## Executes

| Field | Meaning |
| --- | --- |
| `name` | Short enough for a button, such as `A hit` |
| `side` | `T` or `CT` |
| `lineups` | The `id` of each lineup, in the order they are thrown |

The app shows an execute once all of its lineups are verified.

## Recording a lineup

Record on a local offline server only. Close CS2 and start it with this command,
then leave the window open until you have closed CS2 again:

```powershell
.venv\Scripts\python -m lineup_tools.start_game
```

It adds `-insecure` for this one launch and puts your CS2 settings back afterwards.
If you put `-insecure` in the Steam launch options instead, take it out afterwards.

Steam's firewall rule lets the whole network reach CS2, and this console has no
password. Block it for other devices once, in a terminal opened as administrator:

```powershell
netsh advfirewall firewall add rule name="CS2 console" dir=in action=block protocol=TCP localport=29000
```

The tools below type into the console through that port. They refuse to run when CS2
was started without `-insecure` or is not on a local server.

1. Start a practice match on the map with cheats on.
2. Stand at the lineup, aim, and run this from the `companion` folder. CS2 has to be
   visible, because both pictures are taken from its window. The camera flies a few
   steps away for the picture of the spot. If something is in the way, run it again
   with `--turn 90`, `--turn 180` or `--turn 270`:

```powershell
.venv\Scripts\python -m lineup_tools.record de_mirage T Window --area Mid --spawn SPAWN --throw jump --text "SHORT INSTRUCTIONS"
```

To use a `getpos` line and screenshots you already have, add
`--getpos "GETPOS LINE"`, `--stand STAND.png` and `--aim AIM.png`.

It is saved with `verified` set to `false`. Practice mode in the app shows it
marked as not verified, so it can be tested. After you have landed it yourself, run
`.venv\Scripts\python -m lineup_tools.verify LINEUP-ID`.

To test many at once, load the map on a local server and run:

```powershell
.venv\Scripts\python -m lineup_tools.review de_mirage
```

It stands you at each unverified lineup with the grenade in hand. Throw it by hand,
then answer in the game chat: `y` when it landed, which marks it as verified, `n` to
leave it, `r` to go back and try again, or `q` to stop. When the lineup has a
`landing`, the chat also says how far from it your smoke went off.

A CS2 update can move a wall or change how grenades fly. To throw every saved smoke
again and compare it with its `landing`, load the map on a local server and run:

```powershell
.venv\Scripts\python -m lineup_tools.rethrow de_mirage
```

Add `--save` to measure the smokes that have no `landing` yet.

## Lineups from the phone

A lineup added on the phone can be shared as a zip with its two pictures. Add it with:

```powershell
.venv\Scripts\python -m lineup_tools.add_own own-1766384121000.zip
```

It gets an id like a recorded lineup and is saved as unverified, even if it was
marked as working on the phone. If that id is already taken, pick another with
`--id`. Delete the lineup on the phone afterwards, or it shows up twice.

## Workshop guides

CS2 map guides from the Steam Workshop tell us which lineups exist. List the ones
in the guides you are subscribed to:

```powershell
.venv\Scripts\python -m lineup_tools.guides de_mirage
```

Or download one without subscribing, with Valve's
[SteamCMD](https://developer.valvesoftware.com/wiki/SteamCMD). The number is at the end
of the guide's Workshop address:

```powershell
steamcmd +login anonymous +workshop_download_item 730 GUIDE-NUMBER +quit
```

Then add `--workshop` with its `steamapps\workshop\content\730` folder to the commands
here.

With the map loaded on a local server, throw their smokes to see which still land:

```powershell
.venv\Scripts\python -m lineup_tools.try_guide de_mirage
```

To find our own aim for the ones that land, in the middle of every aim that works:

```powershell
.venv\Scripts\python -m lineup_tools.measure de_mirage
```

It prints the command that stands you there with that aim, ready for
`lineup_tools.record`, and keeps the results in `data/measured`, which is not part of
the repository.

Nothing is copied into `map.json`. A lineup that works still has to be recorded with
our own position, pictures and wording, with the guide named in `source`.

## Searching for an aim

This throws from a spawn again and again, correcting the aim until the smoke lands
within 40 units of a place. Then it aims slightly wrong on purpose, to show how
forgiving the lineup is:

```powershell
.venv\Scripts\python -m lineup_tools.aim de_mirage T --spawn SPAWN --land X Y --throw jump
```

The result is only a starting point. It still has to be thrown by hand, recorded and
verified like any other lineup.

## Spawns

For a new map, read its spawns first:

```powershell
.venv\Scripts\python -m lineup_tools.spawns de_mirage T --target Window
```

After a CS2 update, compare the saved spawns of every map with the game files:

```powershell
.venv\Scripts\python -m lineup_tools.spawns --check
```

To see which spawns CS2 really uses, play quick rounds against bots and count where
everyone starts:

```powershell
.venv\Scripts\python -m lineup_tools.count_spawns de_mirage --rounds 30
```
