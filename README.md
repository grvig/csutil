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

Mirage has 21 recorded smokes, but none has been thrown by hand yet. Until then they
only show in practice mode, because a match shows tested lineups only. To test them, see
[lineups/README.md](lineups/README.md#recording-a-lineup).

## Folders

| Folder | Contents |
| --- | --- |
| `companion/` | Laptop program, Python |
| `android/` | Phone app, Kotlin and Jetpack Compose |
| `lineups/` | Lineup and spawn data, one folder per map |

See [ROADMAP.md](ROADMAP.md) for what works and what is planned.

## Laptop setup

Needs Windows and Python 3.12 or newer.

```powershell
cd companion
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[build]"
.venv\Scripts\python build_exe.py
```

Start `companion\dist\CS2 Utility Companion.exe`. On the first run it finds CS2,
adds its Game State Integration file to `game/csgo/cfg` and shows an icon in the
system tray. If CS2 was open, restart it once. The tray menu shows the status and
the laptop's address, and can start the program with Windows.

If Windows asks about network access, allow it for the kind of network you use.

## Phone setup

Needs Android 10 or newer. Build the app with Android Studio or JDK 17 and newer:

```powershell
cd android
.\gradlew :app:assembleRelease
```

Install `android\app\build\outputs\apk\release\app-release.apk`. Android 17 asks for
access to nearby devices, which is what lets the app reach the laptop.

The app finds the laptop on its own when both are on the same network. If it does
not, tap the connection status and type the address from the tray menu.

## Using the app

- Tap the map name to look at another map or side.
- Once the round is live, lineups for grenades you do not have are hidden. This can
  be turned off under the connection status.
- A spawn without its own Window smoke lists the Window smokes thrown from elsewhere first.
- With many lineups, the `A`, `B` and `Mid` buttons show only that part of the map.
- The lists are sorted by part of the map. The star keeps a lineup at the front of its
  part.
- When the bomb is planted, the app switches to post-plant lineups you can throw.
- Practice mode, also under the connection status, shows untested lineups, counts how
  many throws land and copies the `setpos` command for a server with cheats on. The
  lists then show how often each lineup landed, and "Next untested" goes to the next
  one that still needs a try.
- In practice mode, "It works in the game" adds an untested lineup to your matches. It
  counts on this phone only. "Share", under the connection status, sends the command
  that marks those lineups as tested on the laptop too.

If something does not work, look in `%LOCALAPPDATA%\CS2 Utility Companion\log.txt`.

"Record match data to a file" in the tray menu saves what CS2 sends until you turn it
off. Names, Steam IDs and the token are taken out, and the file stays on the laptop.

## Adding your own lineup

1. On a local server, stand at the lineup, aim, and type `getpos` in the console.
2. Get that line and two screenshots onto the phone: where you stand and where you
   aim.
3. Tap the connection status, then "Add a lineup".

It opens in practice mode, marked as not verified. Tap "It works in the game" once you
have landed it, and it shows up in matches too. Own lineups stay on the phone and are
removed when the app is uninstalled.

To keep one for good, tap "Share" and send the zip to the laptop, for example with
Quick Share or a USB cable. Then add it to `lineups` from the `companion`
folder, as described in [lineups/README.md](lineups/README.md#lineups-from-the-phone).

## If the phone does not connect

- **Windows Firewall.** If it blocks the program, the tray menu has an item to let
  the phone through. It needs admin rights and only opens the local network. The
  same rule by hand, in a terminal run as administrator:

  ```powershell
  netsh advfirewall firewall add rule name="CS2 Utility Companion" dir=in action=allow program="C:\PATH\TO\CS2 Utility Companion.exe" profile=any remoteip=localsubnet
  ```

- **College or public Wi-Fi.** These networks often stop devices from seeing each
  other. Turn on the phone's hotspot and connect the laptop to it, or use the
  mobile hotspot in Windows settings and connect the phone to that.
- **VPN.** Turn it off on both devices, or allow local network access in it.

## Development

```powershell
cd companion
.venv\Scripts\python -m pip install -e ".[dev,tools]"
.venv\Scripts\python -m pytest
.venv\Scripts\python -m ruff check .
.venv\Scripts\python -m mypy
```

The whole chain can be tried without CS2. Start the laptop program in one terminal
and send it a saved match from another:

```powershell
.venv\Scripts\python -m cs2_companion --console
.venv\Scripts\python -m cs2_companion.replay tests\fixtures\handwritten_mirage.jsonl
```

Debug builds of the app include a fake map for trying things out.

Lineup data is described in [lineups/README.md](lineups/README.md).

## What it does not do

It only reads what CS2 sends through Game State Integration. It does not read
game memory, capture the screen, draw over the game or send any input to it.
Match data stays on your local network.

## Licence

MIT. This project is not affiliated with or endorsed by Valve. Counter-Strike is
a trademark of Valve Corporation.
