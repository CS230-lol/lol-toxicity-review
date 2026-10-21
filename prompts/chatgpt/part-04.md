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

## Games in this message (6 games, 97 chat lines)

### Game 5659150773

Game: queue Solo. Roster:
P1 blue TOP Darius PLATINUM IV
P2 blue JUNGLE Sejuani GOLD IV
P3 blue MIDDLE Fizz GOLD II
P4 blue BOTTOM Ashe GOLD II
P5 blue UTILITY Leona GOLD II
P6 red TOP Malphite GOLD III
P7 red JUNGLE Amumu GOLD II
P8 red MIDDLE Ahri GOLD II
P9 red BOTTOM Karma GOLD II
P10 red UTILITY Sona GOLD II

Events:
01:01 ping P9 (team): is on the way
01:11 share P5 (team): E - Not learned yet
01:50 ping P3 (team): signals that enemies are missing
02:00 kill P10 killed P4 (assist P9; first blood)
02:03 share P4 (team): Karma used Flash
02:04 share P4 (team): Karma used Flash
02:05 ping P9 (team): signals P10 - (Sona) to fall back
02:05 share P4 (team): Sona used Exhaust
02:40 ping P10 (team): signals to retreat
02:41 ping P10 (team): wants to push forward
02:46 share P6 (team): Darius used Flash
02:47 share P6 (team): Darius used Flash
02:52 kill P1 killed P6
03:08 ping P2 (team): is asking for assistance
03:13 share P5 (team): Dragon - Spawning in 1:47
03:16 ping P10 (team): signals that enemies are missing
03:17 ping P10 (team): signals to retreat
03:20 ping P10 (team): signals to retreat
03:24 ping P3 (team): signals that enemies are missing
03:26 ping P7 (team): signals that enemies are missing
03:26 ping P3 (team): signals enemy has vision here
03:32 ping P7 (team): signals enemy has vision here
03:48 ping P3 (team): signals that enemies are missing
03:49 ping P3 (team): signals that enemies are missing
03:52 kill P6 killed P1 (assist P7)
03:55 ping P8 (team): signals that enemies are missing
03:55 share P5 (team): Amumu - Alive
03:56 ping P8 (team): signals that enemies are missing
04:21 ping P5 (team): signals to retreat
04:32 kill P10 killed P4 (assist P9)
04:42 ping P8 (team): signals to be cautious
04:43 ping P8 (team): signals to be cautious
04:44 ping P8 (team): signals that enemies are missing
04:45 ping P8 (team): signals that enemies are missing
04:49 ping P8 (team): signals to be cautious
04:50 ping P8 (team): signals to be cautious
04:51 ping P8 (team): signals to be cautious
04:52 ping P7 (team): signals that enemies are missing
05:04 kill P3 killed P10
05:05 ping P7 (team): signals that enemies are missing
05:07 ping P7 (team): signals to retreat
05:09 kill P9 killed P3 (assist P10)
05:16 ping P3 (team): is defending the Outer Turret (Plating 5/5)
05:18 chat P9 [All] #43: SIT DOWN DOG
05:19 share P3 (team): Karma Flash
05:20 share P3 (team): Sona Flash
05:26 ping P7 (team): has targeted P1 - (Darius)
05:30 chat P3 [All] #47: lol
05:30 ping P7 (team): has targeted P1 - (Darius)
05:36 ping P8 (team): is on the way
05:37 ping P5 (team): signals enemy has vision here
05:38 ping P3 (team): signals that enemies are missing
05:40 ping P3 (team): signals that enemies are missing
05:41 ping P3 (team): signals enemy has vision here
05:41 ping P5 (team): signals enemy has vision here
05:41 kill P1 killed P7
05:42 kill P6 killed P1 (assist P7)
05:46 chat P1 [All] #57: you suck mumu
05:48 objective blue P2 took Ocean dragon (assist P5)
05:49 ping P3 (team): signals that enemies are missing
05:55 ping P10 (team): signals to retreat
05:56 ping P5 (team): is on the way
05:57 chat P1 [All] #62: literally been top side for the last 5 minutes no wonder why you cant climb
06:09 ping P5 (team): signals to retreat
06:10 ping P2 (team): signals to all in
06:13 chat P7 [All] #65: someones mad ah oh
06:14 share P5 (team): Wait For E - 4s
06:16 chat P1 [All] #67: keep coming top
06:19 share P2 (team): Karma used Heal
06:20 ping P8 (team): signals that enemies are missing
06:21 ping P10 (team): is asking for vision
06:22 ping P8 (team): is on the way
06:23 ping P3 (team): signals that enemies are missing
06:27 ping P5 (team): signals to retreat
06:29 chat P7 [All] #74: top its done nub
06:29 ping P8 (team): signals to be cautious
06:30 ping P8 (team): signals to be cautious
06:33 ping P8 (team): is on the way
06:36 kill P2 killed P9 (assist P4,P5)
06:37 ping P9 (team): is asking for assistance
06:39 ping P8 (team): is on the way
06:41 kill P4 killed P10 (assist P2,P5)
06:42 kill P8 killed P4 (assist P10)
06:47 kill P8 killed P5 (assist P10; double kill)
06:50 ping P3 (team): is on the way
06:54 kill P8 killed P2 (assist P7,P10; triple kill)
06:57 ping P7 (team): signals that enemies are missing
07:06 ping P8 (team): signals to be cautious
07:07 chat P9 [All] #88: fedding my ahri
07:09 chat P9 [All] #89: lmao
08:20 ping P8 (team): signals that enemies are missing
08:23 ping P8 (team): signals that enemies are missing
08:24 ping P5 (team): signals to retreat
08:25 ping P8 (team): is asking for assistance
08:28 share P6 (team): Sejuani used R - Glacial Prison
08:31 chat P6 [All] #95: ?
08:32 ping P7 (team): signals that enemies are missing
08:41 ping P3 (team): signals that enemies are missing
08:42 ping P3 (team): signals that enemies are missing
08:44 ping P8 (team): signals that enemies are missing
08:44 objective blue P2 took Voidgrubs
08:55 ping P4 (team): is on the way
08:56 objective blue P2 took Voidgrubs
09:01 kill P3 killed P8 (assist P4; shutdown of 3-kill streak)
09:09 kill P6 killed P2 (assist P7)
09:18 kill P7 killed P1 (assist P6)
09:20 ping P8 (team): signals to retreat
09:20 ping P10 (team): is on the way
09:21 ping P8 (team): signals to retreat
09:22 ping P8 (team): signals to retreat
09:22 ping P9 (team): is on the way
09:22 ping P8 (team): signals to retreat
09:23 chat P7 [All] #112: nub
09:24 ping P5 (team): is on the way
09:25 ping P3 (team): is on the way
09:25 ping P5 (team): is on the way
09:26 ping P4 (team): is on the way
09:27 share P5 (team): R - Not learned yet
09:34 chat P7 [All] #118: ur doom dar
09:36 ping P8 (team): is on the way
09:37 ping P5 (team): signals to retreat
09:39 ping P8 (team): is on the way
09:46 ping P5 (team): signals to retreat
09:52 ping P7 (team): signals to retreat
09:53 ping P3 (team): signals P4 - (Ashe) to fall back
09:54 ping P3 (team): signals P4 - (Ashe) to fall back
09:59 kill P1 killed P6 (shutdown of 3-kill streak)
10:01 share P6 (team): Darius used R - Noxian Guillotine
10:03 share P6 (team): Darius Unleashed Teleport
10:03 share P5 (team): R - Not learned yet
10:04 share P6 (team): Darius Unleashed Teleport
10:08 ping P5 (team): has targeted P7 - (Amumu)
10:15 ping P3 (team): signals to be cautious
10:21 kill P8 killed P4 (assist P7,P9,P10)
10:24 kill P5 killed P7 (assist P4)
10:25 ping P7 (team): has targeted P5 - (Leona)
10:26 ping P7 (team): has targeted P5 - (Leona)
10:27 kill P4 killed P10
10:27 kill P8 killed P5 (assist P7,P9,P10; double kill)
10:35 ping P8 (team): signals to be cautious
10:45 kill P3 killed P9
10:54 ping P3 (team): is on the way
10:57 share P2 (team): Smite - 20s - 1000 True Damage
11:04 ping P6 (team): signals that enemies are missing
11:04 share P2 (team): Smite - 12s - 1000 True Damage
11:05 share P2 (team): Smite - 11s - 1000 True Damage
11:09 ping P10 (team): signals to retreat
11:10 ping P3 (team): has targeted the Chemtech Drake (34%)
11:11 ping P8 (team): signals that enemies are missing
11:12 ping P7 (team): signals to retreat
11:13 ping P8 (team): signals to be cautious
11:14 ping P7 (team): signals to retreat
11:17 objective blue P2 took Chemtech dragon (assist P3,P4)
11:24 ping P8 (team): signals that enemies are missing
11:26 ping P5 (team): signals enemy has vision here
11:28 ping P5 (team): signals enemy has vision here
11:47 ping P5 (team): is on the way
12:02 ping P5 (team): is on the way
12:09 kill P8 killed P3
12:14 kill P10 killed P4 (assist P9)
12:36 kill P7 killed P5 (assist P9,P10)
12:42 ping P8 (team): signals that enemies are missing
12:59 kill P1 killed P6 (assist P2)
13:05 ping P7 (team): has targeted P4 - (Ashe)
13:07 kill P9 killed P4 (assist P7,P10)
13:16 ping P7 (team): signals to retreat
13:18 objective blue P2 took Voidgrubs
13:23 ping P10 (team): signals to retreat
13:27 ping P7 (team): signals to retreat
13:33 ping P5 (team): signals enemy has vision here
13:36 ping P4 (team): is on the way
13:37 ping P4 (team): is on the way
13:38 ping P4 (team): is on the way
13:39 ping P4 (team): is on the way
13:42 ping P4 (team): has targeted P9 - (Karma)
13:46 ping P8 (team): is on the way
13:50 ping P3 (team): signals that enemies are missing
13:50 ping P3 (team): signals to be cautious
13:51 ping P3 (team): signals that enemies are missing
13:52 P2 has hit a new milestone on Ice Picks: 1,520!
13:56 ping P8 (team): is on the way
13:56 ping P3 (team): signals to be cautious
13:57 ping P8 (team): is on the way
13:59 kill P1 killed P7 (assist P2)
14:05 kill P8 killed P1 (assist P6,P7; shutdown of 3-kill streak)
14:13 share P8 (team): Wait For R - 27s
14:14 ping P3 (team): is on the way
14:15 ping P7 (team): signals that enemies are missing
14:15 ping P8 (team): signals to be cautious
14:16 ping P7 (team): signals to retreat
14:17 ping P8 (team): signals to be cautious
14:18 ping P3 (team): is on the way
14:19 ping P8 (team): signals that enemies are missing
14:24 ping P8 (team): signals that enemies are missing
14:24 building blue minions destroyed red top outer tower
14:26 ping P7 (team): signals that enemies are missing
14:31 ping P8 (team): has targeted P3 - (Fizz)
14:37 ping P8 (team): signals that enemies are missing
14:38 ping P8 (team): signals to be cautious
14:39 ping P8 (team): signals to be cautious
14:42 ping P7 (team): signals that enemies are missing
14:42 ping P8 (team): signals that enemies are missing
14:43 ping P8 (team): signals that enemies are missing
14:44 ping P3 (team): is on the way
14:45 ping P8 (team): signals to be cautious
14:46 ping P3 (team): is on the way
14:47 ping P8 (team): signals to be cautious
14:47 ping P3 (team): is on the way
14:47 ping P8 (team): signals to be cautious
14:48 ping P10 (team): wants to push forward
14:51 ping P7 (team): signals that enemies are missing
14:59 kill P1 killed P6 (assist P2)
15:02 ping P8 (team): is on the way
15:04 kill P3 killed P10 (assist P5)
15:08 kill P8 killed P3 (assist P9,P10)
15:12 ping P5 (team): signals to retreat
15:13 kill P8 killed P5 (assist P9,P10; double kill)
15:33 ping P6 (team): signals to retreat
15:34 ping P6 (team): signals to retreat
15:34 ping P8 (team): signals to be cautious
15:35 ping P8 (team): signals to be cautious
15:36 share P6 (team): Darius - Alive
15:41 ping P10 (team): signals to all in
15:43 kill P1 killed P7 (assist P2)
15:45 ping P7 (team): signals to retreat
15:55 share P4 (team): Ahri used Flash
15:56 share P8 (team): Ashe used Flash
15:58 share P4 (team): Ahri Ignite
16:03 ping P8 (team): is on the way
16:10 share P2 (team): Cloud Drake - Spawning in 0:08
16:14 share P3 (team): Cloud Drake - Spawning in 0:03
16:17 ping P2 (team): is on the way
16:19 ping P7 (team): has targeted the Cloud Drake (100%)
16:19 ping P2 (team): is asking for assistance
16:20 ping P8 (team): is on the way
16:21 ping P8 (team): is on the way
16:22 share P8 (team): Wait For R - 11s
16:28 ping P8 (team): is on the way
16:29 ping P7 (team): signals that enemies are missing
16:36 kill P3 killed P10
16:40 ping P7 (team): has targeted the Cloud Drake (38%)
16:42 ping P5 (team): signals to retreat
16:44 objective blue P2 took Cloud dragon
16:46 ping P3 (team): is on the way
16:46 kill P9 killed P5 (assist P8)
17:01 building blue P3 destroyed red mid outer tower
17:04 ping P10 (team): signals to retreat
17:07 building red P8 destroyed blue bot outer tower
17:23 ping P8 (team): is on the way
17:28 kill P10 killed P3 (assist P7)
17:29 ping P5 (team): signals enemy has vision here
17:30 ping P5 (team): signals enemy has vision here
17:38 ping P6 (team): is on the way
17:56 kill P7 killed P1 (assist P6,P9,P10)
17:59 ping P8 (team): signals that enemies are missing
18:00 ping P8 (team): is asking for vision
18:02 ping P8 (team): signals that enemies are missing
18:03 ping P8 (team): signals that enemies are missing
18:12 ping P3 (team): is on the way
18:13 ping P3 (team): is defending the Inner Turret (Plating 5/5)
18:14 ping P3 (team): is defending the Outer Turret (Plating 2/5)
18:15 ping P7 (team): has targeted the Rift Herald (96%)
18:18 ping P7 (team): has targeted the Rift Herald (76%)
18:19 ping P2 (team): wants to push forward
18:20 ping P2 (team): signals to retreat
18:21 ping P2 (team): signals to retreat
18:22 ping P2 (team): signals to retreat
18:23 share P7 (team): Smite - 55s - 1400 True Damage
18:24 share P7 (team): Smite - 55s - 1400 True Damage
18:24 share P7 (team): Smite - 54s - 1400 True Damage
18:25 building red P6 destroyed blue top outer tower
18:31 objective red P7 took Herald (assist P8,P10)
18:45 ping P8 (team): signals that enemies are missing
18:45 ping P3 (team): signals to be cautious
18:47 ping P7 (team): has targeted P2 - (Sejuani)
18:49 ping P3 (team): signals to be cautious
18:53 kill P1 killed P9 (assist P2,P4,P5)
18:54 building blue P3 destroyed red bot outer tower
18:59 ping P8 (team): signals to be cautious
19:02 ping P7 (team): has targeted P5 - (Leona)
19:02 kill P1 killed P10 (assist P2,P4,P5; double kill)
19:04 ping P7 (team): has targeted P5 - (Leona)
19:04 ping P2 (team): is on the way
19:08 ping P8 (team): signals to be cautious
19:13 ping P8 (team): is on the way
19:14 ping P8 (team): is on the way
19:15 ping P4 (team): signals to retreat
19:16 ping P4 (team): signals to retreat
19:17 ping P4 (team): signals to retreat
19:24 kill P7 killed P5 (assist P6)
19:27 kill P2 killed P7 (assist P1,P5)
19:35 building blue P3 destroyed red bot inner tower
19:36 kill P8 killed P2 (assist P6,P7)
19:45 ping P7 (team): signals to retreat
19:45 kill P1 killed P6
19:47 ping P7 (team): signals to retreat
19:48 ping P7 (team): signals to retreat
19:51 ping P7 (team): signals that enemies are missing
19:53 kill P4 killed P8 (assist P1; shutdown of 7-kill streak)
19:55 ping P7 (team): signals that enemies are missing
20:02 building blue P1 destroyed red mid inner tower
20:28 ping P5 (team): signals to retreat
20:29 ping P2 (team): is on the way
20:40 chat P1 [All] #303: this is probably the easiest game im going to play all year to be honest
20:45 ping P2 (team): is asking for assistance
20:51 share P3 (team): Cloud Drake - Spawning in 0:53
21:05 ping P3 (team): is asking for assistance
21:16 objective blue P2 took Baron (assist P1,P4,P5)
21:18 ping P3 (team): is asking for vision
21:21 ping P7 (team): has targeted the Blue Sentinel (58%)
21:22 ping P3 (team): is asking for assistance
21:25 ping P2 (team): is on the way
21:30 ping P2 (team): is on the way
21:32 ping P3 (team): signals enemy has vision here
21:33 ping P8 (team): signals to retreat
21:44 P7 has hit a new milestone on Support Group: 2m 25s!
21:52 P7 has hit a new milestone on Forever Alone: 10,504!
21:52 kill P1 killed P7 (assist P2,P3,P4,P5)
21:54 kill P6 killed P2 (assist P7,P8,P9,P10)
21:54 ping P7 (team): signals to retreat
21:58 kill P1 killed P10 (assist P3,P5; double kill)
22:00 ping P7 (team): has targeted P3 - (Fizz)
22:08 kill P1 killed P9 (assist P5; triple kill)
22:09 ping P5 (team): signals to retreat
22:09 building red minions destroyed blue top inner tower
22:11 ping P3 (team): signals to all in
22:11 kill P8 killed P5 (assist P6,P9)
22:12 ping P3 (team): signals to all in
22:13 ping P9 (team): is asking for assistance
22:14 ping P9 (team): signals to all in
22:14 ping P8 (team): signals that enemies are missing
22:19 ping P6 (team): is on the way
22:22 ping P4 (team): signals enemy has vision here
22:28 ping P8 (team): is on the way
22:35 ping P3 (team): is on the way
22:37 ping P10 (team): is on the way
22:55 kill P1 killed P6 (assist P2,P3,P4)
23:05 kill P1 killed P7 (assist P2,P3; double kill)
23:06 ping P7 (team): signals to retreat
23:08 ping P8 (team): has targeted P3 - (Fizz)
23:09 kill P1 killed P8 (assist P3; triple kill)
23:10 ping P7 (team): signals to retreat
23:11 ping P7 (team): signals to retreat
23:12 ping P7 (team): signals that enemies are missing
23:31 kill P1 killed P9
23:33 ping P7 (team): signals to retreat
23:33 kill P1 killed P10 (double kill)
23:35 ping P7 (team): signals that enemies are missing
23:37 objective blue P2 took Cloud dragon
23:37 objective blue team claimed dragon soul
23:42 building blue P3 destroyed red bot base tower
23:48 building blue P3 destroyed red bot inhibitor
23:53 chat P2 [All] #352: how you guys in gold with your team comp
24:01 kill P1 killed P7 (assist P2,P5)
24:02 ping P7 (team): has targeted P1 - (Darius)
24:03 ping P7 (team): signals that enemies are missing
24:04 chat P8 [All] #356: surprised us with that karma adc
24:10 building blue P1 destroyed red mid base tower
24:13 chat P3 [All] #358: karma
24:14 chat P3 [All] #359: st
24:15 chat P3 [All] #360: down
24:15 ping P5 (team): signals to retreat
24:15 announcement: Objective Bounties are available soon
24:16 chat P3 [All] #363: dog
24:22 building blue P4 destroyed red top inner tower
24:22 building blue P2 destroyed red mid inhibitor
24:23 chat P8 [All] #366: lol right
24:32 chat P2 [All] #367: well you couuld be this leo with
24:38 ping P5 (team): signals to retreat
24:38 kill P8 killed P3 (assist P6,P9,P10)
24:40 chat P2 [All] #370: with armro
24:46 ping P6 (team): is on the way
24:49 chat P2 [All] #372: or fzz with armor
24:56 building red P10 destroyed blue mid outer tower
25:07 ping P7 (team): signals to retreat
25:07 ping P8 (team): signals to be cautious
25:07 ping P7 (team): signals to retreat
25:08 ping P8 (team): signals to be cautious
25:21 building blue minions destroyed red mid nexus tower
25:21 kill P2 killed P9 (assist P4)
25:22 ping P7 (team): has targeted P1 - (Darius)
25:24 kill P1 killed P8 (assist P5)
25:26 kill P1 killed P7 (assist P2,P4,P5; double kill)
25:28 kill P1 killed P10 (assist P2,P4,P5; triple kill)
25:33 chat P5 [All] #384: gg
25:42 share P7 (team): Darius - Alive
25:44 P2 has hit a new milestone on Frozen Dinner: 106,079!
25:47 kill P4 killed P6 (assist P1,P2,P5)
25:52 P3 disconnected (at game end)
25:52 P6 disconnected (at game end)

Task for game 5659150773: judge each of its 24 chat lines (#43, #47, #57, #62, #65, #67, #74, #88, #89, #95, #112, #118, #303, #352, #356, #358, #359, #360, #363, #366, #367, #370, #372, #384). Output one JSON line per chat line, with "game": 5659150773.


### Game 5659886675

Game: queue Solo. Roster:
P1 blue TOP Jayce GOLD III
P2 blue JUNGLE Nocturne GOLD III
P3 blue MIDDLE Viktor GOLD III
P4 blue BOTTOM Yunara GOLD IV
P5 blue UTILITY Braum GOLD IV
P6 red TOP Gnar GOLD III
P7 red JUNGLE Lillia GOLD III
P8 red MIDDLE Hwei GOLD III
P9 red BOTTOM Aphelios GOLD III
P10 red UTILITY Shaco GOLD IV

Events:
00:24 chat P10 [All] #0: I WILL **** YOUR FAMILIES
00:29 chat P10 [All] #1: **** YOU
00:49 ping P6 (team): signals that enemies are missing
00:49 kill P4 killed P9 (assist P5; first blood)
00:58 chat P8 [All] #4: report shaco
00:59 chat P10 [All] #5: ADC GAP
01:20 ping P2 (team): signals that enemies are missing
02:01 ping P5 (team): signals enemy has vision here
02:43 ping P5 (team): signals that enemies are missing
02:44 ping P5 (team): signals that enemies are missing
02:45 ping P5 (team): signals that enemies are missing
02:47 ping P5 (team): signals to retreat
02:50 ping P8 (team): signals that enemies are missing
02:51 ping P8 (team): signals that enemies are missing
03:18 ping P3 (team): is on the way
03:19 ping P7 (team): is asking for assistance
03:23 ping P1 (team): signals that enemies are missing
03:29 ping P8 (team): signals enemy has vision here
03:31 kill P1 killed P10
03:39 ping P3 (team): is on the way
03:39 kill P4 killed P9 (assist P5)
03:41 share P1 (team): Shaco Flash
03:41 share P1 (team): Shaco used Ignite
03:45 share P9 (team): Braum used Flash
03:45 share P9 (team): Braum used Ignite
03:48 share P8 (team): Viktor Flash
03:52 ping P5 (team): signals that enemies are missing
03:53 ping P5 (team): signals that enemies are missing
04:03 share P1 (team): Shaco Ignite
04:04 share P1 (team): Shaco Ignite
04:05 share P1 (team): Shaco Flash
04:21 ping P10 (team): signals P9 - (Aphelios) to fall back
04:22 ping P10 (team): signals to be cautious
04:25 ping P10 (team): signals to be cautious
04:26 ping P10 (team): signals to be cautious
04:27 ping P10 (team): signals to be cautious
04:49 share P2 (team): Flash - Ready
04:53 ping P5 (team): signals that enemies are missing
04:54 ping P5 (team): signals that enemies are missing
04:55 ping P5 (team): signals to retreat
05:08 ping P5 (team): signals enemy has vision here
05:16 ping P9 (team): is asking for assistance
05:17 ping P7 (team): is on the way
05:38 kill P6 killed P1
05:41 kill P5 killed P7 (assist P2,P4)
06:21 share P2 (team): Smite - 29s - 1000 True Damage
06:30 share P2 (team): Smite - 20s - 1000 True Damage
06:46 ping P5 (team): signals enemy has vision here
06:52 share P2 (team): Smite - Ready - 1000 True Damage
06:54 share P2 (team): Lillia Unleashed Smite
06:58 ping P9 (team): is asking for assistance
06:59 ping P9 (team): is asking for assistance
07:00 kill P6 killed P1
07:02 ping P9 (team): is asking for assistance
07:03 ping P9 (team): is asking for assistance
07:06 ping P7 (team): signals to be cautious
07:07 ping P5 (team): signals that enemies are missing
07:08 ping P5 (team): signals that enemies are missing
07:10 ping P9 (team): signals that enemies are missing
07:11 ping P9 (team): signals that enemies are missing
07:11 ping P2 (team): signals that enemies are missing
07:12 share P9 (team): Yunara Barrier
07:12 ping P2 (team): signals that enemies are missing
07:13 ping P2 (team): signals that enemies are missing
07:20 ping P2 (team): is on the way
07:21 ping P8 (team): is on the way
07:21 ping P2 (team): is on the way
07:22 ping P2 (team): is on the way
07:31 ping P3 (team): is on the way
07:35 ping P5 (team): signals enemy has vision here
07:40 objective blue P2 took Ocean dragon (assist P4,P5,P7)
07:42 kill P10 killed P4 (assist P8)
07:49 kill P2 killed P10 (assist P4,P5)
07:50 kill P7 killed P2 (assist P8,P10)
08:09 kill P6 killed P1
08:22 ping P10 (team): signals that enemies are missing
08:23 ping P10 (team): signals that enemies are missing
08:35 kill P9 killed P4 (assist P7,P10)
08:45 objective blue P2 took Voidgrubs
08:48 share P4 (team): Lillia Flash
08:53 objective blue P2 took Voidgrubs
08:56 objective blue P2 took Voidgrubs
09:28 ping P5 (team): signals that enemies are missing
09:41 share P2 (team): R - 35s
09:53 ping P5 (team): signals enemy has vision here
10:10 share P2 (team): R - 7s
10:16 ping P3 (team): signals that enemies are missing
10:18 ping P5 (team): signals enemy has vision here
10:26 ping P5 (team): signals that enemies are missing
10:27 ping P5 (team): signals that enemies are missing
10:28 ping P5 (team): signals enemy has vision here
10:39 ping P3 (team): is on the way
10:41 ping P7 (team): is asking for assistance
10:43 ping P8 (team): is on the way
10:48 kill P2 killed P7
10:49 ping P7 (team): signals that enemies are missing
10:50 ping P7 (team): signals that enemies are missing
10:51 kill P10 killed P2 (assist P7)
10:53 ping P6 (team): signals enemy has vision here
10:56 kill P3 killed P10 (assist P4,P5)
11:19 kill P4 killed P9 (assist P5)
11:37 ping P7 (team): signals enemy has vision here
11:38 ping P2 (team): is on the way
11:54 ping P8 (team): signals that enemies are missing
12:21 ping P8 (team): signals enemy has vision here
12:21 ping P3 (team): signals that enemies are missing
12:22 ping P5 (team): signals that enemies are missing
12:33 share P2 (team): R - 22s
12:44 kill P3 killed P8
12:47 share P2 (team): R - 9s
12:54 ping P2 (team): is on the way
12:55 share P2 (team): R - 0s
13:02 ping P5 (team): signals to all in
13:03 share P5 (team): Wait For R - 14s
13:07 ping P2 (team): is on the way
13:12 kill P2 killed P9 (assist P4,P5)
13:14 ping P2 (team): is on the way
13:15 ping P2 (team): is on the way
13:19 ping P2 (team): is on the way
13:20 ping P5 (team): signals that enemies are missing
13:25 ping P3 (team): is on the way
13:26 ping P8 (team): signals enemy has vision here
13:28 ping P7 (team): signals enemy has vision here
13:28 ping P8 (team): is on the way
13:31 share P2 (team): Smite - Ready - 1400 True Damage
13:34 share P3 (team): Wait For R - 39s
13:40 ping P3 (team): is on the way
13:52 ping P8 (team): is asking for assistance
13:54 kill P8 killed P3 (assist P7)
13:59 kill P4 killed P10
14:04 kill P4 killed P7 (assist P2,P3; double kill)
14:05 ping P8 (team): is asking for assistance
14:05 kill P5 killed P8 (assist P2,P3,P4)
14:06 ping P8 (team): signals to be cautious
14:06 ping P8 (team): signals that enemies are missing
14:07 ping P8 (team): signals that enemies are missing
14:09 P5 has hit a new milestone on Epic Monsters Killed: 110!
14:09 objective blue P2 took Mountain dragon (assist P4,P5,P8)
14:13 ping P8 (team): signals that enemies are missing
14:13 kill P4 killed P9 (assist P5; triple kill)
14:14 ping P8 (team): signals that enemies are missing
14:15 ping P8 (team): signals that enemies are missing
14:46 kill P4 killed P10 (assist P5)
14:48 building blue P4 destroyed red bot outer tower
14:50 announcement: Objective Bounties are available soon
15:06 ping P3 (team): is on the way
15:09 share P2 (team): R - 16s
15:15 ping P7 (team): is on the way
15:19 ping P7 (team): is asking for assistance
15:21 ping P7 (team): is asking for assistance
15:27 kill P7 killed P3 (assist P8)
15:33 ping P5 (team): signals that enemies are missing
15:36 ping P6 (team): signals enemy has vision here
15:42 ping P2 (team): signals to retreat
15:48 kill P1 killed P8 (assist P4,P5)
15:59 kill P4 killed P7 (assist P1,P5)
16:01 kill P2 killed P9
16:02 kill P4 killed P6 (assist P1,P5; double kill; shutdown of 3-kill streak)
16:07 share P8 (team): Yunara has a 338G bounty
16:11 share P8 (team): Braum has a 451G bounty
16:15 kill P10 killed P2
16:22 kill P3 killed P10 (assist P2)
16:23 ping P6 (team): signals enemy has vision here
16:23 ping P6 (team): signals that enemies are missing
16:24 ping P6 (team): signals that enemies are missing
16:25 ping P6 (team): signals that enemies are missing
16:25 ping P7 (team): signals that enemies are missing
16:27 ping P7 (team): signals that enemies are missing
16:28 ping P7 (team): signals that enemies are missing
16:28 objective blue P5 took Herald (assist P4)
16:34 ping P7 (team): signals that enemies are missing
16:51 ping P5 (team): signals that enemies are missing
17:02 ping P5 (team): is on the way
17:09 ping P9 (team): signals that enemies are missing
17:27 ping P3 (team): is on the way
17:30 ping P2 (team): is on the way
17:33 share P2 (team): Mega Gnar used Flash
17:34 share P2 (team): Mega Gnar used Flash
17:39 ping P10 (team): signals to be cautious
17:41 building blue P5 destroyed red mid outer tower
17:45 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.
17:47 kill P2 killed P6 (assist P1)
17:49 share P6 (team): Jayce used R - Mercury Cannon / Mercury Hammer
17:50 share P6 (team): Jayce used Flash
17:50 share P6 (team): Nocturne used Primal Smite
17:50 share P6 (team): Nocturne used R - Paranoia
17:59 building blue P1 destroyed red top outer tower
18:02 chat P10 [All] #187: top mid gap
18:30 ping P3 (team): is on the way
18:40 kill P10 killed P4 (assist P7,P8; shutdown of 7-kill streak)
18:50 kill P3 killed P8 (assist P2,P4,P5)
19:01 share P2 (team): Infernal Drake - Spawning in 0:08
19:07 ping P7 (team): signals enemy has vision here
19:09 ping P2 (team): is on the way
19:14 share P3 (team): R - Ready
19:18 ping P9 (team): signals that enemies are missing
19:25 ping P2 (team): signals that enemies are missing
19:27 ping P5 (team): signals that enemies are missing
19:28 ping P5 (team): signals to retreat
19:30 ping P8 (team): is on the way
19:31 ping P8 (team): is asking for assistance
19:32 ping P8 (team): is on the way
19:33 ping P10 (team): is asking for assistance
19:34 ping P9 (team): is asking for assistance
19:37 objective blue P2 took Infernal dragon (assist P3,P6,P7)
19:38 ping P8 (team): signals enemy has vision here
19:40 kill P1 killed P7 (assist P2)
19:43 ping P3 (team): is asking for assistance
19:43 P6 has hit a new milestone on Takedowns: 2,200!
19:43 kill P6 killed P3 (assist P10)
19:49 kill P8 killed P4 (assist P6,P9,P10)
19:50 kill P1 killed P6 (assist P2,P3,P5; double kill)
19:54 kill P10 killed P2 (assist P7,P8,P9)
19:57 kill P1 killed P9 (assist P5; triple kill)
20:05 kill P1 killed P10 (assist P5; quadra kill)
20:09 kill P8 killed P1 (assist P9,P10; shutdown of 5-kill streak)
20:11 chat P2 [All] #216: NOOOO
20:14 share P6 (team): Braum used Ignite
20:16 kill P5 killed P8 (assist P1)
20:31 chat P8 [All] #219: tough
20:59 share P3 (team): Unleashed Teleport - Ready
21:07 ping P4 (team): is on the way
21:09 ping P2 (team): is on the way
21:09 ping P7 (team): signals that enemies are missing
21:10 share P3 (team): Unleashed Teleport - Ready
21:10 ping P7 (team): signals that enemies are missing
21:11 ping P7 (team): signals that enemies are missing
21:14 ping P5 (team): is on the way
21:19 ping P8 (team): signals enemy has vision here
21:22 ping P7 (team): signals that enemies are missing
21:23 ping P7 (team): signals that enemies are missing
21:24 ping P7 (team): signals that enemies are missing
21:29 ping P3 (team): is on the way
21:32 objective blue P2 took Baron (assist P4,P5)
21:34 ping P5 (team): signals enemy has vision here
21:47 kill P3 killed P9
21:50 ping P2 (team): signals that enemies are missing
21:53 kill P4 killed P8 (assist P5)
21:53 ping P2 (team): signals that enemies are missing
21:55 kill P4 killed P6 (assist P5; double kill)
21:58 share P6 (team): Yunara used R - Transcend One's Self
21:58 share P6 (team): Yunara used Flash
21:58 share P6 (team): Yunara used Barrier
21:58 share P6 (team): Braum used R - Glacial Fissure
22:04 chat P8 [All] #244: bot canyon
22:07 building blue P4 destroyed red mid inner tower
22:10 building blue P3 destroyed red top inner tower
22:11 chat P5 [All] #247: :}
22:23 chat P2 [All] #248: i pathed bot
22:38 kill P2 killed P7 (assist P1,P4,P5)
22:39 building blue P4 destroyed red mid base tower
22:44 kill P4 killed P10 (assist P2,P5)
22:47 building blue P3 destroyed red top base tower
22:48 building blue P2 destroyed red mid inhibitor
22:59 ping P2 (team): signals to retreat
23:04 ping P2 (team): signals to retreat
23:04 building blue P1 destroyed red top inhibitor
23:11 kill P9 killed P1 (assist P6,P8)
23:20 kill P9 killed P3 (assist P6; double kill)
23:27 chat P10 [All] #259: REPORT APHELIOS
23:30 share P2 (team): Infernal Drake - Spawning in 1:07
23:31 share P2 (team): Infernal Drake - Spawning in 1:07
23:38 chat P2 [All] #262: why
23:42 chat P10 [All] #263: idk
23:43 chat P2 [All] #264: he doesnt have a support
23:50 chat P9 [All] #265: ty
24:01 chat P2 [All] #266: dont worry, i know how miserable it is
24:01 chat P5 [All] #267: that hard
24:01 chat P4 [All] #268: you can tell hes a good player. game just didnt go his way this time
24:03 chat P2 [All] #269: to 1v2
24:06 chat P8 [All] #270: 27 vision score btw
24:12 ping P3 (team): is on the way
24:18 ping P2 (team): signals to all in
24:27 ping P4 (team): is on the way
24:33 chat P2 [All] #274: adc is literally begging u get support
24:36 kill P3 killed P7 (assist P4,P5)
24:48 chat P2 [All] #276: he didnt get one
24:52 chat P9 [All] #277: omg ppl with brains tysm
24:52 chat P2 [All] #278: he got shaco
24:55 ping P3 (team): is on the way
24:59 objective blue P2 took Infernal dragon (assist P5)
24:59 objective blue team claimed dragon soul
25:00 kill P4 killed P8
25:01 ping P6 (team): signals that enemies are missing
25:04 kill P6 killed P4 (assist P8; shutdown of 4-kill streak)
25:08 chat P2 [All] #285: plus im assassin noc
25:09 chat P10 [All] #286: what is support?
25:11 kill P3 killed P6 (assist P4)
25:15 ping P8 (team): signals that enemies are missing
25:18 kill P9 killed P3 (assist P6)
25:19 kill P3 killed P9 (double kill; shutdown of 3-kill streak)
25:20 ping P8 (team): signals that enemies are missing
25:24 building blue P5 destroyed red bot inner tower
25:37 chat P4 [All] #293: its what i do to your mothers flaps
25:45 building blue P2 destroyed red bot base tower
25:49 chat P9 [All] #295: this gnar said i am a bot & hwei said bot canyon, like i cant bruh
25:54 building blue P2 destroyed red bot inhibitor
26:03 building blue P1 destroyed red mid nexus tower
26:04 chat P4 [All] #298: im in your moms bot canyon
26:04 chat P10 [All] #299: adc mid jg diff
26:06 kill P2 killed P7
26:31 chat P10 [All] #301: top diff to
26:35 kill P4 killed P8 (assist P5)
26:36 chat P10 [All] #303: actually
26:39 chat P10 [All] #304: i am my whole team
26:40 chat P2 [All] #305: i get the most pissed when im adc lol bc i have to hope i get a decent support
26:43 kill P1 killed P9 (assist P4,P5)
26:48 ping P9 (team): signals that enemies are missing
26:48 building blue P3 destroyed red mid nexus tower
26:51 chat P9 [All] #309: yea
26:52 chat P5 [All] #310: gg
26:54 P5 has hit a new personal best on Structures Destroyed: 10!
26:54 P8 disconnected (at game end)
26:54 chat P2 [All] #313: laning 1v2 is misery
26:55 P1 disconnected (at game end)
26:55 chat P7 [All] #315: 9x shaco
26:55 chat P5 [All] #316: sorry aaph
26:56 chat P2 [All] #317: gg
26:57 P6 disconnected (at game end)
26:57 P10 disconnected (at game end)

Task for game 5659886675: judge each of its 40 chat lines (#0, #1, #4, #5, #187, #216, #219, #244, #247, #248, #259, #262, #263, #264, #265, #266, #267, #268, #269, #270, #274, #276, #277, #278, #285, #286, #293, #295, #298, #299, #301, #303, #304, #305, #309, #310, #313, #315, #316, #317). Output one JSON line per chat line, with "game": 5659886675.


### Game 5660342454

Game: queue Solo. Roster:
P1 blue TOP Tryndamere PLATINUM II
P2 blue JUNGLE Sejuani EMERALD IV
P3 blue MIDDLE Lux EMERALD IV
P4 blue BOTTOM Ashe EMERALD IV
P5 blue UTILITY Nautilus PLATINUM I
P6 red TOP Ornn PLATINUM IV
P7 red JUNGLE Ekko EMERALD III
P8 red MIDDLE Yone PLATINUM II
P9 red BOTTOM Caitlyn GOLD II
P10 red UTILITY Pyke EMERALD IV

Events:
00:02 ping P3 (team): is on the way
00:07 P10 purchased Oracle Lens
00:15 ping P3 (team): is on the way
00:18 ping P3 (team): signals that enemies are missing
00:19 ping P3 (team): signals that enemies are missing
00:32 ping P3 (team): signals that enemies are missing
00:35 ping P10 (team): signals enemy has vision here
00:36 ping P10 (team): signals enemy has vision here
00:46 ping P4 (team): signals that enemies are missing
00:50 ping P10 (team): signals enemy has vision here
00:51 share P10 (team): Wait For Caitlyn Flash - 295s
00:58 ping P9 (team): signals that enemies are missing
01:22 ping P4 (team): signals that enemies are missing
01:22 kill P9 killed P5 (assist P10; first blood)
01:23 ping P4 (team): signals that enemies are missing
01:24 ping P5 (team): has targeted P10 - (Pyke)
01:31 system: [Party] P4 (Ashe): Nautilus - Respawning in 2s
02:03 ping P4 (team): signals that enemies are missing
02:04 ping P4 (team): signals that enemies are missing
02:19 ping P4 (team): signals that enemies are missing
02:28 kill P4 killed P10 (assist P5)
02:30 share P10 (team): Ashe Flash
02:33 kill P6 killed P1
02:35 share P1 (team): Ornn used Exhaust
02:35 kill P4 killed P9 (assist P5; double kill)
02:36 share P1 (team): Ornn used Flash
02:49 share P9 (team): W - Not learned yet
02:50 share P9 (team): W - Not learned yet
02:51 share P9 (team): Q - Ready
02:52 share P9 (team): E - Ready
02:58 kill minions/turret killed P4
03:25 ping P2 (team): signals to retreat
03:27 ping P2 (team): is on the way
03:42 ping P10 (team): is on the way
03:59 ping P6 (team): signals that enemies are missing
04:03 ping P4 (team): signals that enemies are missing
04:05 ping P4 (team): is on the way
04:21 ping P10 (team): is asking for assistance
04:22 ping P10 (team): signals enemy has vision here
04:24 ping P10 (team): is on the way
04:28 ping P4 (team): signals that enemies are missing
04:35 ping P6 (team): is on the way
04:36 share P6 (team): Tryndamere Flash
04:36 ping P7 (team): is on the way
04:36 share P6 (team): Tryndamere Ignite
04:44 kill P7 killed P1 (assist P6)
04:46 ping P4 (team): signals that enemies are missing
04:52 ping P6 (team): is asking for assistance
04:53 ping P6 (team): is asking for assistance
04:55 kill P9 killed P4 (assist P10)
04:55 ping P6 (team): is asking for assistance
04:55 ping P4 (team): signals that enemies are missing
04:56 ping P4 (team): signals that enemies are missing
05:01 share P10 (team): Wait For Q - 1s
05:11 share P6 (team): Ping is 156 ms
05:15 ping P4 (team): signals that enemies are missing
05:37 P2 has hit a new milestone on Epic Monsters Killed: 980!
05:37 objective blue P2 took Infernal dragon
05:39 ping P10 (team): signals to retreat
05:40 ping P10 (team): signals to retreat
05:41 ping P10 (team): signals to retreat
05:44 share P10 (team): Sejuani - Alive
06:16 ping P3 (team): signals that enemies are missing
06:17 ping P3 (team): signals that enemies are missing
06:20 ping P10 (team): signals enemy has vision here
06:20 ping P7 (team): signals enemy has vision here
06:27 ping P10 (team): signals enemy has vision here
06:48 ping P8 (team): is on the way
06:50 ping P3 (team): signals to retreat
06:54 kill P6 killed P1
07:00 ping P7 (team): is on the way
07:01 ping P7 (team): is on the way
07:02 ping P3 (team): signals that enemies are missing
07:05 ping P3 (team): signals to retreat
07:08 kill P4 killed P9 (assist P5)
07:09 ping P2 (team): signals that enemies are missing
07:10 ping P3 (team): is asking for vision
07:11 kill P10 killed P4 (assist P9)
07:19 share P10 (team): Caitlyn Flash - Ready
07:28 ping P4 (team): signals that enemies are missing
07:28 ping P4 (team): wants to push forward
07:29 ping P4 (team): wants to push forward
07:30 ping P4 (team): wants to push forward
07:34 ping P4 (team): wants to push forward
07:35 ping P4 (team): wants to push forward
07:36 ping P4 (team): wants to push forward
07:43 ping P9 (team): is on the way
07:44 ping P10 (team): is on the way
07:57 kill P9 killed P5 (assist P10)
07:58 ping P4 (team): signals that enemies are missing
08:06 ping P3 (team): signals enemy has vision here
08:08 ping P3 (team): signals enemy has vision here
08:08 share P8 (team): Lux Teleport
08:09 share P8 (team): Lux Teleport
08:09 ping P3 (team): signals enemy has vision here
08:15 ping P9 (team): signals to all in
08:21 ping P3 (team): signals to retreat
08:23 ping P3 (team): signals to retreat
08:42 objective blue P2 took Voidgrubs
08:50 share P10 (team): Wait For Q - 1s
08:51 ping P10 (team): wants to push forward
08:52 ping P10 (team): signals to retreat
08:52 objective blue P2 took Voidgrubs
08:55 objective blue P2 took Voidgrubs
08:56 kill P7 killed P1 (assist P6)
08:58 share P1 (team): Ekko used Flash
08:59 share P1 (team): Ekko used R - Chronobreak
08:59 ping P10 (team): signals to retreat
09:00 share P6 (team): Tryndamere used Flash
09:00 share P6 (team): Tryndamere Ignite
09:01 ping P7 (team): signals to retreat
09:01 ping P4 (team): signals that enemies are missing
09:01 share P10 (team): Ashe R
09:03 ping P4 (team): signals that enemies are missing
09:03 share P10 (team): Nautilus used R - Depth Charge
09:04 ping P10 (team): signals enemy has vision here
09:08 kill P10 killed P5 (assist P9)
09:13 ping P10 (team): is on the way
09:20 share P10 (team): Ashe used Flash
09:21 share P10 (team): Ashe used Flash
09:21 system: [Party] P4 (Ashe): Nautilus - Respawning in 3s
09:22 system: [Party] P4 (Ashe): Nautilus - Respawning in 2s
09:36 kill P2 killed P6
09:40 ping P10 (team): signals to retreat
09:53 share P6 (team): Sejuani used R - Glacial Prison
10:14 ping P4 (team): signals to be cautious
10:14 ping P10 (team): signals enemy has vision here
10:16 ping P3 (team): signals enemy has vision here
10:17 ping P3 (team): signals enemy has vision here
10:17 ping P10 (team): signals that enemies are missing
10:21 ping P3 (team): signals to retreat
10:23 ping P4 (team): has targeted P9 - (Caitlyn)
10:24 ping P10 (team): signals enemy has vision here
10:25 ping P4 (team): has targeted P9 - (Caitlyn)
10:26 ping P4 (team): has targeted P9 - (Caitlyn)
10:29 ping P4 (team): is asking for assistance
10:31 ping P4 (team): is asking for assistance
10:32 ping P4 (team): is asking for assistance
10:32 ping P7 (team): is on the way
10:32 ping P4 (team): is asking for assistance
10:37 kill P9 killed P4
10:39 ping P4 (team): signals that enemies are missing
10:43 kill P6 killed P1
10:44 kill P9 killed P5 (assist P10; double kill)
11:24 kill P7 killed P2 (assist P6)
11:30 ping P6 (team): is on the way
11:32 ping P9 (team): is defending the Outer Turret (Plating 4/5)
11:34 share P10 (team): Wait For E - 11s
11:35 ping P6 (team): is on the way
11:43 kill P7 killed P1 (assist P6)
11:48 kill P5 killed P9 (assist P4; shutdown of 3-kill streak)
11:49 ping P4 (team): signals that enemies are missing
11:50 ping P9 (team): has targeted P5 - (Nautilus)
11:50 ping P4 (team): signals that enemies are missing
11:51 ping P4 (team): signals that enemies are missing
11:51 ping P10 (team): signals enemy has vision here
12:00 kill P8 killed P4 (assist P9)
12:01 ping P10 (team): signals enemy has vision here
12:04 kill P8 killed P5 (assist P10; double kill)
12:10 ping P8 (team): is on the way
12:46 ping P3 (team): is asking for assistance
12:47 ping P3 (team): is asking for assistance
12:48 ping P3 (team): is asking for assistance
12:52 ping P2 (team): signals to all in
12:57 ping P2 (team): signals to all in
12:58 ping P7 (team): signals to retreat
12:59 ping P10 (team): signals enemy has vision here
13:01 ping P10 (team): is on the way
13:09 kill P5 killed P9 (assist P2)
13:20 kill P7 killed P5 (assist P9,P10)
13:20 kill P2 killed P10 (assist P5)
13:29 share P6 (team): Tryndamere used Ignite
13:30 ping P10 (team): signals that enemies are missing
13:30 kill P8 killed P3
13:31 ping P10 (team): signals that enemies are missing
13:31 kill P2 killed P7 (assist P5; shutdown of 5-kill streak)
13:40 kill P4 killed P8 (shutdown of 3-kill streak)
13:43 share P10 (team): Yone - Respawning in 33s
13:48 kill P6 killed P1
13:56 ping P3 (team): signals to retreat
13:58 ping P3 (team): is asking for assistance
13:59 ping P3 (team): is asking for assistance
14:01 ping P3 (team): signals to retreat
14:04 kill P10 killed P4
14:06 ping P5 (team): is defending the Outer Turret (Plating 1/5)
14:09 share P3 (team): Nautilus - Alive
14:10 share P3 (team): Nautilus - Alive
14:10 ping P7 (team): signals enemy has vision here
14:12 ping P3 (team): signals to retreat
14:12 building red P6 destroyed blue top outer tower
14:13 ping P5 (team): is defending the Outer Turret (Plating 1/5)
14:13 ping P3 (team): signals to retreat
14:19 ping P2 (team): is on the way
14:20 ping P2 (team): is on the way
14:21 ping P10 (team): signals enemy has vision here
14:27 ping P8 (team): signals that enemies are missing
14:28 kill P3 killed P9 (assist P2,P5)
14:39 ping P6 (team): is on the way
14:42 ping P6 (team): is on the way
14:43 ping P3 (team): signals to retreat
14:44 ping P5 (team): is on the way
14:44 ping P3 (team): signals to retreat
14:44 ping P6 (team): is on the way
14:45 ping P6 (team): is on the way
14:51 ping P2 (team): signals that enemies are missing
14:53 ping P10 (team): signals enemy has vision here
14:55 ping P6 (team): is on the way
15:02 ping P7 (team): is on the way
15:04 ping P6 (team): is asking for assistance
15:05 kill P2 killed P6 (assist P3,P5)
15:07 ping P7 (team): is on the way
15:21 kill P7 killed P2 (assist P9; shutdown of 3-kill streak)
15:25 ping P9 (team): is on the way
15:29 share P5 (team): Lux R - Ready
15:32 building blue P1 destroyed red top outer tower
15:33 kill P9 killed P4 (assist P8)
15:34 kill P10 killed P5 (assist P7)
15:36 share P5 (team): Lux R - Ready
15:37 share P5 (team): Lux R - Ready
15:38 share P5 (team): Lux R - Ready
15:39 share P5 (team): Lux R - Ready
15:40 kill P3 killed P10 (assist P5)
15:51 share P10 (team): Ornn - Alive
15:54 objective red P7 took Hextech dragon (assist P9)
16:15 ping P4 (team): signals that enemies are missing
16:15 ping P4 (team): signals enemy has vision here
16:16 ping P4 (team): signals that enemies are missing
16:19 ping P5 (team): has targeted P9 - (Caitlyn)
16:19 ping P10 (team): signals that enemies are missing
16:19 building red P9 destroyed blue bot outer tower
16:25 kill P3 killed P9 (assist P5)
16:35 ping P10 (team): is defending the Outer Turret (Plating 1/5)
16:37 ping P10 (team): signals that enemies are missing
16:38 share P8 (team): Ashe used Flash
16:41 ping P2 (team): is on the way
16:45 ping P2 (team): is on the way
16:47 ping P8 (team): is on the way
16:47 ping P2 (team): is on the way
16:49 ping P6 (team): is asking for assistance
16:50 ping P8 (team): is on the way
16:50 ping P10 (team): is defending the Outer Turret (Plating 2/5)
16:57 ping P7 (team): signals that enemies are missing
16:58 ping P6 (team): is asking for assistance
17:02 ping P3 (team): signals enemy has vision here
17:06 ping P7 (team): is on the way
17:08 ping P3 (team): has targeted P8 - (Yone)
17:12 kill P2 killed P6 (assist P1,P5)
17:19 ping P6 (team): has targeted P1 - (Tryndamere)
17:20 ping P6 (team): has targeted P1 - (Tryndamere)
17:22 share P6 (team): Tryndamere used Ignite
17:22 share P6 (team): Tryndamere used R - Undying Rage
17:22 ping P2 (team): is on the way
17:22 ping P3 (team): is on the way
17:23 kill P10 killed P4 (assist P9)
17:27 ping P10 (team): signals enemy has vision here
17:27 kill P8 killed P1
17:29 kill P3 killed P7 (assist P1,P2,P5)
17:39 building red P9 destroyed blue mid outer tower
17:42 ping P10 (team): signals enemy has vision here
17:51 kill P8 killed P5
18:03 kill P8 killed P3 (shutdown of 4-kill streak)
18:04 kill P8 killed P2 (assist P10; double kill)
18:19 building red P9 destroyed blue mid inner tower
18:25 ping P10 (team): signals that enemies are missing
18:27 kill P4 killed P10
18:28 chat P10 [All] #265: lmao
18:30 share P10 (team): Ashe used R - Enchanted Crystal Arrow
18:39 ping P4 (team): signals that enemies are missing
18:51 ping P4 (team): signals that enemies are missing
18:52 ping P10 (team): signals to retreat
18:53 ping P4 (team): signals enemy has vision here
18:57 ping P10 (team): signals that enemies are missing
18:58 objective red P7 took Herald
18:59 ping P10 (team): is asking for assistance
19:01 ping P10 (team): is asking for assistance
19:01 ping P10 (team): signals to retreat
19:01 ping P5 (team): wants to push forward
19:03 ping P3 (team): is asking for assistance
19:07 ping P10 (team): signals enemy has vision here
19:09 ping P8 (team): signals that enemies are missing
19:09 ping P10 (team): signals that enemies are missing
19:10 ping P10 (team): signals that enemies are missing
19:12 kill P4 killed P9 (assist P5)
19:18 ping P10 (team): signals enemy has vision here
19:19 ping P10 (team): signals enemy has vision here
19:27 ping P3 (team): signals to retreat
19:28 ping P3 (team): is defending the Inner Turret (Plating 4/5)
19:36 ping P3 (team): is asking for assistance
19:40 ping P4 (team): is on the way
19:50 kill P8 killed P4
20:25 kill P2 killed P7 (assist P1,P5)
20:43 ping P10 (team): signals enemy has vision here
20:44 kill P1 killed P8 (assist P2,P5; shutdown of 5-kill streak)
20:50 kill P1 killed P10 (assist P2,P4,P5; double kill)
20:51 ping P4 (team): is on the way
20:52 ping P6 (team): signals that enemies are missing
20:52 ping P4 (team): signals to all in
20:52 ping P7 (team): signals that enemies are missing
20:52 ping P4 (team): is on the way
20:53 ping P6 (team): signals that enemies are missing
20:58 share P7 (team): Ekko - Respawning in 7s
21:00 ping P6 (team): is on the way
21:01 share P5 (team): Lux Unleashed Teleport - Ready
21:11 ping P10 (team): signals to retreat
21:12 share P6 (team): Ashe - Alive
21:12 objective blue P2 took Baron (assist P1,P4,P5)
21:14 share P6 (team): Tryndamere - Alive
21:16 ping P10 (team): signals that enemies are missing
21:20 ping P3 (team): signals to retreat
21:25 ping P3 (team): signals to retreat
21:26 ping P3 (team): signals to retreat
21:29 ping P2 (team): signals to retreat
21:30 ping P6 (team): is on the way
21:35 ping P8 (team): is on the way
21:37 kill P7 killed P1 (assist P9)
21:39 ping P3 (team): is on the way
21:43 system: [Party] P4 (Ashe): Tryndamere - Respawning in 40s
21:44 ping P3 (team): signals to retreat
21:46 ping P3 (team): signals to retreat
21:47 ping P3 (team): signals to retreat
21:56 ping P2 (team): is on the way
21:57 ping P10 (team): is asking for assistance
22:01 ping P10 (team): is asking for assistance
22:05 kill P3 killed P7 (assist P2,P5)
22:08 ping P10 (team): is on the way
22:10 objective red P8 took Ocean dragon
22:10 kill P9 killed P4 (assist P10)
22:12 ping P10 (team): is asking for assistance
22:19 kill P9 killed P5 (assist P6,P10; double kill)
22:20 kill P3 killed P9 (assist P4,P5)
22:21 P5 has hit a new milestone on Takedowns: 925!
22:21 ping P2 (team): is on the way
22:44 ping P3 (team): signals to retreat
22:47 ping P10 (team): signals to retreat
22:48 building red P8 destroyed blue bot inner tower
22:52 kill P1 killed P8
22:55 ping P3 (team): is on the way
23:02 ping P10 (team): signals that enemies are missing
23:23 building blue P1 destroyed red bot outer tower
23:23 ping P4 (team): wants to push forward
23:25 ping P4 (team): wants to push forward
23:26 ping P4 (team): wants to push forward
23:29 ping P3 (team): is on the way
23:30 ping P3 (team): is on the way
23:34 ping P2 (team): is on the way
23:35 ping P4 (team): wants to push forward
23:36 kill P7 killed P1 (assist P9,P10)
23:37 ping P4 (team): wants to push forward
23:37 ping P3 (team): is asking for assistance
23:37 ping P4 (team): wants to push forward
23:37 ping P3 (team): is asking for assistance
23:38 ping P4 (team): wants to push forward
23:38 ping P3 (team): signals to retreat
23:39 building blue P4 destroyed red mid outer tower
23:40 ping P3 (team): signals to retreat
23:40 ping P4 (team): wants to push forward
23:40 ping P3 (team): is asking for assistance
23:41 ping P3 (team): is asking for assistance
23:41 ping P4 (team): signals that enemies are missing
23:41 ping P6 (team): is on the way
23:43 ping P3 (team): is asking for assistance
23:43 ping P4 (team): signals that enemies are missing
23:43 ping P3 (team): is asking for assistance
23:45 ping P6 (team): is on the way
23:45 ping P4 (team): signals that enemies are missing
23:47 ping P10 (team): signals that enemies are missing
23:48 ping P6 (team): is on the way
23:56 ping P6 (team): is on the way
23:57 kill P8 killed P4 (assist P6)
24:04 kill P5 killed P7 (assist P2,P3)
24:08 ping P10 (team): is on the way
24:11 ping P10 (team): is on the way
24:21 kill P8 killed P5 (assist P6)
24:22 kill P6 killed P2 (assist P8,P9,P10)
24:25 kill P6 killed P3 (assist P8,P10; double kill)
24:27 share P5 (team): Ashe - Respawning in 16s
24:27 ping P10 (team): is on the way
24:28 share P5 (team): Ashe - Respawning in 14s
24:28 system: [Party] P4 (Ashe): Sejuani - Respawning in 40s
24:31 system: [Party] P4 (Ashe): Nautilus - Respawning in 32s
24:46 ping P3 (team): signals to retreat
24:47 ping P3 (team): is defending the Nexus Turret (100%)
24:47 ping P10 (team): has targeted the Inhibitor Turret (Plating 2/5)
24:51 ping P3 (team): is defending the Nexus Turret (100%)
24:51 building red P9 destroyed blue mid base tower
24:59 building red P9 destroyed blue mid inhibitor
24:59 ping P10 (team): signals to retreat
25:00 ping P10 (team): signals to retreat
25:06 ping P9 (team): signals to retreat
25:06 ping P10 (team): signals to retreat
25:07 ping P10 (team): signals to retreat
25:14 ping P3 (team): is on the way
25:14 share P5 (team): Wait For Ashe R - 1s
25:17 share P3 (team): Ocean Drake - Spawning in 1:53
25:18 share P3 (team): Ocean Drake - Spawning in 1:52
25:18 share P5 (team): Ashe R - Ready
25:20 ping P5 (team): has targeted P6 - (Ornn)
25:25 ping P7 (team): is on the way
25:29 kill P4 killed P8 (assist P2,P3,P5)
25:32 ping P3 (team): is on the way
25:32 kill P10 killed P5 (assist P6,P8,P9)
25:37 kill P1 killed P9 (assist P2,P3,P5)
25:37 kill P7 killed P4 (assist P6)
25:39 P1 has hit a new milestone on Spinning Top: 78!
25:40 ping P10 (team): signals that enemies are missing
25:44 kill P7 killed P1 (assist P9,P10; double kill)
25:48 ping P6 (team): is on the way
25:51 kill P2 killed P10 (assist P1,P3)
25:55 kill P6 killed P3 (assist P7)
26:03 kill P2 killed P7 (assist P3)
26:17 share P3 (team): Ocean Drake - Spawning in 0:53
26:20 share P10 (team): Tryndamere used Flash
26:20 share P10 (team): Tryndamere used R - Undying Rage
26:20 share P10 (team): Tryndamere used Ignite
26:26 ping P6 (team): signals that enemies are missing
26:30 ping P6 (team): is on the way
26:36 ping P10 (team): signals enemy has vision here
26:37 ping P6 (team): is asking for vision
26:39 share P3 (team): Unleashed Teleport - Ready
26:42 ping P1 (team): is on the way
26:49 ping P3 (team): signals to retreat
27:02 kill P9 killed P4 (assist P10)
27:07 ping P10 (team): signals enemy has vision here
27:07 share P5 (team): Ashe - Respawning in 43s
27:08 share P5 (team): Ashe - Respawning in 41s
27:08 ping P10 (team): wants to push forward
27:09 building red P6 destroyed blue top inner tower
27:10 ping P10 (team): is on the way
27:11 ping P3 (team): is defending the Nexus Turret (100%)
27:11 ping P3 (team): is defending the Nexus (100%)
27:14 ping P3 (team): is on the way
27:17 ping P9 (team): is on the way
27:20 ping P10 (team): is asking for assistance
27:22 kill P9 killed P1 (assist P6)
27:25 kill P2 killed P10 (assist P3,P5)
27:26 ping P10 (team): is asking for assistance
27:27 kill P8 killed P3
27:32 ping P10 (team): signals that enemies are missing
27:34 ping P10 (team): is on the way
27:34 ping P10 (team): signals that enemies are missing
27:34 share P5 (team): Ashe - Respawning in 16s
27:35 share P5 (team): Ashe - Respawning in 14s
27:38 objective red P7 took Ocean dragon
27:43 ping P9 (team): is asking for assistance
27:44 ping P9 (team): is asking for assistance
27:45 ping P4 (team): is asking for assistance
27:46 ping P4 (team): is asking for assistance
27:47 ping P4 (team): signals that enemies are missing
27:47 building red P9 destroyed blue top base tower
27:50 ping P6 (team): has targeted the Nexus Turret (73%)
27:54 ping P7 (team): is on the way
27:54 building red P9 destroyed blue mid nexus tower
27:56 ping P7 (team): is on the way
28:01 ping P7 (team): is on the way
28:02 ping P7 (team): is on the way
28:03 building red P9 destroyed blue top inhibitor
28:07 share P10 (team): Ashe used Flash
28:07 kill P9 killed P5 (assist P6,P7,P8)
28:10 ping P4 (team): signals that enemies are missing
28:17 ping P5 (team): has targeted P9 - (Caitlyn)
28:19 kill P4 killed P9 (assist P1,P5; shutdown of 3-kill streak)
28:30 ping P4 (team): is on the way
28:30 ping P10 (team): signals enemy has vision here
28:42 ping P6 (team): is on the way
28:42 ping P4 (team): is on the way
28:44 ping P4 (team): is on the way
28:51 ping P6 (team): is on the way
28:52 kill P6 killed P1 (assist P8)
28:54 ping P4 (team): is on the way
28:54 ping P7 (team): is on the way
29:02 kill P4 killed P7 (assist P2,P3)
29:03 P4 has hit a new milestone on Takedowns: 9,850!
29:05 ping P10 (team): signals that enemies are missing
29:05 ping P7 (team): signals that enemies are missing
29:12 ping P6 (team): is on the way
29:15 kill P3 killed P8 (assist P2)
29:16 ping P10 (team): signals enemy has vision here
29:20 ping P6 (team): is on the way
29:21 ping P6 (team): is on the way
29:29 kill P9 killed P2 (assist P10; shutdown of 3-kill streak)
29:33 kill P3 killed P6 (assist P5; shutdown of 4-kill streak)
29:34 ping P10 (team): is on the way
29:36 kill P9 killed P5 (assist P6; double kill)
29:41 ping P10 (team): signals that enemies are missing
29:41 ping P6 (team): signals that enemies are missing
29:44 ping P6 (team): signals that enemies are missing
29:44 ping P8 (team): signals that enemies are missing
29:45 kill P9 killed P3 (triple kill)
29:48 ping P5 (team): has targeted P9 - (Caitlyn)
29:54 ping P7 (team): is on the way
30:08 ping P3 (team): signals enemy has vision here
30:08 kill P9 killed P1
30:10 system: [Party] P4 (Ashe): Tryndamere - Respawning in 53s
30:11 system: [Party] P4 (Ashe): Tryndamere - Respawning in 51s
30:13 ping P6 (team): signals that enemies are missing
30:15 ping P6 (team): has targeted the Baron Nashor (100%)
30:15 ping P7 (team): is asking for vision
30:16 ping P7 (team): is asking for assistance
30:21 ping P3 (team): is asking for assistance
30:23 ping P3 (team): is asking for assistance
30:37 objective red P8 took Baron (assist P7,P9)
31:00 ping P4 (team): is asking for assistance
31:00 ping P4 (team): is asking for vision
31:01 ping P4 (team): is asking for assistance
31:03 ping P6 (team): signals that enemies are missing
31:03 ping P6 (team): is on the way
31:05 ping P6 (team): is on the way
31:07 ping P4 (team): is asking for assistance
31:13 building red P8 destroyed blue mid inhibitor
31:15 kill P1 killed P8 (assist P3,P4,P5)
31:16 P1 has hit a new milestone on Chicken Hit: 118!
31:16 ping P7 (team): is on the way
31:20 ping P7 (team): signals to retreat
31:24 announcement: Objective Bounties are available soon
31:28 ping P10 (team): signals to retreat
31:30 ping P10 (team): signals to retreat
31:31 ping P10 (team): is on the way
31:32 ping P10 (team): is asking for assistance
31:32 ping P6 (team): is on the way
31:32 ping P10 (team): is asking for assistance
31:34 share P6 (team): Passive - 1s
31:40 ping P10 (team): is on the way
31:47 ping P10 (team): is on the way
31:49 ping P6 (team): is on the way
31:50 ping P6 (team): is on the way
31:51 ping P7 (team): is on the way
31:52 ping P7 (team): is on the way
31:56 kill P7 killed P5 (assist P6,P9,P10)
31:59 ping P3 (team): signals to retreat
32:04 kill P7 killed P4 (assist P6; double kill)
32:07 kill P7 killed P3 (triple kill)
32:09 system: [Party] P4 (Ashe): Nautilus - Respawning in 40s
32:09 kill P7 killed P2 (assist P6,P9; quadra kill)
32:19 chat P8 [All] #533: penta?
32:25 ping P7 (team): is on the way
32:27 ping P6 (team): is on the way
32:27 ping P4 (team): signals that enemies are missing
32:31 kill P1 killed P10
32:32 building red P9 destroyed blue mid nexus tower
32:34 building red P9 destroyed blue mid nexus tower
32:42 kill P9 killed P1 (assist P6,P7,P10)
32:42 kill P1 killed P6
32:56 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.

Task for game 5660342454: judge each of its 2 chat lines (#265, #533). Output one JSON line per chat line, with "game": 5660342454.


### Game 5658850101

Game: queue Flex. Roster:
P1 blue TOP Garen DIAMOND III
P2 blue JUNGLE Mordekaiser EMERALD IV
P3 blue MIDDLE Jayce GOLD II
P4 blue BOTTOM Veigar SILVER II
P5 blue UTILITY Blitzcrank GOLD II
P6 red TOP Camille GOLD II
P7 red JUNGLE Talon EMERALD I
P8 red MIDDLE Zed PLATINUM II
P9 red BOTTOM Tristana EMERALD III
P10 red UTILITY Elise EMERALD II

Events:
00:37 ping P5 (team): signals to retreat
00:39 ping P4 (team): signals enemy has vision here
02:41 ping P1 (team): signals enemy has vision here
02:55 ping P1 (team): signals that enemies are missing
03:20 ping P5 (team): signals to retreat
03:30 P7 purchased Oracle Lens
03:34 ping P2 (team): is on the way
04:08 kill P10 killed P5 (assist P9; first blood)
04:27 kill P9 killed P4 (assist P10)
04:36 kill P2 killed P9
05:32 ping P9 (team): is on the way
05:33 ping P9 (team): is on the way
05:36 ping P7 (team): is on the way
05:47 ping P1 (team): signals that enemies are missing
05:56 kill P7 killed P4 (assist P9,P10)
05:59 kill P2 killed P7 (assist P4,P5)
06:03 kill P2 killed P9 (assist P4,P5; double kill)
06:05 kill P10 killed P2 (assist P9; shutdown of 3-kill streak)
06:16 ping P8 (team): is on the way
06:23 ping P8 (team): is on the way
06:23 ping P5 (team): wants to push forward
06:23 ping P5 (team): signals to retreat
06:26 ping P3 (team): signals that enemies are missing
06:41 ping P8 (team): is on the way
06:48 kill P8 killed P1 (assist P6)
06:52 ping P8 (team): is on the way
07:24 ping P9 (team): signals that enemies are missing
07:34 ping P8 (team): is on the way
07:48 ping P8 (team): signals that enemies are missing
07:49 ping P10 (team): is on the way
07:51 ping P7 (team): is on the way
07:55 objective blue P2 took Cloud dragon (assist P8)
08:00 kill P8 killed P2 (assist P10)
08:02 share P2 (team): W - Ready
08:02 ping P9 (team): is on the way
08:19 share P9 (team): Wait For E - 7s
08:23 kill P3 killed P8
08:27 share P8 (team): Jayce used Ignite
08:28 share P8 (team): Jayce Flash
08:28 chat P1 [All] #39: What is the cd on your q
08:35 ping P4 (team): signals that enemies are missing
08:35 ping P5 (team): has targeted P7 - (Talon)
08:36 ping P4 (team): signals that enemies are missing
08:46 kill P4 killed P10 (assist P5)
08:47 kill P9 killed P5 (assist P7,P10)
08:47 ping P10 (team): signals that enemies are missing
08:49 kill P7 killed P4 (assist P10)
08:52 kill minions/turret killed P7
09:14 objective blue P2 took Voidgrubs
09:20 objective blue P2 took Voidgrubs
09:22 objective blue P2 took Voidgrubs
09:25 ping P8 (team): is on the way
09:27 share P2 (team): Wait For R - 30s
09:32 ping P4 (team): signals enemy has vision here
09:33 ping P4 (team): signals enemy has vision here
09:45 share P2 (team): Wait For R - 12s
09:46 ping P2 (team): is on the way
09:49 share P3 (team): Zed used R - Death Mark
09:52 ping P5 (team): signals to retreat
09:55 ping P2 (team): is on the way
09:55 ping P2 (team): has targeted P6 - (Camille)
09:58 ping P7 (team): wants to push forward
10:02 ping P5 (team): signals to retreat
10:04 kill P2 killed P6 (assist P1)
10:10 ping P3 (team): is on the way
10:15 ping P7 (team): is on the way
10:16 ping P2 (team): signals enemy has vision here
10:17 ping P2 (team): signals enemy has vision here
10:17 ping P7 (team): has targeted P3 - (Jayce)
10:17 ping P2 (team): signals enemy has vision here
10:18 ping P2 (team): signals enemy has vision here
10:19 kill P3 killed P8 (assist P5)
10:26 ping P9 (team): signals enemy has vision here
10:31 ping P5 (team): wants to push forward
10:31 ping P1 (team): is on the way
10:32 ping P5 (team): signals to retreat
10:33 ping P1 (team): is on the way
10:41 ping P7 (team): is on the way
10:44 kill P10 killed P3
10:49 ping P10 (team): signals that enemies are missing
10:53 ping P4 (team): signals that enemies are missing
10:53 ping P2 (team): wants to push forward
11:02 ping P8 (team): is on the way
11:15 ping P2 (team): signals enemy has vision here
11:16 ping P4 (team): signals enemy has vision here
11:26 ping P5 (team): is on the way
11:33 ping P10 (team): signals that enemies are missing
11:39 ping P8 (team): is on the way
11:41 kill P3 killed P6
11:48 kill P7 killed P3 (assist P6)
12:28 ping P5 (team): wants to push forward
12:45 ping P2 (team): signals enemy has vision here
12:48 ping P4 (team): signals that enemies are missing
12:58 ping P8 (team): is on the way
13:03 ping P8 (team): is on the way
13:07 ping P2 (team): is on the way
13:08 ping P2 (team): signals to retreat
13:10 ping P2 (team): has targeted P10 - (Elise)
13:18 ping P4 (team): signals enemy has vision here
13:22 ping P6 (team): signals that enemies are missing
13:23 ping P4 (team): signals to retreat
13:24 ping P4 (team): signals to retreat
13:32 kill P4 killed P10 (assist P2)
13:33 ping P2 (team): signals enemy has vision here
13:38 ping P2 (team): wants to push forward
13:40 ping P2 (team): signals that enemies are missing
13:48 ping P2 (team): wants to push forward
14:05 share P2 (team): Smite - 4s - 1000 True Damage
14:16 kill P4 killed P7 (assist P2,P5)
14:17 ping P7 (team): signals that enemies are missing
14:24 P2 has hit a new milestone on Epic Monsters Killed: 1,050!
14:24 objective blue P2 took Chemtech dragon (assist P5,P7)
14:27 kill P10 killed P5 (assist P7,P9)
14:29 P2 has hit a new milestone on Metal Storm: 38h 18m!
14:32 kill P2 killed P10 (assist P3,P4,P5)
14:33 ping P8 (team): is on the way
14:34 kill P9 killed P3 (assist P10)
14:38 ping P7 (team): signals that enemies are missing
14:39 ping P7 (team): signals that enemies are missing
14:43 system: [Party] P10 (Elise): Zed R - Ready
14:54 share P4 (team): Wait For R - 8s
14:59 kill P8 killed P2
15:00 kill P4 killed P8 (assist P2)
15:03 kill P4 killed P9 (double kill)
15:04 ping P2 (team): signals enemy has vision here
15:05 ping P2 (team): signals enemy has vision here
15:06 ping P2 (team): signals enemy has vision here
15:33 ping P8 (team): signals that enemies are missing
15:59 kill P6 killed P3 (assist P10)
16:01 kill P10 killed P1 (assist P6)
16:19 ping P5 (team): is on the way
16:21 ping P5 (team): is on the way
16:21 building red P9 destroyed blue bot outer tower
16:23 ping P10 (team): signals that enemies are missing
16:23 ping P7 (team): signals that enemies are missing
16:24 ping P8 (team): is on the way
16:29 ping P8 (team): is on the way
16:34 ping P5 (team): is on the way
16:44 kill P8 killed P2 (assist P6)
16:51 kill P3 killed P6 (assist P2,P5)
16:55 ping P9 (team): is on the way
16:59 objective red P7 took Herald (assist P5)
17:00 ping P7 (team): signals that enemies are missing
17:01 ping P4 (team): signals that enemies are missing
17:29 share P9 (team): Jayce used Ignite
17:45 ping P2 (team): is on the way
17:45 ping P8 (team): is on the way
17:46 ping P1 (team): signals that enemies are missing
17:57 ping P2 (team): signals that enemies are missing
18:26 ping P2 (team): is on the way
18:29 ping P2 (team): signals that enemies are missing
18:37 ping P2 (team): signals that enemies are missing
18:38 ping P2 (team): signals that enemies are missing
18:56 building red P10 destroyed blue top outer tower
19:01 ping P4 (team): signals enemy has vision here
19:06 kill P10 killed P2 (assist P6,P7)
19:32 building red P7 destroyed blue mid outer tower
19:50 ping P2 (team): is on the way
19:53 ping P3 (team): is on the way
20:00 ping P6 (team): signals enemy has vision here
20:06 ping P8 (team): is on the way
20:06 ping P4 (team): signals enemy has vision here
20:07 ping P4 (team): signals enemy has vision here
20:18 objective red P7 took Mountain dragon (assist P4,P8,P10)
20:26 ping P7 (team): signals to retreat
20:27 ping P4 (team): signals enemy has vision here
20:34 ping P4 (team): signals enemy has vision here
20:58 ping P5 (team): signals enemy has vision here
21:01 ping P2 (team): is on the way
21:04 ping P10 (team): is on the way
21:23 ping P4 (team): signals enemy has vision here
21:36 ping P4 (team): signals enemy has vision here
21:41 ping P6 (team): signals that enemies are missing
21:45 ping P2 (team): is on the way
21:55 ping P5 (team): signals to all in
21:58 ping P8 (team): is on the way
22:08 kill P10 killed P4 (assist P8; shutdown of 4-kill streak)
22:12 kill P9 killed P2 (assist P7,P8,P10)
22:15 kill P9 killed P5 (assist P7,P8,P10; double kill)
22:53 kill P6 killed P3
22:54 objective red P7 took Baron (assist P8,P10)
22:57 ping P7 (team): signals that enemies are missing
23:00 kill P4 killed P6 (assist P3)
23:07 system: [Party] P10 (Elise): Camille - Respawning in 44s
23:07 system: [Party] P10 (Elise): Camille - Respawning in 43s
23:11 system: [Party] P8 (Zed): Camille - Respawning in 39s
23:12 system: [Party] P8 (Zed): Camille - Respawning in 39s
23:13 building blue P1 destroyed red top outer tower
23:25 building blue P4 destroyed red mid outer tower
23:26 kill P2 killed P9
23:29 kill P8 killed P1 (assist P10)
23:48 kill P7 killed P4
23:54 kill P10 killed P5 (assist P7)
24:16 kill P3 killed P8
24:21 kill P7 killed P3
24:36 share P2 (team): Mountain Drake - Spawning in 0:43
24:37 share P2 (team): Mountain Drake - Spawning in 0:42
24:38 building red minions destroyed blue top inner tower
24:58 ping P2 (team): signals enemy has vision here
25:02 building red P6 destroyed blue bot inner tower
25:10 ping P4 (team): is asking for assistance
25:11 ping P4 (team): is asking for assistance
25:18 kill P2 killed P6
25:19 kill P10 killed P4
25:24 ping P10 (team): signals to retreat
25:27 ping P7 (team): has targeted the Blast Cone (100%)
25:29 objective red P7 took Mountain dragon (assist P9)
25:34 ping P2 (team): signals enemy has vision here
25:39 ping P9 (team): signals enemy has vision here
25:42 ping P9 (team): is on the way
25:59 kill P9 killed P2 (assist P10)
26:04 kill P9 killed P5 (assist P10; double kill)
26:10 building red P9 destroyed blue mid inner tower
26:13 announcement: Objective Bounties are available soon
26:25 kill P3 killed P9
26:27 share P2 (team): Tristana used Flash
26:28 share P2 (team): Tristana used Flash
26:30 kill P7 killed P1 (assist P8,P10)
26:36 ping P2 (team): signals that enemies are missing
26:37 ping P2 (team): signals that enemies are missing
26:45 ping P8 (team): is on the way
26:47 kill P3 killed P10 (shutdown of 5-kill streak)
26:48 kill P8 killed P3 (assist P10)
26:55 kill P4 killed P8 (assist P3)
26:59 kill P7 killed P4 (assist P8)
27:06 system: [Party] P8 (Zed): Camille - Alive
27:31 ping P8 (team): signals that enemies are missing
27:32 ping P8 (team): signals that enemies are missing
27:33 ping P8 (team): signals that enemies are missing
27:35 kill P1 killed P6 (assist P2,P5)
27:53 ping P1 (team): signals that enemies are missing
27:58 ping P5 (team): signals to retreat
28:10 ping P5 (team): is on the way
28:11 ping P5 (team): is on the way
28:13 ping P5 (team): is on the way
28:18 ping P5 (team): signals to retreat
28:22 ping P4 (team): signals to retreat
28:24 ping P4 (team): signals to retreat
28:26 ping P5 (team): is on the way
28:35 building blue P1 destroyed red bot outer tower
28:43 ping P5 (team): wants to push forward
29:01 ping P2 (team): signals enemy has vision here
29:03 ping P5 (team): is on the way
29:07 ping P1 (team): is on the way
29:08 kill P10 killed P4 (assist P8)
29:15 ping P10 (team): signals that enemies are missing
29:16 ping P7 (team): signals that enemies are missing
29:18 kill P8 killed P5 (assist P7,P10)
29:21 kill P2 killed P8 (assist P3,P5)
29:22 kill P7 killed P3 (assist P10)
29:39 kill P9 killed P1 (assist P10)
29:45 building red P6 destroyed blue bot base tower
29:49 P2 has hit a new milestone on Eternal Iron: 849,816!
29:51 building red P6 destroyed blue bot inhibitor
30:04 P6 has hit a new milestone on Flex Defense: 1,310,227!
30:10 kill P2 killed P6 (assist P4,P5)
30:12 objective red P7 took Baron (assist P9,P10)
30:22 share P2 (team): Mountain Drake - Spawning in 0:08
30:23 ping P5 (team): is on the way
30:29 ping P10 (team): is asking for assistance
30:54 ping P1 (team): is on the way
30:55 ping P1 (team): is on the way
30:56 ping P1 (team): is on the way
30:56 share P1 (team): Camille - Respawning in 12s
30:57 share P1 (team): Camille - Respawning in 12s
30:58 ping P2 (team): wants to push forward
31:08 objective blue P2 took Mountain dragon (assist P1,P3,P4,P5)
31:18 building red P8 destroyed blue mid base tower
31:34 ping P3 (team): is asking for assistance
31:34 ping P6 (team): signals that enemies are missing
31:35 ping P6 (team): signals that enemies are missing
31:40 kill P1 killed P10 (assist P3,P5)
31:44 share P10 (team): Garen used R - Demacian Justice
31:50 ping P5 (team): wants to push forward
31:51 kill P7 killed P5
31:59 kill P9 killed P2 (assist P6)
32:03 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.
32:11 ping P7 (team): signals that enemies are missing
32:13 ping P7 (team): signals that enemies are missing
32:14 ping P7 (team): signals that enemies are missing
32:15 kill P4 killed P8 (assist P3)
32:16 system: [Party] P6 (Camille): Zed - Respawning in 56s
32:17 system: [Party] P6 (Camille): Zed - Respawning in 55s
32:18 system: [Party] P6 (Camille): Zed - Respawning in 55s
32:18 system: [Party] P6 (Camille): Zed - Respawning in 54s
32:19 system: [Party] P6 (Camille): Zed - Respawning in 53s
32:20 system: [Party] P6 (Camille): Zed - Respawning in 52s
32:20 ping P8 (team): signals that enemies are missing
32:33 ping P10 (team): signals that enemies are missing
32:38 kill P3 killed P7 (shutdown of 6-kill streak)
32:39 ping P8 (team): signals that enemies are missing
32:39 ping P7 (team): signals that enemies are missing
32:39 kill P9 killed P3 (assist P7)
32:49 kill P4 killed P6 (assist P1,P5)
32:51 system: [Party] P8 (Zed): Talon - Respawning in 47s
32:52 system: [Party] P8 (Zed): Camille - Respawning in 57s
32:53 kill P1 killed P9 (assist P4,P5; shutdown of 3-kill streak)
32:58 building red minions destroyed blue top base tower
33:02 system: [Party] P7 (Talon): Zed - Respawning in 10s
33:03 system: [Party] P7 (Talon): Zed - Respawning in 9s
33:32 ping P4 (team): wants to push forward
33:32 ping P4 (team): signals to retreat
33:55 system: [Party] P6 (Camille): Zed - Alive
33:56 system: [Party] P6 (Camille): Zed - Alive
33:57 system: [Party] P6 (Camille): Zed - Alive
33:59 ping P4 (team): signals to retreat
34:15 ping P9 (team): is on the way
34:31 ping P2 (team): is defending the Inhibitor (1%)
34:45 kill P9 killed P5 (assist P7,P10)
35:05 announcement: Objective Bounties are available soon
35:13 ping P7 (team): signals enemy has vision here
35:16 ping P8 (team): is on the way
35:25 P10 has hit a new milestone on Takedowns: 775!
35:25 kill P8 killed P2 (assist P10)
35:32 ping P4 (team): signals to retreat
35:45 share P10 (team): Mountain Drake - Spawning in 0:24
35:46 share P10 (team): Baron Nashor - Spawning in 0:27
35:59 ping P9 (team): signals enemy has vision here
36:04 ping P7 (team): signals that enemies are missing
36:05 ping P7 (team): signals that enemies are missing
36:09 kill P6 killed P3
36:15 objective red P7 took Mountain dragon (assist P8,P9,P10)
36:16 ping P1 (team): signals that enemies are missing
36:20 ping P2 (team): is on the way
36:38 kill P2 killed P6
36:49 kill P1 killed P9
36:59 share P9 (team): Garen used Ignite
37:00 share P9 (team): Garen used R - Demacian Justice
37:01 share P9 (team): Garen used R - Demacian Justice
37:15 ping P2 (team): signals enemy has vision here
37:16 ping P5 (team): signals to retreat
37:20 ping P10 (team): has targeted the Rift Scuttler (100%)
37:28 ping P5 (team): signals to retreat
37:28 ping P1 (team): signals enemy has vision here
37:32 ping P7 (team): signals enemy has vision here
37:39 kill P10 killed P3
37:43 ping P5 (team): signals to retreat
37:44 ping P5 (team): signals to retreat
37:44 ping P8 (team): is on the way
37:45 ping P7 (team): signals that enemies are missing
37:55 ping P8 (team): signals that enemies are missing
37:56 kill P5 killed P10 (assist P1,P4)
37:59 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.
38:02 share P7 (team): Wait For R - 8s
38:03 kill P1 killed P6 (assist P2,P4,P5)
38:06 ping P6 (team): signals that enemies are missing
38:07 kill P8 killed P4 (assist P6)
38:15 share P6 (team): Zed - Alive
38:25 ping P4 (team): signals that enemies are missing
38:26 ping P4 (team): is asking for assistance
38:27 ping P4 (team): is asking for assistance
38:28 ping P8 (team): is on the way
38:33 kill P1 killed P7 (assist P2,P5)
38:34 ping P7 (team): signals that enemies are missing
38:36 ping P4 (team): signals to retreat
38:36 share P7 (team): Garen used Flash
38:37 ping P4 (team): signals to retreat
38:37 share P7 (team): Mordekaiser used R - Realm of Death
38:37 share P7 (team): Mordekaiser used Primal Smite
38:37 share P7 (team): Blitzcrank used R - Static Field
38:37 share P7 (team): Garen used R - Demacian Justice
38:39 ping P7 (team): signals that enemies are missing
38:41 share P8 (team): Wait For R - 15s
38:54 share P2 (team): Mountain Drake - Spawning in 2:22
39:10 ping P5 (team): is on the way
39:17 ping P2 (team): is on the way
39:20 share P1 (team): Mountain Drake - Spawning in 1:55
39:20 share P2 (team): Talon - Respawning in 15s
39:22 share P1 (team): Mountain Drake - Spawning in 1:54
39:40 building blue P4 destroyed red mid inner tower
39:44 kill P3 killed P9 (assist P1,P2,P4,P5)
40:06 ping P5 (team): signals to retreat
40:07 ping P5 (team): signals to retreat
40:09 ping P5 (team): signals to retreat
40:28 kill P4 killed P6 (assist P1,P2,P5)
40:29 ping P8 (team): is on the way
40:31 ping P6 (team): signals that enemies are missing
40:31 ping P8 (team): is on the way
40:32 ping P1 (team): signals to be cautious
40:32 ping P6 (team): signals that enemies are missing
40:32 ping P1 (team): signals to be cautious
40:36 kill P8 killed P4 (assist P6)
40:45 kill P2 killed P8 (shutdown of 3-kill streak)
40:47 ping P1 (team): is on the way
40:53 kill P2 killed P10 (assist P1,P3,P5; double kill)
40:59 ping P2 (team): wants to push forward
41:10 ping P2 (team): is on the way
41:10 building red minions destroyed blue top inhibitor
41:13 ping P7 (team): signals that enemies are missing
41:27 kill P1 killed P7 (assist P2,P3)
41:28 ping P7 (team): signals that enemies are missing
41:34 objective blue P2 took Mountain dragon (assist P1,P3,P5)
41:34 objective blue team claimed dragon soul
41:37 ping P5 (team): is on the way
41:39 building red P9 destroyed blue mid nexus tower
41:42 ping P7 (team): signals that enemies are missing
41:47 P5 has hit a new milestone on Overclocked: 70!
41:47 kill P1 killed P9 (assist P5)
41:50 building red minions destroyed blue mid inhibitor
41:51 kill P4 killed P6 (assist P1,P2,P3,P5)
41:53 system: [Party] P6 (Camille): Zed - Alive
41:54 system: [Party] P6 (Camille): Zed - Alive
41:55 ping P2 (team): is on the way
41:56 ping P2 (team): is on the way
41:57 ping P2 (team): wants to push forward
42:08 ping P5 (team): is on the way
42:18 share P2 (team): Talon - Respawning in 12s
42:19 ping P2 (team): wants to push forward
42:20 ping P2 (team): wants to push forward
42:28 announcement: Objective Bounties are available soon
42:32 P1 has hit a new milestone on Epic Monsters Killed: 3!
42:32 objective blue P2 took Baron (assist P1,P3)
43:09 kill P8 killed P3 (assist P7)
43:09 ping P5 (team): wants to push forward
43:09 ping P7 (team): signals that enemies are missing
43:15 ping P9 (team): is on the way
43:22 ping P5 (team): is on the way
43:24 share P2 (team): Wait For Mordekaiser Ghost - 74s
43:30 ping P5 (team): signals to retreat
43:45 ping P8 (team): is on the way
44:05 kill P2 killed P7 (assist P4,P5)
44:24 ping P8 (team): is on the way
44:33 kill P4 killed P8 (assist P1,P3,P5)
44:35 kill P3 killed P6 (assist P1,P4,P5)
44:43 kill P1 killed P9 (assist P5)
44:45 ping P2 (team): is on the way
44:48 ping P2 (team): signals enemy has vision here
44:55 ping P2 (team): wants to push forward
45:17 ping P2 (team): wants to push forward
45:17 building blue P3 destroyed red bot inner tower
45:27 building blue P4 destroyed red mid base tower
45:30 building blue P5 destroyed red mid inhibitor
45:31 building blue P2 destroyed red bot base tower
45:32 system: [Party] P9 (Tristana): Camille Unleashed Teleport - Ready
45:35 building blue P3 destroyed red bot inhibitor
45:38 ping P1 (team): signals to retreat
45:38 building red minions destroyed blue mid nexus tower
45:42 ping P7 (team): is on the way
45:46 share P2 (team): Veigar Unleashed Teleport - Ready
45:57 kill P2 killed P7
46:02 ping P5 (team): signals enemy has vision here
46:05 ping P1 (team): is on the way
46:12 ping P2 (team): signals enemy has vision here
46:13 ping P4 (team): is asking for assistance
46:20 kill P8 killed P2 (assist P10; shutdown of 5-kill streak)
46:27 kill P3 killed P6 (assist P4)
46:29 ping P6 (team): signals that enemies are missing
46:36 ping P5 (team): is on the way
46:37 ping P5 (team): is on the way
46:47 kill P1 killed P8 (assist P5)
46:50 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.
46:50 ping P5 (team): is on the way
47:15 ping P4 (team): signals enemy has vision here
47:23 ping P4 (team): signals enemy has vision here
47:26 ping P1 (team): is on the way
47:28 ping P1 (team): is on the way
47:29 ping P2 (team): is on the way
47:42 ping P5 (team): signals that enemies are missing
47:47 ping P2 (team): signals to all in
47:56 ping P5 (team): wants to push forward
47:58 ping P5 (team): signals to retreat
47:59 ping P6 (team): signals that enemies are missing
48:03 objective blue P2 took Elder dragon (assist P1,P3)
48:04 system: [Party] P8 (Zed): Talon - Alive
48:10 ping P5 (team): is on the way
48:12 ping P2 (team): wants to push forward
48:13 ping P4 (team): is asking for assistance
48:14 ping P4 (team): is asking for assistance
48:14 ping P2 (team): wants to push forward
48:14 ping P4 (team): is asking for assistance
48:15 ping P2 (team): wants to push forward
48:15 ping P4 (team): is asking for assistance
48:15 ping P2 (team): wants to push forward
48:17 ping P3 (team): is asking for assistance
48:18 ping P3 (team): is asking for assistance
48:19 share P10 (team): Veigar - Alive
48:20 share P10 (team): Veigar - Alive
48:20 share P2 (team): Camille - Alive
48:20 share P10 (team): Veigar - Alive
48:20 share P2 (team): Camille - Alive
48:26 ping P2 (team): wants to push forward
48:29 share P9 (team): Veigar - Alive
48:35 building blue P1 destroyed red mid nexus tower
48:36 ping P2 (team): has targeted the Nexus Turret (1%)
48:37 ping P2 (team): has targeted the Nexus Turret (100%)
48:38 building blue P2 destroyed red mid nexus tower
48:43 kill P2 killed P8 (assist P1,P3,P5)
48:45 P6 disconnected (at game end)
48:45 P10 disconnected (at game end)
48:46 chat P2 [All] #489: gg
48:46 P1 disconnected (at game end)
48:46 chat P4 [All] #491: Gg
48:46 chat P2 [All] #492: ez
48:48 chat P2 [All] #493: hoily

Task for game 5658850101: judge each of its 5 chat lines (#39, #489, #491, #492, #493). Output one JSON line per chat line, with "game": 5658850101.


### Game 5661563343

Game: queue Solo. Roster:
P1 blue TOP Sion EMERALD IV
P2 blue JUNGLE Shaco PLATINUM IV
P3 blue MIDDLE Jayce PLATINUM IV
P4 blue BOTTOM Yunara EMERALD II
P5 blue UTILITY Brand PLATINUM I
P6 red TOP Olaf PLATINUM II
P7 red JUNGLE Diana PLATINUM II
P8 red MIDDLE Veigar EMERALD IV
P9 red BOTTOM Lucian PLATINUM I
P10 red UTILITY Nami PLATINUM I

Events:
00:03 share P10 (team): E - Ready
00:36 ping P4 (team): signals that enemies are missing
00:37 ping P4 (team): signals enemy has vision here
00:40 share P10 (team): E - Ready
00:45 ping P3 (team): is on the way
00:45 ping P2 (team): signals that enemies are missing
00:46 ping P2 (team): signals that enemies are missing
00:47 ping P3 (team): is on the way
00:55 ping P4 (team): signals that enemies are missing
00:55 ping P6 (team): signals enemy has vision here
00:57 ping P8 (team): signals that enemies are missing
01:03 share P4 (team): Diana used Flash
01:07 ping P7 (team): is asking for assistance
01:08 kill P3 killed P7 (assist P2; first blood)
01:53 ping P1 (team): signals that enemies are missing
01:55 ping P1 (team): signals that enemies are missing
02:07 ping P4 (team): signals that enemies are missing
02:08 ping P4 (team): signals that enemies are missing
02:13 ping P4 (team): signals that enemies are missing
02:19 kill P6 killed P1
02:47 ping P7 (team): is on the way
02:52 ping P2 (team): has targeted P7 - (Diana)
02:55 kill P4 killed P9 (assist P5)
02:56 kill P10 killed P4 (assist P9)
03:00 share P9 (team): Yunara used Barrier
03:00 share P9 (team): Yunara used Flash
03:01 share P9 (team): Brand used Ignite
03:02 kill P2 killed P7
03:04 share P4 (team): Lucian used Flash
03:04 share P4 (team): Lucian used Barrier
03:05 share P4 (team): Nami used Heal
03:10 kill P5 killed P10 (assist P4)
03:18 ping P6 (team): signals enemy has vision here
03:57 ping P7 (team): signals that enemies are missing
03:58 ping P7 (team): signals that enemies are missing
04:04 ping P2 (team): signals to retreat
04:21 ping P10 (team): signals enemy has vision here
04:40 kill P6 killed P1
04:42 kill P1 killed P6
04:49 ping P4 (team): signals enemy has vision here
05:00 ping P7 (team): is on the way
05:01 share P1 (team): Olaf Flash
05:04 ping P2 (team): signals that enemies are missing
05:52 ping P7 (team): is on the way
06:01 ping P2 (team): signals that enemies are missing
06:02 ping P2 (team): signals that enemies are missing
06:05 ping P4 (team): signals that enemies are missing
06:06 ping P4 (team): is on the way
06:06 ping P7 (team): is on the way
06:08 ping P9 (team): signals that enemies are missing
06:14 ping P4 (team): signals to retreat
06:18 kill P8 killed P3 (assist P7)
06:20 share P3 (team): Veigar used Flash
06:21 share P3 (team): Veigar used R - Primordial Burst
06:23 ping P7 (team): is asking for vision
06:25 ping P7 (team): is on the way
06:25 share P9 (team): Brand used Flash
06:27 share P9 (team): Brand used Flash
06:27 ping P9 (team): signals that enemies are missing
06:43 ping P7 (team): signals to all in
06:43 kill P2 killed P8
06:45 ping P4 (team): is on the way
06:45 share P8 (team): Shaco used Ignite
06:45 ping P4 (team): is on the way
06:46 ping P4 (team): is on the way
06:50 ping P10 (team): signals that enemies are missing
06:58 kill P1 killed P6
07:02 kill P3 killed P7 (assist P2)
07:06 ping P7 (team): signals to all in
07:06 ping P7 (team): is asking for assistance
07:08 ping P7 (team): is asking for assistance
07:13 kill P5 killed P9 (assist P4)
07:16 ping P9 (team): signals that enemies are missing
07:22 ping P7 (team): signals that enemies are missing
07:23 ping P7 (team): signals that enemies are missing
07:24 ping P2 (team): has targeted the Chemtech Drake (71%)
07:36 objective blue P2 took Chemtech dragon (assist P5)
07:45 ping P4 (team): signals that enemies are missing
07:47 ping P4 (team): signals enemy has vision here
08:25 ping P4 (team): signals that enemies are missing
08:25 ping P1 (team): signals that enemies are missing
08:25 ping P7 (team): is asking for assistance
08:25 ping P4 (team): signals that enemies are missing
08:26 ping P7 (team): is asking for assistance
08:26 ping P1 (team): signals to retreat
08:27 ping P10 (team): is on the way
08:27 ping P1 (team): signals to retreat
08:52 ping P4 (team): signals enemy has vision here
08:53 ping P3 (team): signals that enemies are missing
08:59 objective red P7 took Voidgrubs (assist P10)
09:03 objective red P7 took Voidgrubs (assist P10)
09:06 ping P7 (team): is asking for assistance
09:08 ping P7 (team): is asking for assistance
09:14 objective red P7 took Voidgrubs
09:14 P7 has hit a new milestone on Epic Monsters Killed: 5,860!
09:48 ping P1 (team): signals that enemies are missing
09:49 ping P1 (team): signals enemy has vision here
10:00 share P5 (team): Nami used Flash
10:00 share P5 (team): Nami Heal
10:13 ping P7 (team): is on the way
10:14 share P3 (team): Red Brambleback (North) - Spawning in 0:07
10:24 share P9 (team): Yunara used Barrier
10:24 share P9 (team): Yunara used Flash
10:29 share P5 (team): Lucian used Flash
10:29 share P5 (team): Lucian used Barrier
10:29 share P5 (team): Nami used Heal
10:30 share P5 (team): Nami Flash
10:31 kill P2 killed P6 (assist P1)
10:37 share P2 (team): Olaf used Flash
10:38 share P2 (team): Olaf used Ghost
10:38 ping P7 (team): is on the way
10:42 chat P1 [All] #111: mad bro?
11:02 ping P4 (team): signals that enemies are missing
11:14 ping P4 (team): signals enemy has vision here
11:14 ping P7 (team): signals to all in
11:19 ping P2 (team): signals that enemies are missing
11:22 ping P5 (team): is on the way
11:23 ping P5 (team): is asking for assistance
11:23 ping P4 (team): is on the way
11:24 ping P5 (team): is asking for assistance
11:26 ping P5 (team): is asking for assistance
11:28 ping P10 (team): signals that enemies are missing
11:33 kill P2 killed P7 (assist P4)
11:39 ping P5 (team): has targeted P10 - (Nami)
11:43 kill P4 killed P10 (assist P5)
12:16 ping P4 (team): signals that enemies are missing
12:27 ping P1 (team): signals that enemies are missing
12:28 ping P1 (team): signals that enemies are missing
12:43 ping P10 (team): has targeted P5 - (Brand)
12:45 ping P10 (team): signals that enemies are missing
12:53 ping P7 (team): is on the way
12:56 ping P7 (team): is on the way
12:56 kill P1 killed P6
13:01 ping P2 (team): is on the way
13:02 ping P5 (team): signals that enemies are missing
13:07 ping P10 (team): signals to retreat
13:09 ping P7 (team): is on the way
13:18 kill P5 killed P7 (assist P4)
13:20 ping P3 (team): signals to be cautious
13:20 kill P9 killed P4 (assist P7,P10)
13:22 share P4 (team): Lucian used Barrier
13:22 ping P3 (team): signals everyone to back away from P8 - (Veigar)
13:26 ping P7 (team): signals that enemies are missing
13:28 ping P5 (team): is asking for assistance
13:29 kill P8 killed P5 (assist P9,P10; shutdown of 3-kill streak)
13:48 ping P4 (team): is on the way
13:52 share P5 (team): Lucian used Barrier
13:53 share P5 (team): Lucian used R - The Culling
13:57 ping P7 (team): signals that enemies are missing
13:58 objective blue P2 took Infernal dragon (assist P3)
14:01 ping P4 (team): is on the way
14:32 ping P10 (team): signals enemy has vision here
15:01 ping P10 (team): signals that enemies are missing
15:03 ping P2 (team): signals that enemies are missing
15:20 ping P8 (team): signals enemy has vision here
15:27 ping P5 (team): signals that enemies are missing
15:30 objective red P7 took Herald
15:51 P7 has hit a new milestone on Lunar Embraces: 43,050!
15:58 chat P1 [All] #158: what did you even back to buy
16:10 ping P3 (team): signals to all in
16:26 kill P2 killed P7 (assist P3)
16:30 kill P6 killed P1 (shutdown of 3-kill streak)
16:30 kill P4 killed P9
16:33 ping P9 (team): signals that enemies are missing
16:41 share P1 (team): Wait For Sion Flash - 288s
16:42 share P1 (team): Olaf used Flash
16:42 share P1 (team): Olaf used R - Ragnarok
16:46 building blue P4 destroyed red bot outer tower
16:53 ping P1 (team): signals to retreat
17:25 ping P9 (team): signals that enemies are missing
17:29 ping P4 (team): signals that enemies are missing
17:45 ping P1 (team): signals enemy has vision here
17:45 ping P6 (team): signals enemy has vision here
18:06 kill P4 killed P10 (assist P5)
18:23 ping P4 (team): signals that enemies are missing
18:34 ping P5 (team): is on the way
18:37 share P1 (team): Olaf Ghost
18:38 share P1 (team): Olaf R
18:45 kill P1 killed P6 (assist P5)
18:54 ping P2 (team): is on the way
18:59 ping P7 (team): signals that enemies are missing
19:01 ping P5 (team): signals that enemies are missing
19:02 ping P5 (team): signals that enemies are missing
19:10 ping P10 (team): is asking for assistance
19:12 kill P7 killed P5
19:14 kill P1 killed P10
19:16 share P9 (team): Nami - Respawning in 28s
19:17 share P9 (team): Nami - Respawning in 27s
19:18 share P5 (team): Diana used R - Moonfall
19:22 kill P7 killed P1 (assist P10; double kill)
19:24 ping P6 (team): signals to retreat
19:27 kill P1 killed P7 (assist P5)
19:27 objective blue P2 took Hextech dragon
19:33 kill P2 killed P9 (assist P4)
19:51 kill P8 killed P4
19:54 share P4 (team): Veigar used Flash
19:54 share P4 (team): Veigar used R - Primordial Burst
19:55 share P9 (team): Yunara used Flash
19:55 share P4 (team): Lucian used Flash
19:56 share P8 (team): Yunara used Barrier
20:07 ping P4 (team): signals enemy has vision here
20:09 ping P7 (team): signals that enemies are missing
20:14 building red P6 destroyed blue top outer tower
20:15 building blue P3 destroyed red bot inner tower
20:17 kill P2 killed P10
20:20 ping P3 (team): is on the way
20:21 share P9 (team): Nami - Respawning in 27s
20:21 kill P7 killed P2 (assist P10; shutdown of 7-kill streak)
20:27 kill P8 killed P3 (assist P7)
20:33 kill P9 killed P5 (assist P8)
20:43 building red P7 destroyed blue mid outer tower
20:53 kill P8 killed P4 (assist P7,P9)
20:55 ping P5 (team): signals enemy has vision here
20:57 kill P6 killed P1
20:57 kill minions/turret killed P7
21:00 building red P8 destroyed blue mid inner tower
21:17 ping P10 (team): signals that enemies are missing
21:20 share P1 (team): Olaf used Ghost
21:27 announcement: Objective Bounties are available soon
21:32 ping P4 (team): signals enemy has vision here
21:36 ping P10 (team): signals enemy has vision here
21:44 ping P2 (team): is defending the Outer Turret (Plating 5/5)
21:59 ping P7 (team): signals that enemies are missing
22:01 ping P8 (team): signals enemy has vision here
22:03 building blue P3 destroyed red top outer tower
22:09 ping P1 (team): is on the way
22:10 ping P4 (team): signals enemy has vision here
22:10 ping P5 (team): signals that enemies are missing
22:11 kill P8 killed P5 (assist P10)
22:12 ping P4 (team): signals enemy has vision here
22:21 kill P2 killed P6 (assist P1)
22:23 ping P7 (team): is on the way
22:32 ping P10 (team): signals enemy has vision here
22:42 ping P4 (team): is on the way
22:46 share P3 (team): Hextech Drake - Spawning in 1:41
22:56 ping P4 (team): is on the way
22:57 ping P4 (team): is on the way
22:57 ping P6 (team): signals to retreat
23:05 kill P4 killed P9
23:12 ping P9 (team): signals that enemies are missing
23:12 ping P2 (team): has targeted P10 - (Nami)
23:12 ping P9 (team): signals that enemies are missing
23:17 kill P4 killed P10 (assist P2,P3,P5)
23:25 share P3 (team): Hextech Drake - Spawning in 1:03
23:26 kill P8 killed P1 (assist P6,P7)
23:44 ping P7 (team): is asking for assistance
23:52 ping P7 (team): is on the way
24:00 share P4 (team): Hextech Drake - Spawning in 0:27
24:01 share P4 (team): Hextech Drake - Spawning in 0:26
24:08 ping P6 (team): is on the way
24:08 ping P7 (team): is on the way
24:11 ping P4 (team): is on the way
24:13 kill P6 killed P5 (assist P7,P9,P10)
24:17 kill P6 killed P3 (assist P7,P10; double kill)
24:18 ping P3 (team): is asking for assistance
24:19 kill P2 killed P10
24:20 kill P4 killed P6 (assist P3,P5)
24:22 kill P7 killed P4 (assist P6,P10; shutdown of 3-kill streak)
24:30 ping P7 (team): is on the way
24:32 ping P7 (team): is on the way
24:35 kill P2 killed P9 (assist P5)
24:37 kill P8 killed P2 (shutdown of 3-kill streak)
24:38 kill P1 killed P8 (assist P2; shutdown of 7-kill streak)
24:42 share P2 (team): Diana - Alive
24:43 share P2 (team): Diana - Alive
24:47 ping P4 (team): signals that enemies are missing
24:49 ping P2 (team): signals to retreat
24:50 share P2 (team): Diana - Alive
25:12 kill P1 killed P7
25:13 ping P2 (team): signals that enemies are missing
25:18 ping P4 (team): is on the way
25:19 ping P4 (team): is on the way
25:27 ping P2 (team): is on the way
25:29 ping P7 (team): signals that enemies are missing
25:31 ping P7 (team): signals that enemies are missing
25:34 ping P7 (team): signals that enemies are missing
25:42 kill P6 killed P3
25:44 kill P4 killed P6 (assist P3)
25:45 objective blue P2 took Hextech dragon (assist P1,P4)
25:45 objective blue team claimed dragon soul
25:54 ping P3 (team): signals that enemies are missing
25:56 kill P8 killed P1 (assist P9,P10)
25:57 ping P3 (team): has targeted the Outer Turret (Plating 2/5)
26:00 kill P1 killed P10 (assist P4,P5)
26:02 kill P1 killed P9 (assist P4,P5; double kill)
26:03 building blue P4 destroyed red mid outer tower
26:19 ping P8 (team): signals enemy has vision here
27:01 ping P1 (team): is on the way
27:01 share P1 (team): Unleashed Teleport - Ready
27:02 ping P5 (team): signals to retreat
27:04 ping P4 (team): is asking for assistance
27:07 ping P2 (team): is on the way
27:20 building red P6 destroyed blue bot outer tower
27:31 ping P4 (team): is on the way
27:31 ping P3 (team): is asking for assistance
27:33 ping P10 (team): signals to retreat
27:37 kill P1 killed P6
27:46 kill P8 killed P5
27:54 kill P3 killed P8 (assist P2,P5)
28:03 ping P1 (team): is asking for assistance
28:03 ping P4 (team): signals that enemies are missing
28:04 share P8 (team): Shaco used Ignite
28:04 ping P1 (team): is asking for assistance
28:04 ping P4 (team): signals that enemies are missing
28:09 ping P2 (team): has targeted the Baron Nashor (100%)
28:21 building blue P4 destroyed red mid inner tower
28:42 ping P1 (team): signals to retreat
28:42 kill P6 killed P3 (assist P7)
28:43 ping P1 (team): is asking for assistance
28:46 share P3 (team): Diana used R - Moonfall
29:13 ping P5 (team): signals that enemies are missing
29:14 ping P5 (team): signals to all in
29:17 kill P8 killed P1 (assist P10; shutdown of 3-kill streak)
29:18 ping P3 (team): is asking for assistance
29:19 ping P3 (team): is asking for assistance
29:21 ping P3 (team): is asking for assistance
29:23 kill P1 killed P10
29:25 ping P5 (team): is asking for assistance
29:25 ping P8 (team): signals enemy has vision here
29:36 ping P7 (team): signals that enemies are missing
29:41 objective blue P4 took Baron (assist P2,P5)
29:50 ping P10 (team): signals enemy has vision here
29:53 ping P10 (team): signals enemy has vision here
30:01 ping P1 (team): signals enemy has vision here
30:09 ping P10 (team): signals to retreat
30:11 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.
30:12 kill P2 killed P8
30:34 building blue P4 destroyed red mid base tower
30:36 ping P7 (team): is on the way
30:38 ping P7 (team): is on the way
30:38 ping P5 (team): signals that enemies are missing
30:43 ping P7 (team): is on the way
30:45 ping P7 (team): is on the way
30:45 building blue P4 destroyed red mid inhibitor
30:47 kill P7 killed P4 (assist P9,P10)
30:58 share P6 (team): Jayce used Flash
31:03 ping P4 (team): is asking for assistance
31:08 ping P4 (team): signals enemy has vision here
31:18 kill P2 killed P10 (assist P3,P5)
31:21 kill P2 killed P7 (assist P3,P5; double kill)
31:24 share P4 (team): Elder Dragon - Spawning in 0:21
31:25 share P4 (team): Elder Dragon - Spawning in 0:20
31:47 kill P1 killed P8
32:04 objective blue P3 took Elder dragon (assist P2)
32:19 share P1 (team): Wait For R - 7s
32:22 ping P3 (team): is on the way
32:25 kill P7 killed P5
32:35 kill P1 killed P10 (assist P2,P4)
32:43 kill P3 killed P7 (assist P1,P2,P4)
32:48 building blue P2 destroyed red mid nexus tower
32:51 building blue P3 destroyed red mid nexus tower
32:53 chat P7 [All] #351: report our lucian and veigar afk
32:54 chat P2 [All] #352: jung diff
32:55 building blue minions destroyed red bot base tower
32:56 kill P2 killed P6 (assist P1,P3,P4)
33:01 kill P4 killed P9 (assist P3)
33:02 kill P9 killed P4 (assist P6)
33:04 kill P6 killed P1 (shutdown of 3-kill streak)
33:07 chat P4 [All] #358: gg
33:07 chat P1 [All] #359: gg top gap

Task for game 5661563343: judge each of its 6 chat lines (#111, #158, #351, #352, #358, #359). Output one JSON line per chat line, with "game": 5661563343.


### Game 5657538135

Game: queue Solo. Roster:
P1 blue TOP Kled PLATINUM II
P2 blue JUNGLE Karthus PLATINUM II
P3 blue MIDDLE Qiyana PLATINUM III
P4 blue BOTTOM Jhin PLATINUM III
P5 blue UTILITY Nasus PLATINUM IV
P6 red TOP Teemo PLATINUM II
P7 red JUNGLE Nocturne PLATINUM I
P8 red MIDDLE Ekko GOLD I
P9 red BOTTOM Viktor PLATINUM III
P10 red UTILITY Zilean EMERALD IV

Events:
00:47 ping P9 (team): signals that enemies are missing
02:59 ping P5 (team): has targeted P10 - (Zilean)
03:10 kill P4 killed P10 (assist P5; first blood)
03:12 ping P10 (team): has targeted P4 - (Jhin)
03:12 ping P8 (team): signals enemy has vision here
03:15 kill P4 killed P9 (assist P5; double kill)
03:15 kill P7 killed P4 (assist P9,P10)
03:22 kill P6 killed P1
03:26 share P1 (team): Teemo used Flash
03:27 share P1 (team): Teemo Ignite
03:38 chat P5 [All] #10: your fuckign trash
03:39 ping P3 (team): signals that enemies are missing
03:45 chat P5 [All] #12: noct
03:46 chat P5 [All] #13: yo
03:47 chat P5 [All] #14: noct
03:49 chat P5 [All] #15: you
03:50 chat P5 [All] #16: are
03:53 chat P5 [All] #17: garbage
03:59 chat P8 [All] #18: HAHAHAHAHAHA
03:59 ping P8 (team): signals enemy has vision here
04:04 ping P1 (team): signals enemy has vision here
04:43 ping P3 (team): signals that enemies are missing
04:44 ping P1 (team): is asking for assistance
04:46 ping P3 (team): signals to be cautious
05:07 kill P6 killed P1
05:09 kill P2 killed P6 (assist P1)
05:10 ping P1 (team): is asking for assistance
05:11 ping P1 (team): is on the way
06:03 ping P3 (team): signals to be cautious
06:12 ping P8 (team): is on the way
06:13 ping P8 (team): is on the way
06:13 ping P3 (team): signals to be cautious
06:18 ping P8 (team): is on the way
06:27 ping P10 (team): signals that enemies are missing
06:29 ping P3 (team): signals that enemies are missing
06:35 kill P10 killed P2
06:52 ping P3 (team): is on the way
06:54 ping P8 (team): signals that enemies are missing
06:55 kill P7 killed P4 (assist P9)
06:56 kill P5 killed P9 (assist P4)
06:57 ping P8 (team): signals that enemies are missing
07:01 kill P3 killed P6 (assist P1)
07:01 P3 has hit a new milestone on Ringers: 27,383!
07:07 kill P10 killed P5 (assist P9)
07:12 ping P3 (team): is asking for assistance
07:15 ping P2 (team): signals to retreat
07:24 system: P5 (Nasus) has exchanged Exhaust to Ignite
07:42 ping P3 (team): signals that enemies are missing
07:55 ping P1 (team): signals enemy has vision here
07:55 kill P3 killed P10
07:58 share P10 (team): Qiyana used Flash
07:58 share P10 (team): Qiyana used Ignite
07:59 share P10 (team): Qiyana - Alive
08:00 ping P3 (team): signals that enemies are missing
08:08 share P1 (team): Ignite - Ready
08:08 share P10 (team): Qiyana Flash
08:09 share P10 (team): Qiyana used Ignite
08:12 ping P10 (team): is on the way
08:13 ping P10 (team): is on the way
08:20 objective red P7 took Voidgrubs
08:24 objective red P7 took Voidgrubs
08:27 ping P8 (team): signals that enemies are missing
08:31 kill P6 killed P1
08:33 objective red P7 took Voidgrubs
08:39 ping P8 (team): is on the way
08:39 system: P5 (Nasus) has exchanged Ignite to Exhaust
08:42 ping P8 (team): signals enemy has vision here
08:43 ping P8 (team): signals enemy has vision here
08:44 ping P8 (team): is asking for assistance
08:46 P4 has hit a new milestone on Grand Finales: 371!
08:46 kill P4 killed P9 (assist P5)
08:50 kill P7 killed P2 (assist P6)
08:54 ping P10 (team): is on the way
08:55 ping P10 (team): has targeted P3 - (Qiyana)
08:56 kill P2 killed P6
08:56 ping P10 (team): is on the way
08:58 ping P3 (team): signals that enemies are missing
09:00 ping P10 (team): is on the way
09:16 ping P2 (team): signals that enemies are missing
09:18 kill P10 killed P3 (assist P7,P8)
09:20 ping P8 (team): signals enemy has vision here
09:28 ping P2 (team): signals that enemies are missing
09:32 ping P7 (team): has targeted the Chemtech Drake (80%)
09:40 ping P8 (team): is on the way
09:42 share P2 (team): Nasus - Alive
09:46 objective red P7 took Chemtech dragon (assist P8)
09:54 ping P3 (team): signals that enemies are missing
10:09 kill P6 killed P1
10:16 ping P8 (team): signals that enemies are missing
10:17 ping P10 (team): signals enemy has vision here
10:18 ping P10 (team): signals enemy has vision here
10:19 ping P10 (team): signals enemy has vision here
10:21 ping P7 (team): signals to retreat
10:37 share P1 (team): R - Ready (In range: No Targets)
10:41 ping P8 (team): is on the way
10:46 kill P7 killed P4 (assist P9,P10)
10:53 ping P3 (team): signals that enemies are missing
10:57 chat P4 [All] #97: why gank a losing lane
10:58 kill P10 killed P5 (assist P7,P9)
11:04 chat P5 [All] #99: fr
11:09 chat P5 [All] #100: you are ass still
11:16 ping P1 (team): is on the way
11:21 ping P2 (team): signals that enemies are missing
11:33 ping P8 (team): signals that enemies are missing
11:49 ping P3 (team): signals to be cautious
11:52 kill P1 killed P6 (assist P3)
12:04 kill P8 killed P2
12:20 system: P5 (Nasus) has exchanged Flash to Ghost
12:22 ping P3 (team): signals that enemies are missing
12:36 ping P3 (team): signals that enemies are missing
13:09 kill P2 killed P8 (assist P3)
13:13 kill P7 killed P3 (assist P8)
13:16 system: P5 (Nasus) has exchanged Ghost to Flash
13:27 P6 disconnected
13:27 kill P9 killed P4 (assist P10)
13:37 kill P9 killed P5 (assist P7,P10; double kill)
13:38 kill P1 killed P6
13:44 P6 reconnected
13:51 building red P10 destroyed blue bot outer tower
14:13 ping P8 (team): is on the way
14:13 ping P10 (team): is on the way
14:14 ping P8 (team): is on the way
14:14 ping P10 (team): is on the way
14:22 kill P3 killed P10
14:24 kill P8 killed P3 (assist P10)
14:34 ping P1 (team): is on the way
14:43 share P3 (team): Wait For Karthus R - 10s
14:45 ping P1 (team): is on the way
14:49 share P3 (team): Wait For Karthus R - 5s
14:53 kill P8 killed P2
14:54 ping P1 (team): is on the way
14:58 kill P6 killed P1
14:58 kill P2 killed P9 (assist P4,P5)
14:58 kill P2 killed P6 (assist P1; double kill)
15:07 kill P7 killed P4 (assist P8)
15:24 building red P10 destroyed blue mid outer tower
15:37 ping P1 (team): is on the way
15:39 objective red P7 took Hextech dragon
15:47 ping P3 (team): signals to be cautious
15:49 P3 has hit a new milestone on Privileged: 342,320!
15:54 share P4 (team): Qiyana R - Ready
15:55 share P4 (team): Wait For Qiyana R - 91s
15:58 kill P4 killed P7 (assist P1,P3,P5; shutdown of 6-kill streak)
16:07 ping P3 (team): signals enemy has vision here
16:09 ping P10 (team): signals that enemies are missing
16:13 kill P6 killed P1 (assist P8,P9)
16:23 ping P10 (team): signals that enemies are missing
16:23 ping P5 (team): signals to retreat
16:30 objective blue P2 took Herald
16:38 system: P5 (Nasus) has exchanged Flash to Heal
16:40 kill P10 killed P2
16:44 kill P3 killed P10 (assist P2)
16:52 kill P6 killed P3
16:57 share P1 (team): Teemo - Alive
16:57 share P1 (team): Ekko - Alive
16:58 share P1 (team): Viktor - Alive
16:58 share P1 (team): Zilean - Respawning in 19s
17:26 ping P1 (team): signals that enemies are missing
17:37 ping P8 (team): is on the way
17:38 building blue P1 destroyed red top outer tower
17:42 kill P9 killed P1 (assist P6,P7)
17:54 ping P3 (team): signals enemy has vision here
17:56 share P8 (team): R - Ready
17:57 ping P10 (team): is on the way
18:00 system: P5 (Nasus) has exchanged Heal to Flash
18:02 building red P10 destroyed blue top outer tower
18:09 kill P10 killed P4 (assist P9)
18:10 ping P7 (team): signals to retreat
18:17 kill P2 killed P8 (assist P3,P5)
18:21 ping P3 (team): is on the way
18:31 ping P3 (team): signals enemy has vision here
18:46 kill P5 killed P6 (assist P3)
19:01 ping P3 (team): signals enemy has vision here
19:02 ping P3 (team): signals enemy has vision here
19:03 ping P3 (team): signals enemy has vision here
19:18 ping P3 (team): is on the way
19:40 share P10 (team): Cloud Drake - Spawning in 0:59
19:47 ping P3 (team): signals that enemies are missing
19:56 ping P10 (team): is on the way
20:02 kill P8 killed P2 (assist P6)
20:05 kill P3 killed P6 (assist P2)
20:07 kill P1 killed P8 (assist P2,P3)
20:12 ping P1 (team): wants to push forward
20:12 ping P7 (team): has targeted P5 - (Nasus)
20:15 kill P7 killed P5 (assist P9,P10)
20:17 kill P4 killed P10 (assist P2,P5)
20:20 kill P4 killed P9 (assist P1,P2; double kill)
20:24 share P10 (team): R - Ready
20:27 ping P1 (team): signals that enemies are missing
20:34 share P5 (team): Cloud Drake - Spawning in 0:05
20:46 system: P5 (Nasus) has exchanged Exhaust to Teleport
20:58 building blue P1 destroyed red mid outer tower
21:05 ping P10 (team): is on the way
21:06 ping P10 (team): is on the way
21:11 ping P10 (team): is on the way
21:17 objective blue P2 took Cloud dragon (assist P5)
21:23 kill P7 killed P2 (assist P6,P9,P10)
21:32 kill P3 killed P9 (assist P1,P2)
21:37 kill P7 killed P3 (assist P6,P10)
21:40 kill P4 killed P10 (assist P1,P2,P3)
21:49 kill P4 killed P7 (assist P1,P3; double kill; shutdown of 3-kill streak)
21:58 system: P5 (Nasus) has exchanged Teleport to Exhaust
21:59 ping P2 (team): is defending the Rift Herald (100%)
22:03 ping P2 (team): has targeted the Inner Turret (Plating 5/5)
22:14 ping P5 (team): is asking for assistance
22:17 ping P5 (team): is asking for vision
22:33 ping P3 (team): signals enemy has vision here
22:54 kill P2 killed P7
22:56 ping P8 (team): wants to push forward
23:04 kill P3 killed P10 (assist P2,P5)
23:07 kill P9 killed P2 (assist P7,P10)
23:08 kill P2 killed P9 (assist P3,P5)
23:14 kill P9 killed P3 (assist P6,P8,P10; double kill)
23:20 kill P4 killed P8 (assist P2,P3,P5)
23:22 ping P10 (team): signals enemy has vision here
23:28 building blue P1 destroyed red bot outer tower
23:47 building blue P4 destroyed red mid inner tower
23:50 kill P7 killed P4 (shutdown of 5-kill streak)
24:00 kill P7 killed P5 (double kill)
24:09 ping P3 (team): signals that enemies are missing
24:10 system: P5 (Nasus) has exchanged Exhaust to Ignite
24:14 ping P1 (team): is on the way
24:15 ping P1 (team): is on the way
24:20 ping P7 (team): signals to retreat
24:25 share P5 (team): Zilean used R - Chronoshift
24:26 share P5 (team): Zilean used R - Chronoshift
24:53 ping P2 (team): signals that enemies are missing
24:59 ping P1 (team): is on the way
25:02 ping P7 (team): signals that enemies are missing
25:06 kill P1 killed P10
25:08 ping P10 (team): signals to retreat
25:09 ping P10 (team): signals to retreat
25:11 kill P2 killed P9 (assist P1)
25:12 kill P9 killed P2 (assist P10)
25:19 kill P7 killed P3 (assist P8)
25:26 kill P4 killed P8 (assist P3)
26:04 share P10 (team): Cloud Drake - Spawning in 0:14
26:05 ping P1 (team): is asking for assistance
26:06 ping P1 (team): is asking for assistance
26:10 ping P4 (team): is asking for assistance
26:16 system: P5 (Nasus) has exchanged Ignite to Exhaust
26:33 kill P2 killed P10 (assist P3,P5)
26:35 kill P4 killed P9 (assist P2)
26:37 ping P3 (team): is asking for assistance
26:41 kill P4 killed P7 (assist P3,P5; double kill; shutdown of 3-kill streak)
26:44 kill P6 killed P2 (assist P9,P10)
26:51 objective blue P2 took Cloud dragon (assist P4,P5)
26:54 share P10 (team): Cloud Drake - Spawning in 4:57
27:12 system: P5 (Nasus) has exchanged Flash to Ghost
27:24 ping P1 (team): is on the way
27:31 kill P4 killed P6 (assist P1,P5)
27:36 system: P5 (Nasus) has exchanged Ghost to Flash
27:41 kill P2 killed P8
27:46 ping P2 (team): is on the way
28:15 ping P5 (team): is on the way
28:22 ping P10 (team): is on the way
28:26 ping P1 (team): signals that enemies are missing
28:27 ping P1 (team): signals that enemies are missing
28:27 ping P5 (team): is on the way
28:28 ping P1 (team): signals that enemies are missing
28:28 ping P5 (team): is on the way
28:46 kill P7 killed P2 (assist P9)
28:49 building blue P1 destroyed red bot inner tower
28:49 kill P2 killed P7 (assist P3,P4,P5)
28:51 P5 has hit a new milestone on Takedowns: 5,575!
28:51 kill P2 killed P10 (assist P4,P5; double kill)
28:53 P2 has hit a new milestone on Takedowns: 215!
28:53 kill P2 killed P9 (assist P3; triple kill)
29:33 building blue P1 destroyed red bot base tower
29:37 share P4 (team): Baron Nashor - Alive
29:37 building blue minions destroyed red mid base tower
29:48 building blue P3 destroyed red top inner tower
29:56 kill P7 killed P3
30:01 ping P10 (team): is on the way
30:13 system: P5 (Nasus) has exchanged Flash to Heal
30:21 kill P1 killed P6
30:22 kill P2 killed P10 (assist P4,P5)
30:29 chat P1 [All] #277: ?
30:33 share P4 (team): Baron Nashor - Alive
30:37 ping P2 (team): is on the way
30:38 ping P5 (team): is asking for assistance
30:38 ping P4 (team): is on the way
30:39 system: P5 (Nasus) has exchanged Heal to Flash
30:44 kill P4 killed P9 (assist P5)
30:50 ping P3 (team): is asking for assistance
30:51 kill P4 killed P7 (assist P5; double kill)
30:56 chat P1 [All] #286: gg top gap
30:58 chat P5 [All] #287: AHHHHHHHHHHHH
30:59 chat P5 [All] #288: MAD
31:03 chat P5 [All] #289: LOSER NOCT
31:09 chat P5 [All] #290: HAHAHA
31:11 chat P5 [All] #291: LOSER
31:12 chat P4 [All] #292: gg
31:12 chat P5 [All] #293: FAT L

Task for game 5657538135: judge each of its 20 chat lines (#10, #12, #13, #14, #15, #16, #17, #18, #97, #99, #100, #277, #286, #287, #288, #289, #290, #291, #292, #293). Output one JSON line per chat line, with "game": 5657538135.


Now output the JSON Lines for all 97 chat lines above, game by game, and nothing else.
