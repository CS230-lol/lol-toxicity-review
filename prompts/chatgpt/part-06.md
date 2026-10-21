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

## Games in this message (5 games, 59 chat lines)

### Game 5659845377

Game: queue Solo. Roster:
P1 blue TOP Garen DIAMOND IV
P2 blue JUNGLE K'Sante DIAMOND III
P3 blue MIDDLE Yasuo DIAMOND IV
P4 blue BOTTOM Corki DIAMOND IV
P5 blue UTILITY Leona EMERALD IV
P6 red TOP Gnar DIAMOND IV
P7 red JUNGLE Zac DIAMOND III
P8 red MIDDLE Zed DIAMOND IV
P9 red BOTTOM Xerath DIAMOND IV
P10 red UTILITY Blitzcrank DIAMOND III

Events:
00:34 ping P9 (team): signals enemy has vision here
00:35 ping P4 (team): signals enemy has vision here
00:38 ping P7 (team): signals enemy has vision here
00:38 ping P3 (team): has targeted P7 - (Zac)
01:00 P6 reconnected
01:31 ping P4 (team): signals that enemies are missing
01:36 kill P5 killed P10 (assist P4; first blood)
01:38 share P10 (team): Leona used Ignite
01:38 share P10 (team): Leona used Flash
01:44 ping P4 (team): signals that enemies are missing
02:07 ping P10 (team): is on the way
02:27 ping P2 (team): signals to all in
02:28 ping P2 (team): signals to all in
02:29 ping P5 (team): is on the way
02:30 ping P2 (team): signals that enemies are missing
02:31 ping P2 (team): is on the way
02:36 ping P2 (team): is on the way
02:37 ping P2 (team): is on the way
02:37 ping P5 (team): is on the way
02:41 ping P10 (team): is on the way
02:42 ping P9 (team): is on the way
02:48 kill P4 killed P10
02:51 ping P8 (team): is on the way
02:52 kill P2 killed P7 (assist P4,P5)
02:53 ping P2 (team): signals to all in
02:54 ping P2 (team): is on the way
02:54 ping P3 (team): is on the way
02:55 ping P5 (team): signals enemy has vision here
03:00 share P1 (team): Zed Teleport
03:00 ping P5 (team): signals to retreat
03:02 ping P4 (team): signals to retreat
03:06 share P2 (team): Leona - Alive
03:31 ping P2 (team): is on the way
03:50 share P4 (team): Blitzcrank Ignite
03:54 ping P7 (team): signals that enemies are missing
03:55 ping P7 (team): signals that enemies are missing
03:57 ping P7 (team): is on the way
03:58 ping P7 (team): is on the way
03:59 ping P7 (team): is on the way
04:00 ping P10 (team): is on the way
04:01 ping P2 (team): is asking for vision
04:07 share P5 (team): Blitzcrank - Alive
04:07 ping P10 (team): is on the way
04:11 ping P5 (team): signals enemy has vision here
04:11 ping P5 (team): signals to retreat
04:11 kill P3 killed P7 (assist P2)
04:16 ping P10 (team): has targeted P3 - (Yasuo)
04:16 kill P6 killed P1
04:17 kill P2 killed P8 (assist P3)
04:27 P3 has hit a new milestone on Way of the Wind: 2,445!
04:27 kill P3 killed P10 (assist P2,P5)
04:29 kill P10 killed P2
04:30 kill minions/turret killed P3
05:06 ping P4 (team): signals that enemies are missing
05:11 ping P9 (team): wants to push forward
05:32 kill P6 killed P1
06:09 ping P4 (team): signals that enemies are missing
06:12 ping P2 (team): is on the way
06:13 share P5 (team): Wait For E - 3s
06:16 ping P10 (team): signals enemy has vision here
06:17 ping P2 (team): is asking for vision
06:17 ping P5 (team): is on the way
06:20 ping P2 (team): is on the way
06:26 ping P2 (team): has targeted P10 - (Blitzcrank)
06:29 ping P5 (team): signals to retreat
06:30 ping P6 (team): is on the way
06:31 ping P4 (team): signals to retreat
06:35 ping P10 (team): signals enemy has vision here
06:37 ping P5 (team): is on the way
06:37 share P2 (team): Gnar Teleport
06:44 kill P9 killed P2 (assist P7,P10)
06:45 ping P5 (team): is on the way
06:46 share P2 (team): Gnar Teleport
06:49 ping P5 (team): signals enemy has vision here
06:49 ping P2 (team): is asking for vision
07:10 system: P10 (Blitzcrank) has exchanged Ignite to Smite
07:13 ping P4 (team): is on the way
07:15 system: P10 (Blitzcrank) has exchanged Smite to Ignite
07:17 ping P3 (team): signals enemy has vision here
07:20 objective red P7 took Chemtech dragon (assist P10)
07:25 share P10 (team): Leona used Ignite
07:32 share P5 (team): Xerath used Flash
07:32 ping P9 (team): signals enemy has vision here
07:47 ping P3 (team): is on the way
07:54 ping P9 (team): signals that enemies are missing
08:13 ping P5 (team): signals enemy has vision here
08:18 ping P4 (team): signals that enemies are missing
08:19 ping P2 (team): is asking for assistance
08:20 ping P5 (team): signals that enemies are missing
08:22 kill P7 killed P1
08:23 share P5 (team): Blitzcrank - Alive
08:24 share P5 (team): Blitzcrank - Alive
08:26 ping P10 (team): is on the way
08:26 ping P5 (team): signals enemy has vision here
08:30 ping P4 (team): signals that enemies are missing
08:30 ping P5 (team): signals that enemies are missing
08:31 ping P5 (team): signals that enemies are missing
08:39 share P5 (team): Blitzcrank - Alive
08:42 ping P9 (team): signals enemy has vision here
08:45 ping P5 (team): signals enemy has vision here
08:48 ping P7 (team): signals that enemies are missing
08:50 ping P10 (team): signals enemy has vision here
08:50 objective blue P2 took Voidgrubs (assist P3)
08:54 objective blue P2 took Voidgrubs (assist P3,P6,P7)
08:56 ping P7 (team): has targeted P3 - (Yasuo)
08:57 kill P6 killed P3 (assist P7)
08:58 share P5 (team): R - Ready
09:03 ping P4 (team): signals that enemies are missing
09:05 kill P2 killed P6 (shutdown of 3-kill streak)
09:05 kill P7 killed P2 (assist P6)
09:07 ping P2 (team): signals to all in
09:08 ping P2 (team): has targeted P7 - (Zac)
09:09 ping P2 (team): has targeted P7 - (Zac)
09:10 ping P2 (team): has targeted P7 - (Zac)
09:15 objective red P7 took Voidgrubs (assist P1)
09:17 ping P10 (team): signals enemy has vision here
09:20 ping P10 (team): signals enemy has vision here
09:20 share P2 (team): Wait For Garen R - 115s
09:23 ping P7 (team): signals that enemies are missing
09:26 share P7 (team): Garen used R - Demacian Justice
09:29 share P1 (team): Zac used Flash
09:35 kill P4 killed P9 (assist P5)
09:38 kill P4 killed P10 (assist P5; double kill)
09:41 share P10 (team): Leona used Flash
09:41 share P10 (team): Leona Ignite
09:42 share P10 (team): Leona used R - Solar Flare
09:43 ping P4 (team): signals that enemies are missing
09:50 share P9 (team): Corki has a 269G bounty
09:51 share P9 (team): Leona has a 184G bounty
10:02 ping P9 (team): is on the way
10:02 kill P6 killed P1
10:07 kill P3 killed P8
10:10 share P8 (team): Yasuo used Flash
10:12 ping P9 (team): is on the way
10:15 kill P9 killed P3 (assist P7,P8)
10:17 share P3 (team): Xerath used R - Rite of the Arcane
10:18 share P3 (team): Xerath used R - Rite of the Arcane
10:34 ping P4 (team): signals that enemies are missing
10:46 ping P2 (team): signals to retreat
10:51 ping P4 (team): signals that enemies are missing
11:18 system: P10 (Blitzcrank) has exchanged Ignite to Exhaust
11:22 ping P10 (team): is on the way
11:26 ping P5 (team): signals enemy has vision here
11:28 ping P10 (team): is on the way
11:29 ping P3 (team): signals that enemies are missing
11:29 ping P3 (team): signals to all in
11:29 ping P6 (team): is on the way
11:33 ping P9 (team): is asking for assistance
11:37 kill P4 killed P9 (assist P5)
11:41 system: P10 (Blitzcrank) has exchanged Exhaust to Ignite
11:42 kill P8 killed P3 (assist P7,P10)
11:45 kill P2 killed P10 (assist P3)
11:47 kill P6 killed P2 (assist P7,P8,P10)
11:49 share P2 (team): Gnar - Alive
12:03 ping P4 (team): signals that enemies are missing
12:05 ping P5 (team): is on the way
12:05 ping P9 (team): is asking for assistance
12:13 ping P9 (team): is asking for assistance
12:14 ping P10 (team): is on the way
12:14 ping P9 (team): is on the way
12:15 ping P7 (team): is on the way
12:15 ping P9 (team): is on the way
12:16 ping P7 (team): is on the way
12:16 ping P9 (team): is on the way
12:17 ping P2 (team): is on the way
12:17 ping P2 (team): signals to retreat
12:17 ping P7 (team): is on the way
12:17 ping P2 (team): signals to retreat
12:19 share P2 (team): Zed - Alive
12:19 ping P7 (team): has targeted P4 - (Corki)
12:19 share P2 (team): Zed - Alive
12:19 ping P3 (team): signals that enemies are missing
12:20 ping P2 (team): is on the way
12:27 kill P9 killed P5 (assist P7,P10)
12:29 share P5 (team): Leona - Respawning in 18s
12:29 kill P9 killed P4 (assist P7; double kill; shutdown of 4-kill streak)
12:30 share P5 (team): Leona - Respawning in 17s
12:32 share P9 (team): Zac - Alive
12:33 share P9 (team): Zac - Alive
12:35 ping P7 (team): is on the way
12:40 share P4 (team): Xerath used Unleashed Teleport
13:01 objective red P7 took Cloud dragon (assist P10)
13:06 ping P10 (team): signals to retreat
13:17 ping P10 (team): is on the way
13:19 ping P10 (team): is on the way
13:20 ping P10 (team): is on the way
13:21 ping P1 (team): signals to retreat
13:21 ping P10 (team): is on the way
13:22 ping P10 (team): is on the way
13:25 ping P7 (team): is on the way
13:29 ping P5 (team): is on the way
13:30 ping P10 (team): signals enemy has vision here
13:33 ping P5 (team): signals enemy has vision here
13:40 kill P6 killed P2 (assist P7,P8,P10)
13:42 ping P2 (team): signals that enemies are missing
13:51 ping P4 (team): signals that enemies are missing
13:51 ping P5 (team): signals enemy has vision here
13:53 ping P4 (team): is on the way
13:58 ping P5 (team): is on the way
13:59 ping P4 (team): is on the way
14:00 ping P3 (team): is on the way
14:00 ping P4 (team): is on the way
14:04 kill P4 killed P8 (assist P3,P5)
14:09 share P10 (team): Leona used R - Solar Flare
14:10 ping P4 (team): signals that enemies are missing
14:20 ping P4 (team): signals that enemies are missing
14:34 ping P9 (team): is asking for assistance
14:34 building blue P3 destroyed red mid outer tower
14:37 ping P10 (team): is on the way
14:43 ping P9 (team): signals that enemies are missing
14:45 share P6 (team): Garen used Flash
14:53 ping P4 (team): signals that enemies are missing
14:55 kill P9 killed P4 (assist P10)
14:57 ping P4 (team): signals that enemies are missing
14:58 share P10 (team): Corki used Barrier
15:00 share P9 (team): Corki used Flash
15:00 share P9 (team): Corki used Barrier
15:01 share P9 (team): Corki used Barrier
15:01 share P9 (team): Corki used Flash
15:03 ping P5 (team): signals enemy has vision here
15:09 ping P2 (team): is asking for vision
15:10 system: P10 (Blitzcrank) has exchanged Ignite to Teleport
15:16 ping P10 (team): is on the way
15:16 ping P2 (team): is on the way
15:19 ping P10 (team): is on the way
15:20 ping P4 (team): signals that enemies are missing
15:21 ping P4 (team): signals that enemies are missing
15:21 ping P10 (team): is on the way
15:21 ping P4 (team): signals that enemies are missing
15:23 system: P10 (Blitzcrank) has exchanged Teleport to Ignite
15:30 ping P4 (team): is on the way
15:35 ping P2 (team): signals that enemies are missing
15:36 share P10 (team): Garen - Alive
15:40 share P2 (team): Leona - Alive
15:41 building red P6 destroyed blue top outer tower
15:44 ping P2 (team): is asking for assistance
15:45 ping P2 (team): is asking for assistance
15:46 ping P2 (team): signals that enemies are missing
15:51 ping P9 (team): is asking for assistance
15:51 ping P5 (team): is on the way
15:56 objective red P7 took Herald (assist P6,P10)
15:58 ping P5 (team): is on the way
15:59 ping P5 (team): is on the way
16:00 share P2 (team): Leona - Alive
16:04 ping P4 (team): signals to all in
16:10 ping P5 (team): is on the way
16:11 ping P5 (team): is on the way
16:14 ping P10 (team): is on the way
16:16 ping P10 (team): wants to push forward
16:16 kill P3 killed P8
16:18 ping P1 (team): signals that enemies are missing
16:18 kill P4 killed P9 (assist P5; shutdown of 3-kill streak)
16:19 ping P9 (team): signals that enemies are missing
16:21 share P10 (team): Leona used R - Solar Flare
16:21 building blue P4 destroyed red bot outer tower
16:22 ping P5 (team): is on the way
16:24 share P8 (team): Yasuo used Flash
16:25 share P8 (team): Yasuo used Ignite
16:26 ping P5 (team): signals enemy has vision here
16:26 ping P2 (team): is on the way
16:30 ping P1 (team): is on the way
16:30 ping P5 (team): signals enemy has vision here
16:31 ping P5 (team): signals enemy has vision here
16:31 ping P5 (team): signals to retreat
16:33 ping P1 (team): is on the way
16:34 ping P1 (team): is on the way
16:39 ping P4 (team): is on the way
16:45 kill P1 killed P6 (assist P2,P3,P5; shutdown of 3-kill streak)
16:48 kill P2 killed P10 (assist P1,P3,P4,P5)
16:49 kill P2 killed P7 (assist P1,P3,P4,P5; double kill)
17:04 kill P9 killed P3 (assist P8)
17:08 ping P10 (team): has targeted P5 - (Leona)
17:10 ping P10 (team): has targeted P5 - (Leona)
17:10 ping P10 (team): has targeted P1 - (Garen)
17:17 ping P10 (team): is on the way
17:18 ping P9 (team): is on the way
17:19 ping P1 (team): signals to retreat
17:19 ping P9 (team): is on the way
17:23 share P6 (team): Mountain Drake - Spawning in 0:38
17:24 share P6 (team): Mountain Drake - Spawning in 0:38
17:25 share P5 (team): Mountain Drake - Spawning in 0:36
17:26 share P5 (team): Mountain Drake - Spawning in 0:36
17:31 ping P2 (team): is on the way
17:33 ping P5 (team): signals enemy has vision here
17:40 share P10 (team): Mountain Drake - Spawning in 0:22
17:40 share P10 (team): Mountain Drake - Spawning in 0:21
17:44 ping P2 (team): is on the way
17:45 ping P1 (team): is on the way
17:47 ping P1 (team): is on the way
17:49 ping P2 (team): is on the way
17:51 ping P10 (team): is on the way
17:51 ping P9 (team): is on the way
17:52 ping P10 (team): is on the way
17:54 ping P1 (team): is asking for assistance
17:55 ping P1 (team): is asking for assistance
17:58 ping P10 (team): signals enemy has vision here
17:58 ping P9 (team): signals to retreat
18:02 ping P9 (team): is on the way
18:03 ping P5 (team): signals enemy has vision here
18:04 ping P4 (team): signals enemy has vision here
18:07 ping P10 (team): signals enemy has vision here
18:07 ping P3 (team): signals enemy has vision here
18:07 ping P5 (team): signals enemy has vision here
18:08 ping P1 (team): is asking for assistance
18:09 ping P1 (team): has targeted the Mountain Drake (72%)
18:12 ping P9 (team): signals to be cautious
18:13 ping P9 (team): signals to be cautious
18:14 P3 has hit a new milestone on Epic Monsters Killed: 2,840!
18:14 objective blue P2 took Mountain dragon (assist P1,P3,P4)
18:15 ping P5 (team): signals enemy has vision here
18:15 ping P2 (team): is on the way
18:16 ping P2 (team): is on the way
18:16 ping P2 (team): signals to all in
18:19 kill P4 killed P7 (assist P1,P2,P5)
18:23 kill P4 killed P9 (assist P2,P3,P5; double kill)
18:25 share P5 (team): Baron Nashor - Spawning in 1:35
18:29 system: P10 (Blitzcrank) has exchanged Ignite to Ghost
18:34 ping P1 (team): is on the way
18:37 kill P10 killed P5 (assist P6)
18:39 ping P5 (team): has targeted P6 - (Mega Gnar)
18:40 system: P10 (Blitzcrank) has exchanged Ghost to Ignite
18:44 ping P9 (team): has targeted P1 - (Garen)
18:44 ping P10 (team): has targeted P1 - (Garen)
18:45 kill P8 killed P1 (assist P6,P10)
18:47 building blue P4 destroyed red mid inner tower
18:59 ping P4 (team): signals to retreat
19:01 ping P9 (team): is on the way
19:02 ping P9 (team): is on the way
19:03 ping P9 (team): is on the way
19:05 share P3 (team): R - 7s
19:11 kill P8 killed P3 (assist P6,P9,P10)
19:12 ping P10 (team): has targeted P2 - (K'Sante)
19:17 kill P6 killed P2 (assist P7,P8,P9,P10)
19:20 share P2 (team): Xerath - Alive
19:22 ping P5 (team): signals enemy has vision here
19:22 ping P6 (team): has targeted the Outer Turret (Plating 3/5)
19:33 share P2 (team): Xerath - Alive
19:38 ping P10 (team): has targeted P4 - (Corki)
19:38 kill P9 killed P4 (assist P6,P10; shutdown of 3-kill streak)
19:41 building red P9 destroyed blue mid outer tower
19:42 share P2 (team): Gnar used Flash
19:44 kill P1 killed P6 (assist P4,P5)
19:51 ping P9 (team): signals P10 - (Blitzcrank) to fall back
19:53 ping P5 (team): is on the way
19:56 ping P10 (team): signals to retreat
19:56 ping P3 (team): is on the way
19:57 ping P10 (team): signals to retreat
20:02 share P10 (team): Leona R
20:07 ping P5 (team): signals enemy has vision here
20:07 ping P3 (team): is on the way
20:11 kill P1 killed P10
20:14 share P4 (team): Xerath used Flash
20:16 ping P4 (team): signals to all in
20:16 share P3 (team): Xerath used Flash
20:17 share P9 (team): Garen used Flash
20:19 ping P4 (team): signals to all in
20:20 ping P5 (team): is on the way
20:20 ping P1 (team): is on the way
20:22 ping P2 (team): signals that enemies are missing
20:25 building red P8 destroyed blue bot outer tower
20:34 ping P2 (team): signals to retreat
20:35 ping P1 (team): is asking for assistance
20:43 building blue P1 destroyed red top outer tower
20:48 ping P5 (team): signals enemy has vision here
20:48 ping P2 (team): is on the way
20:53 ping P5 (team): is on the way
20:55 ping P3 (team): is on the way
20:56 ping P5 (team): is on the way
20:56 ping P3 (team): wants to push forward
20:58 ping P3 (team): is on the way
21:12 ping P5 (team): signals enemy has vision here
21:14 ping P5 (team): signals enemy has vision here
21:14 ping P6 (team): is on the way
21:18 ping P2 (team): is on the way
21:19 ping P6 (team): wants to push forward
21:20 ping P2 (team): signals to all in
21:23 ping P9 (team): signals to be cautious
21:24 kill P4 killed P8 (assist P2,P5)
21:25 ping P3 (team): signals to all in
21:28 kill P4 killed P10 (assist P1,P2,P3,P5; double kill)
21:28 kill P1 killed P9 (assist P2,P3,P4,P5)
21:31 kill P3 killed P6 (assist P1,P2,P5)
21:32 system: [Party] P6 (Gnar): Zed - Respawning in 31s
21:32 ping P2 (team): is on the way
21:32 ping P5 (team): is on the way
21:32 system: [Party] P6 (Gnar): Zed - Respawning in 31s
21:33 system: [Party] P6 (Gnar): Zed - Respawning in 31s
21:33 ping P4 (team): signals to all in
21:34 ping P2 (team): is on the way
21:36 ping P3 (team): is on the way
21:38 ping P4 (team): is on the way
21:51 system: P10 (Blitzcrank) has exchanged Ignite to Heal
21:56 objective blue P2 took Baron (assist P3,P4,P5)
22:01 share P9 (team): Corki has a 470G bounty
22:18 ping P10 (team): is on the way
22:29 share P9 (team): Wait For Xerath Unleashed Teleport - 1s
22:40 ping P9 (team): is on the way
22:42 ping P4 (team): signals to all in
22:43 ping P2 (team): is on the way
22:52 ping P4 (team): signals to all in
22:53 ping P3 (team): is on the way
22:55 ping P3 (team): has targeted P8 - (Zed)
22:58 system: P10 (Blitzcrank) has exchanged Heal to Ignite
23:02 kill P1 killed P10 (assist P4,P5)
23:05 share P10 (team): Garen used Exhaust
23:06 share P10 (team): Garen used R - Demacian Justice
23:13 kill P9 killed P5 (assist P6,P7,P8)
23:15 kill P3 killed P7 (assist P1,P2,P4,P5)
23:18 ping P5 (team): signals to retreat
23:21 ping P9 (team): is on the way
23:22 share P5 (team): Mountain Drake - Alive
23:23 kill P4 killed P9 (assist P2,P5)
23:24 ping P9 (team): signals that enemies are missing
23:24 ping P4 (team): signals that enemies are missing
23:26 ping P2 (team): is on the way
23:37 building blue P3 destroyed red bot inner tower
23:49 ping P4 (team): signals that enemies are missing
23:49 ping P2 (team): signals to all in
23:52 ping P5 (team): signals enemy has vision here
23:55 ping P2 (team): signals to retreat
24:00 ping P9 (team): has targeted P4 - (Corki)
24:01 kill P6 killed P4 (shutdown of 3-kill streak)
24:05 kill P6 killed P2 (assist P8,P10; double kill)
24:07 ping P10 (team): is on the way
24:07 share P9 (team): Mega Gnar - Alive
24:07 ping P10 (team): is on the way
24:07 share P9 (team): Mega Gnar - Alive
24:07 ping P6 (team): is on the way
24:07 ping P10 (team): is on the way
24:08 ping P10 (team): is on the way
24:08 ping P9 (team): is on the way
24:08 ping P10 (team): is on the way
24:14 ping P5 (team): is on the way
24:22 ping P2 (team): wants to push forward
24:23 ping P2 (team): wants to push forward
24:26 kill P6 killed P5 (assist P7,P8,P10)
24:27 building blue P1 destroyed red top inner tower
24:32 objective red P7 took Mountain dragon (assist P5,P6,P8,P10)
24:34 ping P10 (team): is on the way
24:35 building blue P3 destroyed red mid base tower
24:36 P3 has hit a new milestone on Structures Destroyed: 7,480!
24:38 system: P10 (Blitzcrank) has exchanged Ignite to Exhaust
24:38 ping P2 (team): signals that enemies are missing
24:38 kill P1 killed P9
24:38 kill P9 killed P1 (shutdown of 5-kill streak)
24:39 ping P2 (team): signals that enemies are missing
24:42 share P1 (team): Xerath used Flash
24:45 building blue P3 destroyed red mid inhibitor
24:51 kill P8 killed P3 (assist P7,P10)
24:52 P7 has hit a new milestone on Takedowns: 28,675!
25:17 ping P10 (team): signals enemy has vision here
25:18 ping P10 (team): signals enemy has vision here
25:19 ping P10 (team): signals enemy has vision here
25:22 ping P2 (team): is on the way
25:24 ping P4 (team): is on the way
25:24 ping P2 (team): is on the way
25:25 ping P2 (team): is on the way
25:26 ping P2 (team): signals to all in
25:27 ping P2 (team): is asking for assistance
25:28 ping P2 (team): is asking for assistance
25:31 ping P10 (team): signals enemy has vision here
25:38 ping P2 (team): is on the way
25:41 ping P9 (team): signals to be cautious
25:46 kill P5 killed P7 (assist P1,P2,P4)
25:48 ping P4 (team): signals to all in
25:50 ping P5 (team): signals enemy has vision here
25:58 ping P2 (team): signals to retreat
25:59 ping P4 (team): signals that enemies are missing
26:00 ping P4 (team): signals that enemies are missing
26:07 ping P5 (team): signals enemy has vision here
26:20 ping P4 (team): signals to retreat
26:31 kill P9 killed P2 (assist P6,P8,P10)
26:35 ping P10 (team): is on the way
26:35 share P8 (team): Wait For W - 3s
26:37 ping P6 (team): signals to retreat
26:38 ping P6 (team): is on the way
26:39 ping P4 (team): is on the way
26:43 kill P8 killed P3 (assist P9,P10)
26:45 system: P10 (Blitzcrank) has exchanged Exhaust to Ignite
26:47 share P3 (team): Blitzcrank used Hexflash
26:47 share P3 (team): Blitzcrank used Ignite
26:47 kill P3 killed P8
26:49 ping P4 (team): has targeted the Inhibitor Turret (Plating 5/5)
26:49 ping P10 (team): is on the way
26:49 ping P4 (team): is on the way
26:56 ping P4 (team): is on the way
27:05 ping P9 (team): signals that enemies are missing
27:05 ping P2 (team): signals that enemies are missing
27:05 kill P4 killed P9 (assist P5)
27:07 system: P10 (Blitzcrank) has exchanged Ignite to Teleport
27:07 share P7 (team): Garen used Flash
27:10 share P9 (team): Corki used R - Missile Barrage
27:11 share P9 (team): Corki used R - Missile Barrage
27:12 share P9 (team): Leona used R - Solar Flare
27:14 ping P5 (team): is on the way
27:15 ping P5 (team): is on the way
27:16 ping P10 (team): is defending the Inhibitor Turret (Plating 5/5)
27:44 ping P5 (team): signals enemy has vision here
27:54 ping P4 (team): is on the way
27:59 ping P4 (team): signals that enemies are missing
28:00 ping P5 (team): is on the way
28:04 share P10 (team): Mountain Drake - Spawning in 1:28
28:07 ping P2 (team): is on the way
28:08 ping P2 (team): is on the way
28:09 ping P7 (team): signals that enemies are missing
28:09 ping P10 (team): signals enemy has vision here
28:09 ping P7 (team): signals to retreat
28:11 ping P9 (team): is on the way
28:11 ping P2 (team): is on the way
28:11 kill P1 killed P8
28:14 ping P9 (team): signals P7 - (Zac) to fall back
28:15 ping P2 (team): is on the way
28:15 ping P9 (team): signals to be cautious
28:15 ping P10 (team): signals to retreat
28:22 P3 has hit a new milestone on Headwinds: 5,219!
28:23 kill P3 killed P6 (assist P1,P2,P4,P5; shutdown of 3-kill streak)
28:28 chat P9 [All] #516: gg
28:28 kill P4 killed P9 (assist P1,P2,P5)
28:29 ping P4 (team): signals to all in
28:30 chat P9 [All] #519: report mid
28:31 chat P9 [All] #520: !
28:31 ping P2 (team): signals to all in
28:34 ping P3 (team): wants to push forward
28:40 chat P5 [All] #523: you didnt pay the masonry t owin this?
28:43 P10 has hit a new milestone on Short Circuit: 123!
28:48 ping P5 (team): has targeted the Nexus Turret (28%)
28:49 building blue P2 destroyed red mid nexus tower
28:53 ping P5 (team): has targeted the Nexus Turret (65%)
28:54 kill P4 killed P7 (assist P1,P2,P3,P5)
28:54 ping P5 (team): has targeted the Nexus Turret (46%)
28:56 kill P7 killed P1 (assist P10)
28:57 building blue P4 destroyed red mid nexus tower
29:02 P4 disconnected (at game end)
29:03 P9 disconnected (at game end)
29:03 P5 disconnected (at game end)
29:03 P8 disconnected (at game end)
29:05 chat P3 [All] #536: GG

Task for game 5659845377: judge each of its 5 chat lines (#516, #519, #520, #523, #536). Output one JSON line per chat line, with "game": 5659845377.


### Game 5660359514

Game: queue Normal. Roster:
P1 blue TOP Yone unranked
P2 blue JUNGLE Elise GRANDMASTER
P3 blue MIDDLE Yasuo DIAMOND II
P4 blue BOTTOM Jinx DIAMOND IV
P5 blue UTILITY Alistar DIAMOND I
P6 red TOP Pantheon DIAMOND I
P7 red JUNGLE Briar EMERALD II
P8 red MIDDLE Diana DIAMOND I
P9 red BOTTOM Ahri unranked
P10 red UTILITY Karma DIAMOND III

Events:
00:12 share P8 (team): Yasuo Exhaust
00:18 chat P8 [All] #1: yas yone getting nerfed next pathc
00:20 chat P8 [All] #2: patch
00:24 chat P8 [All] #3: nature is healing
00:28 chat P8 [All] #4: we are so back
00:31 ping P3 (team): signals that enemies are missing
00:43 ping P4 (team): signals enemy has vision here
00:49 ping P7 (team): has targeted P3 - (Yasuo)
01:03 ping P9 (team): signals enemy has vision here
02:16 ping P1 (team): signals that enemies are missing
02:27 ping P1 (team): signals enemy has vision here
03:02 ping P2 (team): is on the way
03:14 ping P2 (team): has targeted P7 - (Briar)
03:15 ping P5 (team): is on the way
03:15 ping P2 (team): is on the way
03:16 ping P7 (team): has targeted P2 - (Elise)
03:16 ping P2 (team): is on the way
03:25 ping P3 (team): is on the way
03:27 kill P8 killed P2 (assist P7,P9,P10; first blood)
03:32 share P2 (team): Briar used Flash
03:32 share P2 (team): Ahri used Ignite
03:33 P5 has hit a new milestone on Takedowns: 9,025!
03:33 kill P3 killed P7 (assist P2,P4,P5)
03:35 kill P8 killed P4 (assist P9,P10; double kill)
03:36 ping P7 (team): has targeted P3 - (Yasuo)
03:37 ping P7 (team): has targeted P3 - (Yasuo)
03:40 kill P9 killed P5 (assist P7,P8,P10)
03:47 kill P9 killed P3 (assist P8,P10; double kill)
03:50 share P1 (team): Pantheon used Flash
03:51 kill P6 killed P1
03:53 ping P1 (team): signals that enemies are missing
03:54 share P1 (team): Pantheon Ignite
03:54 share P1 (team): Pantheon used Flash
04:09 share P1 (team): Pantheon Flash
04:09 share P1 (team): Pantheon Ignite
04:10 share P8 (team): Yasuo Flash
04:10 share P8 (team): Yasuo Exhaust
04:17 kill P2 killed P6
04:20 ping P2 (team): signals that enemies are missing
04:23 ping P2 (team): is on the way
04:39 kill P2 killed P7 (assist P1)
04:52 ping P9 (team): signals enemy has vision here
04:52 ping P5 (team): signals enemy has vision here
04:52 ping P9 (team): signals enemy has vision here
05:23 ping P1 (team): signals that enemies are missing
05:24 ping P1 (team): signals that enemies are missing
05:25 ping P1 (team): signals enemy has vision here
05:41 ping P9 (team): is asking for assistance
05:46 kill P10 killed P5 (assist P9)
05:54 ping P2 (team): is on the way
06:02 ping P6 (team): is on the way
06:06 ping P6 (team): is on the way
06:06 kill P8 killed P2
06:07 ping P2 (team): signals that enemies are missing
06:13 kill P7 killed P3 (assist P6,P8)
06:23 share P7 (team): Smite - 24s - 600 True Damage
06:38 share P8 (team): Pantheon - Alive
06:53 share P1 (team): R - Ready
06:55 ping P2 (team): is on the way
07:11 kill P2 killed P6 (assist P1)
07:15 ping P9 (team): signals enemy has vision here
07:15 ping P10 (team): signals enemy has vision here
07:18 share P7 (team): Smite - 45s - 1000 True Damage
07:20 ping P3 (team): signals that enemies are missing
07:36 kill P9 killed P4 (assist P10)
07:39 objective red P7 took Hextech dragon
07:46 share P1 (team): Wait For R - 80s
07:47 share P1 (team): Barrier - Ready
08:00 ping P2 (team): is on the way
08:04 ping P2 (team): is on the way
08:05 ping P2 (team): is on the way
08:21 kill P8 killed P3 (assist P10)
08:36 share P10 (team): Alistar used Hexflash
08:42 objective red P7 took Voidgrubs
08:43 share P8 (team): Alistar R
08:47 ping P2 (team): is on the way
08:48 ping P7 (team): signals that enemies are missing
08:50 ping P6 (team): is on the way
08:52 ping P2 (team): is on the way
08:55 ping P2 (team): is on the way
08:56 ping P3 (team): is on the way
09:00 ping P2 (team): is on the way
09:00 ping P9 (team): signals that enemies are missing
09:03 kill P3 killed P7 (assist P1,P5)
09:03 objective blue P1 took Voidgrubs (assist P5,P7)
09:05 ping P2 (team): is on the way
09:07 ping P9 (team): is on the way
09:08 ping P9 (team): is on the way
09:08 objective blue P2 took Voidgrubs (assist P1,P5,P7)
09:10 ping P10 (team): signals enemy has vision here
09:11 kill P3 killed P6 (assist P1,P4,P5; double kill)
09:14 ping P2 (team): is on the way
09:17 ping P2 (team): is on the way
09:18 ping P2 (team): is on the way
09:19 ping P2 (team): is on the way
09:25 ping P9 (team): is on the way
09:28 ping P9 (team): is on the way
09:35 ping P8 (team): is on the way
09:37 kill P9 killed P2 (assist P8)
09:38 kill P10 killed P4
09:39 ping P6 (team): signals to all in
09:40 ping P6 (team): signals to all in
09:43 ping P6 (team): signals to all in
09:44 ping P6 (team): signals to all in
09:48 ping P6 (team): is on the way
09:54 ping P9 (team): is on the way
09:56 kill P6 killed P1 (assist P7)
10:00 kill P9 killed P3 (assist P8,P10)
10:02 share P2 (team): Diana has a 505G bounty
10:04 ping P8 (team): is on the way
10:05 share P2 (team): Ahri has a 429G bounty
11:13 ping P8 (team): is on the way
11:14 ping P2 (team): is on the way
11:15 kill P7 killed P3 (assist P9,P10)
11:39 ping P2 (team): is on the way
11:40 ping P1 (team): signals that enemies are missing
11:41 ping P1 (team): signals that enemies are missing
11:41 kill P8 killed P4
11:45 kill P5 killed P8 (assist P2,P4; shutdown of 5-kill streak)
11:47 ping P2 (team): signals that enemies are missing
11:50 share P8 (team): Jinx used Flash
11:52 ping P1 (team): signals that enemies are missing
11:54 ping P2 (team): signals enemy has vision here
12:04 ping P6 (team): is on the way
12:10 ping P6 (team): signals that enemies are missing
12:21 ping P1 (team): signals that enemies are missing
12:22 ping P6 (team): signals enemy has vision here
12:22 ping P2 (team): is on the way
12:26 ping P2 (team): is on the way
12:28 chat P8 [All] #129: faker what was that
12:28 share P6 (team): Chemtech Drake - Spawning in 0:11
12:29 share P6 (team): R - 10s
12:32 ping P8 (team): is on the way
12:41 kill P2 killed P6 (assist P1)
12:42 ping P8 (team): signals that enemies are missing
12:42 share P7 (team): R - 75s
12:42 ping P8 (team): is on the way
12:43 ping P8 (team): is asking for assistance
12:43 share P7 (team): Smite - 25s - 1000 True Damage
12:54 kill P9 killed P5 (assist P10)
13:00 kill P4 killed P10 (assist P5)
13:05 ping P3 (team): signals that enemies are missing
13:06 share P8 (team): Elise - Alive
13:09 building blue P1 destroyed red top outer tower
13:19 ping P1 (team): is on the way
13:19 ping P2 (team): signals that enemies are missing
13:19 building red P9 destroyed blue bot outer tower
13:21 ping P2 (team): is on the way
13:27 objective red P7 took Chemtech dragon
13:50 share P8 (team): Yasuo used Exhaust
13:55 ping P2 (team): is on the way
13:55 ping P2 (team): signals enemy has vision here
13:57 ping P1 (team): signals enemy has vision here
13:58 ping P10 (team): signals enemy has vision here
14:01 kill P9 killed P4
14:03 ping P2 (team): signals enemy has vision here
14:20 share P1 (team): Wait For R - 15s
14:25 ping P9 (team): is on the way
14:26 ping P9 (team): is on the way
14:29 share P9 (team): Briar R - Ready
14:33 kill P1 killed P6 (assist P5)
14:44 kill P9 killed P1 (assist P6,P10)
14:50 ping P2 (team): is on the way
14:50 kill P7 killed P5 (assist P9,P10)
14:53 ping P2 (team): is on the way
14:58 ping P6 (team): is on the way
14:59 ping P2 (team): is on the way
15:17 ping P4 (team): is on the way
15:19 kill P2 killed P8 (assist P3)
15:20 ping P6 (team): is on the way
15:23 ping P2 (team): is asking for vision
15:23 ping P1 (team): signals to be cautious
15:24 ping P2 (team): is asking for assistance
15:24 ping P1 (team): is on the way
15:24 kill P6 killed P2 (assist P8)
15:30 chat P8 [All] #175: flash abuser
15:36 ping P10 (team): signals enemy has vision here
15:36 ping P5 (team): is on the way
15:45 ping P4 (team): signals to be cautious
15:45 kill P3 killed P10 (assist P5)
15:51 ping P8 (team): is on the way
15:52 objective red P7 took Herald
15:53 ping P8 (team): is on the way
15:56 share P10 (team): Yasuo used R - Last Breath
15:57 ping P4 (team): signals enemy has vision here
15:57 ping P1 (team): is on the way
15:58 ping P9 (team): is on the way
15:59 ping P2 (team): is on the way
16:06 kill P9 killed P1 (assist P7)
16:18 ping P6 (team): is on the way
16:21 ping P2 (team): signals that enemies are missing
16:23 ping P2 (team): is asking for assistance
16:25 ping P2 (team): is asking for assistance
16:25 ping P2 (team): has targeted P6 - (Pantheon)
16:26 ping P2 (team): has targeted P6 - (Pantheon)
16:31 kill P2 killed P6 (assist P3,P5)
16:39 ping P2 (team): is on the way
16:43 share P6 (team): Yasuo used Flash
16:46 building red P8 destroyed blue top outer tower
16:49 kill P2 killed P9 (assist P5; shutdown of 9-kill streak)
16:57 ping P2 (team): is on the way
17:03 kill P7 killed P4
17:04 ping P2 (team): is on the way
17:09 kill P8 killed P1
17:15 ping P10 (team): signals to retreat
17:17 ping P10 (team): is on the way
17:19 ping P2 (team): is on the way
17:24 kill P2 killed P8 (assist P5)
17:30 building red P10 destroyed blue mid outer tower
17:31 chat P8 [All] #209: flash abuser
17:34 share P8 (team): Alistar used Hexflash
17:36 share P8 (team): Yone used Barrier
17:39 share P4 (team): Wait For R - 9s
17:40 ping P6 (team): is on the way
17:42 ping P6 (team): is on the way
17:42 building red P7 destroyed blue bot inner tower
17:44 ping P5 (team): is on the way
17:46 kill P7 killed P3 (assist P10)
17:56 ping P1 (team): is on the way
17:59 kill P7 killed P5 (assist P6,P9,P10)
18:02 kill P2 killed P7 (assist P5; shutdown of 5-kill streak)
18:04 ping P8 (team): is on the way
18:11 chat P8 [All] #222: imagine if you had flash there
18:13 ping P10 (team): signals enemy has vision here
18:15 ping P9 (team): signals enemy has vision here
18:15 ping P4 (team): signals enemy has vision here
18:15 ping P9 (team): signals enemy has vision here
18:17 ping P6 (team): signals to be cautious
18:20 ping P2 (team): is asking for assistance
18:22 share P1 (team): Wait For R - 17s
18:23 ping P9 (team): signals enemy has vision here
18:23 ping P6 (team): signals that enemies are missing
18:25 ping P6 (team): signals that enemies are missing
18:28 ping P9 (team): is on the way
18:30 ping P9 (team): is on the way
18:38 kill P9 killed P2 (assist P8,P10; shutdown of 4-kill streak)
18:39 kill P9 killed P4 (assist P8,P10; double kill)
18:42 kill P6 killed P1 (assist P8,P10)
18:48 ping P6 (team): is on the way
18:55 kill P9 killed P3 (assist P6,P8,P10)
18:59 kill P8 killed P5 (assist P6,P9,P10)
19:05 chat P7 [All] #241: GG
19:07 chat P1 [All] #242: gg
19:11 P2 disconnected (at game end)
19:11 chat P10 [All] #244: :p
19:13 announcement: Objective Bounties are available soon

Task for game 5660359514: judge each of its 11 chat lines (#1, #2, #3, #4, #129, #175, #209, #222, #241, #242, #244). Output one JSON line per chat line, with "game": 5660359514.


### Game 5660290442

Game: queue Solo. Roster:
P1 blue TOP Mordekaiser PLATINUM III
P2 blue JUNGLE Talon DIAMOND III
P3 blue MIDDLE Malzahar DIAMOND IV
P4 blue BOTTOM Cassiopeia DIAMOND I
P5 blue UTILITY Seraphine EMERALD II
P6 red TOP Sett DIAMOND IV
P7 red JUNGLE Master Yi EMERALD II
P8 red MIDDLE Ahri DIAMOND IV
P9 red BOTTOM Jhin DIAMOND III
P10 red UTILITY Senna DIAMOND II

Events:
00:33 ping P7 (team): is asking for vision
00:35 ping P5 (team): signals enemy has vision here
00:35 ping P9 (team): signals enemy has vision here
01:34 ping P10 (team): signals enemy has vision here
02:02 ping P2 (team): is on the way
02:13 ping P4 (team): is on the way
02:21 kill P4 killed P10 (assist P5; first blood)
02:23 kill P2 killed P9 (assist P4,P5)
02:27 share P5 (team): Jhin Barrier
02:28 share P5 (team): Senna Heal
02:30 ping P2 (team): is asking for vision
02:31 ping P2 (team): is asking for assistance
02:44 ping P3 (team): is on the way
02:45 ping P3 (team): is on the way
02:46 share P5 (team): Master Yi - Alive
02:46 ping P9 (team): signals that enemies are missing
02:47 share P5 (team): Master Yi - Alive
02:54 ping P2 (team): is on the way
03:00 share P1 (team): Sett used Flash
03:00 ping P9 (team): signals P10 - (Senna) to fall back
03:00 share P1 (team): Sett used Ignite
03:06 share P1 (team): Talon - Alive
03:07 ping P7 (team): is asking for assistance
03:12 kill P2 killed P6 (assist P1)
03:13 share P5 (team): Sett - Respawning in 10s
03:14 share P6 (team): Mordekaiser used Flash
03:14 share P5 (team): Sett - Respawning in 10s
03:14 share P6 (team): Mordekaiser used Ghost
03:18 ping P9 (team): signals enemy has vision here
03:30 ping P7 (team): wants to push forward
03:32 ping P7 (team): wants to push forward
03:49 share P8 (team): Malzahar used Flash
04:03 ping P1 (team): signals to be cautious
04:03 ping P7 (team): signals to retreat
04:06 ping P9 (team): signals P10 - (Senna) to fall back
04:09 ping P9 (team): signals P10 - (Senna) to fall back
04:10 share P8 (team): Malzahar Teleport
04:15 ping P9 (team): signals P10 - (Senna) to fall back
04:17 ping P7 (team): signals to retreat
04:28 ping P9 (team): signals to be cautious
04:28 ping P7 (team): signals to retreat
04:30 ping P9 (team): signals to be cautious
04:31 ping P9 (team): signals P10 - (Senna) to fall back
04:32 ping P9 (team): signals P10 - (Senna) to fall back
04:33 ping P9 (team): signals P10 - (Senna) to fall back
04:34 ping P10 (team): signals to retreat
04:37 ping P4 (team): has targeted P9 - (Jhin)
04:41 ping P7 (team): signals that enemies are missing
04:42 ping P7 (team): signals that enemies are missing
04:42 kill P4 killed P9 (assist P2,P5)
04:44 share P5 (team): Senna used Heal
04:49 ping P2 (team): signals that enemies are missing
04:51 ping P3 (team): is on the way
04:52 ping P3 (team): is on the way
05:25 chat P4 [All] #54: jhin are you rewatching breaking bad too
05:31 chat P3 [All] #55: XD
05:42 chat P4 [All] #56: im on ep 6
05:46 ping P2 (team): signals that enemies are missing
05:49 chat P7 [All] #58: jhin is todd
05:49 ping P3 (team): is asking for assistance
05:50 share P3 (team): R - Ready
05:53 ping P2 (team): is on the way
05:54 chat P4 [All] #62: yoooo
06:03 ping P3 (team): is on the way
06:04 ping P1 (team): is on the way
06:04 ping P6 (team): signals that enemies are missing
06:07 ping P3 (team): is asking for assistance
06:18 share P5 (team): Ahri used Flash
06:18 share P1 (team): Ahri used Flash
06:20 share P8 (team): Malzahar used R - Nether Grasp
06:20 share P8 (team): Mordekaiser used R - Realm of Death
06:25 ping P8 (team): has targeted P3 - (Malzahar)
06:26 ping P8 (team): has targeted P3 - (Malzahar)
06:27 share P8 (team): Malzahar Flash
06:28 share P8 (team): Malzahar Flash
06:29 ping P7 (team): is on the way
06:37 ping P3 (team): signals enemy has vision here
06:41 kill P7 killed P3
06:42 share P3 (team): Master Yi R
06:43 share P3 (team): Master Yi R
06:48 ping P5 (team): signals enemy has vision here
07:03 ping P3 (team): signals that enemies are missing
07:11 share P5 (team): Master Yi - Alive
07:11 kill P2 killed P8
07:15 share P8 (team): Talon used Flash
07:15 share P8 (team): Talon used R - Shadow Assault
07:15 kill minions/turret killed P2
07:22 ping P3 (team): signals that enemies are missing
07:22 kill P4 killed P10
07:24 kill P4 killed P9 (assist P5; double kill)
07:26 ping P2 (team): signals that enemies are missing
07:27 share P5 (team): Jhin used Flash
07:27 ping P2 (team): signals that enemies are missing
07:28 share P10 (team): Cassiopeia used Flash
07:28 ping P2 (team): signals to retreat
07:28 share P1 (team): Sett used R - The Show Stopper
07:28 share P10 (team): Cassiopeia used Ignite
07:28 share P1 (team): Sett used R - The Show Stopper
07:30 share P2 (team): Master Yi - Alive
07:57 kill P1 killed P6
07:58 share P6 (team): Mordekaiser used R - Realm of Death
07:59 share P6 (team): Mordekaiser used Ghost
08:00 chat P4 [All] #102: rip walter jr
08:09 ping P2 (team): is on the way
08:16 ping P8 (team): is asking for assistance
08:19 ping P3 (team): signals that enemies are missing
08:22 ping P10 (team): signals enemy has vision here
08:23 chat P7 [All] #107: jhin has palsay for sure
08:28 share P8 (team): Malzahar used Flash
08:38 ping P3 (team): signals enemy has vision here
08:45 ping P3 (team): is on the way
08:45 ping P4 (team): is on the way
08:46 ping P4 (team): is on the way
08:47 ping P4 (team): is on the way
08:52 kill P2 killed P7 (assist P5)
08:53 kill P4 killed P10 (assist P5)
08:57 share P10 (team): Jhin R - Ready
08:58 kill P2 killed P9 (assist P3,P4,P5; double kill)
08:59 ping P10 (team): signals that enemies are missing
09:06 share P9 (team): Senna - Respawning in 3s
09:08 chat P3 [All] #120: wtf
09:19 ping P2 (team): is on the way
09:20 ping P3 (team): is on the way
09:22 ping P1 (team): signals that enemies are missing
09:24 ping P3 (team): is on the way
09:26 ping P7 (team): is on the way
09:28 ping P1 (team): is on the way
09:29 ping P3 (team): has targeted P8 - (Ahri)
09:32 kill P6 killed P3 (assist P8)
09:34 ping P3 (team): signals that enemies are missing
09:47 kill P1 killed P8 (assist P2)
09:57 share P1 (team): Malzahar - Respawning in 0s
09:58 share P1 (team): Malzahar - Alive
09:59 share P1 (team): Malzahar - Alive
10:00 share P1 (team): Malzahar - Alive
10:01 share P8 (team): Mordekaiser used Flash
10:01 share P8 (team): Mordekaiser used R - Realm of Death
10:04 ping P9 (team): signals enemy has vision here
10:15 ping P8 (team): is on the way
10:25 P5 has hit a new milestone on The Sound Barrier: 310,036!
10:26 objective blue P2 took Ocean dragon
10:40 P6 has hit a new milestone on Jaws Broken: 9,290,795!
10:44 ping P2 (team): signals to retreat
10:45 ping P2 (team): signals to retreat
10:45 ping P2 (team): signals that enemies are missing
10:51 ping P1 (team): signals that enemies are missing
10:51 kill P3 killed P8
10:52 ping P8 (team): has targeted P3 - (Malzahar)
10:54 ping P1 (team): is on the way
10:55 share P5 (team): Wait For R - 17s
10:58 share P4 (team): R - Ready
11:00 chat P3 [All] #151: ahir
11:00 kill P10 killed P3 (assist P8)
11:01 ping P3 (team): signals that enemies are missing
11:02 ping P4 (team): has targeted P9 - (Jhin)
11:07 kill P4 killed P9 (assist P5)
11:08 chat P3 [All] #156: ahri
11:14 objective blue P2 took Voidgrubs
11:15 chat P3 [All] #158: you know how to play against a malzahar right?
11:20 chat P3 [All] #159: shouldve brought ignite fella
11:23 objective blue P2 took Voidgrubs
11:31 objective blue P2 took Voidgrubs
11:44 ping P5 (team): signals to retreat
11:45 ping P5 (team): signals to retreat
11:46 kill P4 killed P10 (assist P5)
11:46 ping P5 (team): signals to retreat
11:46 ping P1 (team): signals to be cautious
11:46 ping P8 (team): is on the way
11:47 ping P1 (team): signals to be cautious
11:47 kill P10 killed P4 (shutdown of 7-kill streak)
11:53 ping P8 (team): signals that enemies are missing
12:08 ping P8 (team): is asking for vision
12:09 share P10 (team): Malzahar used R - Nether Grasp
12:10 share P10 (team): Malzahar used R - Nether Grasp
12:13 kill P3 killed P8
12:31 kill P1 killed P6
12:32 share P6 (team): Mordekaiser used R - Realm of Death
12:33 share P6 (team): Mordekaiser used Ghost
12:44 ping P10 (team): is on the way
12:56 ping P2 (team): is on the way
12:58 ping P3 (team): is on the way
12:59 kill P7 killed P1 (shutdown of 3-kill streak)
13:06 kill P3 killed P9 (assist P2,P5)
13:08 share P5 (team): Jhin used Flash
13:15 ping P1 (team): signals that enemies are missing
13:16 ping P2 (team): is on the way
13:19 ping P2 (team): has targeted the Outer Turret (Plating 1/5)
13:20 building blue P4 destroyed red bot outer tower
13:29 building blue P3 destroyed red mid outer tower
13:30 P5 has hit a new milestone on Structures Destroyed: 940!
13:32 kill P2 killed P10 (assist P4)
13:38 share P4 (team): Senna Flash
13:38 kill P5 killed P8 (assist P3)
13:59 chat P4 [All] #193: jhin
14:05 ping P3 (team): is on the way
14:26 share P1 (team): Sett used Flash
14:27 ping P2 (team): signals to retreat
14:31 ping P3 (team): is asking for assistance
14:39 ping P3 (team): is on the way
14:46 announcement: Objective Bounties are available soon
14:53 ping P3 (team): has targeted the Inner Turret (Plating 2/5)
14:54 ping P10 (team): signals that enemies are missing
14:55 ping P4 (team): is on the way
14:58 kill P7 killed P2 (assist P10; shutdown of 3-kill streak)
15:01 kill P4 killed P7 (assist P2,P3,P5)
15:01 kill P9 killed P3 (assist P10)
15:08 share P1 (team): Rift Herald - Alive
15:27 building blue P4 destroyed red mid inner tower
15:31 ping P3 (team): is asking for assistance
15:33 ping P7 (team): signals that enemies are missing
15:34 ping P7 (team): signals that enemies are missing
15:34 kill P4 killed P10 (assist P5)
15:39 ping P3 (team): is on the way
15:44 ping P4 (team): is on the way
15:45 ping P3 (team): is on the way
15:47 ping P3 (team): is on the way
15:53 ping P3 (team): wants to push forward
15:54 ping P3 (team): signals to retreat
15:57 kill P3 killed P8
16:03 ping P5 (team): is on the way
16:03 kill P1 killed P6
16:04 chat P3 [All] #221: report ahri too? xD
16:17 objective blue P4 took Infernal dragon
16:19 share P3 (team): Rift Herald - Alive
16:22 ping P4 (team): has targeted P10 - (Senna)
16:23 ping P1 (team): signals to be cautious
16:26 ping P1 (team): is asking for assistance
16:41 ping P2 (team): is on the way
16:42 building blue P3 destroyed red bot inner tower
16:53 ping P5 (team): is on the way
16:54 kill P1 killed P9 (assist P2)
17:03 ping P5 (team): signals that enemies are missing
17:04 ping P5 (team): signals that enemies are missing
17:09 ping P3 (team): signals that enemies are missing
17:18 ping P7 (team): signals to retreat
17:26 ping P3 (team): is on the way
17:30 ping P2 (team): signals to retreat
17:30 ping P2 (team): signals that enemies are missing
17:31 ping P7 (team): is on the way
17:31 ping P3 (team): signals to retreat
17:31 ping P2 (team): signals to retreat
17:32 ping P3 (team): signals to retreat
17:36 ping P7 (team): is asking for assistance
17:36 ping P2 (team): signals to retreat
17:41 objective blue P2 took Herald
17:41 building blue P5 destroyed red top outer tower
17:44 ping P10 (team): signals to retreat
17:45 ping P3 (team): is on the way
17:46 ping P3 (team): signals to retreat
17:47 ping P3 (team): signals to retreat
17:48 ping P3 (team): signals to retreat
17:49 share P10 (team): Cassiopeia used R - Petrifying Gaze
17:51 ping P3 (team): is on the way
17:52 ping P2 (team): is on the way
17:52 kill P7 killed P4 (assist P8,P10)
17:54 ping P2 (team): is on the way
17:58 ping P8 (team): signals to be cautious
18:04 P5 has hit a new milestone on Fans to Stans: 1,064!
18:12 kill P10 killed P1 (assist P6,P9)
18:14 ping P3 (team): signals to retreat
18:14 ping P1 (team): signals that enemies are missing
18:15 kill P10 killed P2 (assist P6,P9; double kill)
18:20 ping P10 (team): is on the way
18:24 ping P1 (team): signals that enemies are missing
18:28 kill P10 killed P5 (assist P9)
18:37 share P1 (team): Talon - Respawning in 17s
18:38 share P1 (team): Talon - Respawning in 17s
18:38 share P1 (team): Talon - Respawning in 16s
18:39 share P1 (team): Talon - Respawning in 15s
18:44 ping P4 (team): is on the way
18:45 ping P4 (team): is on the way
18:46 ping P4 (team): is on the way
18:47 share P2 (team): Jhin used Barrier
18:47 ping P4 (team): is on the way
18:47 share P2 (team): Jhin used Flash
18:47 ping P4 (team): is on the way
19:05 ping P4 (team): is on the way
19:05 ping P3 (team): is asking for assistance
19:05 ping P4 (team): is on the way
19:07 ping P1 (team): is on the way
19:08 ping P4 (team): is on the way
19:10 ping P3 (team): is asking for assistance
19:12 kill P3 killed P6 (assist P4)
19:13 ping P4 (team): is on the way
19:14 ping P2 (team): is on the way
19:19 ping P3 (team): is on the way
19:22 ping P4 (team): is on the way
19:23 ping P4 (team): is on the way
19:24 ping P1 (team): signals that enemies are missing
19:25 kill P2 killed P9
19:25 kill P7 killed P2 (assist P9,P10)
19:31 share P2 (team): Master Yi used R - Highlander
19:32 share P2 (team): Master Yi used R - Highlander
19:37 share P1 (team): Talon - Respawning in 27s
19:38 share P1 (team): Talon - Respawning in 26s
19:43 share P1 (team): Hextech Drake - Spawning in 1:34
19:43 ping P3 (team): is on the way
19:56 ping P3 (team): is on the way
19:57 ping P3 (team): is on the way
19:57 ping P3 (team): is asking for assistance
19:59 ping P4 (team): is on the way
19:59 ping P2 (team): has targeted P8 - (Ahri)
19:59 ping P4 (team): is on the way
20:00 ping P4 (team): wants to push forward
20:01 ping P4 (team): is on the way
20:01 building blue P1 destroyed red top inner tower
20:02 ping P4 (team): is on the way
20:03 ping P4 (team): is on the way
20:03 ping P4 (team): wants to push forward
20:10 ping P1 (team): is asking for assistance
20:10 kill P4 killed P8 (assist P3,P5)
20:11 ping P1 (team): is asking for assistance
20:13 ping P5 (team): signals that enemies are missing
20:14 ping P4 (team): is on the way
20:17 ping P5 (team): is on the way
20:25 ping P3 (team): is on the way
20:26 share P3 (team): Baron Nashor - Alive
20:27 share P3 (team): Baron Nashor - Alive
20:39 ping P3 (team): is on the way
20:39 ping P1 (team): is on the way
20:40 ping P3 (team): is asking for assistance
20:40 ping P1 (team): signals to be cautious
20:40 ping P4 (team): is on the way
20:41 ping P4 (team): is on the way
20:42 ping P4 (team): is on the way
20:43 share P3 (team): Unleashed Teleport - Ready
20:43 ping P4 (team): is on the way
20:59 ping P3 (team): is on the way
21:01 objective blue P1 took Baron (assist P2,P3,P4,P5)
21:06 ping P4 (team): is on the way
21:07 ping P4 (team): is on the way
21:09 ping P3 (team): signals to retreat
21:09 kill P2 killed P9 (assist P3)
21:10 ping P1 (team): is asking for assistance
21:12 ping P1 (team): is asking for assistance
21:14 ping P4 (team): is on the way
21:15 ping P4 (team): is on the way
21:15 ping P2 (team): is on the way
21:15 ping P7 (team): is asking for vision
21:15 ping P4 (team): is on the way
21:16 ping P4 (team): is on the way
21:17 ping P4 (team): is on the way
21:19 share P4 (team): Hextech Drake - Alive
21:31 ping P2 (team): signals to retreat
21:35 ping P2 (team): is on the way
21:35 ping P3 (team): is on the way
21:39 ping P2 (team): signals that enemies are missing
21:40 chat P3 [All] #347: drake ez pz
21:40 ping P1 (team): signals that enemies are missing
21:41 ping P3 (team): is on the way
21:43 ping P4 (team): has targeted the Hextech Drake (92%) with a %i:bigbounty% 1000G bounty
21:53 objective blue P2 took Hextech dragon (assist P1,P3,P4,P5)
21:54 ping P3 (team): is on the way
21:57 ping P3 (team): wants to push forward
21:59 ping P4 (team): is on the way
22:01 ping P3 (team): signals enemy has vision here
22:01 ping P3 (team): signals to retreat
22:03 ping P3 (team): is asking for assistance
22:04 ping P3 (team): is asking for assistance
22:07 ping P4 (team): is on the way
22:10 ping P7 (team): signals to all in
22:12 kill P1 killed P6 (assist P4)
22:14 ping P3 (team): signals that enemies are missing
22:15 ping P3 (team): signals that enemies are missing
22:21 ping P3 (team): is on the way
22:22 ping P4 (team): is on the way
22:23 ping P4 (team): is on the way
22:23 ping P2 (team): is on the way
22:24 ping P4 (team): is on the way
22:29 kill P5 killed P7 (assist P2,P3)
22:39 chat P7 [All] #370: report the jhin please
22:44 chat P3 [All] #371: foir sure
22:46 chat P7 [All] #372: makes walter jr look normal
22:47 building blue P1 destroyed red mid base tower
22:51 building blue P2 destroyed red mid inhibitor
22:52 chat P4 [All] #375: mean!
22:52 P4 has hit a new milestone on Structures Destroyed: 250!
22:57 ping P2 (team): wants to push forward
23:00 ping P2 (team): has targeted the Nexus Turret (22%)
23:00 building red P9 destroyed blue top outer tower
23:00 building blue P2 destroyed red mid nexus tower
23:01 ping P2 (team): signals to retreat
23:06 P4 has hit a new milestone on Takedowns: 1,450!
23:06 kill P4 killed P6 (assist P1,P2,P3,P5)
23:10 ping P2 (team): has targeted the Nexus Turret (34%)
23:12 building blue P3 destroyed red mid nexus tower
23:17 ping P2 (team): signals to retreat
23:23 kill P7 killed P5 (assist P9,P10)
23:23 kill P7 killed P2 (assist P10; double kill)
23:29 kill P7 killed P4 (assist P8,P9,P10; triple kill)
23:32 ping P3 (team): is asking for assistance
23:35 chat P4 [All] #391: penta krill
23:35 kill P7 killed P3 (assist P10; quadra kill)
23:38 kill P7 killed P1 (penta kill)
23:44 chat P2 [All] #394: XD yi player
23:51 ping P1 (team): has targeted the Inhibitor Turret (Plating 5/5)
23:53 ping P1 (team): has targeted the Inhibitor Turret (Plating 2/5)
23:54 share P3 (team): Talon - Respawning in 15s
23:58 share P1 (team): Talon - Respawning in 12s
24:00 chat P7 [All] #399: let me have fun mann
24:12 ping P2 (team): signals enemy has vision here
24:13 ping P2 (team): signals that enemies are missing
24:18 ping P4 (team): is on the way
24:19 ping P4 (team): is on the way
24:20 ping P4 (team): is on the way
24:20 building red P10 destroyed blue mid outer tower
24:23 ping P3 (team): signals to retreat
24:24 ping P3 (team): signals to retreat
24:27 ping P3 (team): is on the way
24:28 ping P4 (team): is on the way
24:29 ping P4 (team): is on the way
24:32 ping P1 (team): is asking for assistance
24:33 ping P4 (team): is on the way
24:34 ping P4 (team): is on the way
24:34 building red P8 destroyed blue bot outer tower
24:34 kill P2 killed P7 (assist P1,P3; shutdown of 5-kill streak)
24:37 ping P3 (team): is on the way
24:39 ping P5 (team): signals to all in
24:40 ping P1 (team): has targeted P10 - (Senna)
24:40 kill P2 killed P10 (assist P1,P3; double kill; shutdown of 3-kill streak)
24:42 ping P1 (team): is asking for assistance
24:44 chat P7 [All] #421: EZ PENTA GG
24:48 chat P3 [All] #422: ggwp yoi
24:52 chat P4 [All] #423: gg guys!
25:01 P6 has hit a new milestone on Wimps Crushed: 643!
25:01 kill P6 killed P2 (assist P8)
25:05 P10 disconnected (at game end)
25:05 P1 disconnected (at game end)
25:06 chat P5 [All] #428: gg
25:10 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.

Task for game 5660290442: judge each of its 26 chat lines (#54, #55, #56, #58, #62, #102, #107, #120, #151, #156, #158, #159, #193, #221, #347, #370, #371, #372, #375, #391, #394, #399, #421, #422, #423, #428). Output one JSON line per chat line, with "game": 5660290442.


### Game 5659399526

Game: queue Solo. Roster:
P1 blue TOP Urgot CHALLENGER
P2 blue JUNGLE Lee Sin CHALLENGER
P3 blue MIDDLE Twisted Fate CHALLENGER
P4 blue BOTTOM Ashe CHALLENGER
P5 blue UTILITY Seraphine MASTER
P6 red TOP Fiora CHALLENGER
P7 red JUNGLE Qiyana CHALLENGER
P8 red MIDDLE Ahri GRANDMASTER
P9 red BOTTOM Twitch CHALLENGER
P10 red UTILITY Rakan GRANDMASTER

Events:
00:08 P10 purchased Oracle Lens
00:19 ping P4 (team): signals to all in
00:19 share P4 (team): Twisted Fate - Alive
00:20 share P4 (team): Twisted Fate - Alive
00:20 ping P10 (team): is on the way
00:20 ping P4 (team): is asking for assistance
00:22 ping P4 (team): signals to all in
00:23 share P4 (team): Twisted Fate - Alive
00:28 ping P4 (team): is on the way
00:30 ping P4 (team): is on the way
00:32 ping P9 (team): is on the way
00:33 ping P9 (team): has targeted P4 - (Ashe)
00:34 ping P10 (team): is on the way
00:36 ping P10 (team): signals that enemies are missing
00:36 ping P7 (team): signals to be cautious
00:36 ping P9 (team): signals that enemies are missing
00:41 kill P4 killed P9 (assist P3,P5; first blood)
01:15 ping P9 (team): has targeted P4 - (Ashe)
01:27 kill P9 killed P5 (assist P10)
01:29 ping P9 (team): is on the way
01:35 kill P4 killed P9 (assist P5)
01:37 share P4 (team): Twitch used Barrier
01:37 share P4 (team): Twitch used Flash
01:37 share P5 (team): Twitch used Barrier
01:38 share P4 (team): Rakan used Ignite
02:08 ping P7 (team): signals that enemies are missing
02:18 ping P5 (team): signals that enemies are missing
02:24 share P4 (team): Twitch - Alive
02:27 ping P8 (team): signals that enemies are missing
02:29 ping P2 (team): is on the way
02:41 ping P2 (team): is on the way
02:41 ping P4 (team): is on the way
02:43 ping P3 (team): signals to be cautious
02:44 share P10 (team): Seraphine Flash
02:44 share P10 (team): Seraphine Heal
02:47 ping P4 (team): is on the way
02:49 ping P4 (team): has targeted P9 - (Twitch)
02:50 ping P4 (team): is on the way
02:51 ping P4 (team): has targeted P9 - (Twitch)
02:51 ping P2 (team): is on the way
02:53 ping P2 (team): is on the way
02:53 ping P7 (team): signals that enemies are missing
02:55 ping P7 (team): signals to be cautious
02:58 kill P2 killed P10 (assist P4,P5)
02:59 ping P4 (team): is on the way
03:02 kill P9 killed P2 (assist P10)
03:05 ping P4 (team): signals that enemies are missing
03:06 ping P2 (team): signals to be cautious
03:07 ping P2 (team): signals to be cautious
03:08 share P10 (team): Lee Sin used Flash
03:09 ping P8 (team): is on the way
03:14 share P4 (team): Rakan Flash
03:15 share P2 (team): Rakan Flash
03:16 ping P3 (team): signals that enemies are missing
03:20 ping P2 (team): is on the way
03:21 ping P8 (team): is on the way
03:27 ping P2 (team): is on the way
03:29 ping P2 (team): is on the way
03:41 ping P4 (team): has targeted P10 - (Rakan)
03:49 ping P2 (team): is on the way
03:52 ping P7 (team): is on the way
03:53 ping P4 (team): signals to retreat
03:55 ping P9 (team): has targeted P4 - (Ashe)
04:01 kill P9 killed P4 (assist P10)
04:02 ping P9 (team): is on the way
04:03 ping P9 (team): has targeted P5 - (Seraphine)
04:05 ping P9 (team): is on the way
04:07 share P10 (team): Wait For W - 5s
04:07 share P3 (team): Ahri used Flash
04:08 ping P7 (team): signals to be cautious
04:11 kill P9 killed P5 (assist P10)
04:14 ping P1 (team): is asking for assistance
04:15 share P2 (team): Twitch R
04:16 share P1 (team): Fiora used Flash
04:17 ping P6 (team): has targeted P1 - (Urgot)
04:18 share P6 (team): Urgot used Flash
04:18 share P6 (team): Urgot used Ignite
04:22 share P3 (team): Twitch - Alive
04:36 ping P8 (team): signals to all in
04:40 ping P2 (team): is on the way
04:44 kill P7 killed P1
04:46 ping P7 (team): is on the way
04:49 ping P7 (team): signals that enemies are missing
05:04 ping P7 (team): signals that enemies are missing
05:05 ping P7 (team): signals that enemies are missing
05:06 ping P4 (team): is on the way
05:08 ping P2 (team): signals to be cautious
05:09 ping P7 (team): signals to all in
05:10 ping P7 (team): is on the way
05:10 share P3 (team): R - Ready (In range: Ahri)
05:11 ping P7 (team): is on the way
05:11 ping P7 (team): is asking for vision
05:11 ping P4 (team): is on the way
05:11 ping P7 (team): is asking for assistance
05:11 ping P8 (team): is on the way
05:12 ping P7 (team): is asking for assistance
05:12 ping P10 (team): is on the way
05:12 ping P4 (team): is on the way
05:13 ping P4 (team): is on the way
05:13 ping P8 (team): is on the way
05:15 ping P2 (team): signals to be cautious
05:15 ping P9 (team): is on the way
05:15 ping P7 (team): is on the way
05:15 ping P2 (team): signals to be cautious
05:16 ping P7 (team): is asking for assistance
05:16 share P4 (team): Twisted Fate R - Ready
05:16 ping P7 (team): is asking for assistance
05:16 ping P4 (team): is on the way
05:18 ping P7 (team): is on the way
05:19 ping P4 (team): is on the way
05:20 ping P4 (team): is on the way
05:23 ping P4 (team): has targeted P8 - (Ahri)
05:24 kill P7 killed P3 (assist P8,P10)
05:26 ping P7 (team): has targeted P2 - (Lee Sin)
05:27 ping P4 (team): has targeted P7 - (Qiyana)
05:29 ping P7 (team): has targeted P2 - (Lee Sin)
05:30 ping P8 (team): signals enemy has vision here
05:32 kill P7 killed P2 (assist P8,P10; double kill)
05:33 ping P2 (team): has targeted P7 - (Qiyana)
05:35 ping P10 (team): signals to retreat
05:37 kill P5 killed P10 (assist P2,P4)
05:38 ping P2 (team): is asking for assistance
05:42 ping P8 (team): signals that enemies are missing
05:47 ping P4 (team): signals to all in
05:50 ping P2 (team): is asking for assistance
05:51 ping P2 (team): is asking for assistance
05:53 ping P2 (team): is asking for assistance
05:54 ping P2 (team): signals that enemies are missing
05:57 kill P4 killed P7 (assist P5; shutdown of 3-kill streak)
06:00 ping P2 (team): is on the way
06:03 system: P3 (Twisted Fate) has exchanged Ghost to Teleport
06:17 ping P9 (team): is on the way
06:17 ping P2 (team): is on the way
06:19 ping P8 (team): signals enemy has vision here
06:19 share P3 (team): R - 137s
06:25 ping P5 (team): signals that enemies are missing
06:26 ping P9 (team): is on the way
06:27 share P5 (team): Twitch - Alive
06:31 ping P4 (team): signals to retreat
06:32 ping P4 (team): signals that enemies are missing
06:32 share P4 (team): Twitch - Alive
06:33 share P4 (team): Twitch - Alive
06:33 ping P7 (team): signals to be cautious
06:35 ping P1 (team): is on the way
06:35 ping P4 (team): signals that enemies are missing
06:37 share P1 (team): Fiora Flash
06:50 ping P10 (team): signals enemy has vision here
06:50 ping P7 (team): signals enemy has vision here
06:51 ping P2 (team): is on the way
06:54 ping P2 (team): is on the way
06:57 ping P8 (team): signals that enemies are missing
06:57 ping P2 (team): signals to retreat
06:58 ping P2 (team): signals to retreat
06:59 ping P2 (team): is on the way
06:59 system: P3 (Twisted Fate) has exchanged Teleport to Ghost
07:13 ping P4 (team): signals to retreat
07:14 ping P7 (team): is on the way
07:14 ping P2 (team): signals to be cautious
07:14 ping P4 (team): signals to retreat
07:14 ping P9 (team): has targeted P4 - (Ashe)
07:15 ping P2 (team): signals to be cautious
07:15 ping P7 (team): is on the way
07:17 share P8 (team): Wait For E - 8s
07:18 kill P4 killed P9 (assist P5; shutdown of 3-kill streak)
07:20 ping P4 (team): has targeted P10 - (Rakan)
07:21 share P3 (team): Qiyana used Flash
07:22 ping P2 (team): signals that enemies are missing
07:24 ping P2 (team): signals to retreat
07:25 kill P4 killed P10 (assist P5; double kill)
07:28 ping P2 (team): signals to retreat
07:30 ping P2 (team): signals to retreat
07:31 ping P2 (team): signals to retreat
07:31 ping P7 (team): is on the way
07:31 share P10 (team): Ashe used Barrier
07:40 ping P2 (team): signals that enemies are missing
07:44 ping P2 (team): is on the way
07:44 ping P7 (team): is on the way
07:46 ping P4 (team): signals to retreat
07:47 ping P2 (team): is on the way
07:48 ping P4 (team): signals enemy has vision here
07:50 share P3 (team): R - 46s
07:54 ping P2 (team): is on the way
07:56 ping P2 (team): is on the way
07:58 kill P2 killed P6 (assist P1)
07:59 kill P6 killed P1
08:02 ping P7 (team): is on the way
08:04 share P6 (team): Lee Sin used Flash
08:05 share P6 (team): Urgot used Ignite
08:06 share P6 (team): Lee Sin used R - Dragon's Rage
08:06 share P1 (team): Fiora used Ignite
08:12 ping P7 (team): is on the way
08:12 ping P7 (team): has targeted the Raptor (100%)
08:13 ping P5 (team): signals that enemies are missing
08:14 ping P4 (team): signals that enemies are missing
08:15 ping P8 (team): is on the way
08:17 ping P2 (team): signals to retreat
08:18 ping P4 (team): signals that enemies are missing
08:20 ping P7 (team): is asking for vision
08:20 objective blue P2 took Voidgrubs
08:27 ping P9 (team): wants to push forward
08:27 ping P9 (team): is on the way
08:28 ping P4 (team): has targeted P7 - (Qiyana)
08:28 share P9 (team): Ashe R
08:29 share P9 (team): Ashe R
08:29 objective blue P2 took Voidgrubs
08:30 ping P9 (team): is on the way
08:30 ping P7 (team): signals that enemies are missing
08:34 ping P10 (team): signals enemy has vision here
08:36 share P4 (team): Qiyana used Unleashed Smite
08:36 ping P7 (team): is on the way
08:36 objective blue P2 took Voidgrubs
08:38 ping P4 (team): signals to retreat
08:38 ping P7 (team): signals to all in
08:39 share P4 (team): Rakan - Alive
08:39 ping P7 (team): is on the way
08:40 ping P7 (team): is on the way
08:41 ping P8 (team): is on the way
08:42 ping P9 (team): is on the way
08:46 ping P8 (team): is on the way
08:47 ping P7 (team): is on the way
08:47 ping P8 (team): is on the way
08:48 ping P4 (team): is on the way
08:50 ping P4 (team): is on the way
08:51 share P3 (team): Ahri Teleport
08:52 ping P7 (team): signals to be cautious
08:54 ping P9 (team): is on the way
08:56 ping P9 (team): signals to all in
08:56 ping P8 (team): is on the way
08:56 share P10 (team): Wait For E - 6s
08:56 ping P9 (team): is on the way
08:58 ping P9 (team): is on the way
09:00 ping P4 (team): has targeted P9 - (Twitch)
09:00 ping P9 (team): is on the way
09:06 ping P5 (team): signals enemy has vision here
09:08 ping P9 (team): has targeted P4 - (Ashe)
09:09 share P9 (team): Ashe Flash
09:10 share P9 (team): Ashe R
09:11 ping P7 (team): signals that enemies are missing
09:12 ping P7 (team): signals that enemies are missing
09:17 ping P4 (team): signals to all in
09:18 ping P2 (team): signals to be cautious
09:18 ping P4 (team): signals to all in
09:21 share P4 (team): Twisted Fate R - Ready
09:27 ping P9 (team): is on the way
09:27 ping P9 (team): has targeted P4 - (Ashe)
09:28 P10 has hit a new milestone on Watch This: 40,315!
09:28 ping P8 (team): signals that enemies are missing
09:29 ping P8 (team): signals to be cautious
09:32 kill P9 killed P4 (assist P10; shutdown of 3-kill streak)
09:34 ping P9 (team): is on the way
09:36 ping P2 (team): is on the way
09:36 P4 has hit a new milestone on Takedowns: 3,400!
09:36 kill P3 killed P9 (assist P4,P5)
09:37 ping P2 (team): is on the way
09:38 share P4 (team): Twitch Barrier
09:38 share P4 (team): Rakan used Ignite
09:40 kill P9 killed P5 (assist P10; double kill)
09:42 kill P3 killed P10 (assist P5; double kill)
09:45 share P5 (team): Twitch used Flash
09:47 ping P3 (team): is on the way
09:47 kill P2 killed P6 (assist P1)
09:49 share P4 (team): Twitch Flash
09:49 share P4 (team): Rakan Ignite
09:50 share P4 (team): Rakan used Flash
09:50 share P5 (team): Rakan used Flash
09:50 ping P7 (team): is on the way
09:51 ping P7 (team): is asking for assistance
09:52 ping P7 (team): is asking for assistance
09:53 share P7 (team): Twisted Fate - Alive
09:53 ping P7 (team): signals to all in
09:54 ping P7 (team): signals to all in
10:00 ping P4 (team): is on the way
10:00 ping P4 (team): signals that enemies are missing
10:02 ping P4 (team): has targeted P8 - (Ahri)
10:02 ping P4 (team): is on the way
10:06 ping P4 (team): is on the way
10:11 ping P8 (team): signals that enemies are missing
10:12 ping P7 (team): has targeted the Hextech Drake (62%)
10:14 ping P4 (team): signals that enemies are missing
10:15 ping P4 (team): has targeted the Hextech Drake (49%)
10:17 ping P4 (team): is on the way
10:17 ping P10 (team): signals enemy has vision here
10:17 ping P8 (team): signals enemy has vision here
10:19 ping P8 (team): is on the way
10:20 ping P8 (team): signals enemy has vision here
10:21 system: P3 (Twisted Fate) has exchanged Ghost to Ignite
10:22 ping P4 (team): signals to retreat
10:22 objective red P7 took Hextech dragon (assist P4,P10)
10:23 ping P9 (team): is on the way
10:23 ping P9 (team): signals to all in
10:23 ping P8 (team): is on the way
10:24 ping P9 (team): signals to all in
10:25 ping P9 (team): signals to all in
10:27 kill P7 killed P5 (assist P8,P9,P10)
10:30 ping P8 (team): is on the way
10:37 system: P3 (Twisted Fate) has exchanged Ignite to Ghost
10:37 kill P9 killed P4 (assist P7,P8,P10)
10:39 ping P7 (team): is asking for assistance
10:40 kill P3 killed P7 (assist P4,P5)
10:41 share P10 (team): Wait For E - 0s
10:41 ping P4 (team): signals enemy has vision here
10:43 ping P7 (team): signals to be cautious
10:44 ping P7 (team): signals to be cautious
10:44 share P7 (team): Lee Sin - Alive
10:47 share P7 (team): Ashe used Barrier
10:48 share P7 (team): Ashe used R - Enchanted Crystal Arrow
10:55 ping P2 (team): is on the way
10:55 ping P4 (team): signals to all in
10:56 ping P2 (team): is on the way
10:56 ping P7 (team): signals to be cautious
10:56 share P4 (team): Twitch Flash
10:57 share P7 (team): Lee Sin - Alive
10:57 share P4 (team): Twitch Flash
10:57 share P7 (team): Lee Sin - Alive
10:57 share P4 (team): Rakan Flash
11:03 kill P2 killed P8 (assist P3,P5)
11:05 kill P6 killed P1
11:05 ping P4 (team): signals to all in
11:06 share P7 (team): Lee Sin Flash
11:07 share P1 (team): Fiora used Flash
11:07 share P1 (team): Fiora used Ignite
11:09 kill P2 killed P10 (assist P5; double kill)
11:10 share P8 (team): Twisted Fate used Flash
11:11 ping P4 (team): signals that enemies are missing
11:12 ping P4 (team): signals that enemies are missing
11:12 kill P3 killed P9 (assist P5)
11:13 ping P5 (team): signals that enemies are missing
11:15 share P5 (team): Twisted Fate - Alive
11:15 ping P2 (team): signals that enemies are missing
11:20 ping P7 (team): signals to be cautious
11:23 ping P7 (team): signals to be cautious
11:28 ping P7 (team): signals to be cautious
11:31 ping P4 (team): has targeted the Outer Turret (Plating 3/5)
11:35 ping P8 (team): is on the way
11:41 share P3 (team): R - 43s
11:47 ping P4 (team): is asking for assistance
11:47 ping P2 (team): is on the way
11:48 ping P4 (team): is asking for assistance
11:49 share P4 (team): Twitch - Alive
11:49 share P4 (team): Rakan - Alive
11:50 ping P4 (team): is asking for assistance
11:50 ping P2 (team): signals to retreat
11:50 ping P10 (team): signals enemy has vision here
11:50 ping P2 (team): signals to all in
11:51 ping P2 (team): signals to all in
11:53 ping P8 (team): signals that enemies are missing
11:54 ping P4 (team): is on the way
11:55 ping P2 (team): is on the way
11:56 ping P2 (team): is on the way
12:00 ping P4 (team): has targeted P10 - (Rakan)
12:02 ping P4 (team): is on the way
12:08 ping P4 (team): is on the way
12:10 share P7 (team): Twisted Fate Flash
12:11 ping P4 (team): is on the way
12:12 ping P2 (team): signals to retreat
12:12 ping P4 (team): has targeted P9 - (Twitch)
12:13 ping P3 (team): signals enemy has vision here
12:15 ping P7 (team): signals that enemies are missing
12:16 ping P7 (team): signals to be cautious
12:19 ping P10 (team): signals enemy has vision here
12:25 ping P8 (team): signals to all in
12:29 ping P2 (team): signals that enemies are missing
12:31 ping P7 (team): is on the way
12:36 ping P8 (team): signals enemy has vision here
12:38 ping P4 (team): is on the way
12:39 ping P4 (team): is on the way
12:40 ping P4 (team): is on the way
12:40 share P3 (team): Qiyana used Flash
12:40 ping P4 (team): is on the way
12:40 share P2 (team): Qiyana used Flash
12:41 ping P4 (team): is on the way
12:41 share P8 (team): Qiyana - Alive
12:41 ping P4 (team): is on the way
12:45 ping P4 (team): has targeted P10 - (Rakan)
12:50 kill P5 killed P10 (assist P4)
12:50 kill P4 killed P9 (assist P3,P5)
12:53 kill P9 killed P5 (assist P10)
12:55 kill P2 killed P8
12:57 share P8 (team): Lee Sin used Flash
12:57 share P10 (team): Ashe used Flash
12:57 share P10 (team): Ashe used R - Enchanted Crystal Arrow
12:58 share P10 (team): Seraphine used R - Encore
13:04 ping P4 (team): signals to all in
13:04 ping P3 (team): is on the way
13:05 share P2 (team): Qiyana Flash
13:05 building blue P4 destroyed red bot outer tower
13:06 share P2 (team): Qiyana Flash
13:08 P6 has hit a new milestone on Unworthy: 70!
13:10 kill P7 killed P4
13:11 ping P4 (team): signals that enemies are missing
13:11 ping P8 (team): signals that enemies are missing
13:11 ping P2 (team): signals that enemies are missing
13:13 share P4 (team): Ashe - Respawning in 22s
13:14 share P7 (team): Twisted Fate Ghost
13:22 ping P8 (team): is on the way
13:33 ping P3 (team): signals that enemies are missing
13:37 ping P7 (team): has targeted the Outer Turret (Plating 3/5)
13:37 ping P7 (team): signals to all in
13:38 ping P7 (team): is asking for assistance
13:38 share P7 (team): Twisted Fate - Alive
13:38 ping P10 (team): signals enemy has vision here
13:40 ping P8 (team): has targeted the Red Brambleback (26%)
13:46 ping P7 (team): is on the way
13:47 ping P7 (team): is on the way
13:48 ping P7 (team): signals to be cautious
13:50 share P3 (team): R - 104s
13:52 share P7 (team): Twisted Fate - Alive
13:57 ping P3 (team): signals that enemies are missing
13:58 ping P7 (team): is on the way
14:02 share P3 (team): Qiyana used R - Supreme Display of Talent
14:05 system: P3 (Twisted Fate) has exchanged Ghost to Heal
14:06 ping P4 (team): is on the way
14:07 chat P3 [All] #412: wtf are these ults
14:07 ping P7 (team): is on the way
14:10 share P10 (team): Wait For R - 4s
14:11 ping P8 (team): signals enemy has vision here
14:11 ping P7 (team): is on the way
14:11 ping P8 (team): signals enemy has vision here
14:12 ping P7 (team): is on the way
14:13 ping P7 (team): has targeted P4 - (Ashe)
14:14 ping P7 (team): signals to all in
14:15 ping P8 (team): is on the way
14:18 ping P2 (team): is on the way
14:20 ping P2 (team): is on the way
14:20 kill P8 killed P4 (assist P7,P10)
14:22 ping P6 (team): signals that enemies are missing
14:23 share P10 (team): Seraphine used Flash
14:26 share P4 (team): Ahri used R - Spirit Rush
14:26 share P4 (team): Rakan used R - The Quickness
14:27 ping P9 (team): is on the way
14:28 ping P9 (team): is asking for assistance
14:29 ping P9 (team): is on the way
14:32 kill P10 killed P2 (assist P8,P9; shutdown of 5-kill streak)
14:39 ping P3 (team): is on the way
14:41 ping P4 (team): is on the way
14:43 ping P4 (team): has targeted P8 - (Ahri)
14:44 share P4 (team): Ahri R
14:44 ping P3 (team): is on the way
14:46 ping P2 (team): signals to retreat
14:46 ping P7 (team): is on the way
14:46 ping P8 (team): signals that enemies are missing
14:48 system: P3 (Twisted Fate) has exchanged Heal to Ghost
14:48 ping P2 (team): is asking for assistance
14:49 ping P2 (team): is asking for assistance
14:49 ping P9 (team): is asking for assistance
14:49 ping P4 (team): has targeted P8 - (Ahri)
14:49 ping P7 (team): signals to be cautious
14:49 ping P2 (team): is asking for assistance
14:49 ping P9 (team): is asking for assistance
14:50 ping P9 (team): is on the way
14:54 ping P9 (team): is on the way
14:56 ping P4 (team): has targeted P9 - (Twitch)
14:58 kill P5 killed P9 (assist P3,P4)
15:00 ping P4 (team): is on the way
15:00 share P9 (team): Rakan - Alive
15:03 ping P1 (team): signals that enemies are missing
15:07 ping P10 (team): signals enemy has vision here
15:08 ping P4 (team): signals that enemies are missing
15:08 ping P2 (team): is on the way
15:17 ping P4 (team): signals that enemies are missing
15:22 share P3 (team): Twitch - Respawning in 5s
15:24 building blue P4 destroyed red mid outer tower
15:27 ping P4 (team): is on the way
15:31 objective red P7 took Herald
15:33 ping P4 (team): signals to retreat
15:37 P4 has hit a new milestone on Epic Monsters Killed: 240!
15:37 objective blue P2 took Ocean dragon (assist P4,P5)
15:40 ping P4 (team): signals to all in
15:41 ping P4 (team): signals to all in
15:42 share P4 (team): Twitch - Alive
15:44 ping P2 (team): signals to be cautious
15:45 ping P2 (team): signals to be cautious
15:48 ping P4 (team): signals that enemies are missing
15:48 ping P9 (team): signals that enemies are missing
15:49 ping P4 (team): signals enemy has vision here
15:52 ping P8 (team): is on the way
15:52 ping P4 (team): signals to retreat
15:53 share P3 (team): Q - Not enough Mana
15:54 ping P8 (team): is on the way
16:03 ping P8 (team): signals enemy has vision here
16:03 building red P6 destroyed blue top outer tower
16:04 ping P4 (team): is on the way
16:05 ping P4 (team): is on the way
16:07 kill P6 killed P1 (assist P8)
16:08 share P3 (team): Fiora used Flash
16:09 ping P7 (team): signals to be cautious
16:10 ping P7 (team): signals to be cautious
16:10 ping P4 (team): is on the way
16:12 ping P8 (team): signals to be cautious
16:12 ping P4 (team): signals to all in
16:12 ping P10 (team): signals that enemies are missing
16:12 ping P8 (team): signals enemy has vision here
16:13 share P7 (team): Urgot used Flash
16:16 ping P4 (team): is on the way
16:19 kill P4 killed P8 (assist P1)
16:20 ping P9 (team): has targeted P2 - (Lee Sin)
16:20 ping P3 (team): signals that enemies are missing
16:23 ping P10 (team): is on the way
16:24 ping P2 (team): signals to retreat
16:25 ping P2 (team): signals to retreat
16:26 share P2 (team): Twitch - Alive
16:27 kill P4 killed P6 (assist P5; double kill)
16:32 ping P4 (team): has targeted the Outer Turret (Plating 2/5)
16:38 ping P4 (team): is on the way
16:39 ping P3 (team): is on the way
16:40 ping P3 (team): is on the way
16:41 ping P7 (team): is on the way
16:42 ping P7 (team): is on the way
16:43 ping P7 (team): is on the way
16:44 ping P7 (team): signals to all in
16:48 kill P7 killed P3 (assist P10; shutdown of 4-kill streak)
16:50 share P8 (team): Twisted Fate used Flash
16:51 share P6 (team): Twisted Fate used Flash
16:53 ping P7 (team): is on the way
16:54 ping P8 (team): is on the way
16:56 ping P4 (team): is on the way
16:56 share P10 (team): Wait For W - 0s
16:57 kill P7 killed P5 (assist P10; double kill)
16:59 ping P1 (team): is on the way
16:59 ping P7 (team): is asking for assistance
16:59 share P10 (team): Wait For E - 4s
17:00 kill P1 killed P7 (assist P3,P4,P5; shutdown of 3-kill streak)
17:01 ping P7 (team): signals to be cautious
17:02 ping P4 (team): has targeted P10 - (Rakan)
17:02 ping P9 (team): is on the way
17:03 kill P4 killed P10 (assist P1,P5)
17:05 kill P4 killed P9 (assist P1; double kill)
17:13 share P7 (team): Ashe Barrier
17:23 system: P3 (Twisted Fate) has exchanged Flash to Exhaust
17:36 building blue P1 destroyed red top outer tower
17:37 share P7 (team): Twisted Fate Exhaust
17:41 ping P1 (team): is on the way
17:45 kill P2 killed P6 (assist P1)
17:48 ping P4 (team): has targeted P10 - (Rakan)
17:48 share P2 (team): Fiora R
17:51 ping P4 (team): is on the way
17:54 share P2 (team): Qiyana - Alive
17:55 share P2 (team): Qiyana - Alive
17:58 ping P4 (team): signals to all in
18:01 ping P9 (team): has targeted P4 - (Ashe)
18:02 ping P9 (team): has targeted P4 - (Ashe)
18:02 ping P8 (team): signals to be cautious
18:03 ping P4 (team): signals that enemies are missing
18:03 share P8 (team): Twisted Fate - Alive
18:04 share P8 (team): Twisted Fate R
18:05 ping P8 (team): is on the way
18:06 ping P9 (team): is on the way
18:07 ping P4 (team): is asking for assistance
18:08 ping P2 (team): is on the way
18:10 ping P8 (team): is on the way
18:11 ping P7 (team): signals to all in
18:11 ping P8 (team): is on the way
18:11 ping P7 (team): is asking for assistance
18:11 ping P4 (team): signals to retreat
18:12 ping P7 (team): signals to be cautious
18:14 ping P8 (team): is on the way
18:14 building red P7 destroyed blue mid outer tower
18:17 ping P2 (team): signals to be cautious
18:18 building blue P1 destroyed red top inner tower
18:19 share P3 (team): R - Ready
18:20 ping P9 (team): signals to all in
18:20 ping P9 (team): is on the way
18:21 ping P9 (team): signals to all in
18:23 ping P9 (team): is on the way
18:24 ping P9 (team): signals to all in
18:24 ping P4 (team): is asking for assistance
18:26 ping P3 (team): signals to be cautious
18:27 ping P4 (team): signals that enemies are missing
18:27 ping P7 (team): is on the way
18:27 ping P2 (team): signals to retreat
18:27 ping P3 (team): signals to be cautious
18:27 ping P8 (team): signals enemy has vision here
18:28 ping P4 (team): is asking for assistance
18:28 ping P7 (team): is on the way
18:28 ping P3 (team): signals to be cautious
18:29 ping P8 (team): signals to be cautious
18:29 ping P9 (team): signals P10 - (Rakan) to fall back
18:30 ping P9 (team): signals P10 - (Rakan) to fall back
18:31 ping P4 (team): signals to all in
18:31 ping P8 (team): signals to be cautious
18:32 ping P4 (team): is on the way
18:34 share P3 (team): R - Ready
18:34 ping P10 (team): signals enemy has vision here
18:34 ping P8 (team): signals enemy has vision here
18:39 ping P7 (team): is on the way
18:39 ping P2 (team): is on the way
18:40 ping P7 (team): is asking for assistance
18:40 ping P2 (team): is on the way
18:41 ping P4 (team): is on the way
18:41 ping P2 (team): is on the way
18:42 ping P4 (team): is on the way
18:43 ping P4 (team): signals to all in
18:45 ping P3 (team): is asking for assistance
18:46 ping P9 (team): is on the way
18:47 ping P9 (team): is on the way
18:48 ping P9 (team): is on the way
18:49 kill P4 killed P9 (assist P5)
18:50 ping P3 (team): is on the way
18:52 ping P7 (team): is on the way
18:54 ping P8 (team): signals enemy has vision here
18:55 ping P7 (team): is on the way
18:57 ping P4 (team): is on the way
19:00 ping P4 (team): signals to all in
19:00 kill P10 killed P2 (assist P7)
19:01 ping P8 (team): is on the way
19:04 ping P7 (team): is on the way
19:04 ping P4 (team): is on the way
19:05 kill P3 killed P7 (assist P2,P5)
19:09 share P7 (team): Seraphine used R - Encore
19:10 share P7 (team): Seraphine used Flash
19:11 kill P4 killed P10 (assist P3,P5)
19:12 share P2 (team): Qiyana used R - Supreme Display of Talent
19:12 ping P9 (team): signals that enemies are missing
19:12 ping P9 (team): signals enemy has vision here
19:12 ping P4 (team): has targeted P8 - (Ahri)
19:16 ping P4 (team): is on the way
19:17 share P4 (team): Twitch - Respawning in 5s
19:17 share P8 (team): Qiyana - Respawning in 30s
19:17 share P4 (team): Twitch - Respawning in 5s
19:17 share P8 (team): Qiyana - Respawning in 30s
19:19 share P3 (team): Twitch - Respawning in 4s
19:24 kill P1 killed P6
19:26 ping P2 (team): signals enemy has vision here
19:26 ping P8 (team): signals enemy has vision here
19:30 ping P4 (team): is on the way
19:30 share P2 (team): Fiora - Respawning in 36s
19:33 system: P3 (Twisted Fate) has exchanged Exhaust to Flash
19:33 kill P3 killed P8
19:34 building blue P4 destroyed red mid inner tower
19:36 share P3 (team): Ahri used R - Spirit Rush
19:39 ping P4 (team): is on the way
19:59 ping P8 (team): signals enemy has vision here
20:10 ping P9 (team): signals to all in
20:10 ping P8 (team): is on the way
20:10 ping P9 (team): signals to all in
20:11 ping P9 (team): signals to all in
20:12 ping P9 (team): signals to all in
20:13 ping P9 (team): signals to all in
20:14 ping P2 (team): is on the way
20:14 share P3 (team): R - 42s
20:15 ping P4 (team): is asking for assistance
20:16 ping P2 (team): is on the way
20:18 system: P3 (Twisted Fate) has exchanged Ghost to Barrier
20:18 kill P4 killed P9 (assist P5)
20:19 ping P8 (team): signals enemy has vision here
20:21 kill P2 killed P10 (assist P4,P5)
20:26 announcement: Objective Bounties are available soon
20:33 ping P7 (team): is on the way
20:34 ping P2 (team): wants to push forward
20:36 system: P3 (Twisted Fate) has exchanged Barrier to Ghost
20:37 ping P8 (team): is on the way
20:38 kill P7 killed P3 (assist P6)
20:40 share P3 (team): Qiyana used Flash
20:43 building blue P4 destroyed red mid base tower
20:44 ping P1 (team): is on the way
20:51 ping P4 (team): is on the way
20:51 objective blue P1 took Cloud dragon (assist P7,P8)
20:52 ping P4 (team): signals that enemies are missing
20:52 ping P2 (team): signals that enemies are missing
20:52 ping P8 (team): signals enemy has vision here
20:52 ping P5 (team): signals that enemies are missing
20:53 ping P8 (team): signals enemy has vision here
20:54 ping P8 (team): signals enemy has vision here
20:55 building red P6 destroyed blue bot outer tower
20:57 ping P4 (team): signals to all in
20:58 ping P8 (team): signals enemy has vision here
20:58 share P2 (team): Twisted Fate - Respawning in 22s
20:59 ping P8 (team): is on the way
21:00 share P2 (team): Twisted Fate R - Ready
21:01 share P1 (team): Ahri - Alive
21:01 ping P2 (team): signals to all in
21:02 ping P9 (team): signals to be cautious
21:02 ping P4 (team): signals that enemies are missing
21:02 kill P8 killed P2 (assist P7)
21:05 kill P5 killed P7 (assist P1,P2)
21:10 ping P4 (team): is defending the Inner Turret (Plating 3/5) with a %i:bigbounty% 640G bounty
21:11 ping P3 (team): is on the way
21:11 share P3 (team): Twisted Fate - Respawning in 9s
21:14 ping P8 (team): is on the way
21:16 ping P4 (team): is on the way
21:20 ping P7 (team): has targeted the Inner Turret (Plating 1/5) with a %i:bigbounty% 640G bounty
21:21 ping P7 (team): has targeted the Inner Turret (Plating 1/5) with a %i:bigbounty% 640G bounty
21:22 ping P7 (team): has targeted the Inner Turret (Plating 1/5) with a %i:bigbounty% 640G bounty
21:24 share P5 (team): Wait For R - 55s
21:34 kill P3 killed P6 (assist P4,P5)
21:36 kill P4 killed P10 (assist P5)
21:37 ping P4 (team): is on the way
21:37 ping P4 (team): has targeted P9 - (Twitch)
21:41 ping P4 (team): is on the way
21:43 ping P4 (team): signals enemy has vision here
21:46 system: Turrets have a %i:bigbounty% 500G | 800G Allied bounty (Outer | Other).
21:47 ping P4 (team): is on the way
21:48 kill P3 killed P8 (assist P4,P5)
21:48 ping P2 (team): is on the way
21:55 ping P4 (team): is on the way
21:58 ping P2 (team): is on the way
21:58 ping P4 (team): is on the way
22:09 ping P3 (team): is asking for vision
22:09 ping P2 (team): is asking for assistance
22:11 ping P4 (team): is on the way
22:12 ping P2 (team): is on the way
22:12 kill P7 killed P3
22:14 share P3 (team): Qiyana R
22:15 ping P2 (team): signals to be cautious
22:17 share P4 (team): Qiyana R
22:27 ping P4 (team): signals that enemies are missing
22:39 ping P8 (team): is on the way
22:46 system: P3 (Twisted Fate) has exchanged Ghost to Teleport
22:52 kill P7 killed P2 (assist P8,P10)
22:53 ping P4 (team): signals enemy has vision here
22:55 ping P9 (team): signals to all in
22:56 ping P9 (team): signals to all in
22:58 ping P9 (team): is on the way
22:59 ping P8 (team): signals enemy has vision here
22:59 ping P4 (team): is on the way
23:00 ping P6 (team): signals to retreat
23:01 kill P1 killed P8 (assist P2)
23:01 ping P4 (team): is on the way
23:03 ping P4 (team): is asking for assistance
23:03 system: P3 (Twisted Fate) has exchanged Teleport to Ghost
23:04 ping P4 (team): is asking for assistance
23:05 share P8 (team): Lee Sin used Flash
23:06 ping P4 (team): is on the way
23:06 ping P10 (team): signals enemy has vision here
23:06 share P8 (team): Lee Sin used R - Dragon's Rage
23:08 ping P1 (team): signals that enemies are missing
23:10 share P9 (team): Ashe has a 700G bounty
23:10 ping P4 (team): is asking for assistance
23:10 share P9 (team): Ashe has a 700G bounty
23:11 share P9 (team): Ashe has a 700G bounty
23:11 ping P4 (team): is asking for assistance
23:12 ping P4 (team): signals enemy has vision here
23:12 building red P6 destroyed blue bot inner tower
23:13 ping P4 (team): is on the way
23:18 share P2 (team): Twitch - Alive
23:18 building blue P4 destroyed red mid inhibitor
23:19 ping P1 (team): is on the way
23:19 ping P7 (team): is on the way
23:23 ping P10 (team): signals enemy has vision here
23:25 P5 has hit a new milestone on Structures Destroyed: 520!
23:25 building blue P1 destroyed red mid nexus tower
23:26 ping P6 (team): is on the way
23:26 ping P4 (team): is on the way
23:29 building blue P1 destroyed red mid nexus tower
23:35 kill P4 killed P6 (assist P1,P3,P5)
23:36 kill P9 killed P3 (assist P6,P10)
23:36 kill P4 killed P9 (assist P1,P5; double kill)
23:37 kill P4 killed P10 (assist P1,P5; triple kill)
23:39 kill P5 killed P7 (assist P1,P3,P4)
23:40 ping P8 (team): signals enemy has vision here
23:47 chat P10 [All] #750: gg
23:47 ping P8 (team): signals enemy has vision here
23:50 chat P4 [All] #752: gg
23:53 P2 disconnected (at game end)
23:53 P9 disconnected (at game end)
23:53 P4 disconnected (at game end)
23:54 P1 disconnected (at game end)
23:54 P8 disconnected (at game end)
23:54 P10 disconnected (at game end)
23:58 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.

Task for game 5659399526: judge each of its 3 chat lines (#412, #750, #752). Output one JSON line per chat line, with "game": 5659399526.


### Game 5660323725

Game: queue Solo. Roster:
P1 blue TOP Sylas MASTER
P2 blue JUNGLE Quinn EMERALD II
P3 blue MIDDLE Yone MASTER
P4 blue BOTTOM Ezreal MASTER
P5 blue UTILITY Sejuani MASTER
P6 red TOP Yorick MASTER
P7 red JUNGLE Lee Sin MASTER
P8 red MIDDLE Swain MASTER
P9 red BOTTOM Yunara MASTER
P10 red UTILITY Maokai MASTER

Events:
00:08 share P10 (team): Sejuani - Alive
00:30 ping P10 (team): signals to be cautious
00:32 ping P9 (team): is on the way
00:34 ping P9 (team): is on the way
00:36 ping P9 (team): is on the way
00:43 ping P5 (team): is on the way
00:44 ping P10 (team): signals enemy has vision here
00:47 ping P2 (team): signals enemy has vision here
00:50 kill P5 killed P9 (assist P4; first blood)
00:55 kill P4 killed P10 (assist P5)
01:00 share P10 (team): Ezreal used Barrier
01:00 share P10 (team): Sejuani used Exhaust
01:03 ping P1 (team): signals enemy has vision here
01:05 ping P2 (team): signals enemy has vision here
01:05 share P9 (team): Ezreal Flash
02:58 ping P10 (team): is asking for assistance
02:58 ping P1 (team): is on the way
03:02 ping P7 (team): signals to retreat
03:03 ping P10 (team): is asking for assistance
03:04 share P2 (team): Lee Sin - Alive
03:05 ping P10 (team): is on the way
03:06 ping P7 (team): is on the way
03:07 ping P1 (team): is on the way
03:07 ping P2 (team): is on the way
03:11 ping P7 (team): is on the way
03:15 ping P2 (team): is on the way
03:17 kill P7 killed P4 (assist P9,P10)
03:18 ping P2 (team): signals to be cautious
03:22 kill P9 killed P5 (assist P7,P10)
03:22 P10 has hit a new milestone on Takedowns: 9,700!
03:25 ping P2 (team): signals enemy has vision here
03:49 ping P10 (team): is on the way
04:00 ping P5 (team): is on the way
04:00 ping P2 (team): is on the way
04:02 share P2 (team): Wait For E - 1s
04:03 ping P2 (team): is on the way
04:05 ping P8 (team): signals that enemies are missing
04:07 ping P8 (team): signals that enemies are missing
04:12 ping P8 (team): signals that enemies are missing
04:20 ping P2 (team): signals that enemies are missing
04:20 ping P5 (team): is asking for assistance
04:20 ping P2 (team): signals enemy has vision here
04:22 ping P2 (team): signals enemy has vision here
04:23 ping P2 (team): signals enemy has vision here
04:24 kill P2 killed P8 (assist P5)
04:26 ping P2 (team): is on the way
04:27 share P8 (team): Sejuani - Alive
04:28 share P8 (team): Sejuani - Alive
04:33 ping P3 (team): is on the way
04:36 kill P1 killed P6 (assist P2)
04:37 ping P10 (team): signals enemy has vision here
04:46 share P6 (team): Quinn used Flash
04:47 share P6 (team): Sylas used Ignite
05:01 ping P9 (team): is on the way
05:17 ping P7 (team): is on the way
05:26 P6 has hit a new milestone on Wake Up Calls: 7,120!
05:32 ping P4 (team): wants to push forward
05:34 ping P5 (team): signals to retreat
05:38 objective red P7 took Infernal dragon (assist P9,P10)
05:42 ping P5 (team): signals to retreat
05:59 ping P2 (team): is on the way
06:00 ping P1 (team): signals that enemies are missing
06:07 ping P2 (team): is on the way
06:12 ping P7 (team): is on the way
06:15 kill P7 killed P5 (assist P9,P10)
06:18 kill P2 killed P10 (assist P4,P5)
06:21 kill P7 killed P2 (assist P9,P10; double kill)
06:44 kill P4 killed P7 (shutdown of 3-kill streak)
06:46 share P10 (team): Ezreal used Barrier
06:46 share P2 (team): Ezreal - Alive
06:47 share P7 (team): Ezreal used Barrier
06:48 ping P2 (team): is on the way
06:53 ping P10 (team): is on the way
07:01 kill P2 killed P9 (assist P4)
07:11 kill P3 killed P8
07:14 kill P10 killed P3 (assist P8)
07:29 ping P10 (team): signals to retreat
07:33 ping P7 (team): is on the way
07:33 ping P6 (team): has targeted P1 - (Sylas)
07:33 ping P1 (team): is asking for assistance
07:36 share P9 (team): Sylas used Flash
07:41 ping P10 (team): is on the way
07:45 ping P1 (team): has targeted P7 - (Lee Sin)
07:45 kill P7 killed P1 (assist P6)
07:51 ping P8 (team): signals that enemies are missing
07:51 ping P1 (team): is asking for assistance
07:51 share P9 (team): Quinn - Alive
07:51 ping P8 (team): signals that enemies are missing
07:51 share P9 (team): Quinn - Alive
07:54 share P1 (team): Yorick used Flash
07:54 ping P1 (team): is asking for assistance
07:55 ping P1 (team): signals to all in
07:56 ping P1 (team): signals to all in
08:10 kill P2 killed P6
08:11 share P5 (team): Yunara used R - Transcend One's Self
08:18 ping P3 (team): has targeted the Crimson Raptor (100%)
08:19 ping P3 (team): has targeted the Red Brambleback (100%)
08:20 ping P1 (team): signals to be cautious
08:22 ping P1 (team): signals to be cautious
08:45 ping P5 (team): is on the way
08:47 share P8 (team): Voidgrubs - Alive
08:48 kill P4 killed P10 (assist P5)
08:50 kill P9 killed P5 (assist P10)
08:50 kill P4 killed P9 (assist P5; double kill)
08:52 ping P1 (team): signals enemy has vision here
08:52 kill P9 killed P4 (double kill; shutdown of 3-kill streak)
09:12 ping P8 (team): signals that enemies are missing
09:23 ping P2 (team): is on the way
09:24 ping P10 (team): signals enemy has vision here
09:24 ping P4 (team): signals enemy has vision here
09:30 ping P10 (team): signals that enemies are missing
09:32 ping P2 (team): is on the way
09:35 ping P2 (team): has targeted the Voidgrubs (100%)
09:36 ping P10 (team): signals enemy has vision here
09:38 ping P7 (team): is on the way
09:42 ping P10 (team): signals enemy has vision here
09:45 objective blue P2 took Voidgrubs
09:56 objective blue P2 took Voidgrubs
09:57 objective blue P2 took Voidgrubs
10:04 ping P7 (team): is on the way
10:04 ping P1 (team): signals enemy has vision here
10:06 ping P10 (team): signals enemy has vision here
10:12 ping P2 (team): signals to be cautious
10:13 ping P2 (team): signals to be cautious
10:15 ping P7 (team): signals to retreat
10:15 ping P3 (team): signals that enemies are missing
10:16 ping P7 (team): signals to retreat
10:18 ping P10 (team): signals that enemies are missing
10:20 ping P10 (team): signals enemy has vision here
10:21 ping P10 (team): signals to be cautious
10:22 ping P10 (team): signals that enemies are missing
10:26 ping P1 (team): is on the way
10:28 share P1 (team): Yorick Flash
10:40 ping P2 (team): signals that enemies are missing
10:42 ping P10 (team): is on the way
10:46 share P9 (team): Lee Sin - Alive
10:46 ping P10 (team): signals to be cautious
10:46 ping P9 (team): signals to retreat
10:50 ping P2 (team): is on the way
10:56 ping P2 (team): is on the way
11:00 ping P2 (team): is on the way
11:04 ping P2 (team): signals to be cautious
11:08 ping P10 (team): is on the way
11:09 share P8 (team): Yone used R - Fate Sealed
11:13 ping P2 (team): signals that enemies are missing
11:13 ping P1 (team): has targeted P6 - (Yorick)
11:26 kill P2 killed P8
11:30 kill P7 killed P3 (assist P8)
11:37 kill P4 killed P10 (assist P5)
11:40 kill P2 killed P7 (assist P3)
11:45 ping P5 (team): is on the way
11:48 ping P10 (team): signals to retreat
11:48 ping P5 (team): is asking for assistance
11:51 chat P7 [All] #153: u can do that?
12:00 ping P1 (team): has targeted P6 - (Yorick)
12:01 ping P1 (team): has targeted P6 - (Yorick)
12:03 ping P2 (team): is on the way
12:05 ping P10 (team): is on the way
12:08 ping P2 (team): is on the way
12:10 ping P2 (team): is on the way
12:12 ping P7 (team): signals to retreat
12:13 ping P7 (team): signals to retreat
12:17 ping P10 (team): is on the way
12:18 kill P2 killed P6
12:37 objective red P7 took Mountain dragon (assist P9,P10)
12:52 ping P5 (team): has targeted P10 - (Maokai)
12:52 ping P10 (team): has targeted P5 - (Sejuani)
12:58 ping P3 (team): signals to all in
12:59 ping P3 (team): is on the way
13:05 ping P8 (team): signals that enemies are missing
13:17 ping P4 (team): signals enemy has vision here
13:21 ping P10 (team): signals enemy has vision here
13:21 ping P4 (team): signals enemy has vision here
13:27 ping P10 (team): is on the way
13:29 ping P10 (team): is asking for assistance
13:30 ping P10 (team): is asking for assistance
13:32 ping P10 (team): is on the way
13:38 ping P2 (team): is on the way
13:38 kill P7 killed P4 (assist P9,P10)
13:43 ping P2 (team): signals enemy has vision here
13:43 ping P6 (team): is defending the Outer Turret (Plating 3/5)
13:46 kill P9 killed P5 (assist P7,P10)
13:46 P7 has hit a new milestone on Takedowns: 2,800!
13:46 share P1 (team): Yorick used Flash
13:48 share P1 (team): Yorick used Flash
13:51 ping P1 (team): has targeted P6 - (Yorick)
13:53 ping P2 (team): is on the way
14:06 ping P8 (team): signals that enemies are missing
14:07 ping P8 (team): signals that enemies are missing
14:07 ping P7 (team): signals to retreat
14:11 ping P7 (team): is on the way
14:12 ping P1 (team): is on the way
14:12 ping P10 (team): is on the way
14:16 ping P2 (team): is on the way
14:20 kill P1 killed P6 (assist P2)
14:23 kill P8 killed P2 (assist P6; shutdown of 5-kill streak)
14:29 ping P5 (team): is on the way
14:31 kill P7 killed P1 (assist P6,P10)
14:36 kill P4 killed P9 (assist P5)
14:39 share P5 (team): Wait For Ezreal Barrier - 157s
14:40 share P9 (team): Sejuani used R - Glacial Prison
14:43 ping P10 (team): is on the way
14:53 ping P2 (team): is asking for assistance
14:53 ping P1 (team): signals enemy has vision here
14:54 ping P2 (team): is asking for assistance
14:55 share P2 (team): Rift Herald - Spawning in 0:05
15:02 ping P10 (team): signals that enemies are missing
15:02 ping P7 (team): signals that enemies are missing
15:02 ping P10 (team): signals that enemies are missing
15:02 ping P5 (team): is asking for assistance
15:04 ping P10 (team): is on the way
15:05 ping P10 (team): signals that enemies are missing
15:07 share P9 (team): Sejuani R
15:07 ping P2 (team): is on the way
15:08 ping P2 (team): is on the way
15:09 building blue P4 destroyed red bot outer tower
15:14 ping P10 (team): is on the way
15:19 ping P10 (team): signals enemy has vision here
15:22 ping P5 (team): is on the way
15:25 ping P7 (team): signals to retreat
15:25 ping P10 (team): is asking for assistance
15:25 ping P7 (team): signals to retreat
15:29 kill P2 killed P10 (assist P3,P5)
15:33 kill P3 killed P9 (assist P5)
15:36 ping P2 (team): is on the way
15:41 ping P2 (team): signals enemy has vision here
15:44 ping P5 (team): has targeted the Crimson Raptor (100%)
15:46 ping P5 (team): is on the way
15:52 share P10 (team): Sejuani used Flash
16:01 ping P10 (team): signals that enemies are missing
16:07 kill P5 killed P7
16:11 ping P1 (team): has targeted P6 - (Yorick)
16:13 building blue P4 destroyed red mid outer tower
16:19 share P10 (team): Ezreal used Flash
16:27 ping P2 (team): is on the way
16:28 ping P10 (team): signals to retreat
16:30 ping P10 (team): signals that enemies are missing
16:31 ping P10 (team): signals that enemies are missing
16:33 ping P10 (team): is on the way
16:34 ping P2 (team): is on the way
16:34 ping P10 (team): signals to all in
16:35 kill P2 killed P9 (assist P5)
16:36 ping P8 (team): is on the way
16:38 ping P10 (team): signals that enemies are missing
16:57 ping P2 (team): is on the way
17:00 ping P5 (team): signals to retreat
17:07 kill P7 killed P4 (assist P10)
17:10 kill P2 killed P7 (assist P4)
17:11 kill P10 killed P2 (assist P7; shutdown of 3-kill streak)
17:13 share P2 (team): Sejuani - Alive
17:23 share P5 (team): Quinn - Respawning in 27s
17:26 share P8 (team): Ocean Drake - Spawning in 0:12
17:26 ping P10 (team): is on the way
17:28 share P2 (team): Lee Sin used Flash
17:28 share P2 (team): Lee Sin used Primal Smite
17:30 share P2 (team): Maokai used R - Nature's Grasp
17:30 share P2 (team): Maokai used Exhaust
17:36 ping P10 (team): is on the way
17:36 ping P9 (team): is on the way
17:37 ping P10 (team): is on the way
17:38 share P10 (team): Wait For R - 83s
17:41 ping P2 (team): signals that enemies are missing
17:48 ping P7 (team): is on the way
17:49 ping P7 (team): is on the way
17:51 kill P9 killed P3 (assist P8,P10)
17:53 ping P7 (team): is on the way
17:53 ping P2 (team): signals that enemies are missing
17:54 ping P10 (team): is on the way
17:54 ping P2 (team): signals to all in
17:56 ping P2 (team): signals to all in
18:03 ping P1 (team): is on the way
18:06 ping P3 (team): has targeted P9 - (Yunara)
18:06 ping P1 (team): is on the way
18:06 ping P3 (team): has targeted P9 - (Yunara)
18:13 objective red P9 took Ocean dragon (assist P7,P8,P10)
18:17 ping P1 (team): is on the way
18:17 kill P6 killed P5 (assist P7,P8,P9,P10)
18:19 ping P1 (team): is on the way
18:21 ping P1 (team): is on the way
18:21 ping P8 (team): has targeted the Honeyfruit (100%)
18:22 ping P1 (team): is on the way
18:24 kill P2 killed P7 (assist P1,P4,P5)
18:25 kill P2 killed P10 (assist P1,P4,P5; double kill)
18:28 ping P1 (team): is asking for assistance
18:29 ping P1 (team): is on the way
18:29 ping P10 (team): signals to be cautious
18:31 ping P2 (team): is on the way
18:32 ping P1 (team): is on the way
18:32 ping P10 (team): signals to be cautious
18:34 ping P2 (team): is on the way
18:34 ping P1 (team): is on the way
18:35 ping P10 (team): signals that enemies are missing
18:35 ping P1 (team): is on the way
18:49 ping P2 (team): is on the way
18:51 share P2 (team): Wait For E - 4s
19:03 ping P10 (team): signals that enemies are missing
19:09 building blue P3 destroyed red top outer tower
19:13 share P6 (team): Wait For R - 73s
19:13 ping P7 (team): is on the way
19:21 ping P5 (team): is on the way
19:21 kill P1 killed P7
19:22 share P5 (team): Maokai - Alive
19:22 ping P10 (team): is on the way
19:25 ping P5 (team): is on the way
19:27 ping P5 (team): is on the way
19:27 ping P10 (team): is on the way
19:34 share P7 (team): Sylas used Flash
19:37 ping P2 (team): is on the way
19:41 kill P3 killed P6 (assist P5)
19:43 kill P2 killed P9 (assist P3,P5)
19:45 kill P2 killed P10 (assist P3,P4,P5; double kill)
19:45 objective None ? took Herald
19:49 share P5 (team): Quinn - Alive
19:51 share P5 (team): Baron Nashor - Spawning in 0:09
19:52 ping P4 (team): is on the way
19:53 ping P5 (team): is on the way
19:55 ping P2 (team): is on the way
19:58 share P6 (team): Sejuani used Exhaust
19:59 share P6 (team): Yone used R - Fate Sealed
19:59 ping P4 (team): is on the way
20:02 ping P10 (team): signals that enemies are missing
20:05 share P8 (team): Unleashed Teleport - Ready
20:06 share P2 (team): Lee Sin - Alive
20:08 share P2 (team): Lee Sin - Alive
20:08 ping P2 (team): is asking for assistance
20:15 objective blue P2 took Baron (assist P3,P4,P5)
20:16 share P8 (team): Ocean Drake - Spawning in 2:57
20:20 ping P2 (team): is asking for assistance
20:20 ping P1 (team): is on the way
20:22 ping P2 (team): is asking for assistance
20:22 ping P1 (team): is on the way
20:24 ping P2 (team): is on the way
20:29 kill P2 killed P7 (assist P1)
20:33 chat P7 [All] #333: ?????
20:40 chat P7 [All] #334: am i walking on wards everywhere I go?
20:40 ping P10 (team): signals to be cautious
20:43 chat P7 [All] #336: holy fuck
20:47 chat P2 [All] #337: nah
20:49 chat P2 [All] #338: its obvious
20:56 ping P1 (team): is on the way
20:58 ping P2 (team): signals enemy has vision here
21:00 chat P7 [All] #341: i spawned as u killed baron
21:01 ping P8 (team): signals that enemies are missing
21:04 chat P7 [All] #343: how is that obvious
21:09 chat P7 [All] #344: the timings off
21:13 ping P2 (team): is on the way
21:13 ping P1 (team): has targeted P8 - (Swain)
21:17 ping P10 (team): is on the way
21:22 kill P1 killed P7 (assist P2)
21:24 ping P10 (team): signals to be cautious
21:29 announcement: Objective Bounties are available soon
21:32 kill P3 killed P6
21:48 building blue P1 destroyed red bot inner tower
21:50 building blue P3 destroyed red top inner tower
21:56 ping P1 (team): signals enemy has vision here
22:00 ping P10 (team): signals to be cautious
22:00 building blue P4 destroyed red mid inner tower
22:05 ping P2 (team): signals to be cautious
22:05 ping P10 (team): signals enemy has vision here
22:07 share P5 (team): Yunara used R - Transcend One's Self
22:07 kill P7 killed P3
22:08 ping P2 (team): signals to be cautious
22:10 ping P1 (team): signals enemy has vision here
22:23 ping P7 (team): signals that enemies are missing
22:27 share P1 (team): Ocean Drake - Spawning in 0:46
22:30 ping P2 (team): is on the way
22:30 share P4 (team): Ocean Drake - Spawning in 0:43
22:31 ping P10 (team): signals enemy has vision here
22:33 ping P7 (team): is asking for assistance
22:38 ping P10 (team): is on the way
22:39 ping P4 (team): signals enemy has vision here
22:39 ping P1 (team): signals enemy has vision here
22:41 share P8 (team): Wait For R - 36s
22:42 ping P1 (team): signals enemy has vision here
22:42 ping P2 (team): signals to be cautious
22:42 share P8 (team): Ocean Drake - Spawning in 0:31
22:44 share P8 (team): Ocean Drake - Spawning in 0:29
22:44 share P5 (team): Ocean Drake - Spawning in 0:29
22:45 ping P10 (team): is on the way
22:48 share P5 (team): Quinn - Alive
22:50 share P5 (team): Ocean Drake - Spawning in 0:23
22:52 ping P7 (team): wants to push forward
22:54 ping P7 (team): wants to push forward
22:54 ping P7 (team): is on the way
22:58 ping P10 (team): signals enemy has vision here
23:02 ping P7 (team): signals to retreat
23:02 ping P1 (team): is on the way
23:08 ping P2 (team): is on the way
23:11 ping P10 (team): signals that enemies are missing
23:11 ping P1 (team): signals enemy has vision here
23:19 ping P2 (team): is on the way
23:26 objective blue P2 took Ocean dragon (assist P4)
23:30 ping P10 (team): signals that enemies are missing
23:32 ping P10 (team): signals enemy has vision here
23:32 ping P7 (team): is on the way
23:33 ping P10 (team): signals that enemies are missing
23:33 ping P1 (team): is on the way
23:35 ping P1 (team): is on the way
23:37 building red P6 destroyed blue top outer tower
23:39 ping P2 (team): is on the way
23:41 ping P2 (team): is on the way
23:43 kill P3 killed P9 (assist P2,P5)
23:50 share P5 (team): Quinn - Alive
23:50 ping P10 (team): is asking for assistance
23:50 ping P7 (team): is on the way
23:52 ping P2 (team): is on the way
23:53 kill P1 killed P8
23:54 kill P7 killed P1 (assist P8; shutdown of 3-kill streak)
23:57 ping P1 (team): signals enemy has vision here
24:06 ping P2 (team): signals to be cautious
24:06 share P2 (team): Yorick - Alive
24:07 share P2 (team): Yorick - Alive
24:09 share P1 (team): Lee Sin used R - Dragon's Rage
24:11 share P1 (team): Lee Sin used R - Dragon's Rage
24:13 building blue P4 destroyed red mid base tower
24:14 ping P2 (team): signals that enemies are missing
24:18 share P5 (team): Yorick used Unleashed Teleport
24:21 ping P1 (team): signals to be cautious
24:21 building blue P3 destroyed red mid inhibitor
24:22 ping P2 (team): signals that enemies are missing
24:25 share P6 (team): Quinn used Flash
24:27 ping P5 (team): has targeted the Murk Wolf (100%)
24:31 ping P2 (team): is on the way
24:32 ping P4 (team): signals enemy has vision here
24:38 kill P3 killed P7 (assist P4,P5)
24:43 ping P4 (team): signals enemy has vision here
24:43 ping P1 (team): signals enemy has vision here
25:12 ping P1 (team): is on the way
25:13 ping P1 (team): has targeted the Inhibitor Turret (Plating 4/5)
25:14 ping P1 (team): has targeted the Inhibitor Turret (Plating 2/5)
25:35 ping P7 (team): is on the way
25:39 ping P4 (team): signals to retreat
25:43 kill P7 killed P3 (assist P9,P10)
25:51 ping P1 (team): signals enemy has vision here
25:52 ping P9 (team): is asking for assistance
26:00 ping P9 (team): is asking for assistance
26:00 ping P9 (team): wants to push forward
26:00 share P5 (team): Baron Nashor - Spawning in 0:15
26:08 ping P1 (team): is on the way
26:10 share P2 (team): Baron Nashor - Spawning in 0:06
26:10 ping P1 (team): is on the way
26:15 ping P1 (team): signals to all in
26:27 ping P1 (team): is on the way
26:28 ping P1 (team): is on the way
26:28 share P1 (team): R - Ready (Maokai)
26:40 ping P1 (team): is on the way
26:46 ping P1 (team): is on the way
26:50 ping P2 (team): is on the way
26:55 ping P8 (team): has targeted P5 - (Sejuani)
26:56 ping P8 (team): has targeted P5 - (Sejuani)
27:01 kill P9 killed P3 (assist P7,P8,P10)
27:04 ping P1 (team): signals to be cautious
27:08 ping P9 (team): wants to push forward
27:10 ping P1 (team): is on the way
27:12 ping P9 (team): is asking for assistance
27:12 share P1 (team): Wait For R - 5s
27:22 ping P7 (team): is on the way
27:26 ping P1 (team): is on the way
27:30 kill P2 killed P9
27:33 ping P7 (team): is asking for assistance
27:33 ping P1 (team): is on the way
27:34 ping P7 (team): signals that enemies are missing
27:34 share P5 (team): Ocean Drake - Spawning in 0:52
27:34 ping P4 (team): is on the way
27:34 ping P1 (team): is on the way
27:36 ping P2 (team): is on the way
27:37 ping P10 (team): signals to retreat
27:42 share P8 (team): Ocean Drake - Spawning in 0:44
27:50 ping P2 (team): is asking for assistance
27:52 share P2 (team): Lee Sin - Alive
27:56 objective blue P2 took Baron (assist P1,P4,P5)
27:57 ping P10 (team): signals enemy has vision here
27:59 ping P1 (team): signals enemy has vision here
28:01 share P4 (team): Ocean Drake - Spawning in 0:26
28:03 ping P1 (team): is on the way
28:10 share P7 (team): Ocean Drake - Spawning in 0:16
28:10 share P6 (team): Wait For R - 66s
28:18 share P8 (team): Wait For R - 36s
28:21 ping P1 (team): has targeted P8 - (Swain)
28:23 ping P2 (team): is asking for assistance
28:28 kill P2 killed P8
28:30 ping P1 (team): is on the way
28:31 ping P1 (team): is on the way
28:34 share P5 (team): Ocean Drake - Alive
28:38 ping P1 (team): is on the way
28:39 ping P10 (team): signals that enemies are missing
28:40 ping P8 (team): signals that enemies are missing
28:40 ping P8 (team): is asking for assistance
28:42 ping P8 (team): is asking for assistance
28:43 objective blue P2 took Ocean dragon (assist P4,P5)
28:45 kill P7 killed P3 (assist P6,P9,P10)
28:53 ping P1 (team): is on the way
28:57 ping P10 (team): is on the way
29:01 ping P5 (team): has targeted the Gromp (74%)
29:07 chat P7 [All] #494: EVERYONE HAVIN A FIELD DAY IN MY JG
29:11 chat P7 [All] #495: ENJOY THE COOKIES MAN
29:17 chat P2 [All] #496: first time?
29:21 ping P10 (team): is on the way
29:23 ping P10 (team): is on the way
29:24 ping P10 (team): is on the way
29:24 share P2 (team): Yone - Respawning in 19s
29:24 ping P1 (team): is asking for assistance
29:25 ping P1 (team): wants to push forward
29:25 ping P8 (team): is on the way
29:26 ping P1 (team): wants to push forward
29:31 ping P10 (team): is on the way
29:35 ping P1 (team): is asking for assistance
29:37 ping P1 (team): is asking for assistance
29:42 ping P8 (team): signals to be cautious
29:54 ping P10 (team): is on the way
29:54 ping P1 (team): has targeted the Inhibitor Turret (Plating 4/5)
29:56 ping P10 (team): is on the way
29:57 ping P1 (team): signals to be cautious
29:59 ping P1 (team): wants to push forward
30:01 ping P1 (team): signals to be cautious
30:01 ping P1 (team): signals P5 - (Sejuani) to fall back
30:09 share P7 (team): Quinn used Flash
30:10 share P7 (team): Quinn used Flash
30:10 share P10 (team): Quinn used Flash
30:18 ping P10 (team): has targeted P2 - (Quinn)
30:19 kill P1 killed P9 (assist P2)
30:19 kill P3 killed P7 (assist P2)
30:20 ping P10 (team): has targeted P2 - (Quinn)
30:20 building blue P4 destroyed red bot base tower
30:22 ping P10 (team): has targeted P2 - (Quinn)
30:22 ping P10 (team): signals that enemies are missing
30:24 ping P10 (team): signals that enemies are missing
30:24 kill P1 killed P10 (assist P2,P3,P5; double kill)
30:32 kill P5 killed P8 (assist P1,P2,P4)
30:35 building blue P3 destroyed red mid inhibitor
30:35 kill P3 killed P6
30:39 chat P5 [All] #531: gg
30:44 building blue P1 destroyed red bot inhibitor
30:44 building blue P3 destroyed red mid nexus tower
30:45 chat P7 [All] #534: ggs
30:46 P9 disconnected (at game end)
30:46 building blue P5 destroyed red mid nexus tower
30:50 P4 disconnected (at game end)
30:51 P10 disconnected (at game end)

Task for game 5660323725: judge each of its 14 chat lines (#153, #333, #334, #336, #337, #338, #341, #343, #344, #494, #495, #496, #531, #534). Output one JSON line per chat line, with "game": 5660323725.


Now output the JSON Lines for all 59 chat lines above, game by game, and nothing else.
