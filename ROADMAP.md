# Roadmap

The code for v1.1 to v2.2 was written before v1 was tested in real matches. A box is
ticked when the code is done. Lineups are ticked once they are verified in the game.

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
- [x] Find the laptop on its own, tested on a real phone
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
- [x] Spawns CS2 really uses counted in the game
- [x] Lists sorted by part of the map
- [x] Tools that measure guide smokes and throw saved ones again
- [ ] Those two tools tried on a local server
- [ ] Window smoke recorded and verified for each T spawn
- [ ] Other Mirage T smokes recorded and verified

Done when three real matches have been played with the phone only touched to tap
a spawn.

## v1.1: Mirage CT side

- [x] Mirage CT spawns taken from the game files
- [x] List of lineups for sides without a spawn picture
- [x] Hide grenades that were not bought
- [x] Favourites
- [ ] Mirage CT lineups recorded and verified

## v1.2: Post-plant mode

- [x] Switch to post-plant lineups once the bomb is planted
- [ ] Mirage molotov lineups recorded and verified

## v1.3: Practice mode

- [x] Copyable setpos commands
- [x] Log of landed throws
- [x] Tried on a local server
- [x] Mark a lineup as tested on the phone
- [ ] Marking and sharing tried on a real phone

## v2: Other maps

These are the other maps in the Active Duty pool, checked on 20 December 2026.

- [x] Map picker
- [x] Spawns of Ancient, Anubis, Cache, Dust II, Inferno and Nuke taken from the
  game files
- [x] Workshop guides found for every map
- [ ] Ancient lineups
- [ ] Anubis lineups
- [ ] Cache lineups
- [ ] Dust II lineups
- [ ] Inferno lineups
- [ ] Nuke lineups

## v2.1: Executes

- [x] Groups of lineups in the data and the app
- [ ] First Mirage execute recorded and verified

## v2.2: Own lineups

- [x] Add a lineup on the phone from getpos output and two pictures
- [x] Share it from the phone and add it to the lineups folder on the laptop
- [x] Tried on a real phone

## Later

- v3: find popular lineups from pro demos (optional)

Not planned: accounts, community uploads and in-game overlays.
