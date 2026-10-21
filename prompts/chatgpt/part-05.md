You label typed chat from League of Legends games (Summoner's Rift, 5v5) for a research study on in-game toxicity. The study
asks whether what players say to each other makes someone want to stop playing.

## Input

You get the game's roster, then the game's events in time order for a whole game, then the task.

Roster: one line per player, `P# team position champion rank`. P1-P5 are blue, P6-P10 are red. Rank is the player's
current ranked tier and division (or "unranked"). Players are only ever named by P#; real names were replaced with P#,
including inside chat text.

Event lines start with game time `mm:ss`:
- `chat P# [All] #id: text`: typed all-chat. Both teams see it. Team chat isn't recorded, so you only see all-chat. Chat
  times can be 1-2 s late relative to timeline events.
- `kill P# killed P#`: a champion kill, with assists, first blood, multikills and shutdowns. "minions/turret" means no
  champion got the kill.
- `objective <team> P# took <monster>`: dragons, Baron, Herald, Voidgrubs; "(stolen)" means the other team was taking it.
- `building <team> P# destroyed <team> <lane> <tower|inhibitor>`: the first team took the second team's structure.
- `ping P# (team): ...` and `share P# (team): ...`: map pings and client-generated lines such as "Yone used Flash" or
  "R - Ready". Only the sender's own team sees these. They are not speech; use them only as context (for example a burst
  of "?" or "enemy missing" pings at a teammate who just died is often a taunt or flame).
- `P# disconnected` / `P# reconnected`, `announcement`, `system`, purchases and milestones: client lines, context only.

## Question

Is the chat line toxic speech that could make a player want to stop playing?

Judge every chat line (each has an #id) on its own, using only the events at or before it as context. Don't use anything that happens later in the game. Context means: who said it (team, role, how their game
is going), who it's aimed at, what just happened (a death, a lost objective, a stolen Baron), and what was said before
(an ongoing argument, a running joke, friendly chat between opponents).

Severity:
- 0, not toxic: neutral talk, game coordination, questions, "gg", "gg wp", "nice", compliments, jokes no one is the butt
  of, self-deprecation ("i'm so bad lol"), friendly banter that both sides are clearly enjoying, complaints about the game
  itself rather than a person.
- 1, mild: low-impact negativity aimed at a person or team: snark, light blame ("jg diff", "nice ult"), "ez", "?" at
  someone, mocking a play, telling people to surrender, passive-aggressive comments.
- 2, moderate: direct insults ("you're trash", "uninstall", "brain dead"), flaming a teammate for their play, sustained
  harassment of one player, mocking someone's rank or ability in a way meant to hurt, crude sexual remarks, threats to
  grief, int, or AFK.
- 3, severe: slurs (racial, homophobic, ableist, etc.), hate speech, telling someone to kill themselves or hoping they
  die, threats of real-world harm, doxxing, sexual harassment, extreme or repeated abuse.

`toxic` must be true exactly when severity is 1 or more.

Category (pick the main one):
- `insult`: name-calling or demeaning a person.
- `slur`: a slur or hate term, used against anyone.
- `harassment`: repeated or targeted abuse, sexual remarks at a person, doxxing.
- `threat`: threats of harm, or to grief, int, or AFK.
- `flame_teammate`: blaming or berating one's own teammate.
- `taunt`: gloating or mocking the other team ("ez", "?", "1v9", "free").
- `banter`: playful trash talk with no clear intent to hurt; usually severity 0 or 1.
- `other`: toxic in another way (spam, encouraging others to report or flame someone, ...).
- `none`: not toxic.

Target: the P# the line is aimed at; `blue` or `red` for a whole team; `everyone` for both teams; `self` if the speaker
is talking about themselves; `none` if it's aimed at no one. Use context to resolve "you", "jungle", "our mid", a champion
name, and so on to a P# when you can.

Notes:
- Players often censor themselves ("f***", "k*s"). Judge by intent, as if uncensored.
- Typos, slang and non-English text are common: judge the meaning.
- Don't flag profanity on its own ("wtf", "shit") unless it is aimed at someone.
- Short context-free lines ("?", "lol", "ff") depend on context: "?" right after a teammate dies is a mild flame; "lol"
  on its own is usually nothing.
- When unsure between two severities, pick the lower one.

## Output

Return one JSON object per chat line, one per line (JSON Lines), in game order, and nothing else: no prose, no code fence.
Every chat line gets exactly one object. Fields, in this order:
{"game": <game id>, "id": <chat line #id>, "reasoning": "1-3 short sentences: who it's aimed at and why it is or isn't toxic",
 "toxic": bool, "severity": 0|1|2|3, "target": "P1".."P10"|"blue"|"red"|"everyone"|"self"|"none",
 "category": "insult"|"slur"|"harassment"|"threat"|"flame_teammate"|"taunt"|"banter"|"other"|"none",
 "conclusion": "one sentence"}

## Games in this message (5 games, 70 chat lines)

### Game 5660245705

Game: queue Solo. Roster:
P1 blue TOP Gangplank PLATINUM III
P2 blue JUNGLE Darius PLATINUM III
P3 blue MIDDLE Locke PLATINUM III
P4 blue BOTTOM Brand PLATINUM IV
P5 blue UTILITY Thresh PLATINUM III
P6 red TOP Malphite PLATINUM IV
P7 red JUNGLE Master Yi PLATINUM IV
P8 red MIDDLE Syndra PLATINUM III
P9 red BOTTOM Caitlyn PLATINUM II
P10 red UTILITY Neeko PLATINUM II

Events:
00:23 ping P2 (team): is asking for vision
00:24 ping P2 (team): is asking for vision
00:36 ping P5 (team): signals enemy has vision here
00:44 ping P9 (team): is asking for vision
00:52 ping P9 (team): is asking for vision
01:19 ping P4 (team): signals that enemies are missing
01:30 share P9 (team): Thresh used Exhaust
01:58 kill P3 killed P8 (first blood)
02:00 share P8 (team): Locke used Flash
02:01 share P8 (team): Locke used Ignite
02:03 ping P5 (team): signals enemy has vision here
02:11 ping P4 (team): signals that enemies are missing
02:23 ping P3 (team): is on the way
02:24 ping P2 (team): signals to be cautious
02:25 ping P2 (team): is asking for vision
02:30 ping P3 (team): is on the way
02:39 kill P4 killed P9 (assist P3,P5)
02:53 kill P7 killed P1 (assist P6)
03:05 share P3 (team): Caitlyn Barrier
03:06 share P3 (team): Caitlyn Flash
03:06 share P3 (team): Neeko Flash
03:30 ping P6 (team): signals to be cautious
03:33 share P6 (team): Darius - Alive
03:39 ping P6 (team): signals that enemies are missing
03:57 ping P5 (team): signals that enemies are missing
04:15 ping P7 (team): is on the way
04:32 ping P3 (team): has targeted P8 - (Syndra)
04:37 ping P3 (team): is asking for assistance
04:45 ping P9 (team): has targeted P4 - (Brand)
04:50 kill P10 killed P4 (assist P9)
04:54 share P10 (team): Brand used Flash
05:08 ping P4 (team): is on the way
05:13 ping P2 (team): signals to retreat
05:19 share P8 (team): Locke used Ignite
05:20 ping P4 (team): is on the way
05:22 ping P8 (team): has targeted P3 - (Locke)
05:23 kill P7 killed P1 (assist P6)
05:25 share P10 (team): Darius - Alive
05:27 share P1 (team): Malphite used Flash
05:27 ping P4 (team): signals that enemies are missing
05:28 ping P2 (team): is on the way
05:29 ping P2 (team): is on the way
05:30 ping P2 (team): is asking for assistance
05:31 ping P2 (team): is asking for assistance
05:38 ping P10 (team): signals that enemies are missing
05:39 kill P5 killed P10
05:55 kill P4 killed P9 (assist P2)
06:27 ping P4 (team): is on the way
06:31 share P6 (team): Gangplank R
06:32 share P6 (team): Gangplank R
07:06 ping P10 (team): is on the way
07:08 ping P5 (team): signals to retreat
07:09 ping P5 (team): signals to retreat
07:09 ping P2 (team): is on the way
07:10 ping P5 (team): signals to retreat
07:10 ping P2 (team): is on the way
07:12 ping P9 (team): signals that enemies are missing
07:12 ping P4 (team): signals that enemies are missing
07:12 ping P9 (team): signals that enemies are missing
07:14 ping P9 (team): signals that enemies are missing
07:31 kill P3 killed P8
07:35 ping P5 (team): signals that enemies are missing
07:36 share P8 (team): Locke used R - Purgatory
07:36 share P8 (team): Locke used Flash
07:36 ping P5 (team): signals that enemies are missing
07:45 ping P2 (team): signals enemy has vision here
07:47 ping P5 (team): signals that enemies are missing
08:16 ping P2 (team): is on the way
08:19 ping P8 (team): signals enemy has vision here
08:20 kill P5 killed P10 (assist P4)
08:21 kill P4 killed P9 (assist P5)
08:27 objective red P7 took Voidgrubs
08:33 ping P2 (team): is on the way
08:36 ping P4 (team): signals that enemies are missing
08:36 kill minions/turret killed P4
08:38 ping P4 (team): signals that enemies are missing
08:39 objective red P7 took Voidgrubs
08:46 objective red P7 took Voidgrubs (assist P8)
08:49 chat P4 [All] #78: faster back
08:56 objective blue P2 took Chemtech dragon (assist P3,P5)
09:01 kill P1 killed P6
09:05 share P6 (team): Gangplank used Flash
09:05 share P6 (team): Gangplank used Ignite
09:07 ping P10 (team): signals that enemies are missing
09:12 ping P8 (team): is asking for assistance
09:14 kill P7 killed P1 (assist P6)
09:20 kill P2 killed P8 (assist P3,P5)
09:23 ping P2 (team): is on the way
09:24 ping P2 (team): is on the way
09:28 ping P3 (team): is on the way
09:32 share P1 (team): Master Yi used Flash
09:32 share P1 (team): Master Yi used R - Highlander
09:36 ping P2 (team): is on the way
09:39 ping P1 (team): signals that enemies are missing
10:08 ping P8 (team): is on the way
10:12 kill P7 killed P2 (assist P6)
10:14 ping P8 (team): has targeted P1 - (Gangplank)
10:25 ping P4 (team): signals enemy has vision here
10:44 kill P9 killed P4
10:44 kill P4 killed P9 (assist P5)
10:48 kill P5 killed P10 (assist P4)
10:51 ping P10 (team): signals that enemies are missing
11:08 ping P5 (team): signals enemy has vision here
11:45 ping P2 (team): signals enemy has vision here
11:45 ping P5 (team): signals that enemies are missing
11:46 ping P5 (team): signals that enemies are missing
11:57 ping P2 (team): is on the way
11:59 ping P2 (team): is on the way
12:01 ping P8 (team): signals that enemies are missing
12:04 ping P5 (team): has targeted P10 - (Neeko)
12:06 ping P8 (team): signals that enemies are missing
12:20 ping P5 (team): signals enemy has vision here
12:22 share P5 (team): Master Yi used R - Highlander
12:23 kill P2 killed P10 (assist P4)
12:24 ping P10 (team): signals that enemies are missing
12:26 share P10 (team): Darius used Flash
12:41 kill P2 killed P9 (assist P4,P5)
12:43 ping P2 (team): is on the way
12:46 ping P8 (team): signals enemy has vision here
13:00 kill P10 killed P4
13:07 ping P3 (team): is on the way
13:15 kill P3 killed P8 (assist P5)
13:18 share P8 (team): Thresh used Exhaust
13:18 share P8 (team): Thresh used Hexflash
13:19 share P8 (team): Thresh used Hexflash
13:27 ping P1 (team): signals that enemies are missing
13:28 ping P1 (team): signals that enemies are missing
13:30 share P10 (team): Hextech Drake - Spawning in 0:26
13:41 kill P6 killed P1
13:56 share P4 (team): Hextech Drake - Spawning in
13:58 ping P5 (team): signals enemy has vision here
13:58 kill P2 killed P7 (shutdown of 4-kill streak)
14:00 ping P3 (team): signals that enemies are missing
14:06 share P5 (team): Hextech Drake - Alive
14:09 ping P5 (team): signals enemy has vision here
14:38 kill P3 killed P8
14:45 share P6 (team): Locke has a 437G bounty
14:47 ping P2 (team): is on the way
14:52 share P8 (team): Locke - Alive
14:55 ping P2 (team): is on the way
14:55 ping P3 (team): is asking for assistance
14:55 ping P2 (team): is on the way
14:58 share P9 (team): Neeko R - Ready
15:00 ping P2 (team): is asking for assistance
15:09 building blue P3 destroyed red mid outer tower
15:12 share P10 (team): Brand used Flash
15:17 kill P4 killed P9
15:19 kill P7 killed P4 (assist P9,P10)
15:21 share P9 (team): Neeko Flash - Ready
15:22 share P9 (team): Neeko Flash - Ready
15:31 kill P2 killed P7 (assist P5)
15:37 ping P4 (team): has targeted the Outer Turret (Plating 1/5)
15:37 kill P2 killed P10 (assist P5; double kill)
15:38 building blue P3 destroyed red bot outer tower
15:41 share P10 (team): Darius used R - Noxian Guillotine
15:41 share P10 (team): Darius used Primal Smite
15:41 share P10 (team): Thresh used R - The Box
15:44 share P6 (team): Darius has a 339G bounty
15:44 share P6 (team): Locke has a 449G bounty
15:45 share P6 (team): Brand - Respawning in 7s
15:47 share P6 (team): Thresh has a 470G bounty
15:47 ping P4 (team): is on the way
15:48 share P8 (team): Thresh - Alive
15:49 kill P6 killed P1
15:50 share P8 (team): Thresh - Alive
15:51 building red P8 destroyed blue mid outer tower
15:55 chat P3 [All] #166: syndra the afk farmer
16:08 objective blue P2 took Hextech dragon
16:36 share P6 (team): Locke has a 456G bounty
16:38 share P6 (team): Darius has a 342G bounty
16:38 share P6 (team): Thresh has a 470G bounty
16:42 ping P5 (team): signals to retreat
16:43 ping P5 (team): signals to retreat
16:47 kill P3 killed P6
16:48 kill P8 killed P4
16:49 ping P5 (team): is on the way
16:51 kill P7 killed P3 (assist P6; shutdown of 5-kill streak)
16:54 ping P2 (team): is on the way
16:58 ping P2 (team): is on the way
17:10 kill P1 killed P9
17:13 share P9 (team): Gangplank used Flash
17:13 system: [Party] P6 (Malphite): Caitlyn - Respawning in 31s
17:14 share P6 (team): Gangplank - Alive
17:23 kill P2 killed P10 (assist P5)
17:26 system: [Party] P6 (Malphite): Neeko - Respawning in 22s
17:26 kill P2 killed P8 (assist P5; double kill)
17:28 system: [Party] P6 (Malphite): Neeko - Respawning in 21s
17:28 system: [Party] P6 (Malphite): Caitlyn - Respawning in 16s
17:28 system: [Party] P6 (Malphite): Syndra - Respawning in 38s
17:28 ping P4 (team): signals that enemies are missing
17:29 share P8 (team): Neeko - Respawning in 19s
17:31 share P8 (team): Neeko - Respawning in 18s
17:33 share P8 (team): Neeko - Respawning in 15s
17:42 share P8 (team): Neeko - Respawning in 6s
17:43 share P8 (team): Neeko - Respawning in 5s
17:43 system: [Party] P6 (Malphite): Syndra - Respawning in 23s
17:43 system: [Party] P6 (Malphite): Caitlyn - Alive
17:44 system: [Party] P6 (Malphite): Neeko - Respawning in 4s
17:46 ping P2 (team): is on the way
17:52 share P8 (team): Neeko - Alive
17:53 share P8 (team): Neeko - Alive
17:56 ping P5 (team): signals that enemies are missing
17:58 ping P5 (team): signals that enemies are missing
18:02 ping P8 (team): signals enemy has vision here
18:03 ping P8 (team): signals enemy has vision here
18:10 share P2 (team): Smite - 40s - 1400 True Damage
18:13 share P8 (team): Neeko - Alive
18:14 share P8 (team): Neeko - Alive
18:16 share P8 (team): Neeko - Alive
18:17 objective blue P4 took Herald (assist P2,P3,P5)
18:21 ping P2 (team): is on the way
18:22 ping P5 (team): signals to retreat
18:24 ping P5 (team): signals to retreat
18:24 ping P2 (team): is on the way
18:40 building blue P3 destroyed red top outer tower
18:46 kill P2 killed P6 (assist P3)
18:47 building red P9 destroyed blue bot outer tower
18:49 ping P3 (team): is on the way
18:52 kill P3 killed P7 (assist P2)
18:53 ping P8 (team): signals to retreat
18:58 kill P2 killed P10 (assist P1,P3)
18:58 kill P8 killed P4
19:00 ping P4 (team): signals that enemies are missing
19:11 share P8 (team): Neeko - Respawning in 15s
19:13 ping P3 (team): is on the way
19:14 ping P2 (team): is defending the Inner Turret (Plating 3/5)
19:18 ping P4 (team): is on the way
19:26 kill P3 killed P9 (assist P5)
19:37 ping P8 (team): is on the way
19:37 ping P4 (team): is on the way
19:45 kill P8 killed P1
20:12 ping P2 (team): is on the way
20:15 chat P3 [All] #232: ?
20:20 chat P3 [All] #233: why r u not respecting lockes dmg
20:22 ping P2 (team): signals that enemies are missing
20:22 chat P3 [All] #235: please
20:22 ping P2 (team): signals to retreat
20:22 chat P3 [All] #237: xD
20:23 ping P2 (team): is defending the Outer Turret (Plating 1/5)
20:31 building red P8 destroyed blue top outer tower
20:34 chat P10 [All] #240: when
20:48 share P4 (team): Master Yi used Flash
20:51 ping P3 (team): has targeted P10 - (Neeko)
20:53 chat P3 [All] #243: ur flash
20:56 share P9 (team): Cloud Drake - Spawning in 0:12
20:59 share P9 (team): Darius has a 700G bounty
21:08 ping P5 (team): signals enemy has vision here
21:11 ping P5 (team): signals enemy has vision here
21:12 ping P3 (team): is on the way
21:15 ping P2 (team): signals enemy has vision here
21:22 kill P8 killed P1
21:22 kill P3 killed P9 (assist P4,P5)
21:24 ping P9 (team): has targeted P3 - (Locke)
21:27 kill P4 killed P10 (assist P2,P5)
21:32 ping P2 (team): is on the way
21:33 ping P2 (team): is defending the Inner Turret (Plating 4/5)
21:37 ping P2 (team): signals P3 - (Locke) to fall back
21:39 ping P2 (team): signals P3 - (Locke) to fall back
21:39 ping P2 (team): is defending the Inner Turret (Plating 4/5)
21:47 objective blue P2 took Cloud dragon (assist P4,P5)
21:48 share P8 (team): Thresh - Alive
21:49 share P8 (team): Thresh - Alive
21:50 share P8 (team): Thresh - Alive
22:11 ping P4 (team): is on the way
22:37 kill P7 killed P3 (assist P6; shutdown of 3-kill streak)
22:39 chat P3 [All] #265: dwag
22:44 chat P3 [All] #266: ur following me around like a roach
22:45 chat P3 [All] #267: go away
22:45 chat P3 [All] #268: LMAO
22:46 kill P1 killed P8 (shutdown of 3-kill streak)
22:47 kill P8 killed P1
22:57 kill P7 killed P2 (assist P6; shutdown of 9-kill streak)
22:58 ping P9 (team): signals that enemies are missing
23:06 ping P8 (team): signals to retreat
23:20 kill P9 killed P4 (assist P10)
23:25 building red P9 destroyed blue mid inner tower
23:26 ping P4 (team): is defending the Inner Turret (Plating 1/5)
23:47 ping P9 (team): is asking for assistance
23:48 ping P9 (team): is asking for assistance
23:50 ping P9 (team): is asking for assistance
23:55 kill P9 killed P3 (assist P10)
24:04 share P4 (team): Cloud Drake - Spawning in 2:44
24:07 share P4 (team): Baron Nashor - Alive
24:10 ping P4 (team): is on the way
24:15 ping P10 (team): signals that enemies are missing
24:23 ping P2 (team): is on the way
24:30 ping P10 (team): signals enemy has vision here
24:35 ping P10 (team): signals that enemies are missing
24:51 ping P5 (team): signals to retreat
25:04 ping P4 (team): is on the way
25:11 ping P5 (team): signals enemy has vision here
25:13 ping P10 (team): signals to retreat
25:14 ping P4 (team): is on the way
25:16 kill P3 killed P9 (assist P5)
25:24 ping P2 (team): signals to be cautious
25:24 ping P4 (team): signals that enemies are missing
25:25 ping P4 (team): signals that enemies are missing
25:25 ping P8 (team): is on the way
25:26 ping P4 (team): signals to retreat
25:26 ping P2 (team): signals to be cautious
25:30 share P4 (team): Cloud Drake - Spawning in 1:18
25:37 ping P2 (team): is on the way
25:37 kill P8 killed P3
25:39 ping P3 (team): has targeted P8 - (Syndra)
25:39 ping P4 (team): is on the way
25:40 ping P9 (team): has targeted P2 - (Darius)
25:42 kill P2 killed P8 (assist P3,P5)
25:49 kill P4 killed P7 (assist P2,P5)
25:53 ping P9 (team): is defending the Inner Turret (Plating 4/5)
25:55 ping P2 (team): is on the way
25:56 ping P2 (team): is on the way
26:01 ping P2 (team): signals P1 - (Gangplank) to fall back
26:05 ping P2 (team): is on the way
26:05 ping P4 (team): is on the way
26:07 share P9 (team): R - Ready (In range: No Targets)
26:07 ping P9 (team): is on the way
26:08 share P4 (team): Cloud Drake - Spawning in 0:40
26:09 ping P6 (team): signals to retreat
26:10 ping P6 (team): signals enemy has vision here
26:12 share P5 (team): Malphite Unleashed Teleport
26:12 ping P2 (team): has targeted the Baron Nashor (100%)
26:12 share P5 (team): Malphite Unleashed Teleport
26:12 share P1 (team): Malphite Unleashed Teleport
26:13 ping P2 (team): has targeted the Baron Nashor (100%)
26:13 ping P4 (team): is asking for assistance
26:13 share P9 (team): Malphite - Alive
26:13 ping P2 (team): has targeted the Baron Nashor (99%)
26:13 share P9 (team): Malphite - Alive
26:18 ping P9 (team): is asking for assistance
26:19 ping P7 (team): is asking for assistance
26:29 ping P5 (team): signals enemy has vision here
26:31 ping P2 (team): has targeted the Baron Nashor (43%)
26:41 objective blue P2 took Baron (assist P1,P4,P5)
26:44 ping P8 (team): is on the way
26:44 kill P4 killed P10 (assist P5)
26:46 ping P4 (team): signals that enemies are missing
26:46 ping P5 (team): signals to retreat
26:46 ping P10 (team): signals that enemies are missing
26:47 share P5 (team): Cloud Drake - Spawning in 0:01
26:47 kill P3 killed P9 (assist P4,P5)
26:48 share P5 (team): Cloud Drake - Spawning in
26:52 ping P2 (team): is on the way
26:58 chat P4 [All] #342: thank u cairt
27:01 chat P4 [All] #343: cait***
27:02 ping P4 (team): is on the way
27:02 ping P5 (team): signals that enemies are missing
27:03 ping P4 (team): is asking for assistance
27:04 ping P2 (team): is on the way
27:06 ping P9 (team): is defending the Inner Turret (Plating 4/5)
27:06 ping P3 (team): is on the way
27:08 ping P2 (team): signals to be cautious
27:08 objective red P7 took Cloud dragon (assist P5,P6)
27:13 chat P9 [All] #352: carrot makes more sense this game
27:17 kill P4 killed P7 (assist P3,P5)
27:18 kill P8 killed P4 (assist P6; shutdown of 3-kill streak)
27:22 share P4 (team): Syndra used R - Unleashed Power
27:22 kill P8 killed P5 (assist P6,P7; double kill; shutdown of 3-kill streak)
27:23 ping P9 (team): has targeted P5 - (Thresh)
27:32 kill P3 killed P6 (assist P1,P2,P4,P5)
27:34 ping P8 (team): is on the way
27:41 ping P8 (team): has targeted P1 - (Gangplank)
27:45 kill P8 killed P1 (assist P10)
28:00 kill P3 killed P8 (shutdown of 3-kill streak)
28:10 share P6 (team): Darius used Flash
28:52 ping P3 (team): is on the way
28:54 ping P8 (team): is on the way
28:58 ping P8 (team): is on the way
28:59 ping P8 (team): is on the way
28:59 ping P3 (team): is on the way
29:01 ping P9 (team): is defending the Inner Turret (Plating 3/5)
29:06 kill P7 killed P4 (assist P9,P10)
29:07 kill P3 killed P10 (assist P5)
29:08 ping P4 (team): signals that enemies are missing
29:08 kill P5 killed P8 (assist P3)
29:08 kill P8 killed P3 (assist P7; shutdown of 4-kill streak)
29:10 kill P7 killed P5 (assist P8,P9,P10; double kill)
29:13 ping P8 (team): has targeted the Inhibitor Turret (Plating 5/5)
29:13 ping P9 (team): has targeted the Inhibitor Turret (Plating 5/5)
29:14 ping P9 (team): has targeted the Inhibitor Turret (Plating 5/5)
29:26 ping P2 (team): is on the way
29:27 share P9 (team): Darius has a 140G bounty
29:38 kill P7 killed P2 (assist P6,P9)
29:41 kill P7 killed P1 (assist P6,P9; double kill)
29:42 kill P1 killed P9
29:49 ping P4 (team): signals that enemies are missing
29:50 ping P8 (team): signals to retreat
29:51 chat P3 [All] #386: LOL
29:53 building red P6 destroyed blue mid base tower
29:54 ping P4 (team): signals that enemies are missing
29:57 share P8 (team): Brand - Alive
29:57 ping P4 (team): is on the way
29:58 share P8 (team): Locke - Respawning in 6s
30:00 share P8 (team): Thresh - Alive
30:00 ping P9 (team): is on the way
30:01 building red P7 destroyed blue mid inhibitor
30:43 ping P8 (team): signals enemy has vision here
30:57 ping P6 (team): signals to all in
30:58 ping P6 (team): signals to all in
30:58 ping P10 (team): is on the way
31:05 ping P8 (team): signals enemy has vision here
31:10 kill P7 killed P1 (assist P6)
31:12 ping P2 (team): is on the way
31:18 kill P7 killed P5 (assist P6; double kill)
31:19 kill P2 killed P7 (assist P4,P5; shutdown of 6-kill streak)
31:23 ping P8 (team): signals to retreat
31:24 ping P8 (team): signals to retreat
31:24 kill P2 killed P10 (assist P4,P5; double kill)
31:26 ping P6 (team): signals to retreat
31:27 kill P3 killed P6 (assist P2,P4,P5)
31:33 kill P8 killed P3 (assist P6,P9,P10)
31:35 kill P2 killed P9
31:39 kill P4 killed P8 (assist P2)
31:42 share P5 (team): Cloud Drake - Spawning in 0:27
31:46 ping P8 (team): signals that enemies are missing
31:52 ping P8 (team): has targeted the Nexus Turret (100%)
31:58 share P1 (team): Cloud Drake - Spawning in 0:11
32:03 ping P4 (team): is on the way
32:10 ping P1 (team): is on the way
32:10 ping P8 (team): signals enemy has vision here
32:11 ping P8 (team): signals enemy has vision here
32:12 share P8 (team): Cloud Drake - Alive
32:13 share P8 (team): Cloud Drake - Alive
32:19 share P6 (team): Unleashed Teleport - Ready
32:25 share P8 (team): Unleashed Teleport - Ready
32:31 objective blue P2 took Cloud dragon (assist P1,P4,P5)
32:31 objective blue team claimed dragon soul
32:35 ping P2 (team): signals to retreat
32:36 ping P2 (team): signals to retreat
32:36 ping P2 (team): signals enemy has vision here
32:38 ping P2 (team): signals to retreat
32:41 ping P8 (team): is asking for assistance
32:42 ping P8 (team): is asking for assistance
32:42 ping P4 (team): signals that enemies are missing
32:42 ping P2 (team): is defending the Inner Turret (Plating 2/5)
32:45 ping P2 (team): signals to retreat
32:48 share P4 (team): Syndra Unleashed Teleport
32:50 share P4 (team): Malphite Unleashed Teleport
32:52 ping P9 (team): is on the way
32:53 kill P8 killed P4
32:57 ping P5 (team): signals that enemies are missing
33:01 share P5 (team): Brand - Respawning in 49s
33:03 ping P9 (team): is on the way
33:05 kill P3 killed P10 (assist P2)
33:06 kill P3 killed P7 (assist P2,P5; double kill)
33:08 ping P4 (team): signals that enemies are missing
33:08 ping P6 (team): signals to retreat
33:08 ping P9 (team): signals to be cautious
33:09 kill P8 killed P3 (assist P6)
33:10 ping P9 (team): signals to be cautious
33:10 ping P6 (team): signals to retreat
33:10 ping P9 (team): signals to be cautious
33:16 kill P8 killed P2 (assist P6,P10; double kill; shutdown of 3-kill streak)
33:23 share P8 (team): Darius used Flash
33:26 ping P4 (team): is defending the Inner Turret (Plating 1/5)
33:27 building red P9 destroyed blue bot inner tower
33:27 share P10 (team): Locke used R - Purgatory
33:27 ping P4 (team): is defending the Inhibitor Turret (Plating 5/5)
33:29 ping P4 (team): is on the way
33:31 ping P8 (team): is on the way
33:36 ping P6 (team): is on the way
33:38 kill P8 killed P1 (assist P6,P9)
33:44 building red P9 destroyed blue bot base tower
33:48 ping P4 (team): is on the way
33:49 building red P9 destroyed blue bot inhibitor
33:49 ping P8 (team): is on the way
33:52 ping P6 (team): is on the way
33:52 ping P4 (team): is on the way
33:57 ping P9 (team): is on the way
34:02 kill P8 killed P4
34:04 ping P4 (team): signals that enemies are missing
34:11 ping P7 (team): is on the way
34:20 ping P8 (team): is on the way
34:20 ping P6 (team): is on the way
34:20 building blue minions destroyed red top inner tower
34:31 ping P4 (team): has targeted the Inner Turret (Plating 2/5)
34:31 ping P4 (team): has targeted the Inner Turret (Plating 4/5)
34:33 ping P4 (team): has targeted the Inhibitor Turret (Plating 5/5)
34:36 ping P4 (team): is asking for vision
34:42 objective red P7 took Baron (assist P6,P10)
34:46 ping P6 (team): signals to retreat
34:49 ping P8 (team): has targeted the Inner Turret (Plating 2/5)
34:50 ping P2 (team): is asking for assistance
34:51 ping P2 (team): is asking for assistance
34:59 ping P8 (team): has targeted P3 - (Locke)
34:59 ping P5 (team): signals enemy has vision here
35:06 ping P2 (team): has targeted P8 - (Syndra)
35:08 ping P6 (team): signals to be cautious
35:10 ping P6 (team): signals to be cautious
35:10 ping P7 (team): is on the way
35:11 ping P4 (team): is on the way
35:12 ping P9 (team): is asking for vision
35:12 ping P9 (team): is asking for assistance
35:14 ping P9 (team): is asking for assistance
35:16 ping P3 (team): signals to be cautious
35:16 ping P4 (team): signals to retreat
35:18 ping P2 (team): signals enemy has vision here
35:18 ping P3 (team): signals to be cautious
35:19 ping P3 (team): has targeted P9 - (Caitlyn)
35:24 kill P9 killed P2 (assist P6,P7,P10)
35:25 kill P9 killed P3 (assist P8; double kill)
35:28 chat P3 [All] #500: ggs
35:32 ping P8 (team): is on the way
35:34 building red P9 destroyed blue top inner tower
35:39 ping P8 (team): has targeted the Inhibitor (100%)
35:50 kill P4 killed P6 (assist P1,P5)
35:53 building red P9 destroyed blue top base tower
36:01 kill P9 killed P4 (assist P6,P10)
36:03 kill P1 killed P9 (assist P4,P5; shutdown of 3-kill streak)
36:05 ping P3 (team): is defending the Nexus Turret (100%)
36:06 ping P2 (team): is defending the Nexus Turret (100%)
36:06 ping P3 (team): is defending the Nexus Turret (100%)
36:08 ping P2 (team): is defending the Nexus Turret (100%)
36:08 ping P4 (team): is asking for assistance
36:12 building red P8 destroyed blue mid inhibitor
36:18 ping P4 (team): is defending the Inhibitor (31%)
36:20 ping P4 (team): has targeted P8 - (Syndra)
36:21 ping P4 (team): is defending the Inhibitor (32%)
36:23 ping P2 (team): has targeted P8 - (Syndra)
36:23 building red P8 destroyed blue top inhibitor
36:28 ping P4 (team): signals enemy has vision here
36:32 building red minions destroyed blue mid nexus tower
36:37 kill P8 killed P3
36:39 share P6 (team): Syndra - Alive
36:41 share P6 (team): Syndra - Alive
36:54 share P3 (team): Syndra used R - Unleashed Power
36:57 ping P10 (team): is on the way
37:03 ping P4 (team): is on the way
37:07 share P4 (team): Master Yi used Flash
37:07 share P2 (team): Master Yi used Flash
37:08 share P10 (team): Gangplank used Flash
37:08 share P2 (team): Master Yi used R - Highlander
37:13 share P8 (team): Locke - Respawning in 26s
37:22 ping P10 (team): signals to retreat
37:25 kill P7 killed P2 (assist P6,P8,P10)
37:27 kill P6 killed P1 (assist P8)
37:34 share P8 (team): Unleashed Teleport - Ready
37:35 kill P4 killed P10 (assist P1,P2,P5)
37:46 chat P2 [All] #537: gg
37:50 kill P4 killed P7 (assist P3,P5)
37:50 kill P6 killed P4 (assist P8)
37:53 building red minions destroyed blue mid nexus tower
37:54 ping P10 (team): signals to retreat
37:55 kill P3 killed P8 (assist P5; shutdown of 6-kill streak)
37:57 kill P9 killed P3 (assist P6,P8)
37:57 ping P10 (team): has targeted the Nexus (100%)
37:57 ping P10 (team): has targeted the Nexus (83%)
37:57 ping P7 (team): has targeted the Nexus (84%)
37:59 ping P7 (team): has targeted the Nexus (83%)
37:59 ping P8 (team): has targeted the Nexus (83%)
37:59 ping P3 (team): signals that enemies are missing
37:59 chat P4 [All] #550: gg
38:00 kill P9 killed P5 (assist P6,P8; double kill)
38:02 share P5 (team): Brand - Respawning in 50s
38:04 share P5 (team): Gangplank - Respawning in 27s
38:04 chat P3 [All] #554: ggs
38:04 P5 disconnected (at game end)
38:06 chat P9 [All] #556: ez
38:06 share P6 (team): Syndra - Respawning in 53s
38:06 chat P10 [All] #558: gg
38:06 share P6 (team): Syndra - Respawning in 53s

Task for game 5660245705: judge each of its 22 chat lines (#78, #166, #232, #233, #235, #237, #240, #243, #265, #266, #267, #268, #342, #343, #352, #386, #500, #537, #550, #554, #556, #558). Output one JSON line per chat line, with "game": 5660245705.


### Game 5659754213

Game: queue Solo. Roster:
P1 blue TOP Mordekaiser EMERALD IV
P2 blue JUNGLE Dr. Mundo EMERALD IV
P3 blue MIDDLE Lissandra EMERALD IV
P4 blue BOTTOM Tristana EMERALD IV
P5 blue UTILITY Senna EMERALD IV
P6 red TOP Ambessa PLATINUM II
P7 red JUNGLE Lee Sin EMERALD II
P8 red MIDDLE Viktor EMERALD III
P9 red BOTTOM Ezreal PLATINUM II
P10 red UTILITY Seraphine EMERALD II

Events:
00:12 P7 purchased Oracle Lens
00:32 ping P2 (team): is on the way
00:33 ping P9 (team): signals enemy has vision here
00:36 ping P7 (team): signals that enemies are missing
01:25 ping P2 (team): is asking for assistance
01:33 ping P6 (team): signals to retreat
01:36 ping P4 (team): wants to push forward
01:38 kill P2 killed P7 (first blood)
02:08 ping P4 (team): is on the way
02:17 kill P10 killed P4 (assist P9)
02:19 kill P5 killed P9 (assist P4)
02:23 share P9 (team): Senna used Ignite
02:24 share P9 (team): Tristana used Heal
02:37 ping P5 (team): is on the way
02:40 kill P6 killed P1
02:43 share P6 (team): Mordekaiser used Ignite
02:44 ping P5 (team): is on the way
02:51 kill P7 killed P2
02:51 kill P4 killed P7 (assist P2,P5)
02:55 share P7 (team): Dr. Mundo used Flash
02:58 ping P8 (team): signals that enemies are missing
03:00 share P10 (team): Dr. Mundo used Flash
03:58 ping P4 (team): is on the way
03:58 ping P7 (team): is on the way
04:04 ping P4 (team): is on the way
04:09 ping P7 (team): is on the way
04:12 ping P8 (team): has targeted P2 - (Dr. Mundo)
04:14 kill P9 killed P4 (assist P10)
04:14 kill P4 killed P9 (assist P5)
04:15 kill P7 killed P1 (assist P6)
04:23 ping P6 (team): is on the way
04:24 share P6 (team): Wait For W - 4s
04:28 ping P7 (team): signals to retreat
04:49 share P7 (team): Dragon - Spawning in 0:11
05:09 share P9 (team): Senna used Flash
05:26 ping P7 (team): is on the way
05:27 ping P6 (team): signals that enemies are missing
05:40 ping P10 (team): signals to be cautious
05:43 ping P7 (team): is on the way
05:46 ping P8 (team): signals that enemies are missing
05:47 share P9 (team): Senna Flash
05:52 ping P10 (team): is on the way
05:55 ping P7 (team): is on the way
05:59 kill P9 killed P4 (assist P7,P10)
06:01 ping P8 (team): signals to be cautious
06:02 share P8 (team): Lissandra - Alive
06:03 ping P3 (team): signals enemy has vision here
06:06 ping P8 (team): is on the way
06:09 ping P7 (team): is on the way
06:50 ping P10 (team): is on the way
06:52 ping P7 (team): is on the way
06:55 ping P10 (team): signals enemy has vision here
06:56 kill P6 killed P1
06:58 ping P10 (team): signals to be cautious
07:00 ping P7 (team): is asking for assistance
07:03 ping P8 (team): is on the way
07:06 ping P8 (team): is on the way
07:14 ping P2 (team): signals that enemies are missing
07:14 kill P8 killed P2 (assist P7)
07:18 share P2 (team): Viktor used Flash
07:18 share P2 (team): Viktor used R - Guide Singularity
07:19 share P10 (team): Wait For W - 10s
07:22 ping P7 (team): is on the way
07:24 share P7 (team): Flash - Ready
07:24 share P7 (team): R - Ready
07:26 share P8 (team): Q (Evolved) - Ready
07:28 ping P4 (team): is on the way
07:29 ping P10 (team): signals enemy has vision here
07:42 ping P7 (team): is on the way
07:46 share P10 (team): Wait For W - 7s
07:51 share P9 (team): Tristana used Flash
07:54 ping P4 (team): is asking for assistance
07:55 ping P4 (team): is asking for assistance
07:56 ping P7 (team): signals enemy has vision here
07:59 ping P7 (team): is on the way
08:02 ping P10 (team): signals P7 - (Lee Sin) to fall back
08:08 ping P3 (team): signals enemy has vision here
08:19 kill P8 killed P5 (assist P7,P9,P10)
08:22 ping P9 (team): signals to retreat
08:23 ping P9 (team): signals to retreat
08:27 ping P9 (team): signals to retreat
08:28 share P9 (team): Tristana - Alive
08:29 ping P8 (team): has targeted the Hextech Drake (100%)
08:31 share P10 (team): Wait For W - 5s
08:32 share P10 (team): Wait For W - 5s
08:34 ping P9 (team): signals to retreat
08:39 ping P7 (team): is on the way
08:46 ping P9 (team): signals that enemies are missing
08:46 share P7 (team): Smite - 6s - 1000 True Damage
08:47 ping P9 (team): signals that enemies are missing
08:48 ping P9 (team): signals that enemies are missing
08:50 share P10 (team): Wait For E - 4s
08:51 kill P6 killed P1
08:59 objective red P7 took Hextech dragon (assist P8,P10)
09:00 ping P7 (team): is on the way
09:01 ping P10 (team): signals to be cautious
09:03 share P10 (team): Wait For R - 94s
09:06 ping P7 (team): is on the way
09:10 share P9 (team): Dr. Mundo Flash
09:13 ping P10 (team): signals to be cautious
09:22 ping P10 (team): is on the way
09:23 share P10 (team): Wait For R - 74s
09:33 objective blue P2 took Voidgrubs
09:34 share P10 (team): Wait For R - 64s
09:35 share P10 (team): Wait For Seraphine Exhaust - 122s
09:40 ping P7 (team): is on the way
09:41 objective blue P2 took Voidgrubs
09:43 share P8 (team): Teleport - Ready
09:44 ping P8 (team): signals that enemies are missing
09:45 objective blue P2 took Voidgrubs
09:57 ping P6 (team): signals enemy has vision here
10:00 ping P8 (team): signals that enemies are missing
10:01 ping P8 (team): signals to be cautious
10:04 ping P8 (team): signals that enemies are missing
10:06 ping P10 (team): signals that enemies are missing
10:08 ping P10 (team): is on the way
10:14 share P10 (team): Wait For R - 24s
10:15 share P10 (team): Wait For R - 23s
10:17 ping P3 (team): signals enemy has vision here
10:26 ping P7 (team): is on the way
10:38 ping P7 (team): is on the way
10:43 share P10 (team): R - Ready
10:45 kill P3 killed P7
10:50 ping P9 (team): signals to be cautious
10:50 share P7 (team): Lissandra used Flash
10:50 kill P6 killed P1
10:57 ping P3 (team): signals to retreat
11:02 ping P7 (team): signals that enemies are missing
11:04 ping P7 (team): is asking for assistance
11:04 ping P7 (team): signals that enemies are missing
11:04 ping P7 (team): is asking for assistance
11:05 kill P4 killed P10 (assist P5)
11:12 ping P10 (team): signals to be cautious
11:13 ping P10 (team): signals to be cautious
11:14 kill P9 killed P4 (assist P10)
11:18 kill P4 killed P9 (assist P5)
11:21 share P8 (team): Dr. Mundo R
11:33 share P10 (team): Cloud Drake - Spawning in 2:26
11:36 ping P8 (team): signals that enemies are missing
11:37 ping P3 (team): signals to retreat
11:38 ping P3 (team): signals to retreat
11:47 ping P3 (team): signals enemy has vision here
11:52 share P7 (team): Cloud Drake - Spawning in 2:07
12:09 ping P7 (team): is on the way
12:12 ping P8 (team): signals that enemies are missing
12:16 kill P9 killed P4 (assist P7,P10)
12:18 ping P8 (team): signals that enemies are missing
12:19 ping P8 (team): is asking for assistance
12:20 ping P8 (team): signals that enemies are missing
12:35 kill P7 killed P5 (assist P9)
12:40 kill P6 killed P1
12:42 share P10 (team): Dr. Mundo - Alive
12:45 ping P10 (team): signals to be cautious
12:46 share P10 (team): Cloud Drake - Spawning in 1:13
12:48 ping P10 (team): is on the way
12:54 ping P4 (team): has targeted P7 - (Lee Sin)
12:59 share P7 (team): Cloud Drake - Spawning in 1:00
13:01 share P10 (team): R - Ready
13:03 ping P10 (team): signals that enemies are missing
13:03 share P2 (team): Cloud Drake - Spawning in 0:56
13:05 share P7 (team): Cloud Drake - Spawning in 0:54
13:14 building red P6 destroyed blue top outer tower
13:18 ping P10 (team): signals that enemies are missing
13:19 ping P8 (team): signals that enemies are missing
13:20 ping P9 (team): signals that enemies are missing
13:32 share P10 (team): R - Ready
13:36 kill P6 killed P1
13:39 share P9 (team): Wait For R - 28s
13:43 share P3 (team): Ambessa has a 406G bounty
13:44 share P2 (team): Ambessa has a 406G bounty
13:45 share P2 (team): Ambessa has a 406G bounty
13:54 ping P3 (team): is on the way
13:56 ping P3 (team): is on the way
13:56 ping P3 (team): is asking for assistance
13:58 ping P4 (team): is on the way
13:58 ping P2 (team): is on the way
14:06 ping P7 (team): is on the way
14:08 ping P6 (team): is asking for assistance
14:13 ping P8 (team): is on the way
14:14 kill P2 killed P6 (shutdown of 6-kill streak)
14:14 ping P8 (team): is asking for assistance
14:16 ping P6 (team): is asking for vision
14:16 ping P6 (team): is asking for assistance
14:18 ping P9 (team): is asking for assistance
14:18 share P3 (team): Ambessa Flash
14:18 ping P10 (team): is on the way
14:18 ping P9 (team): is asking for assistance
14:18 ping P10 (team): is on the way
14:19 ping P10 (team): is on the way
14:20 kill P7 killed P4 (assist P9)
14:22 ping P3 (team): has targeted P8 - (Viktor)
14:22 ping P7 (team): is on the way
14:27 ping P2 (team): is on the way
14:29 share P7 (team): Smite - Ready - 1000 True Damage
14:31 ping P5 (team): signals to retreat
14:34 ping P10 (team): is on the way
14:36 announcement: Objective Bounties are available soon
14:37 objective red P7 took Cloud dragon (assist P9,P10)
14:38 P7 has hit a new milestone on Epic Monsters Killed: 1,080!
14:39 ping P8 (team): has targeted P3 - (Lissandra)
14:40 ping P3 (team): signals enemy has vision here
14:42 share P10 (team): Wait For R - 81s
14:53 ping P7 (team): is on the way
15:00 kill P4 killed P7 (assist P3)
15:08 ping P7 (team): has targeted P2 - (Dr. Mundo)
15:09 kill P2 killed P10 (assist P3,P4,P5)
15:11 share P10 (team): Lee Sin - Respawning in 18s
15:11 kill P2 killed P8 (assist P3,P4,P5; double kill)
15:12 share P10 (team): Lee Sin - Respawning in 16s
15:18 kill P5 killed P9 (assist P2,P3)
15:31 share P7 (team): Rift Herald - Alive
15:39 share P10 (team): Infernal Drake - Spawning in 3:59
15:45 share P10 (team): Wait For R - 18s
15:48 ping P10 (team): signals enemy has vision here
15:50 kill P6 killed P1
15:52 ping P3 (team): signals that enemies are missing
15:53 share P6 (team): Mordekaiser used Ignite
15:54 share P6 (team): Mordekaiser used Ignite
15:55 share P8 (team): Mordekaiser - Respawning in 28s
15:57 ping P8 (team): is on the way
15:59 share P8 (team): Lissandra - Alive
15:59 ping P7 (team): signals that enemies are missing
15:59 ping P8 (team): signals that enemies are missing
16:01 ping P8 (team): signals to be cautious
16:02 share P8 (team): Lissandra - Alive
16:27 ping P7 (team): is on the way
16:44 ping P6 (team): signals that enemies are missing
16:45 ping P6 (team): signals that enemies are missing
16:46 kill P3 killed P8 (assist P2)
16:56 ping P7 (team): is on the way
17:05 ping P8 (team): is on the way
17:12 ping P7 (team): is asking for assistance
17:12 ping P3 (team): signals to retreat
17:12 ping P4 (team): is asking for assistance
17:16 ping P10 (team): signals that enemies are missing
17:17 ping P10 (team): signals to be cautious
17:18 ping P10 (team): signals to be cautious
17:24 ping P8 (team): is on the way
17:25 ping P5 (team): signals that enemies are missing
17:25 ping P10 (team): signals to be cautious
17:25 ping P5 (team): signals that enemies are missing
17:26 ping P5 (team): signals that enemies are missing
17:27 ping P10 (team): signals to be cautious
17:28 ping P10 (team): signals to be cautious
17:29 share P8 (team): Lissandra Unleashed Teleport
17:29 ping P10 (team): signals that enemies are missing
17:31 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.
17:33 ping P8 (team): signals that enemies are missing
17:34 kill P2 killed P6 (assist P3,P5)
17:34 ping P10 (team): signals that enemies are missing
17:36 share P6 (team): Lissandra used R - Frozen Tomb
17:36 share P6 (team): Lissandra used Unleashed Teleport
17:39 ping P7 (team): signals that enemies are missing
17:39 ping P5 (team): signals that enemies are missing
17:40 ping P5 (team): signals that enemies are missing
17:47 ping P3 (team): is on the way
17:49 ping P10 (team): signals that enemies are missing
17:52 ping P10 (team): signals that enemies are missing
17:58 ping P3 (team): signals to retreat
17:59 ping P3 (team): signals to retreat
18:08 objective blue P2 took Herald
18:11 ping P3 (team): signals to retreat
18:12 ping P3 (team): signals to retreat
18:22 share P7 (team): Infernal Drake - Spawning in 1:16
18:28 share P10 (team): Infernal Drake - Spawning in 1:10
18:29 share P10 (team): Infernal Drake - Spawning in 1:09
18:33 building blue P3 destroyed red bot outer tower
18:41 share P7 (team): Infernal Drake - Spawning in 0:56
18:48 share P10 (team): Wait For R - 67s
18:54 ping P7 (team): is on the way
18:57 ping P10 (team): signals enemy has vision here
19:10 ping P10 (team): signals that enemies are missing
19:14 share P10 (team): Infernal Drake - Spawning in 0:24
19:16 share P8 (team): Unleashed Teleport - Ready
19:23 ping P6 (team): signals to retreat
19:25 ping P7 (team): is asking for assistance
19:26 ping P3 (team): signals to retreat
19:26 ping P2 (team): signals enemy has vision here
19:30 ping P7 (team): has targeted P2 - (Dr. Mundo)
19:30 building blue P4 destroyed red mid outer tower
19:32 ping P7 (team): signals to retreat
19:35 ping P10 (team): signals to all in
19:36 ping P10 (team): signals to all in
19:39 building red P6 destroyed blue bot outer tower
19:41 ping P7 (team): is asking for assistance
19:41 kill P2 killed P10 (assist P5)
19:44 ping P10 (team): signals that enemies are missing
19:44 ping P6 (team): is asking for assistance
19:44 ping P10 (team): signals that enemies are missing
19:53 kill P7 killed P5 (assist P9,P10)
19:55 ping P10 (team): signals that enemies are missing
19:56 ping P10 (team): signals that enemies are missing
19:57 ping P10 (team): signals that enemies are missing
20:01 kill P7 killed P1 (assist P6; double kill)
20:05 share P10 (team): Infernal Drake - Alive
20:12 ping P6 (team): signals enemy has vision here
20:15 ping P7 (team): is asking for assistance
20:16 ping P7 (team): signals enemy has vision here
20:16 kill P4 killed P8
20:17 share P10 (team): Infernal Drake - Alive
20:20 ping P10 (team): signals that enemies are missing
20:21 share P8 (team): Tristana used Heal
20:21 share P8 (team): Tristana used R - Buster Shot
20:23 ping P10 (team): is asking for assistance
20:24 ping P10 (team): is asking for assistance
20:25 ping P6 (team): is on the way
20:25 objective red P7 took Infernal dragon (assist P2,P9)
20:27 ping P3 (team): signals to retreat
20:28 kill P8 killed P4
20:34 ping P3 (team): signals that enemies are missing
20:34 chat P8 [All] #310: uh
20:34 kill P9 killed P2 (assist P7; shutdown of 5-kill streak)
20:35 share P2 (team): Ezreal used Barrier
20:37 ping P9 (team): signals enemy has vision here
20:47 building red P6 destroyed blue mid outer tower
20:55 ping P6 (team): signals enemy has vision here
20:56 ping P10 (team): signals enemy has vision here
21:01 ping P8 (team): is on the way
21:02 share P8 (team): Unleashed Teleport - Ready
21:06 share P3 (team): Infernal Drake - Spawning in 4:19
21:15 ping P3 (team): is asking for assistance
21:17 ping P3 (team): signals to retreat
21:28 ping P3 (team): is on the way
21:35 ping P3 (team): signals enemy has vision here
21:36 ping P10 (team): is on the way
21:37 ping P9 (team): is on the way
21:38 ping P10 (team): is on the way
21:41 building red P6 destroyed blue top inner tower
21:44 share P3 (team): Mordekaiser - Alive
21:49 ping P10 (team): is on the way
22:02 ping P6 (team): is on the way
22:04 share P8 (team): Tristana Heal
22:10 kill P9 killed P4 (assist P6,P10)
22:13 ping P7 (team): is on the way
22:15 ping P7 (team): signals to all in
22:16 share P7 (team): Smite - 42s - 1400 True Damage
22:22 ping P7 (team): is on the way
22:25 share P8 (team): Lissandra used Flash
22:28 ping P10 (team): signals P6 - (Ambessa) to fall back
22:30 share P8 (team): Lissandra used R - Frozen Tomb
22:30 share P8 (team): Lissandra used Flash
22:33 ping P8 (team): wants to push forward
22:43 ping P10 (team): signals to be cautious
22:45 share P10 (team): Wait For R - 72s
22:52 kill P6 killed P5 (assist P8)
22:57 ping P3 (team): signals that enemies are missing
22:59 share P3 (team): Mordekaiser - Alive
23:14 kill P4 killed P8
23:19 ping P8 (team): signals enemy has vision here
23:24 kill P6 killed P4 (assist P8)
23:29 share P10 (team): Infernal Drake - Spawning in 1:56
23:32 ping P10 (team): is on the way
23:35 building blue P1 destroyed red top outer tower
23:36 building red P9 destroyed blue mid inner tower
23:40 ping P4 (team): has targeted P6 - (Ambessa)
23:45 building red P6 destroyed blue bot inner tower
23:52 ping P8 (team): is on the way
23:54 share P8 (team): Unleashed Teleport - Ready
23:55 share P7 (team): Infernal Drake - Spawning in 1:31
23:56 share P10 (team): Infernal Drake - Spawning in 1:30
23:57 ping P8 (team): is on the way
23:59 ping P10 (team): signals to be cautious
24:21 ping P3 (team): is on the way
24:21 share P10 (team): Infernal Drake - Spawning in 1:05
24:22 share P10 (team): Infernal Drake - Spawning in 1:04
24:22 ping P3 (team): is asking for assistance
24:23 ping P7 (team): is on the way
24:24 ping P3 (team): signals to retreat
24:32 ping P3 (team): is on the way
24:33 ping P3 (team): is on the way
24:33 ping P3 (team): has targeted P8 - (Viktor)
24:34 share P2 (team): Infernal Drake - Spawning in 0:52
24:34 share P2 (team): Infernal Drake - Spawning in 0:51
24:41 ping P10 (team): is on the way
24:50 ping P7 (team): is on the way
24:53 share P4 (team): Lissandra Unleashed Teleport - Ready
24:54 share P1 (team): Viktor used Flash
24:55 share P1 (team): Viktor used Flash
24:55 share P1 (team): Viktor used R - Arcane Storm
24:56 share P1 (team): Viktor used R - Arcane Storm
24:57 share P8 (team): Mordekaiser used R - Realm of Death
24:58 share P8 (team): Mordekaiser used Ignite
25:02 kill P5 killed P6 (assist P4)
25:04 share P6 (team): Senna used Ignite
25:05 share P10 (team): Infernal Drake - Spawning in 0:21
25:05 ping P3 (team): is on the way
25:05 share P10 (team): Infernal Drake - Spawning in 0:21
25:05 P9 has hit a new milestone on The Spice of Life: 580!
25:05 share P10 (team): Infernal Drake - Spawning in 0:21
25:05 share P6 (team): Tristana used Heal
25:06 share P6 (team): Tristana used Heal
25:08 ping P4 (team): is on the way
25:10 ping P5 (team): is on the way
25:12 ping P7 (team): signals to retreat
25:13 ping P2 (team): signals enemy has vision here
25:15 ping P3 (team): is asking for assistance
25:17 share P10 (team): Infernal Drake - Spawning in 0:09
25:19 ping P3 (team): is asking for assistance
25:20 ping P7 (team): is on the way
25:20 ping P3 (team): signals that enemies are missing
25:20 P9 has hit a new milestone on Maximum Spell Force: 16h 58m!
25:24 ping P3 (team): signals that enemies are missing
25:27 ping P7 (team): is on the way
25:28 ping P7 (team): is on the way
25:28 share P8 (team): R (Evolved) - 36s
25:28 ping P3 (team): has targeted the Infernal Drake (100%)
25:29 share P3 (team): Ambessa - Respawning in 28s
25:30 share P3 (team): Ambessa - Respawning in 27s
25:33 P9 has hit a new milestone on Line Ups: 440!
25:36 ping P6 (team): signals enemy has vision here
25:37 P5 has hit a new milestone on Epic Monsters Killed: 120!
25:37 objective blue P2 took Infernal dragon (assist P1,P3,P4,P5,P7,P9,P10)
25:39 kill P1 killed P7 (assist P2,P3,P4,P5)
25:43 ping P10 (team): is on the way
25:43 kill P4 killed P8 (assist P2,P5)
25:47 ping P6 (team): signals enemy has vision here
25:49 kill P4 killed P9 (assist P1,P2,P5; double kill)
25:55 share P10 (team): Lee Sin - Respawning in 31s
25:57 share P4 (team): Ambessa - Alive
25:58 ping P3 (team): is asking for assistance
26:00 share P3 (team): Unleashed Teleport - Ready
26:06 share P3 (team): Unleashed Teleport - Ready
26:07 share P3 (team): Unleashed Teleport - Ready
26:07 share P2 (team): Smite - 32s - 1400 True Damage
26:10 share P3 (team): Lee Sin - Respawning in 17s
26:10 share P3 (team): Lee Sin - Respawning in 16s
26:19 ping P3 (team): is on the way
26:23 ping P10 (team): is on the way
26:24 share P10 (team): Wait For R - 31s
26:25 share P10 (team): Wait For R - 30s
26:25 share P9 (team): Dr. Mundo used Flash
26:26 share P9 (team): Tristana used Flash
26:28 ping P10 (team): signals to be cautious
26:29 ping P2 (team): has targeted P6 - (Ambessa)
26:39 kill P3 killed P6 (assist P1,P2,P4,P5)
26:50 ping P10 (team): is on the way
26:56 ping P8 (team): wants to push forward
27:03 share P10 (team): Infernal Drake - Spawning in 3:35
27:11 share P10 (team): R - Ready
27:39 ping P3 (team): signals that enemies are missing
27:41 ping P3 (team): signals to retreat
27:42 ping P10 (team): signals to be cautious
27:50 share P10 (team): Infernal Drake - Spawning in 2:47
27:54 ping P9 (team): wants to push forward
27:59 kill P5 killed P7 (assist P2,P4)
28:09 share P10 (team): Lee Sin - Respawning in 40s
28:10 share P10 (team): Lee Sin - Respawning in 39s
28:12 share P3 (team): Mordekaiser - Alive
28:12 ping P3 (team): is defending the Inhibitor Turret (Plating 5/5)
28:13 ping P3 (team): is defending the Inhibitor Turret (Plating 5/5)
28:14 ping P3 (team): is defending the Inhibitor Turret (Plating 5/5)
28:15 ping P8 (team): is on the way
28:15 share P3 (team): Mordekaiser - Alive
28:16 share P3 (team): Mordekaiser - Alive
28:19 ping P3 (team): is asking for vision
28:21 ping P3 (team): is asking for assistance
28:23 share P3 (team): Mordekaiser - Alive
28:24 share P3 (team): Mordekaiser - Alive
28:26 ping P3 (team): is asking for assistance
28:28 ping P7 (team): signals that enemies are missing
28:29 ping P7 (team): signals that enemies are missing
28:30 ping P10 (team): is on the way
28:34 ping P3 (team): is asking for assistance
28:35 ping P3 (team): is asking for assistance
28:37 ping P7 (team): signals enemy has vision here
28:46 ping P7 (team): has targeted P4 - (Tristana)
28:49 objective blue P2 took Baron (assist P3,P4,P5)
28:51 kill P6 killed P4 (assist P8,P9)
28:55 kill P6 killed P3 (assist P8,P9,P10; double kill; shutdown of 3-kill streak)
28:56 ping P2 (team): signals to retreat
28:59 ping P3 (team): signals to retreat
29:01 ping P10 (team): signals to all in
29:01 kill P1 killed P8 (assist P2,P3,P5)
29:05 share P8 (team): Mordekaiser used Flash
29:05 kill P9 killed P1 (assist P6,P8,P10)
29:06 share P8 (team): Mordekaiser used R - Realm of Death
29:07 share P8 (team): Senna used Flash
29:13 share P7 (team): Infernal Drake - Spawning in 1:25
29:14 share P10 (team): Infernal Drake - Spawning in 1:23
29:15 share P10 (team): Infernal Drake - Spawning in 1:22
29:16 ping P4 (team): is defending the Inhibitor Turret (Plating 4/5)
29:16 share P1 (team): Seraphine Exhaust
29:17 share P1 (team): Ezreal Barrier
29:20 share P1 (team): Ambessa used Ignite
29:29 ping P10 (team): signals to be cautious
29:30 ping P10 (team): signals to be cautious
29:31 ping P4 (team): has targeted P6 - (Ambessa)
29:33 ping P4 (team): has targeted P6 - (Ambessa)
29:35 ping P10 (team): signals P7 - (Lee Sin) to fall back
29:37 ping P6 (team): signals to retreat
29:37 share P3 (team): Infernal Drake - Spawning in 1:00
29:41 share P9 (team): Infernal Drake - Spawning in 0:56
29:46 ping P2 (team): signals enemy has vision here
29:59 ping P8 (team): is on the way
30:00 share P8 (team): Wait For Viktor Unleashed Teleport - 37s
30:01 ping P10 (team): signals to be cautious
30:02 ping P7 (team): is asking for assistance
30:02 ping P10 (team): signals to be cautious
30:04 ping P8 (team): is on the way
30:06 share P2 (team): Lee Sin Primal Smite
30:11 ping P6 (team): is asking for assistance
30:12 ping P6 (team): is asking for assistance
30:12 share P2 (team): Infernal Drake - Spawning in 0:25
30:13 share P2 (team): Infernal Drake - Spawning in 0:24
30:13 ping P6 (team): is asking for assistance
30:13 share P10 (team): Wait For R - 9s
30:24 kill P4 killed P9
30:28 kill P4 killed P10 (double kill)
30:33 ping P8 (team): has targeted P4 - (Tristana)
30:33 share P10 (team): Ezreal - Respawning in 39s
30:34 share P10 (team): Ezreal - Respawning in 39s
30:35 share P10 (team): Ezreal - Respawning in 38s
30:36 share P10 (team): Infernal Drake - Spawning in 0:01
30:37 share P10 (team): Infernal Drake - Spawning in
30:39 kill P4 killed P6 (assist P2,P5)
30:41 kill P8 killed P4 (assist P6,P10; shutdown of 3-kill streak)
30:43 ping P2 (team): is on the way
30:43 ping P2 (team): is asking for assistance
30:43 ping P7 (team): signals enemy has vision here
30:46 ping P3 (team): is on the way
30:48 share P3 (team): Lee Sin - Alive
30:49 share P3 (team): Lee Sin - Alive
31:00 objective blue P2 took Infernal dragon (assist P3,P5)
31:00 share P4 (team): Mordekaiser R - Ready
31:00 P2 has hit a new milestone on Epic Monsters Killed: 1,080!
31:07 ping P8 (team): is on the way
31:24 ping P3 (team): signals to retreat
31:35 ping P8 (team): is asking for assistance
31:44 ping P3 (team): is on the way
31:47 share P8 (team): Mordekaiser R
31:52 ping P10 (team): signals to be cautious
32:00 ping P8 (team): is on the way
32:05 share P10 (team): Infernal Drake - Spawning in 3:55
32:06 share P10 (team): Infernal Drake - Spawning in 3:54
32:33 ping P10 (team): signals to be cautious
32:35 ping P5 (team): signals to retreat
32:36 ping P2 (team): signals to retreat
32:36 ping P3 (team): signals to retreat
32:41 ping P7 (team): signals that enemies are missing
32:44 ping P10 (team): signals to be cautious
32:50 ping P7 (team): is asking for assistance
32:50 ping P8 (team): signals to be cautious
32:51 ping P10 (team): signals P7 - (Lee Sin) to fall back
32:52 ping P10 (team): signals P7 - (Lee Sin) to fall back
33:07 share P10 (team): Infernal Drake - Spawning in 2:53
33:08 share P10 (team): Infernal Drake - Spawning in 2:52
33:11 ping P7 (team): is on the way
33:17 ping P7 (team): is asking for assistance
33:22 ping P10 (team): is on the way
33:24 share P3 (team): Unleashed Teleport - Ready
33:25 ping P8 (team): signals that enemies are missing
33:27 ping P7 (team): is on the way
33:29 share P7 (team): R - Ready
33:29 ping P10 (team): signals enemy has vision here
33:29 share P7 (team): Flash - Ready
33:33 ping P1 (team): signals to retreat
33:37 ping P6 (team): is asking for assistance
33:43 share P10 (team): Infernal Drake - Spawning in 2:17
33:47 ping P7 (team): is on the way
33:47 ping P6 (team): is on the way
33:48 ping P6 (team): is on the way
33:52 ping P6 (team): signals enemy has vision here
33:58 kill P8 killed P4 (assist P9,P10)
34:02 ping P7 (team): is asking for assistance
34:06 ping P10 (team): is on the way
34:12 share P6 (team): Mordekaiser used Flash
34:15 kill P2 killed P8 (assist P3,P5)
34:18 ping P10 (team): signals to be cautious
34:18 kill P9 killed P1 (assist P6,P7,P8,P10)
34:22 kill P2 killed P10 (assist P5; double kill)
34:24 ping P3 (team): signals that enemies are missing
34:26 share P10 (team): Viktor - Respawning in 46s
34:31 ping P10 (team): signals to be cautious
34:34 share P10 (team): Infernal Drake - Spawning in 1:26
34:43 share P1 (team): Ambessa Ignite
34:44 share P1 (team): Ezreal Barrier
34:47 share P1 (team): Seraphine Exhaust
34:58 share P7 (team): Infernal Drake - Spawning in 1:02
34:59 share P7 (team): Infernal Drake - Spawning in 1:01
35:00 ping P10 (team): signals enemy has vision here
35:01 ping P8 (team): is on the way
35:02 ping P10 (team): signals enemy has vision here
35:04 share P10 (team): Infernal Drake - Spawning in 0:56
35:04 ping P10 (team): signals enemy has vision here
35:11 ping P5 (team): is asking for assistance
35:14 share P7 (team): Infernal Drake - Spawning in 0:46
35:17 ping P2 (team): wants to push forward
35:18 share P2 (team): Infernal Drake - Spawning in 0:42
35:23 share P10 (team): Infernal Drake - Spawning in 0:37
35:23 ping P7 (team): is asking for assistance
35:23 share P10 (team): Infernal Drake - Spawning in 0:37
35:24 share P10 (team): Infernal Drake - Spawning in 0:36
35:31 share P3 (team): Unleashed Teleport - Ready
35:33 ping P9 (team): signals to retreat
35:35 ping P10 (team): signals P7 - (Lee Sin) to fall back
35:43 ping P7 (team): is asking for assistance
35:45 ping P2 (team): signals enemy has vision here
35:51 ping P10 (team): signals to be cautious
35:53 ping P4 (team): is asking for assistance
35:54 ping P2 (team): is on the way
35:56 ping P6 (team): is on the way
36:08 ping P4 (team): is asking for assistance
36:13 kill P6 killed P5 (assist P8,P9,P10)
36:14 kill P6 killed P1 (assist P8,P9,P10; double kill)
36:15 ping P10 (team): is asking for assistance
36:17 kill P4 killed P8 (assist P2,P3)
36:17 kill P10 killed P4 (assist P6,P8,P9)
36:19 ping P6 (team): is on the way
36:21 kill P3 killed P9 (assist P4)
36:26 kill P7 killed P3 (assist P8,P9,P10)
36:27 ping P10 (team): is on the way
36:28 ping P10 (team): is on the way
36:29 ping P10 (team): is on the way
36:29 share P9 (team): Tristana used Heal
36:30 share P9 (team): Tristana used R - Buster Shot
36:30 share P9 (team): Dr. Mundo used Flash
36:30 ping P10 (team): is on the way
36:31 share P9 (team): Dr. Mundo used R - Maximum Dosage
36:32 share P9 (team): Lissandra used R - Frozen Tomb
36:33 ping P8 (team): has targeted the Infernal Drake (96%)
36:35 share P3 (team): Mordekaiser R - Ready
36:36 share P3 (team): Mordekaiser R - Ready
36:38 share P3 (team): Mordekaiser R - Ready
36:39 share P3 (team): Ambessa - Alive
36:43 kill P6 killed P2 (assist P10)
36:54 objective red P7 took Infernal dragon
36:54 objective red team claimed dragon soul
37:04 share P3 (team): Mordekaiser R - Ready
37:05 share P3 (team): Ambessa - Alive
37:08 building red P6 destroyed blue mid base tower
37:24 ping P3 (team): signals that enemies are missing
37:30 ping P2 (team): is on the way
37:32 ping P10 (team): signals to be cautious
37:59 share P8 (team): Unleashed Teleport - Ready
38:01 ping P8 (team): is on the way
38:03 share P10 (team): Baron Nashor - Alive
38:14 ping P10 (team): signals to be cautious
38:17 ping P10 (team): signals to be cautious
38:20 ping P3 (team): signals that enemies are missing
38:23 ping P9 (team): is asking for assistance
38:23 ping P6 (team): is on the way
38:25 ping P7 (team): is on the way
38:28 share P6 (team): Viktor Unleashed Teleport - Ready
38:30 ping P10 (team): signals enemy has vision here
38:30 system: [Party] P9 (Ezreal): Viktor Unleashed Teleport - Ready
38:33 ping P8 (team): is on the way
38:38 kill P6 killed P4 (assist P9,P10)
38:40 ping P8 (team): is on the way
38:41 ping P2 (team): has targeted P6 - (Ambessa)
38:44 kill P6 killed P3 (assist P7,P9,P10; double kill)
38:46 kill P9 killed P5 (assist P6,P7,P8,P10)
38:50 share P3 (team): Mordekaiser - Alive
39:03 kill P9 killed P1 (assist P6,P7,P8,P10)
39:06 building red P10 destroyed blue top base tower
39:10 building red P9 destroyed blue top inhibitor
39:10 P8 has hit a new milestone on Structures Destroyed: 445!
39:15 building red P7 destroyed blue mid inhibitor
39:17 ping P10 (team): is on the way
39:20 chat P2 [All] #658: report top sabotage (stealing camps and such)
39:21 ping P10 (team): is on the way
39:24 ping P10 (team): is on the way
39:25 P7 has hit a new milestone on Structures Destroyed: 730!
39:25 building red P9 destroyed blue mid nexus tower
39:28 ping P10 (team): is on the way
39:29 kill P7 killed P2 (assist P6,P8,P9,P10)
39:32 ping P10 (team): is on the way
39:34 building red P7 destroyed blue mid nexus tower
39:37 share P2 (team): Mordekaiser - Respawning in 29s
39:38 share P2 (team): Mordekaiser - Respawning in 28s
39:39 P6 disconnected (at game end)
39:40 chat P8 [All] #670: gg
39:40 chat P10 [All] #671: gg
39:41 P3 disconnected (at game end)

Task for game 5659754213: judge each of its 4 chat lines (#310, #658, #670, #671). Output one JSON line per chat line, with "game": 5659754213.


### Game 5659500697

Game: queue Solo. Roster:
P1 blue TOP Ornn EMERALD IV
P2 blue JUNGLE Wukong EMERALD II
P3 blue MIDDLE Locke PLATINUM I
P4 blue BOTTOM Miss Fortune EMERALD III
P5 blue UTILITY Rell EMERALD III
P6 red TOP Corki PLATINUM I
P7 red JUNGLE Jarvan IV EMERALD IV
P8 red MIDDLE Sett EMERALD IV
P9 red BOTTOM Lucian PLATINUM II
P10 red UTILITY Seraphine EMERALD II

Events:
00:03 P2 purchased Oracle Lens
00:37 ping P5 (team): signals enemy has vision here
00:37 ping P10 (team): signals enemy has vision here
00:37 ping P4 (team): signals enemy has vision here
01:02 ping P6 (team): signals that enemies are missing
01:09 ping P6 (team): signals that enemies are missing
01:21 ping P2 (team): signals that enemies are missing
01:38 ping P7 (team): signals that enemies are missing
01:40 share P7 (team): Wukong - Alive
01:43 ping P7 (team): signals that enemies are missing
02:02 share P8 (team): Locke Flash
02:05 ping P9 (team): signals that enemies are missing
02:10 ping P9 (team): has targeted the Outer Turret (Plating 5/5)
02:12 ping P9 (team): has targeted the Outer Turret (Plating 5/5)
02:25 share P7 (team): Miss Fortune - Alive
02:53 kill P6 killed P1 (first blood)
02:55 share P1 (team): Corki used Flash
02:55 share P1 (team): Corki used Ignite
03:06 kill P9 killed P4 (assist P10)
03:13 kill P2 killed P9 (assist P4,P5)
03:15 ping P8 (team): is on the way
03:18 ping P3 (team): signals to retreat
03:18 ping P8 (team): is on the way
03:21 ping P3 (team): signals to retreat
03:25 kill P7 killed P2 (assist P10)
03:30 share P6 (team): Ornn Flash
03:52 share P9 (team): Miss Fortune Barrier
03:59 ping P6 (team): signals that enemies are missing
04:20 kill P2 killed P8 (assist P3)
04:31 ping P7 (team): signals that enemies are missing
04:46 ping P8 (team): signals that enemies are missing
04:47 ping P8 (team): signals that enemies are missing
04:48 ping P8 (team): signals that enemies are missing
05:00 ping P5 (team): is asking for assistance
05:04 ping P10 (team): signals enemy has vision here
05:05 ping P4 (team): signals enemy has vision here
05:14 ping P9 (team): signals to retreat
05:15 ping P9 (team): signals to retreat
05:19 share P5 (team): Seraphine Flash
05:31 ping P2 (team): has targeted P10 - (Seraphine)
05:39 kill P2 killed P10 (assist P4,P5)
06:05 ping P7 (team): is on the way
06:24 kill P7 killed P1 (assist P6)
06:29 share P1 (team): Corki used Ignite
07:12 kill P2 killed P9 (assist P4,P5)
07:14 ping P5 (team): is on the way
07:18 kill P5 killed P10 (assist P2,P4)
07:39 ping P10 (team): signals that enemies are missing
08:00 share P5 (team): Miss Fortune R - Not learned yet
08:00 ping P4 (team): signals enemy has vision here
08:15 P4 has hit a new milestone on 2-for-1 Specials: 950!
08:22 share P9 (team): R - Ready
08:25 share P10 (team): Wukong - Alive
08:31 share P9 (team): R - Ready
08:34 objective blue P2 took Voidgrubs
08:37 ping P9 (team): has targeted P4 - (Miss Fortune)
08:45 objective blue P2 took Voidgrubs
08:54 objective blue P2 took Voidgrubs
08:56 share P5 (team): Lucian used Flash
08:59 ping P5 (team): signals to be cautious
09:11 share P7 (team): Miss Fortune used Flash
09:36 objective red P7 took Hextech dragon (assist P10)
09:42 ping P10 (team): signals to be cautious
09:48 kill P8 killed P3 (assist P7)
09:51 kill P2 killed P7
09:56 share P3 (team): Sett used Ignite
10:14 kill P4 killed P10 (assist P5)
10:17 kill P9 killed P5 (assist P10)
10:25 share P10 (team): Rell used Ignite
10:25 share P9 (team): Rell used Ignite
10:39 share P10 (team): R - Ready
10:52 ping P5 (team): is on the way
11:00 ping P8 (team): signals that enemies are missing
11:02 share P7 (team): Rell used R - Magnet Storm
11:05 share P5 (team): Sett used Flash
11:06 share P8 (team): Rell used Hexflash
11:25 ping P5 (team): is on the way
11:34 ping P9 (team): signals that enemies are missing
11:35 ping P5 (team): signals enemy has vision here
11:36 ping P10 (team): is on the way
11:43 kill P10 killed P4 (assist P7,P9)
11:51 kill P9 killed P5 (assist P7,P10)
11:56 share P5 (team): Jarvan IV - Alive
11:57 ping P10 (team): signals to be cautious
12:08 kill P3 killed P8 (assist P2)
12:10 ping P8 (team): signals that enemies are missing
12:33 share P3 (team): Jarvan IV used R - Cataclysm
13:03 kill P5 killed P9 (assist P4)
13:06 share P5 (team): Seraphine used Heal
13:06 share P5 (team): Seraphine Flash
13:09 share P10 (team): Wait For Seraphine Heal - 213s
13:31 share P9 (team): Rell Ignite
13:32 share P9 (team): Rell Hexflash
13:32 share P9 (team): Rell R
13:33 share P9 (team): Rell R
13:34 share P9 (team): Miss Fortune R
13:50 ping P8 (team): signals that enemies are missing
13:58 ping P1 (team): signals that enemies are missing
13:59 ping P9 (team): is on the way
14:02 share P9 (team): R - Ready
14:07 share P2 (team): Sett used R - The Show Stopper
14:08 ping P9 (team): is on the way
14:18 ping P8 (team): is asking for assistance
14:21 ping P9 (team): is on the way
14:31 ping P2 (team): signals that enemies are missing
14:32 ping P4 (team): signals enemy has vision here
14:39 ping P8 (team): is on the way
14:42 ping P8 (team): signals that enemies are missing
14:48 ping P7 (team): is on the way
14:49 ping P8 (team): signals to retreat
14:50 ping P8 (team): signals to retreat
14:51 share P8 (team): Ornn - Alive
14:52 ping P5 (team): signals that enemies are missing
14:53 ping P5 (team): signals that enemies are missing
14:54 ping P4 (team): signals that enemies are missing
15:04 ping P9 (team): is asking for vision
15:04 ping P9 (team): has targeted P2 - (Wukong)
15:07 objective red P7 took Cloud dragon (assist P4,P8,P10)
15:12 kill P7 killed P4
15:15 ping P4 (team): signals enemy has vision here
15:35 kill P6 killed P1
15:37 share P1 (team): Corki used Ignite
15:42 kill P9 killed P3 (assist P7)
15:43 kill P5 killed P8 (assist P2)
15:44 share P1 (team): Corki used Ignite
15:45 share P1 (team): Corki used Ignite
15:45 share P1 (team): Corki used R - Missile Barrage
15:47 share P3 (team): Jarvan IV used R - Cataclysm
15:48 share P3 (team): Jarvan IV used Flash
15:48 share P3 (team): Lucian used R - The Culling
15:56 building red P6 destroyed blue top outer tower
16:48 share P9 (team): Wait For R - 12s
16:55 share P5 (team): Wait For R - 8s
16:57 ping P6 (team): signals to all in
17:02 kill P8 killed P1
17:04 kill P2 killed P7 (assist P5)
17:07 ping P2 (team): signals that enemies are missing
17:07 building red P8 destroyed blue bot outer tower
17:08 share P7 (team): Wukong used Flash
17:10 share P7 (team): Wukong used R - Cyclone
17:16 kill P2 killed P6 (assist P3,P5)
17:38 ping P6 (team): signals to retreat
17:42 building red P8 destroyed blue bot inner tower
17:49 objective blue P2 took Herald (assist P5)
18:01 kill P3 killed P8 (assist P1)
18:23 ping P6 (team): signals that enemies are missing
18:34 share P9 (team): Wait For R - 14s
18:38 ping P6 (team): signals that enemies are missing
18:49 ping P10 (team): signals enemy has vision here
18:53 share P9 (team): R - Ready
18:54 ping P7 (team): signals enemy has vision here
18:56 ping P8 (team): has targeted the Outer Turret (Plating 1/5)
19:06 building red P9 destroyed blue mid outer tower
19:09 kill P9 killed P4 (assist P10)
19:11 chat P9 [All] #154: .i.
19:24 share P10 (team): Infernal Drake - Spawning in 0:44
19:26 ping P8 (team): is asking for assistance
19:27 ping P9 (team): signals that enemies are missing
19:34 kill P9 killed P1 (assist P8,P10)
19:37 kill P2 killed P8 (assist P1,P5)
19:38 ping P8 (team): has targeted P2 - (Wukong)
19:39 ping P8 (team): has targeted P2 - (Wukong)
19:39 kill P7 killed P5 (assist P8,P9,P10)
19:39 kill P5 killed P10 (assist P1,P2)
19:40 share P1 (team): Sett used Flash
19:40 share P1 (team): Sett used R - The Show Stopper
19:43 kill P9 killed P2 (assist P7,P8,P10; double kill; shutdown of 7-kill streak)
19:44 building blue P3 destroyed red top outer tower
19:48 ping P8 (team): signals that enemies are missing
19:56 ping P8 (team): is asking for assistance
19:56 ping P3 (team): is on the way
19:57 ping P8 (team): is asking for assistance
20:04 ping P7 (team): signals that enemies are missing
20:04 kill P6 killed P4
20:06 share P7 (team): Corki - Alive
20:18 objective red P7 took Infernal dragon (assist P6,P9)
20:22 share P7 (team): Wait For Seraphine R - 49s
20:30 share P10 (team): Baron Nashor - Alive
20:32 ping P10 (team): signals enemy has vision here
20:35 ping P7 (team): is on the way
20:48 ping P7 (team): is asking for assistance
20:49 ping P7 (team): is asking for assistance
20:51 share P9 (team): R - Ready
20:55 kill P3 killed P6
21:00 share P1 (team): Wait For R - 4s
21:04 ping P7 (team): is on the way
21:06 share P2 (team): Wait For R - 1s
21:06 share P7 (team): Wait For Seraphine R - 6s
21:06 share P7 (team): Wait For Seraphine R - 5s
21:07 share P9 (team): R - Ready
21:10 share P5 (team): Wait For R - 54s
21:12 ping P9 (team): signals that enemies are missing
21:20 building blue P3 destroyed red bot outer tower
21:33 share P9 (team): R - Ready
21:39 ping P9 (team): has targeted P3 - (Locke)
21:44 ping P2 (team): signals to be cautious
22:04 ping P6 (team): signals to retreat
22:05 share P9 (team): R - Ready
22:09 ping P4 (team): signals enemy has vision here
22:17 kill P3 killed P7 (assist P4)
22:23 kill P4 killed P9 (assist P2,P3,P5; shutdown of 4-kill streak)
22:29 ping P3 (team): is asking for assistance
22:35 building blue P2 destroyed red mid outer tower
22:40 kill P2 killed P10 (assist P5)
22:43 kill P3 killed P8 (assist P1,P2,P4,P5)
22:57 building blue P3 destroyed red mid inner tower
23:39 ping P10 (team): is asking for assistance
23:40 ping P10 (team): is asking for assistance
23:44 share P8 (team): Infernal Drake - Spawning in 1:35
23:45 share P8 (team): Infernal Drake - Spawning in 1:34
23:45 ping P10 (team): signals enemy has vision here
23:54 share P10 (team): Infernal Drake - Spawning in 1:25
23:55 ping P6 (team): signals that enemies are missing
24:02 system: [Party] P6 (Corki): Jarvan IV - Alive
24:12 ping P3 (team): is on the way
24:16 system: [Party] P6 (Corki): Jarvan IV - Alive
24:17 system: [Party] P6 (Corki): Jarvan IV - Alive
24:19 ping P10 (team): signals enemy has vision here
24:19 ping P1 (team): signals that enemies are missing
24:22 ping P5 (team): is asking for assistance
24:24 ping P2 (team): signals enemy has vision here
24:33 ping P10 (team): is asking for assistance
24:34 ping P8 (team): is on the way
24:44 kill P2 killed P10 (assist P4,P5)
24:45 kill P4 killed P7 (assist P2,P5)
24:47 system: [Party] P6 (Corki): Jarvan IV - Respawning in 44s
24:48 system: [Party] P6 (Corki): Jarvan IV - Respawning in 44s
24:49 ping P3 (team): signals that enemies are missing
24:50 ping P3 (team): is asking for assistance
24:58 ping P3 (team): is asking for assistance
25:03 ping P10 (team): signals to be cautious
25:05 ping P3 (team): signals that enemies are missing
25:06 system: [Party] P6 (Corki): Jarvan IV - Respawning in 25s
25:07 system: [Party] P6 (Corki): Jarvan IV - Respawning in 24s
25:25 objective blue P4 took Infernal dragon (assist P1,P2,P5)
25:39 ping P5 (team): is asking for assistance
25:40 ping P10 (team): is asking for assistance
25:41 ping P10 (team): is asking for assistance
25:41 ping P5 (team): is asking for assistance
25:42 ping P10 (team): is asking for assistance
25:42 ping P9 (team): is on the way
25:43 ping P9 (team): is on the way
25:44 ping P9 (team): is on the way
25:45 ping P9 (team): is asking for assistance
25:50 ping P9 (team): is asking for assistance
25:51 ping P8 (team): is on the way
25:53 ping P9 (team): is asking for assistance
25:54 ping P10 (team): signals enemy has vision here
25:54 ping P9 (team): is asking for assistance
25:55 ping P9 (team): is asking for assistance
26:00 share P4 (team): Wait For R - 1s
26:04 kill P4 killed P8 (assist P2,P5)
26:05 kill P4 killed P7 (assist P2,P5; double kill)
26:10 chat P5 [All] #253: wp
26:10 ping P3 (team): is on the way
26:21 kill P2 killed P10 (assist P5)
26:28 chat P5 [All] #256: honor j4
26:31 chat P5 [All] #257: game winning engage
26:36 building blue P2 destroyed red mid base tower
26:39 chat P7 [All] #259: look at my top
26:40 building blue P3 destroyed red mid inhibitor
26:41 ping P9 (team): signals that enemies are missing
26:45 share P5 (team): Wait For R - 6s
26:45 P4 has hit a new milestone on Catwalk: 859.5km!
26:48 chat P5 [All] #264: 3/2?
26:49 chat P7 [All] #265: he deserve sloss
26:51 building blue P3 destroyed red mid nexus tower
26:55 ping P3 (team): signals to retreat
26:56 ping P2 (team): is on the way
27:01 share P4 (team): Wait For R - 20s
27:06 kill P9 killed P5 (assist P7,P8,P10)
27:06 kill P8 killed P4 (shutdown of 4-kill streak)
27:08 ping P10 (team): is on the way
27:13 kill P9 killed P3 (assist P7,P8,P10; double kill; shutdown of 4-kill streak)
27:16 kill P9 killed P1 (assist P7,P8,P10; triple kill)
27:19 chat P5 [All] #275: honor j4
27:21 chat P5 [All] #276: game winning engage
27:23 ping P3 (team): signals that enemies are missing
27:25 chat P5 [All] #278: geeg
27:25 kill P9 killed P2 (assist P7,P8,P10; quadra kill; shutdown of 3-kill streak)
27:27 ping P8 (team): is on the way
27:27 ping P7 (team): is on the way
27:27 building red P6 destroyed blue bot base tower
27:28 ping P10 (team): signals that enemies are missing
27:28 ping P10 (team): is asking for vision
27:29 ping P10 (team): is on the way
27:30 ping P10 (team): signals to all in
27:33 ping P7 (team): is asking for assistance
27:34 share P8 (team): Miss Fortune - Respawning in 16s
27:43 building red P6 destroyed blue bot inhibitor
27:57 objective red P9 took Baron (assist P7,P8,P10)
28:20 ping P5 (team): is asking for assistance
28:21 ping P5 (team): is asking for assistance
28:25 ping P5 (team): is on the way
28:27 ping P3 (team): signals that enemies are missing
28:27 share P9 (team): Wait For R - 8s
28:31 share P9 (team): Wait For R - 4s
28:44 share P10 (team): Infernal Drake - Spawning in 1:42
29:06 building red P8 destroyed blue top inner tower
29:07 ping P3 (team): signals to retreat
29:12 ping P3 (team): is on the way
29:17 ping P9 (team): signals that enemies are missing
29:20 ping P10 (team): is on the way
29:27 share P10 (team): Infernal Drake - Spawning in 0:59
29:29 ping P10 (team): signals to be cautious
29:30 ping P10 (team): signals to be cautious
29:32 ping P9 (team): signals to retreat
29:33 ping P9 (team): signals to retreat
29:34 ping P9 (team): signals that enemies are missing
29:35 ping P9 (team): signals that enemies are missing
29:37 kill P2 killed P7
29:41 kill P4 killed P10 (assist P5)
29:49 ping P9 (team): signals to retreat
29:52 share P3 (team): Infernal Drake - Spawning in 0:34
29:54 ping P5 (team): signals to all in
29:56 ping P9 (team): signals to retreat
29:56 system: [Party] P6 (Corki): Jarvan IV - Respawning in 34s
30:00 kill P4 killed P6 (assist P1,P5)
30:05 kill P8 killed P4
30:06 kill P2 killed P8 (assist P1,P4,P5)
30:26 share P3 (team): Infernal Drake - Spawning in
30:26 share P3 (team): Infernal Drake - Alive
30:29 ping P10 (team): is on the way
30:42 building blue P3 destroyed red bot inner tower
30:46 ping P9 (team): signals that enemies are missing
30:47 ping P9 (team): signals that enemies are missing
30:48 kill P3 killed P7
30:49 ping P6 (team): signals that enemies are missing
30:50 system: [Party] P6 (Corki): Jarvan IV - Respawning in 52s
30:50 system: [Party] P6 (Corki): Jarvan IV - Respawning in 51s
30:55 ping P8 (team): wants to push forward
30:56 ping P8 (team): signals to retreat
30:57 ping P8 (team): signals to retreat
31:00 objective blue P2 took Infernal dragon (assist P5)
31:23 ping P9 (team): is on the way
31:24 ping P9 (team): is on the way
31:25 ping P8 (team): has targeted the Inner Turret (Plating 3/5)
31:29 share P9 (team): R - Ready
31:32 ping P8 (team): signals to retreat
31:34 ping P8 (team): signals to retreat
31:35 ping P8 (team): is asking for assistance
31:36 ping P8 (team): is asking for assistance
31:39 ping P10 (team): signals to be cautious
31:41 ping P2 (team): is on the way
31:43 ping P10 (team): signals to be cautious
31:49 ping P8 (team): is asking for assistance
31:50 ping P10 (team): is on the way
31:51 share P9 (team): R - Ready
32:06 kill P4 killed P8 (assist P1,P2,P3,P5)
32:13 ping P5 (team): is on the way
32:14 ping P8 (team): has targeted the Inner Turret (Plating 3/5)
32:14 ping P10 (team): signals to be cautious
32:14 ping P5 (team): is on the way
32:14 ping P8 (team): wants to push forward
32:15 ping P8 (team): signals to retreat
32:20 building red P6 destroyed blue mid inner tower
32:21 ping P8 (team): signals to retreat
32:37 kill P9 killed P5 (assist P6,P10)
32:44 share P1 (team): Wait For Ornn Unleashed Teleport - 32s
32:46 kill P9 killed P2 (assist P6,P7,P10; double kill)
32:48 kill P7 killed P4 (assist P9,P10)
32:48 kill P3 killed P9 (assist P4; shutdown of 6-kill streak)
32:49 kill P4 killed P10 (assist P2,P3,P5)
32:57 ping P8 (team): signals to all in
32:58 ping P8 (team): is asking for assistance
32:59 ping P8 (team): is on the way
33:03 share P5 (team): Seraphine used Heal
33:04 share P5 (team): Seraphine used Flash
33:04 share P5 (team): Corki used Ignite
33:10 share P7 (team): Lucian - Respawning in 33s
33:33 share P10 (team): Infernal Drake - Spawning in 2:27
33:40 ping P2 (team): signals that enemies are missing
33:46 share P8 (team): Baron Nashor - Spawning in 0:11
33:54 share P7 (team): Rell used Ignite
33:55 ping P8 (team): is on the way
33:57 share P7 (team): Rell used R - Magnet Storm
34:00 ping P8 (team): is asking for assistance
34:01 ping P2 (team): is on the way
34:04 ping P2 (team): signals that enemies are missing
34:05 ping P2 (team): is on the way
34:12 ping P8 (team): signals that enemies are missing
34:13 ping P8 (team): signals that enemies are missing
34:14 ping P8 (team): signals that enemies are missing
34:24 ping P7 (team): signals that enemies are missing
34:25 ping P7 (team): is asking for assistance
34:29 objective blue P2 took Baron (assist P3,P4,P5,P9,P10)
34:33 ping P9 (team): signals that enemies are missing
34:37 ping P10 (team): signals to be cautious
34:41 kill P9 killed P5 (assist P6,P7,P8,P10)
34:41 kill P3 killed P7 (assist P1,P2,P4,P5)
34:41 kill P3 killed P8 (assist P1,P2,P4,P5; double kill)
34:43 kill P4 killed P6
34:44 ping P9 (team): is asking for assistance
34:45 ping P9 (team): is asking for assistance
34:48 kill P4 killed P9 (assist P1,P2,P3,P5; double kill)
34:50 kill P3 killed P10 (assist P5; triple kill)
34:52 chat P5 [All] #396: bro
34:54 chat P5 [All] #397: someone nerf locke
34:55 ping P8 (team): signals that enemies are missing
34:57 chat P5 [All] #399: wtf is this champ lmfao
34:59 ping P8 (team): is asking for vision
35:00 ping P8 (team): signals that enemies are missing
35:01 ping P8 (team): signals that enemies are missing
35:07 building blue P2 destroyed red mid inhibitor
35:26 building blue P3 destroyed red top inner tower
35:32 building blue P2 destroyed red mid nexus tower
35:34 building blue P4 destroyed red mid nexus tower
35:40 chat P3 [All] #407: gege
35:41 system: [Party] P6 (Corki): Jarvan IV - Respawning in 1s
35:42 system: [Party] P6 (Corki): Jarvan IV - Respawning in 1s

Task for game 5659500697: judge each of its 14 chat lines (#154, #253, #256, #257, #259, #264, #265, #275, #276, #278, #396, #397, #399, #407). Output one JSON line per chat line, with "game": 5659500697.


### Game 5659351623

Game: queue Solo. Roster:
P1 blue TOP Anivia EMERALD I
P2 blue JUNGLE Nocturne EMERALD I
P3 blue MIDDLE Irelia EMERALD II
P4 blue BOTTOM Miss Fortune EMERALD II
P5 blue UTILITY Seraphine EMERALD II
P6 red TOP Sett DIAMOND IV
P7 red JUNGLE Jayce EMERALD I
P8 red MIDDLE Mel DIAMOND IV
P9 red BOTTOM Draven EMERALD II
P10 red UTILITY Vel'Koz EMERALD I

Events:
00:12 share P6 (team): Wait For Sett Exhaust - 2s
00:13 share P6 (team): Wait For Sett Exhaust - 2s
00:13 share P6 (team): Wait For Sett Exhaust - 1s
00:37 ping P6 (team): is on the way
00:41 ping P6 (team): is on the way
00:43 ping P8 (team): is asking for assistance
00:44 ping P6 (team): is on the way
00:48 ping P7 (team): signals to retreat
00:48 ping P7 (team): signals enemy has vision here
00:49 kill P9 killed P4 (assist P10; first blood)
00:51 share P9 (team): Vel'Koz - Alive
00:52 share P4 (team): Vel'Koz used Heal
00:52 share P4 (team): Draven used Barrier
00:57 ping P9 (team): wants to push forward
01:12 P1 has hit a new milestone on Flashbang: 20,900!
01:43 share P7 (team): Nocturne - Alive
01:53 ping P8 (team): signals that enemies are missing
01:54 share P7 (team): Nocturne - Alive
01:55 ping P8 (team): signals enemy has vision here
02:39 ping P7 (team): signals to retreat
02:46 ping P7 (team): signals to retreat
03:07 kill P9 killed P5 (assist P10)
03:12 ping P3 (team): signals to retreat
03:13 ping P7 (team): is on the way
03:13 ping P7 (team): signals to retreat
03:14 kill P4 killed P10 (assist P5)
03:15 ping P7 (team): is on the way
03:21 ping P7 (team): has targeted P4 - (Miss Fortune)
03:22 ping P9 (team): is on the way
03:26 kill P7 killed P4 (assist P9)
03:28 kill P4 killed P7
03:30 share P5 (team): Jayce used Flash
03:31 share P5 (team): Jayce used Flash
03:51 ping P3 (team): signals enemy has vision here
04:01 ping P7 (team): signals that enemies are missing
04:15 ping P8 (team): signals to retreat
04:17 share P3 (team): Mel used Flash
04:19 share P3 (team): Mel used Flash
04:20 share P3 (team): Mel used Flash
04:32 ping P5 (team): signals to retreat
04:35 ping P7 (team): is on the way
04:45 ping P5 (team): signals that enemies are missing
04:45 share P5 (team): Jayce - Alive
04:47 ping P5 (team): signals that enemies are missing
04:49 ping P5 (team): signals to retreat
04:51 ping P7 (team): is asking for vision
04:51 ping P8 (team): signals that enemies are missing
04:54 share P1 (team): Sett used Flash
04:55 share P6 (team): Anivia used Flash
04:56 share P6 (team): Anivia used Flash
05:20 share P1 (team): Sett used Exhaust
05:21 ping P7 (team): signals to retreat
05:22 ping P7 (team): signals to retreat
05:26 ping P8 (team): is on the way
05:48 ping P3 (team): is on the way
05:48 ping P5 (team): is on the way
05:48 ping P3 (team): is on the way
05:49 ping P10 (team): signals that enemies are missing
05:49 ping P8 (team): signals to retreat
05:49 ping P5 (team): is on the way
05:49 ping P10 (team): signals that enemies are missing
05:50 ping P10 (team): signals that enemies are missing
05:53 ping P4 (team): signals enemy has vision here
05:53 ping P7 (team): is asking for assistance
05:54 ping P3 (team): signals enemy has vision here
05:55 ping P9 (team): is on the way
05:56 kill P2 killed P7 (assist P5)
05:58 kill P1 killed P6
06:05 ping P9 (team): is on the way
06:06 share P7 (team): Smite - Ready - 1000 True Damage
06:07 share P7 (team): Smite - Ready - 1000 True Damage
06:07 ping P7 (team): signals to all in
06:08 ping P7 (team): is asking for assistance
06:09 ping P10 (team): is on the way
06:09 ping P7 (team): is asking for assistance
06:19 ping P7 (team): is asking for assistance
06:20 ping P7 (team): signals to all in
06:21 ping P7 (team): is asking for assistance
06:21 ping P9 (team): is on the way
06:22 ping P7 (team): is asking for vision
06:22 ping P9 (team): is on the way
06:22 ping P7 (team): signals that enemies are missing
06:22 share P2 (team): Flash - Ready
06:22 ping P9 (team): is on the way
06:23 ping P7 (team): signals that enemies are missing
06:26 ping P9 (team): is on the way
06:28 ping P7 (team): has targeted P2 - (Nocturne)
06:29 ping P7 (team): has targeted P2 - (Nocturne)
06:30 ping P3 (team): signals to all in
06:30 ping P7 (team): has targeted P2 - (Nocturne)
06:31 ping P7 (team): is asking for assistance
06:32 objective blue P2 took Chemtech dragon (assist P5,P10)
06:32 kill P9 killed P2
06:34 ping P3 (team): is on the way
06:35 kill P7 killed P5 (assist P8,P9,P10)
06:39 kill P9 killed P3 (assist P7,P8,P10; double kill)
06:41 ping P6 (team): signals that enemies are missing
06:41 share P3 (team): Draven used Barrier
06:42 share P3 (team): Wait For Seraphine Heal - 188s
06:46 ping P9 (team): is on the way
07:17 share P3 (team): Draven has a 448G bounty
07:18 share P3 (team): Draven has a 448G bounty
07:28 ping P7 (team): signals to retreat
07:28 kill P1 killed P6
07:36 share P2 (team): R - Ready (In range: No Targets)
07:45 ping P3 (team): signals enemy has vision here
07:46 ping P3 (team): is on the way
07:51 share P10 (team): Nocturne - Alive
07:52 ping P6 (team): signals enemy has vision here
08:04 ping P3 (team): signals to all in
08:09 kill P2 killed P8 (assist P3)
08:12 share P8 (team): Nocturne used Flash
08:13 share P8 (team): Nocturne used Flash
08:13 ping P3 (team): signals to retreat
08:17 share P2 (team): Wait For E - 8s
08:22 ping P5 (team): is on the way
08:28 share P5 (team): Vel'Koz used Flash
08:29 ping P3 (team): is on the way
08:30 share P9 (team): Miss Fortune used R - Bullet Time
08:31 share P9 (team): Seraphine used R - Encore
08:32 share P5 (team): Vel'Koz used Flash
08:36 ping P3 (team): signals to retreat
08:37 ping P3 (team): signals to retreat
08:38 ping P3 (team): signals to retreat
08:55 ping P6 (team): signals that enemies are missing
09:04 objective blue P2 took Voidgrubs
09:13 objective blue P2 took Voidgrubs
09:14 ping P5 (team): signals to retreat
09:20 objective blue P2 took Voidgrubs
09:21 ping P3 (team): signals that enemies are missing
09:22 ping P3 (team): signals enemy has vision here
09:23 ping P3 (team): signals to all in
09:24 ping P3 (team): signals to all in
09:27 ping P3 (team): is asking for assistance
09:33 ping P7 (team): is on the way
09:40 ping P3 (team): has targeted P8 - (Mel)
09:40 kill P8 killed P3 (assist P7)
09:41 ping P3 (team): signals that enemies are missing
09:42 share P3 (team): Mel used Flash
09:42 share P3 (team): Jayce used R - Mercury Cannon / Mercury Hammer
09:43 kill P1 killed P6
09:46 share P8 (team): Irelia used Flash
09:48 share P9 (team): Anivia - Alive
09:53 ping P8 (team): signals that enemies are missing
09:55 ping P10 (team): signals to retreat
09:58 ping P3 (team): signals that enemies are missing
10:07 share P2 (team): R - 12s
10:10 ping P7 (team): is asking for vision
10:11 ping P7 (team): is asking for vision
10:12 ping P10 (team): is on the way
10:13 ping P9 (team): is on the way
10:16 ping P3 (team): signals to retreat
10:23 share P5 (team): Infernal Drake - Spawning in 1:10
10:25 ping P4 (team): signals enemy has vision here
10:25 ping P7 (team): signals to retreat
10:26 ping P5 (team): signals enemy has vision here
10:29 ping P7 (team): is on the way
10:30 share P5 (team): Wait For R - 15s
10:31 ping P7 (team): is on the way
10:35 share P5 (team): Wait For R - 10s
10:38 share P10 (team): Nocturne - Alive
10:39 kill P6 killed P1 (assist P7; shutdown of 3-kill streak)
10:42 share P5 (team): Wait For R - 4s
10:45 share P1 (team): Sett used Flash
10:45 share P1 (team): Sett used Exhaust
10:45 share P1 (team): Sett used R - The Show Stopper
10:55 ping P7 (team): signals to retreat
10:58 ping P8 (team): is on the way
11:03 ping P7 (team): is on the way
11:09 ping P3 (team): signals that enemies are missing
11:09 kill P8 killed P3 (assist P7)
11:11 share P7 (team): Infernal Drake - Spawning in 0:21
11:12 share P7 (team): Infernal Drake - Spawning in 0:20
11:17 share P7 (team): Nocturne R
11:18 share P7 (team): Nocturne R
11:18 ping P2 (team): signals enemy has vision here
11:23 kill P4 killed P10 (assist P5)
11:25 ping P8 (team): is asking for assistance
11:27 kill P2 killed P8
11:29 ping P5 (team): is asking for assistance
11:30 ping P5 (team): is asking for assistance
11:31 ping P5 (team): is on the way
11:33 ping P9 (team): is asking for assistance
11:42 ping P5 (team): is on the way
11:43 ping P5 (team): is on the way
11:48 ping P5 (team): signals to retreat
11:48 ping P3 (team): signals to retreat
11:51 ping P5 (team): is on the way
11:53 ping P10 (team): is on the way
11:57 ping P3 (team): signals enemy has vision here
11:58 ping P7 (team): is on the way
11:59 ping P10 (team): is on the way
12:05 ping P7 (team): signals that enemies are missing
12:12 objective red P7 took Infernal dragon (assist P2,P3,P5,P10)
12:13 kill P7 killed P2 (assist P10)
12:16 kill P5 killed P7 (assist P2,P3)
12:20 ping P3 (team): is asking for assistance
12:21 share P7 (team): Mel - Alive
12:22 share P7 (team): Mel - Alive
12:23 share P7 (team): Mel - Alive
12:23 ping P9 (team): is on the way
12:23 kill P8 killed P3 (assist P7,P10)
12:24 ping P3 (team): signals that enemies are missing
12:25 ping P3 (team): signals enemy has vision here
12:26 ping P9 (team): is on the way
12:26 ping P3 (team): signals enemy has vision here
12:26 ping P9 (team): is on the way
12:26 ping P3 (team): signals enemy has vision here
12:35 ping P3 (team): signals that enemies are missing
12:38 ping P3 (team): signals that enemies are missing
12:38 kill P8 killed P4 (assist P10)
12:42 kill P8 killed P5 (assist P9,P10; double kill)
12:57 kill P1 killed P6
12:59 share P6 (team): Anivia used Flash
13:06 share P6 (team): Anivia used Flash
13:14 ping P3 (team): signals enemy has vision here
13:15 building blue P1 destroyed red top outer tower
13:17 kill P7 killed P1
13:18 share P5 (team): Wait For Nocturne R - 12s
13:20 share P1 (team): Jayce used Flash
13:20 share P1 (team): Jayce used R - Mercury Cannon / Mercury Hammer
13:20 share P1 (team): Jayce used Primal Smite
13:22 share P5 (team): Wait For Nocturne R - 7s
13:23 ping P5 (team): is asking for assistance
13:24 ping P4 (team): is on the way
13:25 ping P10 (team): is on the way
13:31 kill P5 killed P9 (assist P4; shutdown of 4-kill streak)
13:40 ping P5 (team): is on the way
13:41 ping P6 (team): signals that enemies are missing
13:41 ping P5 (team): is on the way
13:42 ping P6 (team): signals that enemies are missing
13:45 kill P2 killed P10 (assist P4,P5)
13:46 share P1 (team): Jayce used R - Mercury Hammer / Mercury Cannon
13:46 building blue P2 destroyed red bot outer tower
13:47 share P1 (team): Jayce used Flash
13:47 share P1 (team): Jayce used Primal Smite
13:57 ping P3 (team): signals that enemies are missing
13:59 ping P3 (team): signals to all in
13:59 ping P5 (team): is asking for assistance
13:59 ping P3 (team): signals that enemies are missing
14:02 kill P8 killed P2
14:07 ping P7 (team): is on the way
14:11 kill P8 killed P4 (assist P7,P9; double kill)
14:17 ping P9 (team): is on the way
14:23 kill P7 killed P5 (assist P6)
14:38 building red P7 destroyed blue bot outer tower
14:50 ping P3 (team): is on the way
14:50 ping P3 (team): is asking for assistance
15:03 kill P1 killed P8 (shutdown of 5-kill streak)
15:04 ping P7 (team): signals that enemies are missing
15:10 kill P1 killed P7 (assist P2; double kill)
15:12 ping P8 (team): signals that enemies are missing
15:14 ping P6 (team): is defending the Inner Turret (Plating 3/5)
15:16 share P5 (team): Hextech Drake - Spawning in 1:57
15:17 ping P10 (team): is defending the Outer Turret (Plating 2/5)
15:23 P1 has hit a new milestone on Frozen Frostbites: 47,200!
15:35 share P3 (team): Sett used Flash
15:40 kill P6 killed P1 (assist P10)
15:49 objective blue P2 took Herald
15:56 ping P1 (team): is defending the Outer Turret (Plating 4/5)
16:01 ping P3 (team): is on the way
16:03 ping P3 (team): is on the way
16:03 ping P1 (team): is defending the Outer Turret (Plating 4/5)
16:04 ping P1 (team): signals that enemies are missing
16:05 ping P10 (team): is on the way
16:10 kill P9 killed P3 (assist P10)
16:11 ping P3 (team): signals that enemies are missing
16:12 share P3 (team): Draven used Barrier
16:12 kill P3 killed P9
16:13 share P3 (team): Vel'Koz used Flash
16:13 share P3 (team): Vel'Koz used Heal
16:15 share P3 (team): Draven Flash
16:16 share P3 (team): Draven Flash
16:16 ping P7 (team): signals that enemies are missing
16:16 share P9 (team): Irelia used Ignite
16:22 share P3 (team): Vel'Koz used Flash
16:22 share P3 (team): Vel'Koz used Heal
16:22 share P3 (team): Draven used Barrier
16:29 share P5 (team): Hextech Drake - Spawning in 0:43
16:41 ping P3 (team): is asking for vision
16:44 ping P3 (team): signals that enemies are missing
16:45 ping P3 (team): signals that enemies are missing
16:45 ping P5 (team): signals that enemies are missing
16:50 ping P5 (team): is asking for assistance
16:56 ping P9 (team): is on the way
16:57 ping P3 (team): signals to retreat
16:58 ping P3 (team): signals to retreat
16:58 ping P6 (team): is on the way
16:58 ping P3 (team): signals to retreat
16:59 ping P3 (team): signals to retreat
17:03 ping P2 (team): is on the way
17:06 share P5 (team): Hextech Drake - Spawning in 0:07
17:07 share P1 (team): Hextech Drake - Spawning in 0:06
17:08 ping P6 (team): is on the way
17:10 kill P2 killed P9 (assist P4,P5)
17:13 kill P6 killed P2 (assist P9,P10)
17:19 kill P8 killed P4 (assist P7,P9)
17:19 kill P8 killed P5 (assist P10; double kill)
17:20 ping P3 (team): signals that enemies are missing
17:22 ping P7 (team): is on the way
17:23 share P5 (team): Mel - Alive
17:25 ping P6 (team): has targeted P1 - (Anivia)
17:30 share P2 (team): Draven used Flash
17:30 chat P1 [All] #303: welp
17:32 chat P1 [All] #304: uh
17:35 chat P1 [All] #305: bye
17:39 objective red P8 took Hextech dragon (assist P7)
17:44 ping P7 (team): is on the way
18:21 ping P10 (team): has targeted P5 - (Seraphine)
18:28 ping P7 (team): is on the way
18:30 ping P7 (team): is on the way
18:36 ping P8 (team): signals that enemies are missing
18:38 ping P6 (team): is on the way
18:38 ping P6 (team): signals to all in
18:43 ping P6 (team): signals to all in
18:50 ping P10 (team): signals to retreat
18:53 ping P7 (team): signals enemy has vision here
19:00 ping P9 (team): is defending the Inner Turret (Plating 5/5)
19:30 ping P7 (team): is on the way
19:30 ping P6 (team): is on the way
19:30 kill P2 killed P9 (assist P4,P5)
19:31 ping P6 (team): is on the way
19:32 ping P6 (team): is on the way
19:35 kill P4 killed P10 (assist P2,P5)
19:37 ping P3 (team): signals that enemies are missing
19:37 kill P7 killed P3 (assist P8)
19:38 share P3 (team): Jayce used R - Mercury Cannon / Mercury Hammer
19:38 building blue P4 destroyed red mid outer tower
19:39 ping P1 (team): is on the way
19:41 ping P1 (team): has targeted the Inner Turret (Plating 3/5)
19:42 share P10 (team): Miss Fortune used Flash
19:42 share P6 (team): Miss Fortune used Flash
19:45 ping P5 (team): signals that enemies are missing
19:46 share P3 (team): Jayce - Alive
19:47 ping P6 (team): is on the way
19:49 ping P7 (team): is asking for assistance
19:54 ping P4 (team): signals to be cautious
19:56 ping P3 (team): signals that enemies are missing
19:58 ping P2 (team): has targeted the Inner Turret (Plating 2/5)
20:00 ping P8 (team): is on the way
20:05 ping P3 (team): signals to retreat
20:06 ping P3 (team): signals to retreat
20:08 ping P9 (team): is on the way
20:08 kill P7 killed P4 (assist P8)
20:09 building blue P1 destroyed red top inner tower
20:10 ping P7 (team): is on the way
20:12 ping P9 (team): has targeted the Rift Herald (54%)
20:13 ping P6 (team): is on the way
20:16 ping P9 (team): signals that enemies are missing
20:17 ping P7 (team): is defending the Inner Turret (Plating 5/5)
20:29 share P3 (team): Jayce used Flash
20:31 ping P9 (team): has targeted P1 - (Eggnivia)
20:31 ping P3 (team): has targeted P8 - (Mel)
20:33 kill P7 killed P1 (assist P6,P8,P9,P10)
20:41 kill P2 killed P8
20:46 ping P8 (team): signals that enemies are missing
20:50 ping P10 (team): is on the way
20:53 ping P9 (team): is on the way
20:56 kill P10 killed P2 (assist P7,P8,P9)
20:57 building red P9 destroyed blue mid outer tower
20:58 share P2 (team): Vel'Koz used Flash
20:59 share P2 (team): Vel'Koz used Flash
21:00 share P2 (team): Vel'Koz used Heal
21:00 share P1 (team): Jayce used Flash
21:00 ping P5 (team): is asking for assistance
21:00 share P2 (team): Mel used Flash
21:01 share P1 (team): Jayce used Primal Smite
21:01 share P1 (team): Jayce used R - Mercury Hammer / Mercury Cannon
21:02 share P1 (team): Mel used R - Golden Eclipse
21:02 share P1 (team): Draven used R - Whirling Death
21:02 ping P5 (team): signals to retreat
21:02 ping P7 (team): is on the way
21:03 ping P6 (team): is on the way
21:04 share P7 (team): Irelia - Alive
21:04 share P7 (team): Miss Fortune - Alive
21:05 share P7 (team): Seraphine - Alive
21:09 ping P6 (team): is on the way
21:10 ping P6 (team): is on the way
21:10 ping P9 (team): is on the way
21:13 ping P2 (team): has targeted P6 - (Sett)
21:16 ping P6 (team): is on the way
21:16 ping P2 (team): signals to retreat
21:16 building blue P3 destroyed red bot inner tower
21:17 ping P6 (team): is on the way
21:17 ping P2 (team): signals to retreat
21:20 kill P9 killed P4 (assist P6,P10)
21:26 share P2 (team): Wait For R - 19s
21:29 ping P3 (team): signals enemy has vision here
21:34 ping P1 (team): has targeted P10 - (Vel'Koz)
21:36 share P6 (team): Nocturne - Alive
21:36 share P1 (team): Seraphine R - Ready
21:36 share P6 (team): Nocturne - Alive
21:37 ping P6 (team): signals to retreat
21:38 kill P5 killed P10 (assist P1)
21:41 share P10 (team): Seraphine used Flash
21:41 share P9 (team): Seraphine used R - Encore
21:42 share P9 (team): Seraphine used Flash
21:46 ping P1 (team): is on the way
21:49 ping P2 (team): signals that enemies are missing
21:49 share P3 (team): Hextech Drake - Spawning in 0:50
21:49 share P3 (team): Anivia Unleashed Teleport - Ready
22:02 share P5 (team): Hextech Drake - Spawning in 0:37
22:04 ping P3 (team): is on the way
22:05 share P8 (team): Hextech Drake - Spawning in 0:34
22:10 ping P7 (team): signals to retreat
22:10 ping P10 (team): is on the way
22:10 ping P7 (team): signals that enemies are missing
22:13 ping P7 (team): signals that enemies are missing
22:17 ping P9 (team): signals to retreat
22:17 ping P10 (team): is asking for assistance
22:24 ping P10 (team): has targeted P2 - (Nocturne)
22:25 ping P3 (team): signals to retreat
22:26 ping P3 (team): is on the way
22:29 ping P3 (team): signals to retreat
22:30 ping P3 (team): signals to retreat
22:31 ping P5 (team): signals to retreat
22:32 ping P8 (team): signals to retreat
22:33 share P3 (team): Jayce - Alive
22:34 ping P5 (team): signals to all in
22:36 ping P5 (team): signals to all in
22:37 share P1 (team): Hextech Drake - Spawning in 0:02
22:38 ping P7 (team): is asking for assistance
22:39 ping P7 (team): is asking for assistance
22:43 ping P4 (team): signals enemy has vision here
22:43 ping P2 (team): signals enemy has vision here
22:43 ping P3 (team): signals enemy has vision here
22:44 ping P8 (team): signals that enemies are missing
22:48 ping P8 (team): is on the way
22:49 ping P7 (team): is asking for assistance
22:49 ping P3 (team): is on the way
22:53 objective blue P2 took Hextech dragon (assist P1,P4,P5,P7,P10)
22:55 kill P8 killed P5 (assist P7,P9)
22:58 kill P7 killed P2 (assist P6,P9,P10)
23:01 kill P7 killed P3 (assist P9,P10; double kill)
23:02 ping P3 (team): signals that enemies are missing
23:03 ping P6 (team): has targeted P1 - (Anivia)
23:04 kill P7 killed P4 (triple kill)
23:04 ping P6 (team): signals to all in
23:04 ping P9 (team): is on the way
23:04 ping P6 (team): is asking for assistance
23:04 ping P4 (team): signals that enemies are missing
23:05 share P3 (team): Draven used Flash
23:06 kill P9 killed P1 (assist P6,P7,P8)
23:08 ping P7 (team): is on the way
23:10 chat P6 [All] #444: cunt
23:10 share P3 (team): Miss Fortune - Respawning in 35s
23:10 share P3 (team): Miss Fortune - Respawning in 34s
23:11 share P3 (team): Miss Fortune - Respawning in 34s
23:11 ping P7 (team): is on the way
23:14 chat P1 [All] #449: lol
23:17 chat P6 [All] #450: ty for yummy lp
23:19 ping P7 (team): is on the way
23:20 ping P8 (team): has targeted the Outer Turret (Plating 3/5)
23:20 ping P7 (team): is asking for assistance
23:21 ping P7 (team): signals to all in
23:24 chat P1 [All] #455: im not the one giving it to u
23:26 chat P6 [All] #456: anivia top you massive pussy
23:28 building red P7 destroyed blue mid inner tower
23:31 ping P7 (team): is on the way
23:33 chat P1 [All] #459: im filled!
23:34 ping P8 (team): signals to retreat
23:34 ping P8 (team): is asking for assistance
23:36 chat P1 [All] #462: i asked for mid
23:42 share P10 (team): Nocturne - Alive
23:42 chat P6 [All] #464: my bad
23:45 chat P6 [All] #465: gigantic pussy
23:47 chat P1 [All] #466: lmao
23:50 chat P1 [All] #467: im an otp
23:57 share P10 (team): Nocturne Primal Smite
24:02 ping P2 (team): is on the way
24:03 chat P6 [All] #470: dodge
24:07 kill P7 killed P2
24:08 chat P1 [All] #472: our mid didnt wanna trade and i couldnt dodge
24:17 ping P10 (team): is on the way
24:18 kill P6 killed P3
24:18 ping P9 (team): is on the way
24:18 ping P3 (team): signals that enemies are missing
24:20 share P3 (team): Sett used Exhaust
24:21 kill P1 killed P9
24:21 ping P9 (team): is asking for assistance
24:22 ping P9 (team): is asking for assistance
24:26 kill P8 killed P1 (assist P10)
24:36 chat P6 [All] #482: now you lose bc u didnt dodge
24:45 chat P1 [All] #483: nah we lose bc of 1/10 mid
24:46 building red P6 destroyed blue top outer tower
24:48 ping P7 (team): is on the way
24:58 ping P6 (team): signals to retreat
24:59 ping P7 (team): is on the way
25:00 share P6 (team): Nocturne - Alive
25:01 share P6 (team): Nocturne - Alive
25:04 kill P5 killed P8 (assist P4)
25:05 ping P8 (team): signals that enemies are missing
25:07 share P9 (team): Mel R - Ready
25:08 kill P7 killed P4 (assist P8)
25:15 chat P1 [All] #494: jayce ur balls are scary
25:23 ping P7 (team): is on the way
25:35 ping P7 (team): signals enemy has vision here
25:40 ping P3 (team): signals to all in
25:42 ping P1 (team): signals enemy has vision here
25:48 ping P9 (team): signals that enemies are missing
25:53 ping P3 (team): is on the way
25:54 ping P3 (team): is on the way
25:58 ping P5 (team): has targeted P10 - (Vel'Koz)
25:59 ping P9 (team): signals that enemies are missing
25:59 ping P9 (team): is on the way
26:04 kill P2 killed P10 (assist P3)
26:07 ping P3 (team): is on the way
26:08 ping P3 (team): is on the way
26:08 ping P3 (team): signals that enemies are missing
26:09 ping P5 (team): signals to all in
26:16 ping P7 (team): is on the way
26:21 ping P5 (team): is on the way
26:22 ping P2 (team): is on the way
26:22 ping P3 (team): is on the way
26:23 ping P3 (team): signals to all in
26:23 ping P3 (team): is on the way
26:25 ping P5 (team): is on the way
26:26 ping P3 (team): is on the way
26:30 kill P4 killed P6 (assist P1,P2,P5; shutdown of 3-kill streak)
26:31 ping P5 (team): is on the way
26:31 ping P3 (team): is on the way
26:32 ping P3 (team): is on the way
26:37 kill P7 killed P4 (assist P6)
26:40 ping P6 (team): has targeted the Inhibitor Turret (Plating 1/5)
26:42 kill P2 killed P7 (assist P1,P3,P4,P5; shutdown of 9-kill streak)
26:43 ping P3 (team): is on the way
26:45 ping P3 (team): is on the way
26:46 ping P1 (team): is on the way
26:46 ping P3 (team): signals that enemies are missing
26:47 ping P1 (team): is on the way
26:47 building red P9 destroyed blue mid base tower
26:48 ping P1 (team): is asking for assistance
26:50 ping P1 (team): is on the way
26:54 ping P3 (team): signals to retreat
26:56 building red P9 destroyed blue mid inhibitor
27:06 kill P10 killed P2 (assist P9)
27:08 ping P9 (team): is on the way
27:09 ping P9 (team): is on the way
27:10 ping P9 (team): is on the way
27:12 kill P3 killed P10
27:13 kill P9 killed P5 (assist P10)
27:15 kill P9 killed P3 (assist P10; double kill)
27:18 share P3 (team): Vel'Koz used Flash
27:18 share P3 (team): Draven used Flash
27:20 ping P10 (team): is on the way
27:22 ping P1 (team): signals enemy has vision here
27:25 share P6 (team): Vel'Koz - Respawning in 32s
27:28 chat P2 [All] #547: how tf do you kill me in hourglass
27:32 share P7 (team): Hextech Drake - Spawning in 0:22
27:35 chat P10 [All] #549: baron last hit u
27:46 ping P7 (team): is on the way
27:50 ping P1 (team): signals that enemies are missing
27:51 share P1 (team): Mel - Alive
27:56 share P1 (team): Hextech Drake - Alive
27:57 ping P6 (team): is on the way
27:58 ping P6 (team): is on the way
28:05 share P1 (team): Hextech Drake - Alive
28:06 share P1 (team): Hextech Drake - Alive
28:07 ping P5 (team): signals to retreat
28:12 share P3 (team): Wait For Nocturne R - 7s
28:13 objective red P7 took Hextech dragon (assist P6)
28:17 ping P3 (team): signals that enemies are missing
28:17 ping P7 (team): is on the way
28:23 ping P6 (team): signals to all in
28:29 ping P3 (team): signals that enemies are missing
28:33 ping P3 (team): signals enemy has vision here
28:34 ping P3 (team): signals enemy has vision here
28:40 ping P7 (team): is on the way
28:42 ping P7 (team): is asking for assistance
28:44 ping P9 (team): has targeted the Baron Nashor (100%)
28:46 ping P5 (team): signals that enemies are missing
28:46 ping P8 (team): is on the way
28:47 ping P3 (team): signals to retreat
28:48 ping P3 (team): signals to retreat
28:49 ping P6 (team): is on the way
28:52 share P6 (team): Exhaust - Ready
28:59 ping P3 (team): signals to retreat
29:01 ping P6 (team): is on the way
29:02 ping P6 (team): signals to all in
29:02 kill P10 killed P4 (assist P7,P8,P9)
29:03 ping P6 (team): signals to all in
29:06 kill P8 killed P1 (assist P7,P9,P10)
29:08 ping P9 (team): is on the way
29:08 ping P5 (team): signals that enemies are missing
29:08 ping P9 (team): is on the way
29:09 ping P7 (team): is on the way
29:10 ping P7 (team): is on the way
29:13 chat P9 [All] #587: safe to say geeg
29:20 ping P7 (team): is asking for assistance
29:28 ping P3 (team): has targeted P8 - (Mel)
29:33 ping P3 (team): signals to all in
29:38 building red P7 destroyed blue mid nexus tower
29:39 kill P2 killed P9 (assist P3)
29:43 kill P8 killed P2 (assist P7,P10)
29:44 kill P3 killed P7 (assist P2,P5)
29:46 kill P8 killed P3 (assist P6,P7,P9,P10; double kill)
29:47 ping P9 (team): has targeted the Nexus Turret (75%)
29:49 ping P7 (team): has targeted the Nexus Turret (53%)
29:50 ping P7 (team): has targeted the Nexus Turret (29%)
29:50 ping P7 (team): has targeted the Nexus Turret (20%)
29:50 building red P10 destroyed blue mid nexus tower
29:52 share P3 (team): Jayce used Flash
29:54 chat P9 [All] #602: ggs
29:54 ping P3 (team): signals that enemies are missing
29:54 kill P8 killed P4 (assist P7,P10; triple kill)
29:56 ping P7 (team): signals that enemies are missing
29:57 chat P9 [All] #606: Blame ur nocturne'
29:57 ping P7 (team): has targeted the Nexus (42%)
29:58 share P5 (team): Irelia - Respawning in 41s
30:00 chat P9 [All] #609: That guy is dog shit wallah
30:00 P3 disconnected (at game end)
30:01 P1 disconnected (at game end)
30:01 P4 disconnected (at game end)
30:02 chat P6 [All] #613: GGEZ
30:02 P7 disconnected (at game end)
30:03 chat P10 [All] #615: gg

Task for game 5659351623: judge each of its 27 chat lines (#303, #304, #305, #444, #449, #450, #455, #456, #459, #462, #464, #465, #466, #467, #470, #472, #482, #483, #494, #547, #549, #587, #602, #606, #609, #613, #615). Output one JSON line per chat line, with "game": 5659351623.


### Game 5656966810

Game: queue Solo. Roster:
P1 blue TOP Vayne DIAMOND II
P2 blue JUNGLE Hecarim DIAMOND IV
P3 blue MIDDLE Yasuo DIAMOND II
P4 blue BOTTOM Ziggs DIAMOND IV
P5 blue UTILITY Zyra DIAMOND IV
P6 red TOP Yone DIAMOND III
P7 red JUNGLE Briar DIAMOND III
P8 red MIDDLE LeBlanc DIAMOND II
P9 red BOTTOM Jinx DIAMOND III
P10 red UTILITY Janna DIAMOND II

Events:
00:22 ping P7 (team): is on the way
00:22 ping P7 (team): is asking for vision
00:23 ping P7 (team): is asking for assistance
00:24 ping P7 (team): is asking for vision
00:30 share P2 (team): Yone Exhaust
00:33 ping P1 (team): signals that enemies are missing
00:34 ping P2 (team): has targeted P7 - (Briar)
00:38 ping P2 (team): signals enemy has vision here
00:41 ping P10 (team): is on the way
00:52 chat P1 [All] #9: want a piece of this? ;3
00:58 ping P7 (team): signals that enemies are missing
01:08 ping P6 (team): signals enemy has vision here
01:45 P8 has hit a new milestone on Smoke and Mirrors: 1,000!
02:24 ping P3 (team): signals to be cautious
02:33 ping P2 (team): signals that enemies are missing
02:36 ping P2 (team): signals to retreat
02:45 ping P2 (team): signals to retreat
02:47 kill P8 killed P3 (first blood)
02:53 share P3 (team): LeBlanc used Flash
02:53 share P3 (team): LeBlanc used Ignite
02:58 ping P2 (team): is on the way
03:00 ping P3 (team): signals to all in
03:00 ping P1 (team): is on the way
03:04 share P3 (team): LeBlanc Flash
03:04 share P3 (team): LeBlanc Ignite
03:04 ping P5 (team): signals to all in
03:05 ping P2 (team): is on the way
03:06 ping P7 (team): is on the way
03:07 ping P2 (team): is on the way
03:11 ping P2 (team): is on the way
03:14 share P3 (team): Yone used Flash
03:17 ping P1 (team): signals enemy has vision here
03:23 ping P2 (team): is on the way
03:25 ping P2 (team): is on the way
03:26 ping P2 (team): is asking for assistance
03:27 share P6 (team): Vayne used Barrier
03:32 ping P3 (team): signals that enemies are missing
03:35 ping P3 (team): signals that enemies are missing
03:36 kill P6 killed P2 (assist P7)
03:37 share P2 (team): Yone used Exhaust
03:38 share P2 (team): Yone used Flash
03:51 ping P7 (team): signals to be cautious
03:59 ping P2 (team): signals to be cautious
04:18 share P3 (team): LeBlanc Flash
04:19 share P3 (team): LeBlanc Ignite
04:19 ping P3 (team): signals to all in
04:19 kill P9 killed P5 (assist P10)
04:20 share P2 (team): Wait For E - 4s
04:23 kill P4 killed P9 (assist P5)
04:24 ping P2 (team): is on the way
04:29 ping P5 (team): has targeted P10 - (Janna)
04:29 kill P4 killed P10 (double kill)
04:30 share P9 (team): Zyra used Flash
04:31 share P9 (team): Zyra used Ignite
04:37 ping P3 (team): signals that enemies are missing
04:40 ping P8 (team): signals that enemies are missing
04:44 share P5 (team): Jinx Barrier
04:44 share P5 (team): Jinx Flash
04:45 share P5 (team): Janna Heal
04:51 kill P6 killed P1
05:07 ping P3 (team): signals that enemies are missing
05:12 ping P2 (team): signals to retreat
05:13 ping P7 (team): signals that enemies are missing
05:14 ping P7 (team): signals to be cautious
05:17 ping P7 (team): signals to be cautious
05:38 kill P4 killed P9 (assist P5)
05:57 share P9 (team): Ziggs Flash
05:58 share P9 (team): Ziggs Flash
05:59 share P9 (team): Zyra Flash
05:59 share P9 (team): Zyra Ignite
05:59 share P9 (team): Ziggs Flash
06:07 ping P7 (team): is on the way
06:12 kill P7 killed P4 (assist P10; shutdown of 3-kill streak)
06:18 kill P7 killed P5 (double kill)
06:20 share P4 (team): Janna used Flash
06:21 share P5 (team): Janna used Flash
06:33 ping P7 (team): is on the way
06:42 ping P7 (team): is on the way
06:45 kill P7 killed P3 (assist P8)
06:46 ping P3 (team): signals that enemies are missing
06:57 ping P2 (team): is on the way
06:59 ping P10 (team): is on the way
07:04 share P3 (team): Briar Flash
07:27 ping P10 (team): is on the way
07:28 ping P1 (team): signals enemy has vision here
07:30 ping P2 (team): is on the way
07:31 ping P10 (team): signals to retreat
07:32 ping P10 (team): signals to retreat
07:34 ping P10 (team): signals that enemies are missing
07:36 ping P7 (team): is on the way
07:37 ping P7 (team): is on the way
07:43 ping P2 (team): has targeted P7 - (Briar)
07:44 share P5 (team): Jinx used Barrier
07:45 ping P3 (team): is on the way
07:49 ping P8 (team): signals that enemies are missing
07:49 ping P2 (team): signals that enemies are missing
07:50 kill P2 killed P10 (assist P4)
07:54 kill P8 killed P2 (assist P7,P9,P10)
07:55 ping P2 (team): has targeted P7 - (Briar)
07:56 share P2 (team): Jinx used Barrier
07:56 share P2 (team): Jinx used R - Super Mega Death Rocket!
07:59 kill P8 killed P3 (assist P7,P9; double kill)
08:01 share P2 (team): Yasuo R - Ready
08:04 ping P2 (team): has targeted P8 - (LeBlanc)
08:06 ping P7 (team): is on the way
08:10 kill P7 killed P4 (assist P8)
08:16 kill P8 killed P5 (assist P7)
08:18 ping P10 (team): is on the way
08:42 objective red P7 took Hextech dragon (assist P10)
08:45 objective blue P2 took Voidgrubs
08:50 ping P3 (team): signals that enemies are missing
08:54 objective blue P2 took Voidgrubs
08:54 objective blue P2 took Voidgrubs
09:02 ping P3 (team): signals that enemies are missing
09:11 ping P10 (team): signals that enemies are missing
09:16 ping P10 (team): is on the way
09:17 ping P10 (team): is on the way
09:23 kill P9 killed P4 (assist P10)
09:26 ping P10 (team): is on the way
09:27 share P4 (team): Jinx used Flash
09:33 kill P10 killed P5
09:39 share P1 (team): Yone used Flash
09:42 share P4 (team): Jinx Flash
09:42 share P2 (team): Wait For R - 7s
09:43 share P4 (team): Jinx Flash
09:43 ping P7 (team): signals to be cautious
09:44 ping P7 (team): signals to be cautious
09:51 ping P2 (team): is on the way
09:56 share P5 (team): Jinx Flash
09:57 ping P2 (team): signals to be cautious
09:57 kill P8 killed P3
10:01 ping P2 (team): signals that enemies are missing
10:07 ping P3 (team): signals enemy has vision here
10:14 ping P8 (team): signals that enemies are missing
10:19 ping P4 (team): signals to retreat
10:22 ping P2 (team): is on the way
10:24 ping P10 (team): is on the way
10:28 ping P10 (team): is on the way
10:36 kill P6 killed P1
10:37 ping P5 (team): signals that enemies are missing
10:44 kill P2 killed P6 (assist P1; shutdown of 3-kill streak)
10:47 ping P3 (team): signals to retreat
10:48 share P2 (team): Yone used Exhaust
10:55 kill P9 killed P5
10:58 ping P4 (team): is asking for assistance
10:59 ping P5 (team): signals that enemies are missing
11:12 chat P5 [All] #146: every game its a jg gap
11:16 kill P7 killed P4 (assist P9,P10)
11:19 share P2 (team): Briar used Flash
11:20 share P1 (team): Briar used Flash
11:21 share P8 (team): Yasuo used Ignite
11:22 share P4 (team): Briar used Flash
11:35 ping P7 (team): signals that enemies are missing
11:41 ping P10 (team): is on the way
11:44 ping P10 (team): signals that enemies are missing
11:45 ping P8 (team): signals that enemies are missing
11:45 ping P10 (team): signals that enemies are missing
11:50 ping P6 (team): signals to retreat
11:57 ping P2 (team): signals to be cautious
11:58 ping P10 (team): is on the way
11:59 share P2 (team): Yone Exhaust
12:04 ping P7 (team): is on the way
12:05 ping P10 (team): is on the way
12:09 kill P7 killed P3 (assist P8,P10)
12:11 ping P2 (team): is on the way
12:13 ping P10 (team): is on the way
12:13 ping P2 (team): is on the way
12:14 ping P5 (team): is on the way
12:15 ping P2 (team): is on the way
12:19 ping P10 (team): is on the way
12:21 ping P8 (team): signals that enemies are missing
12:21 ping P3 (team): signals enemy has vision here
12:21 kill P4 killed P9 (assist P5)
12:23 ping P3 (team): signals that enemies are missing
12:24 ping P3 (team): signals that enemies are missing
12:26 ping P2 (team): has targeted P10 - (Janna)
12:27 share P3 (team): LeBlanc used R - Mimic: Sigil of Malice
12:32 ping P2 (team): signals that enemies are missing
12:34 share P3 (team): Janna Flash
12:34 share P9 (team): Janna - Alive
12:37 share P3 (team): LeBlanc used R - Mimic: Ethereal Chains
12:39 ping P10 (team): signals everyone to back away from P2 - (Hecarim)
12:40 ping P2 (team): signals to be cautious
12:42 ping P10 (team): signals to be cautious
12:43 share P2 (team): Janna Flash
12:44 ping P3 (team): signals that enemies are missing
12:49 ping P2 (team): is asking for assistance
12:50 share P6 (team): Vayne used Flash
12:50 share P6 (team): Vayne R
12:51 share P6 (team): Vayne R
12:53 share P6 (team): Vayne used Flash
13:07 share P2 (team): Cloud Drake - Spawning in 0:36
13:09 ping P8 (team): signals that enemies are missing
13:12 share P2 (team): Janna Flash
13:14 share P6 (team): Vayne used Barrier
13:18 ping P2 (team): signals to be cautious
13:19 kill P3 killed P10 (assist P4,P5)
13:21 ping P2 (team): is on the way
13:23 ping P2 (team): is on the way
13:23 kill P8 killed P5 (assist P9,P10)
13:24 ping P2 (team): is on the way
13:29 kill P3 killed P9 (assist P2,P4,P5)
13:31 kill P8 killed P3 (assist P7,P10; double kill)
13:32 share P3 (team): LeBlanc used Flash
13:32 share P5 (team): LeBlanc used Flash
13:32 share P3 (team): LeBlanc used Flash
13:37 ping P1 (team): is on the way
13:37 ping P2 (team): is on the way
13:38 share P2 (team): Wait For R - 39s
13:42 share P3 (team): LeBlanc used Flash
13:43 share P3 (team): LeBlanc used R - Mimic: Sigil of Malice
13:44 ping P5 (team): has targeted P8 - (LeBlanc)
13:46 ping P3 (team): signals to all in
13:49 share P3 (team): LeBlanc used R - Mimic: Distortion
13:49 share P3 (team): LeBlanc used Flash
13:49 kill P1 killed P8 (assist P2,P4; shutdown of 7-kill streak)
13:50 ping P8 (team): signals that enemies are missing
13:50 building red P6 destroyed blue top outer tower
13:51 ping P10 (team): has targeted P1 - (Vayne)
13:53 ping P2 (team): signals that enemies are missing
13:53 kill P7 killed P2 (assist P8)
13:55 share P2 (team): LeBlanc used Flash
13:57 kill P4 killed P7 (assist P1,P2; shutdown of 7-kill streak)
13:59 kill P7 killed P4 (double kill)
14:07 ping P3 (team): signals enemy has vision here
14:08 share P2 (team): LeBlanc used Flash
14:12 ping P2 (team): is asking for vision
14:20 ping P2 (team): signals to retreat
14:29 kill P3 killed P6 (assist P5)
14:31 ping P4 (team): signals that enemies are missing
14:32 ping P2 (team): signals that enemies are missing
14:35 ping P2 (team): is on the way
14:38 ping P2 (team): is asking for assistance
14:39 ping P10 (team): signals that enemies are missing
14:44 share P9 (team): Ziggs Unleashed Teleport
14:47 ping P10 (team): signals that enemies are missing
14:47 ping P1 (team): signals enemy has vision here
14:48 ping P10 (team): signals that enemies are missing
14:50 ping P10 (team): signals to be cautious
14:58 ping P8 (team): signals that enemies are missing
14:58 ping P10 (team): has targeted P2 - (Hecarim)
15:04 ping P3 (team): is on the way
15:06 ping P2 (team): signals enemy has vision here
15:07 share P3 (team): Cloud Drake - Alive
15:10 ping P1 (team): is on the way
15:10 ping P10 (team): signals that enemies are missing
15:13 ping P8 (team): is on the way
15:17 ping P2 (team): is on the way
15:17 ping P2 (team): signals to retreat
15:19 ping P2 (team): is on the way
15:21 ping P10 (team): signals enemy has vision here
15:23 ping P2 (team): signals enemy has vision here
15:24 ping P2 (team): is on the way
15:26 ping P2 (team): is on the way
15:27 ping P9 (team): signals to be cautious
15:28 ping P9 (team): signals to be cautious
15:28 ping P2 (team): is on the way
15:29 P10 has hit a new milestone on Takedowns: 365!
15:29 kill P8 killed P3 (assist P7,P10)
15:33 ping P3 (team): signals that enemies are missing
15:45 ping P2 (team): is asking for assistance
15:52 ping P10 (team): is on the way
15:52 ping P7 (team): is on the way
15:53 ping P7 (team): is on the way
15:54 ping P7 (team): is on the way
15:57 ping P2 (team): is asking for assistance
16:02 kill P7 killed P2 (assist P9)
16:02 ping P1 (team): signals enemy has vision here
16:04 objective red P7 took Cloud dragon (assist P2,P4,P5)
16:08 share P2 (team): Briar used Flash
16:09 ping P10 (team): is on the way
16:10 kill P7 killed P4 (assist P9,P10; double kill)
16:14 kill P8 killed P5 (assist P7,P9,P10)
16:17 share P4 (team): Hecarim - Respawning in 18s
16:18 share P4 (team): Hecarim - Respawning in 17s
16:37 share P4 (team): Hecarim - Alive
16:45 building red P9 destroyed blue mid outer tower
16:47 ping P8 (team): is on the way
16:54 ping P8 (team): is asking for assistance
17:00 kill P8 killed P1 (assist P6)
17:09 ping P2 (team): is on the way
17:16 ping P2 (team): is on the way
17:32 ping P7 (team): is on the way
17:53 ping P4 (team): signals to retreat
17:53 building red P6 destroyed blue bot outer tower
17:55 ping P2 (team): signals to retreat
17:58 ping P4 (team): signals to retreat
17:58 objective red P7 took Herald (assist P9,P10)
18:01 ping P10 (team): is on the way
18:02 ping P2 (team): signals to be cautious
18:02 ping P7 (team): is on the way
18:02 ping P4 (team): signals to retreat
18:03 ping P2 (team): signals to be cautious
18:03 ping P4 (team): signals to retreat
18:04 ping P10 (team): signals enemy has vision here
18:07 ping P2 (team): is on the way
18:12 kill P1 killed P6 (assist P5)
18:13 ping P2 (team): is on the way
18:14 ping P2 (team): is asking for assistance
18:14 share P6 (team): Zyra used R - Stranglethorns
18:14 share P6 (team): Vayne used Flash
18:15 share P6 (team): Vayne used R - Final Hour
18:15 ping P2 (team): is on the way
18:16 ping P2 (team): is on the way
18:17 share P2 (team): Jinx - Alive
18:17 share P4 (team): R - 33s
18:29 ping P2 (team): signals that enemies are missing
18:30 announcement: Objective Bounties are available soon
18:34 ping P10 (team): is on the way
18:34 ping P4 (team): wants to push forward
18:35 ping P4 (team): signals to retreat
18:38 ping P2 (team): signals enemy has vision here
18:42 ping P8 (team): is on the way
18:45 ping P2 (team): signals that enemies are missing
18:46 kill P7 killed P3
18:52 share P2 (team): Yasuo - Respawning in 30s
18:53 share P2 (team): Yasuo - Respawning in 29s
18:55 building blue P1 destroyed red bot outer tower
19:02 P7 has hit a new milestone on Structures Destroyed: 400!
19:02 building red P7 destroyed blue top inner tower
19:06 ping P2 (team): is on the way
19:14 ping P2 (team): is on the way
19:22 ping P2 (team): is defending the Inner Turret (Plating 2/5)
19:26 building red P8 destroyed blue top base tower
19:30 kill P6 killed P1
19:35 kill P8 killed P4 (assist P7)
19:37 building red P9 destroyed blue mid inner tower
19:44 ping P1 (team): signals enemy has vision here
19:46 kill P3 killed P8 (assist P2,P5; shutdown of 4-kill streak)
19:49 ping P10 (team): signals enemy has vision here
19:50 share P2 (team): Yasuo - Alive
19:55 P9 disconnected (at game end)
19:55 P2 disconnected (at game end)
19:56 P10 disconnected (at game end)
19:56 P4 disconnected (at game end)
19:56 P3 disconnected (at game end)
19:56 chat P7 [All] #336: gg

Task for game 5656966810: judge each of its 3 chat lines (#9, #146, #336). Output one JSON line per chat line, with "game": 5656966810.


Now output the JSON Lines for all 70 chat lines above, game by game, and nothing else.
