# Roadmap

One version is finished and tested before the next one starts.

## v1: Mirage T side

Laptop program

- [ ] Find the CS2 install through Steam's library folders, or ask for it
- [ ] Write the GSI config and say when CS2 needs a restart
- [ ] Receive GSI posts on 127.0.0.1 and check the token
- [ ] Turn GSI data into map, mode, side, round phase, bomb state and grenades
- [ ] Replay tool for saved payloads
- [ ] Send the state to the phone over a WebSocket
- [ ] Announce the laptop on the network
- [ ] Detect a firewall that blocks the phone
- [ ] Tray icon with status, address, start with Windows and quit
- [ ] Packaged as an exe

Android app

- [ ] Find the laptop, remember it and reconnect
- [ ] Type an address by hand
- [ ] Follow the match: map, side and round phase
- [ ] Numbered T spawn picture
- [ ] Lineup screen with stand, aim, throw type and zoom
- [ ] Short list of other smokes
- [ ] Back to the spawn picture every round
- [ ] Screen stays on during a match
- [ ] Browse by hand with the laptop off
- [ ] Small states for no connection, no match, CT side and unsupported map

Lineup data

- [ ] Documented schema and validator
- [ ] Mirage T spawns taken from the game files
- [ ] Recording tool for getpos output and screenshots
- [ ] Real GSI payloads saved as fixtures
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
