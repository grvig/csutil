# CS2 Utility Companion

A phone app that shows the right grenade lineup while you play Counter-Strike 2.

```
CS2 -> laptop program -> Android app
```

CS2 reports the map, side and round phase to a small program on the laptop
through Valve's Game State Integration. The program passes that on to the phone
over the local network. When freeze time starts on Mirage T side, the phone
shows a numbered picture of T spawn. Tap your spot to see the window smoke for
it.

Game State Integration does not say where a playing player is, so the tap is
needed.

## Folders

| Folder | Contents |
| --- | --- |
| `companion/` | Laptop program, Python |
| `android/` | Phone app, Kotlin and Jetpack Compose |
| `lineups/` | Lineup and spawn data, one folder per map |

See [ROADMAP.md](ROADMAP.md) for what works and what is planned.

## What it does not do

It only reads what CS2 sends through Game State Integration. It does not read
game memory, capture the screen, draw over the game or send any input to it.
Match data stays on your local network.

## Licence

MIT. This project is not affiliated with or endorsed by Valve. Counter-Strike is
a trademark of Valve Corporation.
