## Input: League of Legends games

These games are League of Legends (Summoner's Rift, 5v5), not Dota 2. The labels mean the same thing; map Dota terms to
League ones ("mmr" is like "elo"/"LP", "commend" is like "honor", "jungle"/"jg", "adc", "supp" are roles).

For each game you get the roster, then its events in time order, then the list of units to label.

Roster: one line per player, `P# team position champion rank`. P1-P5 are blue, P6-P10 are red. Players are only ever
named by P#; real names were replaced with P#, including inside chat text.

Event lines start with game time `mm:ss`:
- `chat P# [All] #id: text`: typed all-chat, seen by both teams. Team chat isn't recorded. Lines that share an `#id` were
  merged into one unit. Chat times can be 1-2 s late relative to timeline events.
- `kill P# killed P#`: a champion kill, with assists, first blood, multikills and shutdowns.
- `objective <team> P# took <monster>`, `building <team> P# destroyed <team> <lane> <tower|inhibitor>`.
- `ping P# (team): ...`: a map ping, seen only by the pinger's team; context, not speech.
- `P# disconnected` / `P# reconnected`: context only.
Some games are shown with chat only and no other events; then judge from the chat alone.
