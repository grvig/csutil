# Roadmap

One version is finished and tested before the next one starts.

## v1: Mirage T side

Laptop program

- [x] Find the CS2 install through Steam's library folders, or ask for it
- [x] Write the GSI config and say when CS2 needs a restart
- [x] Receive GSI posts on 127.0.0.1 and check the token
- [x] Turn GSI data into map, mode, side, round phase, bomb state and grenades
- [x] Replay tool for saved payloads
- [x] Send the state to the phone over a WebSocket
- [x] Announce the laptop on the network
- [x] Detect a firewall that blocks the phone
- [x] Tray icon with status, address, start with Windows and quit
- [x] Packaged as an exe

Android app

- [x] Remember the laptop and reconnect
- [ ] Find the laptop on its own, tested on a real phone
- [x] Type an address by hand
- [x] Follow the match: map, side and round phase
- [x] Numbered T spawn picture
- [x] Lineup screen with stand, aim, throw type and zoom
- [x] Short list of other smokes
- [x] Back to the spawn picture every round
- [x] Screen stays on during a match
- [x] Browse by hand with the laptop off
- [x] Small states for no connection, no match, CT side and unsupported map

Lineup data

- [x] Documented schema and validator
- [x] Mirage T spawns taken from the game files
- [x] Recording tool for getpos output and screenshots
- [x] Real GSI payloads saved as fixtures
- [x] Scripted throws and aim search on an offline server
- [ ] Spawns CS2 really uses counted in the game
- [ ] Window smoke recorded and verified for each T spawn
- [ ] Other Mirage T smokes recorded and verified

Done when three real matches have been played with the phone only touched to tap
a spawn.

## Later

- v1.1: Mirage CT side, hide smokes that were not bought, favourites
- v1.2: post-plant mode, switching to molotov lineups once the bomb is planted
- v1.3: practice mode with copyable setpos commands and a log of landed throws
- v2: the other maps one at a time: Ancient, Anubis, Cache, Dust II, Inferno and
  Nuke, after checking the current Active Duty pool
- v2.1: executes, which group several smokes
- v2.2: add a lineup from getpos output and a screenshot
- v3: find popular lineups from pro demos (optional)

Not planned: accounts, community uploads and in-game overlays.
