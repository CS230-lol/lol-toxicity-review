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

## Games in this message (6 games, 69 chat lines)

### Game 5658953953

Game: queue Solo. Roster:
P1 blue TOP Xin Zhao BRONZE IV
P2 blue JUNGLE Talon IRON III
P3 blue MIDDLE Yasuo IRON III
P4 blue BOTTOM Aphelios BRONZE II
P5 blue UTILITY Pyke IRON III
P6 red TOP Renekton BRONZE II
P7 red JUNGLE Nidalee IRON II
P8 red MIDDLE Aurora IRON III
P9 red BOTTOM Kog'Maw BRONZE II
P10 red UTILITY Xerath IRON IV

Events:
00:07 P3 purchased Oracle Lens
01:42 ping P5 (team): signals to retreat
01:55 kill P4 killed P10 (assist P5; first blood)
01:58 kill P9 killed P5
01:59 ping P5 (team): has targeted P9 - (Kog'Maw)
02:03 ping P2 (team): signals to retreat
02:07 kill P9 killed P4 (double kill)
02:12 share P4 (team): Kog'Maw used Flash
02:12 share P4 (team): Kog'Maw used Barrier
02:37 kill P6 killed P1
02:40 kill P1 killed P6
02:45 share P1 (team): Renekton used Flash
02:46 share P1 (team): Renekton used Ignite
03:12 ping P1 (team): is on the way
03:13 ping P2 (team): has targeted P7 - (Nidalee)
03:13 ping P1 (team): is on the way
03:14 ping P1 (team): is on the way
03:15 ping P3 (team): signals to all in
03:18 ping P3 (team): is on the way
03:18 ping P2 (team): is on the way
03:28 ping P4 (team): signals that enemies are missing
03:40 kill P1 killed P7 (assist P2,P3)
03:50 ping P7 (team): signals that enemies are missing
04:30 ping P8 (team): signals that enemies are missing
04:36 ping P7 (team): signals that enemies are missing
04:44 ping P3 (team): signals that enemies are missing
04:46 ping P7 (team): is asking for vision
04:46 ping P3 (team): signals that enemies are missing
04:53 ping P4 (team): signals that enemies are missing
04:53 ping P5 (team): signals enemy has vision here
05:01 ping P4 (team): signals that enemies are missing
05:05 ping P5 (team): is asking for assistance
05:07 ping P2 (team): is on the way
05:10 ping P5 (team): wants to push forward
05:12 ping P5 (team): wants to push forward
05:21 ping P8 (team): signals enemy has vision here
05:22 ping P3 (team): signals to retreat
05:23 ping P9 (team): is asking for assistance
05:24 share P8 (team): R - Not learned yet
05:33 ping P4 (team): signals to be cautious
05:34 ping P4 (team): signals to retreat
05:35 ping P3 (team): signals enemy has vision here
05:41 ping P3 (team): is on the way
05:49 share P8 (team): R - Not enough Mana
05:52 kill P4 killed P10 (assist P5)
05:54 kill P7 killed P2 (assist P9,P10)
05:56 kill P3 killed P7 (assist P2)
06:04 share P8 (team): R - Not enough Mana
07:05 ping P9 (team): has targeted P4 - (Aphelios)
07:05 ping P5 (team): signals to retreat
07:06 ping P5 (team): signals that enemies are missing
07:07 ping P9 (team): has targeted P4 - (Aphelios)
07:15 ping P3 (team): is asking for assistance
07:21 ping P5 (team): signals to retreat
07:28 ping P2 (team): is asking for assistance
07:29 ping P2 (team): signals that enemies are missing
07:37 ping P8 (team): signals to retreat
07:45 ping P5 (team): signals to retreat
07:46 ping P5 (team): signals to retreat
07:56 ping P3 (team): is on the way
08:03 ping P2 (team): signals that enemies are missing
08:11 ping P2 (team): is asking for assistance
08:13 ping P3 (team): is on the way
08:14 ping P3 (team): is on the way
08:20 ping P3 (team): is asking for assistance
08:27 ping P2 (team): has targeted P7 - (Nidalee)
08:27 ping P9 (team): signals to retreat
08:27 kill P10 killed P2 (assist P7,P8)
08:29 kill P3 killed P7 (assist P2,P4,P5)
08:32 kill P3 killed P10 (double kill)
08:33 kill P4 killed P8 (assist P2)
08:44 ping P2 (team): is on the way
09:32 ping P2 (team): has targeted P7 - (Nidalee)
09:36 objective red P7 took Ocean dragon (assist P2)
09:36 ping P9 (team): is on the way
09:43 ping P3 (team): signals to all in
09:43 kill P5 killed P7 (assist P2)
09:48 ping P8 (team): signals that enemies are missing
09:50 ping P4 (team): signals that enemies are missing
09:51 ping P7 (team): signals to retreat
10:09 ping P4 (team): signals that enemies are missing
10:35 ping P8 (team): signals that enemies are missing
10:37 ping P3 (team): signals that enemies are missing
10:40 ping P2 (team): is asking for assistance
10:48 kill P7 killed P4 (assist P9,P10)
10:57 kill P3 killed P8
11:01 ping P2 (team): has targeted P6 - (Renekton)
11:05 ping P8 (team): is asking for assistance
11:06 ping P2 (team): signals that enemies are missing
11:08 ping P3 (team): is on the way
11:12 ping P2 (team): signals that enemies are missing
11:13 ping P3 (team): signals to all in
11:20 ping P7 (team): is on the way
11:20 ping P7 (team): signals to retreat
11:21 ping P7 (team): signals to retreat
11:22 ping P7 (team): signals to retreat
11:24 kill P9 killed P5 (assist P10)
11:24 kill P1 killed P6 (assist P2,P3)
11:25 ping P5 (team): signals that enemies are missing
11:51 ping P7 (team): signals that enemies are missing
11:52 ping P7 (team): signals that enemies are missing
11:53 ping P9 (team): is on the way
12:07 ping P3 (team): signals to retreat
12:07 ping P7 (team): is on the way
12:08 ping P3 (team): signals to retreat
12:08 ping P7 (team): is on the way
12:13 ping P3 (team): signals to retreat
12:14 ping P2 (team): has targeted P7 - (Nidalee)
12:27 ping P4 (team): signals that enemies are missing
12:28 ping P4 (team): signals that enemies are missing
12:39 objective blue P2 took Voidgrubs
12:48 ping P3 (team): is on the way
12:48 kill P4 killed P9 (assist P5; shutdown of 3-kill streak)
12:50 ping P3 (team): is on the way
12:50 objective red P7 took Voidgrubs (assist P2)
12:56 kill P3 killed P7 (assist P2)
12:58 objective blue P3 took Voidgrubs (assist P2,P7)
13:59 kill P3 killed P8
14:19 ping P2 (team): is on the way
14:22 kill P6 killed P1 (shutdown of 3-kill streak)
14:25 ping P1 (team): signals that enemies are missing
14:26 ping P1 (team): signals that enemies are missing
14:31 ping P2 (team): signals that enemies are missing
14:33 ping P7 (team): is asking for assistance
14:38 ping P8 (team): signals that enemies are missing
14:48 ping P2 (team): is asking for assistance
14:56 ping P3 (team): signals to all in
14:56 ping P8 (team): signals that enemies are missing
14:57 ping P8 (team): signals to retreat
14:59 kill P4 killed P7 (assist P3)
15:01 ping P7 (team): signals that enemies are missing
15:03 kill P4 killed P10 (assist P5; double kill)
15:06 kill P3 killed P9 (assist P4)
15:07 objective blue P2 took Cloud dragon (assist P4,P5,P10)
15:11 building red P6 destroyed blue top outer tower
15:22 kill P6 killed P1
15:27 ping P3 (team): signals that enemies are missing
15:45 ping P5 (team): is asking for assistance
16:05 ping P1 (team): signals that enemies are missing
16:06 ping P1 (team): signals that enemies are missing
16:07 ping P4 (team): signals enemy has vision here
16:07 ping P1 (team): signals that enemies are missing
16:11 ping P2 (team): signals that enemies are missing
16:12 ping P2 (team): signals that enemies are missing
16:13 ping P5 (team): signals to retreat
16:14 ping P3 (team): signals to retreat
16:20 ping P8 (team): signals to retreat
16:21 ping P8 (team): signals to retreat
16:21 ping P5 (team): signals to retreat
16:28 ping P2 (team): is asking for assistance
16:30 ping P5 (team): is asking for assistance
16:30 ping P9 (team): signals that enemies are missing
16:41 kill P6 killed P1
16:44 ping P1 (team): signals that enemies are missing
16:44 kill P6 killed P5 (double kill)
16:44 kill P6 killed P2 (triple kill)
16:45 ping P1 (team): signals that enemies are missing
16:46 ping P5 (team): signals that enemies are missing
16:49 ping P8 (team): signals that enemies are missing
16:54 ping P5 (team): signals that enemies are missing
16:57 ping P8 (team): signals that enemies are missing
17:14 ping P3 (team): signals to all in
17:15 ping P3 (team): is asking for assistance
17:19 ping P3 (team): signals that enemies are missing
17:24 share P7 (team): Smite - 40s - 1400 True Damage
17:31 kill P5 killed P8 (assist P3)
17:42 ping P4 (team): signals that enemies are missing
17:48 ping P1 (team): signals that enemies are missing
17:49 ping P1 (team): signals that enemies are missing
17:52 ping P5 (team): signals that enemies are missing
17:52 ping P9 (team): is asking for assistance
17:52 ping P5 (team): signals that enemies are missing
17:53 ping P5 (team): signals that enemies are missing
18:06 ping P3 (team): is asking for assistance
18:06 ping P7 (team): is asking for assistance
18:11 share P1 (team): Pyke - Alive
18:12 share P1 (team): Pyke - Alive
18:16 ping P3 (team): is asking for vision
18:16 kill P9 killed P4 (assist P10; shutdown of 3-kill streak)
18:17 ping P2 (team): is on the way
18:17 ping P3 (team): is asking for assistance
18:20 share P4 (team): Kog'Maw used R - Living Artillery
18:20 share P4 (team): Kog'Maw used Barrier
18:20 share P4 (team): Xerath used R - Rite of the Arcane
18:35 kill P7 killed P3 (assist P8; shutdown of 7-kill streak)
19:10 kill P7 killed P1 (assist P8)
19:12 ping P2 (team): signals that enemies are missing
19:26 ping P7 (team): signals to all in
19:39 kill P7 killed P4 (assist P9,P10)
19:41 kill P5 killed P7 (assist P2,P4; shutdown of 3-kill streak)
19:45 objective None ? took Herald
19:53 ping P3 (team): is asking for assistance
19:54 ping P3 (team): is asking for assistance
20:04 ping P1 (team): signals that enemies are missing
20:06 building red P8 destroyed blue mid outer tower
20:08 ping P4 (team): is on the way
20:15 kill P1 killed P10 (assist P5)
20:20 share P3 (team): Mountain Drake - Alive
20:23 ping P3 (team): is asking for assistance
20:24 ping P3 (team): is asking for assistance
20:29 building red P6 destroyed blue top inner tower
20:32 ping P7 (team): is asking for vision
20:34 ping P2 (team): is on the way
20:35 ping P3 (team): is asking for assistance
20:36 ping P3 (team): is asking for assistance
20:37 ping P5 (team): is asking for assistance
20:37 building blue P1 destroyed red bot outer tower
20:45 kill P8 killed P5 (assist P7)
20:46 ping P5 (team): signals that enemies are missing
20:47 kill P7 killed P2 (assist P8)
20:49 kill P3 killed P7 (assist P2,P5)
20:52 objective red P9 took Mountain dragon (assist P2,P3,P7,P8)
20:53 kill P3 killed P8 (assist P2; double kill)
20:54 ping P8 (team): is asking for assistance
20:55 ping P5 (team): signals that enemies are missing
20:55 kill P3 killed P9 (triple kill)
20:56 ping P8 (team): is asking for assistance
20:56 ping P5 (team): signals that enemies are missing
20:58 ping P4 (team): signals that enemies are missing
21:00 ping P9 (team): has targeted P3 - (Yasuo)
21:51 building blue P4 destroyed red top outer tower
21:54 ping P3 (team): signals that enemies are missing
21:57 building blue P3 destroyed red mid outer tower
22:00 ping P2 (team): has targeted P6 - (Renekton)
22:01 ping P3 (team): is on the way
22:05 ping P6 (team): has targeted P4 - (Aphelios)
22:09 ping P3 (team): is on the way
22:16 ping P3 (team): has targeted P6 - (Renekton)
22:21 kill P6 killed P2 (assist P7)
22:22 building red P10 destroyed blue bot outer tower
22:23 ping P2 (team): signals that enemies are missing
22:25 kill P4 killed P7 (assist P2,P3)
22:29 kill P1 killed P6 (assist P2,P3,P4,P5; shutdown of 6-kill streak)
22:30 kill P8 killed P3 (assist P6,P7; shutdown of 3-kill streak)
22:31 ping P3 (team): has targeted P8 - (Aurora)
22:40 ping P1 (team): signals that enemies are missing
22:41 ping P1 (team): signals that enemies are missing
22:42 ping P5 (team): signals that enemies are missing
22:42 ping P1 (team): signals that enemies are missing
22:42 ping P5 (team): signals that enemies are missing
22:43 ping P5 (team): signals that enemies are missing
22:44 share P1 (team): Wait For Pyke Flash - 295s
22:47 ping P3 (team): has targeted the Inner Turret (Plating 5/5)
22:55 ping P2 (team): has targeted P9 - (Kog'Maw)
23:03 ping P2 (team): is on the way
23:14 share P8 (team): Wait For R - 47s
23:31 ping P9 (team): is on the way
23:48 ping P3 (team): signals to retreat
23:50 ping P3 (team): signals that enemies are missing
23:52 ping P8 (team): signals enemy has vision here
24:07 ping P5 (team): signals to retreat
24:12 ping P3 (team): signals that enemies are missing
24:19 ping P7 (team): signals that enemies are missing
24:20 ping P2 (team): has targeted P6 - (Renekton)
24:26 ping P3 (team): is on the way
24:33 ping P8 (team): signals to retreat
24:34 kill P4 killed P7 (assist P1)
24:39 ping P3 (team): is asking for assistance
24:40 ping P3 (team): signals that enemies are missing
24:42 ping P3 (team): has targeted P6 - (Renekton)
24:50 ping P9 (team): signals that enemies are missing
24:56 kill P6 killed P3
25:04 kill P6 killed P1 (double kill)
25:04 ping P3 (team): is asking for assistance
25:04 kill P6 killed P2 (triple kill)
25:05 ping P3 (team): is asking for assistance
25:09 share P1 (team): Talon - Respawning in 39s
25:11 ping P5 (team): signals that enemies are missing
25:12 ping P5 (team): signals that enemies are missing
25:13 ping P5 (team): signals that enemies are missing
25:16 system: [Party] P5 (Pyke): Xin Zhao - Respawning in 33s
25:19 ping P9 (team): is on the way
25:23 system: [Party] P4 (Aphelios): Xin Zhao - Respawning in 27s
25:23 share P3 (team): Xin Zhao - Respawning in 27s
25:23 system: [Party] P4 (Aphelios): Xin Zhao - Respawning in 27s
25:23 share P3 (team): Xin Zhao - Respawning in 27s
25:24 share P3 (team): Xin Zhao - Respawning in 26s
25:24 system: [Party] P4 (Aphelios): Xin Zhao - Respawning in 26s
25:24 system: [Party] P4 (Aphelios): Xin Zhao - Respawning in 25s
25:26 share P3 (team): Mountain Drake - Spawning in 0:27
25:26 share P3 (team): Mountain Drake - Spawning in 0:26
25:27 share P3 (team): Mountain Drake - Spawning in 0:26
25:31 system: [Party] P4 (Aphelios): Xin Zhao - Respawning in 19s
25:32 system: [Party] P4 (Aphelios): Xin Zhao - Respawning in 18s
25:33 share P8 (team): Wait For R - 23s
25:34 share P8 (team): Wait For R - 22s
25:35 share P8 (team): Wait For R - 22s
25:51 ping P3 (team): is asking for assistance
25:55 ping P9 (team): signals to retreat
25:58 ping P6 (team): has targeted the Mountain Drake (100%)
25:59 ping P6 (team): has targeted the Mountain Drake (100%)
26:09 share P6 (team): R - Ready
26:09 ping P3 (team): is asking for assistance
26:16 objective red P6 took Mountain dragon (assist P4,P7,P8,P9)
26:19 kill P7 killed P5 (assist P6,P10)
26:22 kill P8 killed P3 (assist P6,P7,P9,P10)
26:24 kill P4 killed P8 (assist P3)
26:26 share P5 (team): Renekton - Alive
26:32 kill P6 killed P4 (assist P7,P8,P9,P10; shutdown of 3-kill streak)
26:36 share P3 (team): Renekton - Alive
26:36 kill P7 killed P2 (assist P6,P9,P10)
26:37 ping P3 (team): signals that enemies are missing
26:40 share P8 (team): Aphelios - Respawning in 42s
26:41 share P8 (team): Aphelios - Respawning in 41s
26:41 system: [Party] P4 (Aphelios): Xin Zhao - Alive
26:42 system: [Party] P4 (Aphelios): Xin Zhao - Alive
26:45 ping P5 (team): signals that enemies are missing
26:46 ping P5 (team): signals that enemies are missing
26:47 ping P5 (team): signals that enemies are missing
26:53 system: [Party] P4 (Aphelios): Xin Zhao - Alive
26:56 share P1 (team): Pyke - Respawning in 1s
27:05 building red P6 destroyed blue bot inner tower
27:19 system: [Party] P5 (Pyke): Talon - Respawning in 4s
27:19 building red P9 destroyed blue mid inner tower
27:20 system: [Party] P5 (Pyke): Talon - Respawning in 4s
27:23 ping P9 (team): signals to retreat
27:26 ping P3 (team): is asking for assistance
27:27 ping P3 (team): is asking for assistance
27:29 ping P9 (team): signals to retreat
27:33 ping P9 (team): signals to retreat
27:39 kill P1 killed P8
27:47 kill P1 killed P7 (double kill)
27:59 kill P4 killed P6 (assist P3,P5; shutdown of 4-kill streak)
28:00 ping P3 (team): signals to all in
28:02 ping P3 (team): is asking for assistance
28:03 ping P3 (team): signals to all in
28:05 ping P3 (team): is on the way
28:07 ping P3 (team): is asking for assistance
28:10 share P3 (team): Mountain Drake - Spawning in 3:06
28:10 share P3 (team): Baron Nashor - Alive
28:11 share P3 (team): Baron Nashor - Alive
28:12 kill P10 killed P1
28:12 building blue P4 destroyed red mid inner tower
28:14 ping P2 (team): is on the way
28:15 ping P5 (team): signals that enemies are missing
28:19 ping P3 (team): has targeted P10 - (Xerath)
28:25 ping P5 (team): signals that enemies are missing
28:26 kill P4 killed P10 (assist P1)
28:29 kill P3 killed P9 (assist P4,P5)
28:33 kill P9 killed P3 (assist P10)
28:35 ping P9 (team): is asking for assistance
28:36 share P3 (team): Baron Nashor - Alive
28:50 ping P3 (team): is asking for vision
28:52 share P3 (team): Baron Nashor - Alive
28:53 share P3 (team): Baron Nashor - Alive
28:53 ping P2 (team): is on the way
28:54 kill P7 killed P4 (assist P8)
28:59 share P3 (team): Aphelios - Respawning in 45s
29:16 ping P9 (team): is on the way
29:32 ping P2 (team): has targeted P7 - (Nidalee)
29:32 ping P5 (team): signals to retreat
29:33 ping P9 (team): is on the way
29:35 ping P3 (team): signals that enemies are missing
29:37 ping P6 (team): has targeted P2 - (Talon)
29:37 ping P3 (team): signals to retreat
29:37 ping P9 (team): is on the way
29:40 kill P5 killed P7 (assist P2)
29:41 ping P3 (team): signals to retreat
29:43 ping P3 (team): signals to retreat
29:56 share P8 (team): Wait For R - 21s
30:15 kill P10 killed P3 (assist P6,P9)
30:22 ping P7 (team): is on the way
30:23 kill P6 killed P5 (assist P9,P10)
30:24 ping P5 (team): signals that enemies are missing
30:26 building blue P1 destroyed red bot inner tower
30:27 ping P2 (team): signals to retreat
30:28 ping P3 (team): signals that enemies are missing
30:32 ping P7 (team): is on the way
30:33 ping P9 (team): is asking for assistance
30:34 share P5 (team): Xin Zhao - Alive
30:35 ping P9 (team): is on the way
31:11 ping P8 (team): signals that enemies are missing
31:18 ping P7 (team): is on the way
31:19 ping P3 (team): signals to all in
31:22 ping P2 (team): is on the way
31:22 ping P3 (team): signals that enemies are missing
31:23 share P3 (team): Mountain Drake - Alive
31:25 ping P3 (team): is asking for assistance
31:28 ping P3 (team): is asking for assistance
31:30 ping P5 (team): signals to retreat
31:34 objective red P7 took Mountain dragon (assist P4,P8,P9,P10)
31:34 objective red team claimed dragon soul
31:37 ping P2 (team): signals to retreat
31:38 kill P6 killed P4 (assist P7,P8,P9,P10)
31:46 ping P8 (team): signals enemy has vision here
31:51 kill P2 killed P7 (assist P1,P3,P5)
31:52 kill P6 killed P2 (assist P7,P8,P9,P10)
31:54 kill P8 killed P3 (assist P6,P7,P9,P10)
31:57 ping P9 (team): is on the way
32:00 ping P9 (team): is on the way
32:00 kill P6 killed P1 (assist P8,P9,P10; double kill)
32:01 ping P9 (team): is on the way
32:02 share P1 (team): Pyke - Alive
32:02 ping P5 (team): signals that enemies are missing
32:02 share P1 (team): Pyke - Alive
32:03 share P1 (team): Pyke - Alive
32:04 share P3 (team): Xin Zhao - Respawning in 53s
32:04 ping P1 (team): signals that enemies are missing
32:05 share P3 (team): Xin Zhao - Respawning in 52s
32:05 ping P1 (team): signals that enemies are missing
32:06 ping P1 (team): signals that enemies are missing
32:06 ping P5 (team): signals that enemies are missing
32:07 ping P5 (team): signals that enemies are missing
32:10 ping P9 (team): has targeted the Inhibitor Turret (Plating 3/5)
32:15 ping P9 (team): has targeted the Inhibitor Turret (Plating 3/5)
32:15 ping P1 (team): signals that enemies are missing
32:16 ping P1 (team): signals that enemies are missing
32:17 ping P1 (team): signals that enemies are missing
32:18 ping P5 (team): signals that enemies are missing
32:19 ping P5 (team): signals that enemies are missing
32:20 ping P5 (team): signals that enemies are missing
32:23 ping P4 (team): signals that enemies are missing
32:24 ping P4 (team): signals that enemies are missing
32:25 ping P4 (team): signals that enemies are missing
32:26 ping P3 (team): signals that enemies are missing
32:28 ping P1 (team): signals that enemies are missing
32:29 ping P1 (team): signals that enemies are missing
32:29 ping P3 (team): signals to retreat
32:29 building blue minions destroyed red top inner tower
32:30 ping P1 (team): signals that enemies are missing
32:32 ping P3 (team): signals to retreat
32:41 ping P9 (team): signals to retreat
32:42 ping P9 (team): signals to retreat
32:50 ping P9 (team): is on the way
32:53 ping P9 (team): is on the way
33:09 kill P6 killed P2 (assist P8)
33:14 kill P6 killed P3 (assist P8; double kill)
33:15 kill P4 killed P10 (assist P5)
33:18 ping P5 (team): is asking for assistance
33:22 kill P8 killed P1 (assist P6,P9)
33:24 ping P3 (team): signals that enemies are missing
33:24 share P1 (team): Pyke - Alive
33:25 share P1 (team): Pyke - Alive
33:26 share P1 (team): Talon - Respawning in 37s
33:27 kill P5 killed P8 (assist P1)
33:28 ping P9 (team): has targeted the Inhibitor Turret (Plating 3/5)
33:29 ping P9 (team): has targeted the Inhibitor Turret (Plating 3/5)
33:29 building blue P4 destroyed red mid base tower
33:35 building blue P4 destroyed red mid inhibitor
33:38 ping P2 (team): signals to retreat
33:51 ping P2 (team): has targeted P6 - (Renekton)
34:08 ping P7 (team): signals that enemies are missing
34:16 share P8 (team): Unleashed Teleport - Ready
34:36 ping P3 (team): signals to retreat
34:37 ping P3 (team): signals to retreat
34:39 ping P5 (team): wants to push forward
34:40 ping P5 (team): signals to retreat
34:41 ping P5 (team): signals to retreat
34:45 kill P9 killed P2 (assist P7,P10)
34:48 ping P8 (team): signals to retreat
34:50 ping P8 (team): signals enemy has vision here
35:00 ping P9 (team): is on the way
35:02 ping P3 (team): is on the way
35:19 kill P3 killed P8 (assist P1,P4)
35:22 kill P3 killed P6 (assist P1,P4; double kill; shutdown of 6-kill streak)
35:24 ping P3 (team): is asking for assistance
35:24 ping P3 (team): is on the way
35:26 ping P3 (team): is asking for assistance
35:26 ping P5 (team): is asking for assistance
35:34 ping P3 (team): is asking for assistance
35:39 share P8 (team): Aphelios - Alive
35:40 share P8 (team): Aphelios - Alive
35:41 share P8 (team): Kog'Maw - Alive
35:47 ping P2 (team): is on the way
35:47 objective red P9 took Baron (stolen) (assist P1,P3,P4)
35:51 ping P5 (team): signals that enemies are missing
35:54 ping P5 (team): signals that enemies are missing
35:55 ping P5 (team): signals that enemies are missing
35:55 kill P4 killed P7 (assist P1,P5)
35:58 kill P4 killed P9 (assist P1,P3; double kill)
35:58 kill P10 killed P1 (assist P7,P9)
36:03 ping P3 (team): is asking for assistance
36:15 kill P3 killed P10
36:26 ping P3 (team): signals to retreat
36:29 kill P8 killed P4 (assist P6; shutdown of 3-kill streak)
36:30 ping P2 (team): has targeted P8 - (Aurora)
36:34 building blue P4 destroyed red mid nexus tower
36:40 ping P2 (team): signals to retreat
36:42 ping P5 (team): wants to push forward
36:42 ping P5 (team): signals to retreat
37:11 ping P1 (team): signals that enemies are missing
37:12 ping P1 (team): signals that enemies are missing
37:17 ping P5 (team): signals that enemies are missing
37:18 ping P5 (team): signals that enemies are missing
37:19 ping P1 (team): signals that enemies are missing
37:20 share P10 (team): R - 2s
37:20 ping P5 (team): signals enemy has vision here
37:45 ping P5 (team): signals to retreat
37:49 share P8 (team): R - Ready
38:02 objective red P7 took Elder dragon (assist P1,P2,P6,P8,P9,P10)
38:03 kill P4 killed P8 (assist P5)
38:04 kill P6 killed P2 (assist P9)
38:05 kill P1 killed P7
38:06 kill P4 killed P10 (assist P2; double kill)
38:09 kill P6 killed P1 (assist P7,P9; double kill)
38:09 kill P4 killed P9 (assist P1,P2,P5; triple kill)
38:12 ping P9 (team): is asking for vision
38:12 kill P7 killed P5 (assist P6,P9,P10)
38:15 kill P6 killed P3 (assist P9; triple kill; shutdown of 3-kill streak)
38:23 kill P4 killed P6 (assist P1,P3,P5; shutdown of 3-kill streak)
38:25 ping P3 (team): is asking for assistance
38:35 ping P3 (team): has targeted the Inhibitor Turret (Plating 5/5)
38:48 building blue P4 destroyed red bot base tower
38:51 ping P1 (team): wants to push forward
38:52 ping P1 (team): wants to push forward
38:52 building blue P4 destroyed red mid inhibitor
38:53 ping P1 (team): wants to push forward
38:56 ping P3 (team): has targeted the Nexus Turret (100%)
39:01 building blue P4 destroyed red mid nexus tower
39:08 chat P4 [All] #509: ez
39:08 P1 disconnected (at game end)

Task for game 5658953953: judge each of its 1 chat lines (#509). Output one JSON line per chat line, with "game": 5658953953.


### Game 5657392040

Game: queue Solo. Roster:
P1 blue TOP Jax SILVER IV
P2 blue JUNGLE Sejuani IRON II
P3 blue MIDDLE Yone BRONZE III
P4 blue BOTTOM Xayah IRON III
P5 blue UTILITY Zyra BRONZE IV
P6 red TOP Tryndamere IRON I
P7 red JUNGLE Wukong BRONZE IV
P8 red MIDDLE Katarina BRONZE II
P9 red BOTTOM Zeri IRON III
P10 red UTILITY Lux IRON II

Events:
00:13 P10 reconnected
01:13 kill P6 killed P1 (first blood)
01:36 chat P8 [All] #2: So we are jjust gonna be mean
02:33 ping P2 (team): is on the way
02:35 ping P8 (team): is asking for assistance
02:38 ping P5 (team): signals to be cautious
02:39 ping P7 (team): is on the way
02:47 kill P9 killed P4 (assist P10)
02:50 kill P9 killed P5 (assist P10; double kill)
03:04 kill P2 killed P10
03:08 ping P5 (team): signals to be cautious
03:09 ping P5 (team): signals to be cautious
03:10 ping P5 (team): signals to be cautious
03:12 kill P2 killed P9 (double kill)
03:40 ping P7 (team): is on the way
03:41 kill P1 killed P6
04:54 ping P7 (team): signals to retreat
04:58 ping P7 (team): is asking for assistance
04:59 ping P7 (team): is asking for assistance
05:04 ping P7 (team): is on the way
05:05 kill P3 killed P8
05:07 kill P1 killed P6 (assist P2)
05:11 ping P7 (team): is asking for assistance
05:17 ping P10 (team): is asking for assistance
05:20 ping P10 (team): is on the way
05:22 ping P10 (team): is on the way
05:23 chat P6 [All] #26: keys pussys
05:28 ping P5 (team): signals to be cautious
05:33 ping P7 (team): is asking for assistance
05:48 objective red P7 took Cloud dragon (assist P10)
05:50 share P7 (team): Zeri - Alive
06:08 share P10 (team): E - Not enough Mana
06:23 ping P7 (team): is on the way
06:37 ping P7 (team): signals to retreat
06:38 ping P7 (team): signals to retreat
06:39 ping P7 (team): signals that enemies are missing
06:45 kill P3 killed P8
07:02 ping P7 (team): signals to retreat
07:03 share P7 (team): Sejuani - Alive
07:04 share P7 (team): Sejuani - Alive
07:24 ping P2 (team): is on the way
07:27 ping P7 (team): is on the way
07:29 kill P9 killed P5 (assist P10)
07:31 ping P1 (team): signals to retreat
07:36 kill P7 killed P2 (assist P6)
07:53 ping P10 (team): signals to retreat
07:54 kill minions/turret killed P9
08:04 ping P7 (team): signals that enemies are missing
08:05 kill P3 killed P8
08:11 ping P7 (team): is asking for assistance
08:18 ping P7 (team): is asking for assistance
08:21 objective red P7 took Voidgrubs
08:27 objective red P7 took Voidgrubs
08:34 ping P8 (team): signals that enemies are missing
08:39 objective red P7 took Voidgrubs
08:50 kill P9 killed P5 (assist P10)
08:53 ping P5 (team): signals P4 - (Xayah) to fall back
08:58 ping P5 (team): signals that enemies are missing
08:59 ping P5 (team): signals that enemies are missing
09:00 ping P5 (team): signals that enemies are missing
09:02 ping P5 (team): signals to be cautious
09:06 kill P10 killed P2 (assist P8,P9)
09:06 kill P8 killed P4 (assist P9,P10)
09:19 ping P3 (team): signals that enemies are missing
09:21 ping P1 (team): signals that enemies are missing
09:21 ping P10 (team): signals to retreat
09:26 ping P1 (team): signals to retreat
09:27 ping P7 (team): signals that enemies are missing
09:29 ping P1 (team): signals to retreat
09:29 ping P1 (team): signals that enemies are missing
09:33 ping P1 (team): has targeted P6 - (Tryndamere)
09:56 ping P5 (team): signals that enemies are missing
10:19 kill P7 killed P4 (assist P10)
10:25 kill P5 killed P10 (assist P4)
10:27 ping P1 (team): signals that enemies are missing
10:29 kill P7 killed P5 (double kill)
10:34 ping P7 (team): is on the way
10:47 ping P10 (team): is on the way
10:48 kill P2 killed P8
10:52 kill P8 killed P2
10:58 ping P7 (team): is on the way
11:05 ping P10 (team): is on the way
11:16 ping P5 (team): signals everyone to back away from P7 - (Wukong)
11:20 ping P2 (team): is on the way
11:21 ping P2 (team): is on the way
11:22 ping P2 (team): is on the way
11:23 ping P2 (team): is on the way
11:33 ping P1 (team): signals that enemies are missing
11:38 kill P9 killed P5 (assist P7)
11:41 ping P5 (team): signals that enemies are missing
11:42 ping P5 (team): signals that enemies are missing
11:42 ping P10 (team): signals to retreat
11:58 kill P7 killed P2 (assist P8,P10)
12:08 ping P1 (team): signals that enemies are missing
12:14 ping P5 (team): signals to be cautious
12:27 ping P10 (team): is on the way
12:32 kill P6 killed P1
12:33 kill P5 killed P9 (assist P4)
12:35 objective red P7 took Infernal dragon
12:41 ping P8 (team): signals that enemies are missing
13:09 ping P8 (team): signals that enemies are missing
13:15 building red P6 destroyed blue top outer tower
13:53 ping P3 (team): signals that enemies are missing
14:15 ping P8 (team): signals to be cautious
14:15 ping P8 (team): signals that enemies are missing
14:16 ping P8 (team): signals that enemies are missing
14:18 share P8 (team): Sejuani - Alive
14:22 ping P10 (team): signals to retreat
14:27 share P10 (team): Sejuani - Alive
14:34 kill P5 killed P9 (assist P4)
14:35 kill P10 killed P4 (assist P9)
14:37 building blue P3 destroyed red mid outer tower
14:37 ping P7 (team): signals to retreat
14:38 kill P6 killed P1
14:40 kill P3 killed P8
14:49 kill P10 killed P5 (assist P9)
15:03 ping P10 (team): is asking for assistance
15:04 kill P2 killed P10 (assist P5)
15:10 ping P7 (team): is on the way
15:11 ping P7 (team): is asking for assistance
15:12 ping P7 (team): is asking for assistance
15:25 ping P7 (team): is asking for assistance
15:37 objective red P6 took Herald (assist P7)
15:45 share P2 (team): Wukong has a 262G bounty
15:45 ping P10 (team): is on the way
15:46 share P2 (team): Tryndamere has a 106G bounty
15:51 ping P8 (team): signals that enemies are missing
16:05 ping P2 (team): signals to retreat
16:08 ping P8 (team): is on the way
16:18 kill P9 killed P4 (assist P8,P10)
16:21 P8 has hit a new milestone on Takedowns: 1,150!
16:21 kill P8 killed P5 (assist P9,P10)
16:27 kill P5 killed P10
16:30 kill P3 killed P9 (assist P5)
16:32 kill P3 killed P8 (assist P5; double kill)
16:41 kill P1 killed P6 (assist P2)
16:51 ping P10 (team): is asking for assistance
17:01 kill P3 killed P7 (shutdown of 4-kill streak)
17:09 share P7 (team): Katarina - Alive
17:41 ping P7 (team): is on the way
17:45 kill P9 killed P5 (assist P10)
17:46 ping P5 (team): signals that enemies are missing
17:47 ping P5 (team): signals that enemies are missing
18:06 ping P7 (team): is on the way
18:11 ping P5 (team): signals to be cautious
18:12 kill P2 killed P9
18:24 ping P5 (team): signals to be cautious
18:27 ping P7 (team): is on the way
18:35 ping P5 (team): signals P2 - (Sejuani) to fall back
18:53 objective red P7 took Ocean dragon (assist P10)
19:13 ping P2 (team): signals to retreat
19:15 ping P7 (team): is on the way
19:19 ping P8 (team): signals that enemies are missing
19:30 kill P3 killed P6 (assist P1)
19:30 ping P5 (team): signals to be cautious
19:39 ping P4 (team): signals to be cautious
19:41 kill P2 killed P10 (assist P5)
19:43 kill P7 killed P5 (assist P9,P10)
19:47 ping P5 (team): signals that enemies are missing
19:53 kill P7 killed P4
19:55 kill P2 killed P9 (assist P5)
19:59 kill P7 killed P2 (assist P9; double kill; shutdown of 4-kill streak)
20:10 building blue P1 destroyed red top outer tower
20:16 building red P7 destroyed blue bot outer tower
20:19 building blue P3 destroyed red mid inner tower
20:20 P3 has hit a new milestone on Structures Destroyed: 685!
20:21 ping P6 (team): signals that enemies are missing
20:21 ping P10 (team): is on the way
20:22 ping P6 (team): signals that enemies are missing
20:29 ping P6 (team): signals that enemies are missing
20:44 building red P6 destroyed blue mid outer tower
20:57 ping P7 (team): is on the way
21:08 kill P3 killed P9
21:11 P2 has hit a new milestone on Frozen Dinner: 1,961,104!
21:11 kill P1 killed P8 (assist P3)
21:18 ping P2 (team): is asking for assistance
21:20 ping P2 (team): is asking for assistance
21:20 building blue P4 destroyed red bot outer tower
21:22 ping P5 (team): signals to be cautious
21:38 kill P1 killed P10 (assist P2)
21:59 ping P4 (team): signals everyone to back away from P6 - (Tryndamere)
22:03 ping P10 (team): signals that enemies are missing
22:04 ping P10 (team): signals that enemies are missing
22:31 kill P9 killed P4 (assist P6,P7,P10)
22:33 kill P9 killed P5 (assist P6,P8,P10; double kill)
22:34 kill P9 killed P3 (assist P6,P7,P8,P10; triple kill; shutdown of 9-kill streak)
22:41 ping P8 (team): signals enemy has vision here
22:57 building red P10 destroyed blue mid inner tower
22:58 ping P7 (team): signals to retreat
23:02 share P7 (team): Jax - Alive
23:09 kill P8 killed P2 (assist P9)
23:13 kill P1 killed P8
23:48 share P6 (team): Wait For R - 8s
23:50 ping P6 (team): signals to all in
23:51 ping P10 (team): is asking for assistance
23:52 ping P7 (team): is on the way
23:52 share P6 (team): Wait For R - 5s
23:53 ping P7 (team): is asking for assistance
23:53 ping P4 (team): signals to be cautious
23:57 ping P6 (team): signals to all in
23:57 ping P6 (team): signals that enemies are missing
24:02 ping P10 (team): is asking for assistance
24:05 kill P1 killed P6
24:07 ping P7 (team): signals that enemies are missing
24:08 ping P4 (team): signals to be cautious
24:08 ping P10 (team): is asking for assistance
24:09 ping P6 (team): signals that enemies are missing
24:10 ping P6 (team): signals that enemies are missing
24:11 ping P2 (team): is on the way
24:19 objective red P7 took Ocean dragon (assist P2,P10)
24:19 objective red team claimed dragon soul
24:21 kill P2 killed P10 (assist P1,P4)
24:24 kill P8 killed P1 (assist P10; shutdown of 5-kill streak)
24:25 ping P6 (team): signals that enemies are missing
24:25 kill P4 killed P8 (assist P2,P3)
24:26 ping P6 (team): signals that enemies are missing
25:05 kill P6 killed P5
25:24 kill P3 killed P9 (shutdown of 3-kill streak)
25:27 kill P2 killed P10 (assist P3)
25:39 ping P5 (team): signals to be cautious
25:58 building red P6 destroyed blue top inner tower
26:03 kill P6 killed P5
26:03 kill P1 killed P6 (assist P5)
26:12 share P8 (team): Yone used Ignite
26:44 ping P10 (team): wants to push forward
26:45 ping P10 (team): wants to push forward
26:47 ping P10 (team): signals to retreat
26:57 ping P7 (team): is on the way
27:04 ping P7 (team): is on the way
27:05 ping P7 (team): is on the way
27:11 ping P5 (team): signals to be cautious
27:13 ping P3 (team): is on the way
27:15 kill P6 killed P1 (assist P7)
27:34 ping P2 (team): has targeted P6 - (Tryndamere)
27:35 kill P6 killed P4
27:37 kill P5 killed P6 (assist P3,P4)
27:45 ping P1 (team): is defending the Inner Turret (Plating 3/5)
27:48 ping P10 (team): signals to be cautious
28:11 kill P3 killed P7 (assist P5; shutdown of 3-kill streak)
28:15 ping P6 (team): signals that enemies are missing
28:16 ping P6 (team): signals that enemies are missing
28:17 ping P6 (team): signals that enemies are missing
28:21 ping P10 (team): is on the way
28:23 ping P6 (team): signals that enemies are missing
28:24 ping P6 (team): signals that enemies are missing
28:25 kill P1 killed P8 (assist P2)
28:29 building blue P3 destroyed red top inner tower
28:35 kill P1 killed P9 (assist P2)
28:36 kill P10 killed P2 (assist P8,P9)
28:43 kill P4 killed P10 (assist P1)
28:52 ping P7 (team): is on the way
28:55 ping P3 (team): signals to be cautious
28:56 ping P3 (team): signals to be cautious
29:06 share P2 (team): Sejuani - Respawning in 21s
29:06 share P2 (team): Sejuani - Respawning in 20s
29:08 share P2 (team): Lux - Respawning in 20s
29:15 ping P1 (team): signals to retreat
29:18 ping P2 (team): is on the way
29:19 ping P2 (team): is asking for assistance
29:19 ping P8 (team): signals that enemies are missing
29:21 share P8 (team): Elder Dragon - Spawning in 0:59
29:39 share P8 (team): Elder Dragon - Spawning in 0:40
29:48 ping P2 (team): is on the way
29:49 ping P2 (team): is on the way
29:54 kill P3 killed P9
29:54 kill P2 killed P6 (assist P3)
29:56 ping P8 (team): signals to be cautious
29:58 ping P6 (team): signals that enemies are missing
29:59 ping P6 (team): signals that enemies are missing
30:00 ping P6 (team): signals that enemies are missing
30:01 share P9 (team): R - Ready
30:07 ping P8 (team): signals enemy has vision here
30:09 kill P4 killed P8 (assist P1,P2,P5)
30:10 kill P5 killed P10 (assist P1,P2,P4)
30:21 ping P5 (team): signals everyone to fall back from the Elder Dragon
30:25 building blue P2 destroyed red mid base tower
30:32 ping P5 (team): signals that enemies are missing
30:32 share P5 (team): Sejuani - Alive
30:32 building blue P3 destroyed red mid inhibitor
30:36 ping P3 (team): is on the way
30:41 ping P5 (team): signals to be cautious
30:43 ping P2 (team): is on the way
30:45 ping P5 (team): signals to be cautious
30:46 ping P5 (team): signals to be cautious
30:51 ping P2 (team): is asking for assistance
30:51 objective blue P3 took Elder dragon (assist P1,P4,P5)
30:57 ping P10 (team): is defending the Nexus Turret (100%)
31:26 objective blue P2 took Baron (assist P3,P4,P5,P6)
31:29 P2 has hit a new milestone on Ice Picks: 33,020!
31:31 kill P2 killed P6 (assist P3,P4,P5)
31:34 ping P6 (team): signals that enemies are missing
31:35 kill P9 killed P1 (assist P7,P10)
31:38 kill P3 killed P9 (assist P1)
31:40 kill P8 killed P3 (assist P7,P9,P10; shutdown of 4-kill streak)
31:42 kill P2 killed P8 (assist P4,P5)
31:44 ping P6 (team): signals that enemies are missing
31:44 kill P2 killed P10 (assist P1; double kill)
31:49 ping P6 (team): signals that enemies are missing
31:50 ping P6 (team): signals that enemies are missing
31:50 share P7 (team): Tryndamere - Respawning in 39s
31:51 share P7 (team): Tryndamere - Respawning in 38s
31:52 ping P5 (team): signals to be cautious
32:04 building red minions destroyed blue bot inner tower
32:07 building blue P4 destroyed red mid nexus tower
32:09 chat P8 [All] #304: gg
32:11 building blue P4 destroyed red mid nexus tower
32:14 chat P1 [All] #306: gg
32:21 chat P5 [All] #307: gg

Task for game 5657392040: judge each of its 5 chat lines (#2, #26, #304, #306, #307). Output one JSON line per chat line, with "game": 5657392040.


### Game 5658998817

Game: queue Solo. Roster:
P1 blue TOP Caitlyn IRON IV
P2 blue JUNGLE Warwick BRONZE III
P3 blue MIDDLE Lux BRONZE III
P4 blue BOTTOM Ashe BRONZE IV
P5 blue UTILITY Senna IRON II
P6 red TOP Teemo IRON III
P7 red JUNGLE Briar IRON I
P8 red MIDDLE Sylas IRON II
P9 red BOTTOM Xerath BRONZE I
P10 red UTILITY Morgana IRON IV

Events:
01:01 kill P3 killed P8 (first blood)
01:26 kill P4 killed P10 (assist P5)
02:17 ping P4 (team): signals to retreat
02:38 ping P2 (team): is asking for vision
02:39 ping P2 (team): is asking for vision
02:40 ping P2 (team): signals to be cautious
02:54 ping P8 (team): is asking for assistance
02:58 kill P6 killed P1
03:09 kill P6 killed P2
03:14 ping P8 (team): is asking for assistance
03:17 ping P8 (team): is asking for assistance
03:18 chat P6 [All] #11: Nice try
03:18 ping P8 (team): is asking for assistance
03:31 ping P8 (team): signals that enemies are missing
03:32 ping P8 (team): signals that enemies are missing
03:50 kill P10 killed P5 (assist P9)
04:04 kill P9 killed P4 (assist P7,P10)
04:41 kill P3 killed P8
04:47 ping P8 (team): signals that enemies are missing
04:48 ping P8 (team): is on the way
04:57 kill P6 killed P1
04:57 chat P8 [All] #21: lux mid
04:58 chat P8 [All] #22: lol
05:00 share P2 (team): Caitlyn - Respawning in 11s
05:00 share P2 (team): Caitlyn - Respawning in 10s
05:03 chat P8 [All] #25: too skillful
05:10 ping P4 (team): has targeted P9 - (Xerath)
05:11 ping P3 (team): is on the way
05:11 ping P8 (team): is on the way
05:13 ping P4 (team): signals to retreat
05:17 ping P8 (team): is on the way
05:19 ping P2 (team): signals enemy has vision here
05:20 ping P3 (team): signals to retreat
05:21 kill P10 killed P5 (assist P9)
05:31 ping P4 (team): signals to retreat
05:33 ping P9 (team): is on the way
05:40 ping P9 (team): signals to retreat
05:43 ping P8 (team): signals that enemies are missing
05:44 ping P9 (team): is on the way
05:45 ping P9 (team): is on the way
05:59 kill P8 killed P2 (assist P7)
06:20 kill P1 killed P6 (shutdown of 3-kill streak)
06:22 objective red P7 took Cloud dragon (assist P8,P9,P10)
06:32 ping P4 (team): has targeted P9 - (Xerath)
06:38 P4 has hit a new milestone on Frozen Tendency: 9h 58m!
06:40 kill P4 killed P9 (assist P5)
07:55 kill P9 killed P5 (assist P10)
08:01 share P5 (team): Xerath used R - Rite of the Arcane
08:07 ping P8 (team): is on the way
08:23 ping P2 (team): is on the way
08:29 ping P2 (team): signals to be cautious
08:41 kill P7 killed P2 (assist P8)
08:44 ping P9 (team): signals to retreat
08:55 kill P10 killed P5 (assist P9)
09:05 ping P8 (team): is asking for assistance
09:08 kill P3 killed P8
09:11 ping P8 (team): signals that enemies are missing
09:14 ping P8 (team): signals that enemies are missing
09:15 ping P8 (team): signals that enemies are missing
09:20 chat P8 [All] #59: report briar
09:20 kill P1 killed P6
09:24 objective blue P2 took Voidgrubs (assist P7)
09:33 objective blue P2 took Voidgrubs (assist P7)
09:38 ping P4 (team): signals to all in
09:38 objective blue P2 took Voidgrubs
09:42 P10 has hit a new milestone on Binding Snipes: 485!
09:55 kill P4 killed P9 (assist P5)
09:56 kill P10 killed P4 (assist P9)
10:09 kill P10 killed P5
10:55 ping P8 (team): is asking for assistance
11:12 kill P9 killed P4 (assist P10)
11:13 ping P4 (team): wants to push forward
11:13 kill P3 killed P8
11:14 ping P4 (team): signals to retreat
11:14 ping P8 (team): signals that enemies are missing
11:15 ping P4 (team): signals to retreat
11:15 kill P9 killed P5 (double kill)
11:16 ping P4 (team): signals to retreat
11:16 ping P8 (team): signals that enemies are missing
11:17 ping P3 (team): is on the way
11:19 kill P2 killed P7
11:20 ping P8 (team): signals that enemies are missing
11:33 ping P9 (team): signals to retreat
11:47 kill P9 killed P2 (assist P10)
11:50 kill P1 killed P6
12:00 ping P4 (team): signals to retreat
12:05 ping P4 (team): is asking for assistance
12:11 ping P2 (team): signals to be cautious
12:12 ping P2 (team): signals to be cautious
12:16 kill P8 killed P3 (shutdown of 4-kill streak)
12:18 ping P2 (team): signals that enemies are missing
12:19 ping P2 (team): signals that enemies are missing
12:22 kill P4 killed P9 (assist P5; shutdown of 3-kill streak)
12:27 ping P2 (team): is on the way
12:28 ping P4 (team): is asking for assistance
12:29 ping P4 (team): signals that enemies are missing
12:30 ping P4 (team): signals that enemies are missing
12:43 kill P2 killed P10 (assist P4,P5; shutdown of 5-kill streak)
12:48 ping P2 (team): is on the way
12:57 ping P2 (team): is on the way
12:58 ping P2 (team): is on the way
12:59 ping P2 (team): is asking for assistance
13:01 ping P4 (team): is on the way
13:20 objective blue P2 took Hextech dragon (assist P3,P5)
13:24 kill P9 killed P4
13:27 ping P4 (team): signals to retreat
13:28 ping P4 (team): signals to retreat
13:29 ping P4 (team): signals to retreat
13:50 ping P8 (team): is asking for assistance
13:51 ping P8 (team): is asking for assistance
13:52 ping P8 (team): is asking for assistance
13:52 kill P9 killed P5
14:12 kill P7 killed P3 (assist P8,P10)
14:15 kill P3 killed P8 (assist P2)
14:16 kill P2 killed P7 (assist P3)
14:19 kill P2 killed P10 (assist P3; double kill)
14:28 share P4 (team): Senna R - Ready
15:06 ping P8 (team): is asking for assistance
15:08 ping P3 (team): is on the way
15:14 kill P9 killed P5 (assist P10)
15:26 objective blue P2 took Herald (assist P3)
15:29 ping P3 (team): is on the way
15:33 kill P3 killed P6 (assist P1)
15:36 kill P3 killed P7 (assist P1,P2; double kill)
15:40 ping P8 (team): signals that enemies are missing
15:40 ping P1 (team): signals that enemies are missing
15:41 ping P1 (team): signals that enemies are missing
15:56 building blue P3 destroyed red top outer tower
16:00 kill P9 killed P4
16:04 building red P10 destroyed blue bot outer tower
16:09 ping P9 (team): signals to retreat
16:10 ping P3 (team): signals to retreat
16:11 ping P3 (team): signals to retreat
16:14 ping P3 (team): has targeted P7 - (Briar)
16:17 kill P1 killed P7 (assist P3)
16:20 kill P8 killed P2 (assist P9; shutdown of 3-kill streak)
16:25 share P2 (team): Sylas used R - Hijack
16:26 share P2 (team): Xerath used R - Rite of the Arcane
16:38 ping P4 (team): is on the way
16:39 ping P4 (team): is on the way
16:41 ping P4 (team): is on the way
16:44 kill P3 killed P10 (assist P4,P5)
16:53 ping P8 (team): signals to be cautious
16:54 ping P4 (team): wants to push forward
17:02 ping P4 (team): signals enemy has vision here
17:15 ping P4 (team): is on the way
17:16 ping P3 (team): has targeted the Outer Turret (Plating 3/5)
17:16 kill P1 killed P6
17:17 ping P4 (team): signals that enemies are missing
17:22 ping P4 (team): signals to retreat
17:32 kill P3 killed P9 (assist P5; shutdown of 4-kill streak)
17:37 ping P4 (team): is on the way
17:40 kill P2 killed P7 (assist P3,P5)
17:43 building blue P3 destroyed red bot outer tower
17:44 ping P2 (team): signals to all in
17:46 ping P8 (team): signals to all in
17:47 ping P3 (team): is on the way
17:58 ping P2 (team): signals that enemies are missing
18:16 kill P3 killed P8 (assist P4)
18:24 kill P9 killed P3 (assist P7; shutdown of 6-kill streak)
18:27 kill P4 killed P7 (assist P3)
18:29 kill P9 killed P4 (assist P7,P10; double kill)
18:37 objective blue P2 took Mountain dragon (assist P5)
18:44 ping P9 (team): is on the way
18:50 ping P9 (team): is on the way
18:51 ping P9 (team): signals to all in
18:55 ping P8 (team): is on the way
18:59 kill P6 killed P1 (assist P9; shutdown of 5-kill streak)
19:05 chat P1 [All] #168: xerath
19:11 ping P2 (team): signals enemy has vision here
19:13 ping P4 (team): has targeted the Outer Turret (Plating 1/5)
19:13 chat P1 [All] #171: what are u doıng on top
19:18 kill P3 killed P8
19:19 ping P4 (team): signals to retreat
19:20 ping P4 (team): signals to retreat
19:21 kill P2 killed P7
19:52 kill P2 killed P10 (assist P3,P5)
19:57 kill P6 killed P4
19:58 kill P1 killed P6 (assist P4)
20:08 chat P6 [All] #179: i was taking that butt
20:15 building blue P1 destroyed red top inner tower
20:16 kill P8 killed P3 (assist P9)
20:30 ping P2 (team): signals that enemies are missing
20:31 ping P2 (team): signals that enemies are missing
20:31 ping P2 (team): signals to be cautious
20:32 ping P2 (team): signals to be cautious
20:36 kill P7 killed P1 (assist P9)
20:49 chat P4 [All] #187: ur butt better
20:56 ping P4 (team): is on the way
21:24 kill P3 killed P8
21:37 kill P4 killed P10 (assist P3,P5)
21:39 kill P7 killed P4 (assist P9,P10)
21:41 ping P4 (team): has targeted P9 - (Xerath)
21:41 kill P2 killed P9
21:42 ping P4 (team): has targeted the Outer Turret (Plating 1/5)
21:45 building blue P3 destroyed red mid outer tower
22:11 ping P6 (team): is on the way
22:19 ping P9 (team): signals to all in
22:19 ping P4 (team): is on the way
22:20 kill P6 killed P5
22:25 kill P6 killed P3 (assist P8; double kill)
22:29 kill P8 killed P2 (assist P6; shutdown of 4-kill streak)
22:33 ping P9 (team): is on the way
22:34 ping P9 (team): is asking for assistance
22:40 ping P4 (team): signals to retreat
22:44 ping P6 (team): signals that enemies are missing
22:46 ping P6 (team): is on the way
22:49 ping P6 (team): is asking for assistance
22:51 kill P8 killed P4 (assist P10)
22:54 building red P8 destroyed blue mid outer tower
22:56 ping P9 (team): is on the way
22:58 kill P1 killed P6
23:13 kill P9 killed P1 (assist P6,P7)
23:18 ping P8 (team): is on the way
23:20 ping P8 (team): is on the way
23:21 ping P8 (team): is on the way
23:22 ping P8 (team): signals to all in
23:23 ping P8 (team): signals to all in
23:24 ping P8 (team): signals to all in
23:30 ping P5 (team): is asking for assistance
23:42 ping P8 (team): signals everyone to fall back from the Mountain Drake
23:43 ping P8 (team): signals everyone to fall back from the Mountain Drake
23:44 ping P8 (team): signals to retreat
23:45 ping P8 (team): wants to push forward
23:57 ping P4 (team): is on the way
24:10 ping P4 (team): is on the way
24:12 kill P3 killed P7 (assist P4,P5)
24:13 share P2 (team): Smite - Ready - 1400 True Damage
24:17 kill P4 killed P10 (assist P2,P3,P5)
24:21 kill P9 killed P2 (assist P6,P8,P10)
24:23 kill P9 killed P4 (assist P6; double kill)
24:24 kill P8 killed P5 (assist P9)
24:32 kill P3 killed P6 (assist P4,P5)
24:32 kill P8 killed P3 (assist P6; double kill)
24:39 ping P8 (team): is on the way
24:45 ping P2 (team): is asking for assistance
24:56 ping P2 (team): is asking for assistance
25:08 objective red P8 took Mountain dragon (assist P9)
25:19 ping P4 (team): is on the way
25:19 kill P9 killed P1
25:21 ping P1 (team): signals that enemies are missing
25:21 ping P4 (team): is on the way
25:24 kill P9 killed P2 (assist P8; double kill)
25:35 kill P3 killed P8 (assist P2; shutdown of 4-kill streak)
25:43 kill P3 killed P9 (assist P4; double kill; shutdown of 5-kill streak)
25:50 ping P8 (team): signals that enemies are missing
25:50 ping P8 (team): wants to push forward
25:51 ping P8 (team): signals to retreat
25:52 ping P8 (team): signals to retreat
26:07 ping P9 (team): signals to all in
26:10 kill P3 killed P6
26:13 ping P9 (team): wants to push forward
26:16 kill P7 killed P3 (assist P6,P10; shutdown of 3-kill streak)
26:16 kill P5 killed P10 (assist P3)
26:19 ping P4 (team): is on the way
26:20 ping P4 (team): is on the way
26:21 ping P4 (team): is on the way
26:22 ping P4 (team): is on the way
26:23 ping P4 (team): is on the way
26:24 ping P8 (team): signals that enemies are missing
26:25 kill P7 killed P5 (double kill)
26:27 kill P2 killed P7 (assist P4,P5)
26:27 ping P8 (team): signals to retreat
26:34 ping P4 (team): wants to push forward
27:22 ping P2 (team): is on the way
27:28 kill P2 killed P9 (assist P3)
27:33 ping P9 (team): signals to retreat
27:35 kill P7 killed P2 (assist P9)
27:36 kill P1 killed P7 (assist P2,P3,P5)
27:56 kill P1 killed P8 (assist P5)
27:57 kill P6 killed P4
28:11 kill P5 killed P10 (assist P3)
28:13 ping P8 (team): signals that enemies are missing
28:14 building blue P1 destroyed red mid inner tower
28:26 kill P9 killed P3 (assist P10)
28:31 kill P9 killed P1 (double kill)
28:38 ping P2 (team): is on the way
28:41 ping P2 (team): signals to retreat
28:42 ping P4 (team): signals to retreat
28:43 ping P4 (team): signals to retreat
28:46 ping P9 (team): is on the way
28:46 ping P8 (team): is on the way
28:46 ping P9 (team): is asking for assistance
28:47 ping P9 (team): is asking for assistance
28:47 ping P8 (team): signals that enemies are missing
28:48 ping P9 (team): is asking for assistance
28:48 ping P8 (team): is on the way
28:57 ping P8 (team): signals that enemies are missing
28:58 ping P8 (team): is asking for vision
29:00 ping P8 (team): is asking for vision
29:12 ping P8 (team): is on the way
29:21 kill P9 killed P4
29:23 ping P4 (team): signals that enemies are missing
29:24 ping P4 (team): signals that enemies are missing
29:29 chat P4 [All] #294: 3 top?`
29:40 ping P4 (team): signals that enemies are missing
29:41 ping P6 (team): has targeted the Baron Nashor (49%)
29:48 objective red P6 took Baron (assist P7,P8,P9,P10)
29:58 kill P1 killed P7 (assist P5)
30:01 ping P2 (team): is on the way
30:05 building blue P3 destroyed red bot inner tower
30:10 ping P8 (team): is on the way
30:19 kill P9 killed P3
30:21 ping P4 (team): is on the way
30:22 ping P8 (team): is on the way
30:23 ping P4 (team): is on the way
30:26 kill P4 killed P6 (assist P1)
30:28 ping P9 (team): is on the way
30:28 kill P2 killed P8 (assist P5)
30:42 kill P9 killed P5 (assist P10)
30:44 kill P2 killed P9 (assist P5; shutdown of 5-kill streak)
30:46 kill P2 killed P10 (assist P5; double kill)
30:52 objective blue P2 took Mountain dragon (assist P4,P5)
31:08 kill P2 killed P7 (assist P4)
31:09 ping P8 (team): signals that enemies are missing
31:10 ping P8 (team): signals that enemies are missing
31:11 ping P8 (team): signals that enemies are missing
31:15 chat P8 [All] #317: report briar
31:17 chat P8 [All] #318: hes inting
31:43 ping P8 (team): is on the way
31:44 ping P8 (team): is on the way
31:45 ping P8 (team): is on the way
31:52 kill P3 killed P9 (assist P1)
32:01 ping P4 (team): is on the way
32:01 kill P8 killed P1 (assist P6,P9)
32:04 kill P3 killed P10 (assist P5)
32:15 kill P2 killed P6
32:16 kill P3 killed P8 (assist P5)
32:20 ping P2 (team): is on the way
32:26 ping P2 (team): signals that enemies are missing
32:36 building blue P5 destroyed red top base tower
32:37 P5 has hit a new milestone on Structures Destroyed: 250!
32:47 building blue P3 destroyed red top inhibitor
32:57 kill P7 killed P4 (assist P9)
33:04 building blue P3 destroyed red mid base tower
33:16 kill P3 killed P10 (assist P5)
33:31 ping P4 (team): signals to retreat
33:34 share P4 (team): Xerath - Alive
33:36 kill P9 killed P3 (shutdown of 4-kill streak)
33:45 ping P4 (team): has targeted P6 - (Teemo)
33:52 kill P7 killed P2 (assist P6,P8,P9; shutdown of 5-kill streak)
33:52 kill P6 killed P1 (assist P9)
33:59 ping P4 (team): signals to all in
33:59 share P2 (team): Sylas used Flash
33:59 ping P4 (team): signals to all in
33:59 share P2 (team): Sylas used R - Hijack
33:59 ping P4 (team): signals to all in
34:00 share P2 (team): Xerath used R - Rite of the Arcane
34:01 ping P8 (team): is on the way
34:17 building red P6 destroyed blue mid inner tower
34:21 kill P9 killed P4 (assist P6)
34:23 ping P4 (team): signals that enemies are missing
34:23 ping P9 (team): signals to retreat
34:27 ping P8 (team): is on the way
34:29 ping P8 (team): signals that enemies are missing
34:37 chat P4 [All] #355: TEEMO U LITTLE **********
34:43 ping P9 (team): signals to retreat
34:43 kill P3 killed P6 (assist P5)
34:59 ping P4 (team): signals enemy has vision here
35:01 ping P4 (team): signals enemy has vision here
35:12 ping P4 (team): is on the way
35:30 ping P2 (team): is asking for assistance
35:31 ping P2 (team): is asking for assistance
35:34 ping P4 (team): is on the way
35:35 ping P4 (team): is on the way
35:43 ping P8 (team): signals to be cautious
35:45 ping P8 (team): signals to be cautious
35:47 ping P9 (team): signals to be cautious
35:51 ping P9 (team): is asking for assistance
35:52 ping P9 (team): is asking for assistance
35:54 ping P5 (team): wants to push forward
36:00 ping P9 (team): signals to be cautious
36:17 kill P2 killed P7 (assist P3,P5)
36:18 kill P1 killed P8
36:21 objective blue P2 took Mountain dragon (assist P3,P5,P7)
36:21 objective blue team claimed dragon soul
36:27 kill P9 killed P2 (assist P7)
36:30 kill P5 killed P9 (assist P2; shutdown of 3-kill streak)
36:35 ping P8 (team): signals to be cautious
36:47 kill P1 killed P10 (assist P5)
36:49 building blue P1 destroyed red bot base tower
36:56 building blue P1 destroyed red bot inhibitor
37:04 ping P4 (team): is asking for assistance
37:09 kill P3 killed P6 (assist P4,P5)
37:09 building blue P5 destroyed red mid nexus tower
37:12 building blue P1 destroyed red mid nexus tower
37:22 building blue P4 destroyed red mid inhibitor
37:24 kill P1 killed P7 (assist P3,P5)
37:36 announcement: Objective Bounties are available soon

Task for game 5658998817: judge each of its 13 chat lines (#11, #21, #22, #25, #59, #168, #171, #179, #187, #294, #317, #318, #355). Output one JSON line per chat line, with "game": 5658998817.


### Game 5657358954

Game: queue Solo. Roster:
P1 blue TOP Mordekaiser IRON II
P2 blue JUNGLE Sejuani IRON II
P3 blue MIDDLE Hwei IRON IV
P4 blue BOTTOM Miss Fortune BRONZE IV
P5 blue UTILITY Thresh BRONZE IV
P6 red TOP Gangplank IRON I
P7 red JUNGLE Wukong BRONZE IV
P8 red MIDDLE Xerath BRONZE IV
P9 red BOTTOM Jinx IRON II
P10 red UTILITY Yuumi BRONZE IV

Events:
00:09 chat P1 [All] #0: glhf!
00:48 share P4 (team): Jinx used Flash
00:49 share P5 (team): Jinx used Barrier
00:49 share P5 (team): Jinx used Flash
00:59 ping P5 (team): is on the way
01:06 ping P1 (team): signals that enemies are missing
01:12 ping P5 (team): is on the way
01:20 ping P10 (team): signals to be cautious
01:21 ping P10 (team): signals to be cautious
01:22 ping P10 (team): signals to be cautious
01:31 kill P4 killed P9 (assist P5; first blood)
01:38 kill P6 killed P1
01:46 share P6 (team): Mordekaiser used Ignite
01:46 share P6 (team): Mordekaiser used Flash
02:33 ping P2 (team): is on the way
03:02 ping P4 (team): signals that enemies are missing
03:04 ping P4 (team): signals to be cautious
03:27 ping P5 (team): is asking for assistance
03:30 ping P2 (team): is asking for assistance
03:30 ping P2 (team): is asking for assistance
03:37 kill P6 killed P1
03:48 ping P4 (team): is asking for vision
03:50 ping P5 (team): is on the way
04:00 ping P4 (team): signals to be cautious
04:53 ping P4 (team): signals to be cautious
05:07 ping P4 (team): signals to be cautious
05:10 share P5 (team): Exhaust - Ready
05:46 kill P6 killed P1
05:47 ping P10 (team): signals to retreat
05:57 share P1 (team): Gangplank used R - Cannon Barrage
05:59 ping P2 (team): is asking for assistance
06:26 ping P5 (team): signals that enemies are missing
06:27 ping P10 (team): signals to retreat
06:29 share P2 (team): Gangplank has a 175G bounty
06:30 share P2 (team): Gangplank has a 175G bounty
06:36 kill P8 killed P3
06:38 ping P10 (team): wants to push forward
07:10 ping P10 (team): signals to retreat
07:11 ping P10 (team): signals to retreat
07:20 ping P8 (team): is on the way
07:20 kill P4 killed P9 (assist P2,P5)
07:22 kill minions/turret killed P5
07:26 kill P9 killed P2 (assist P10)
07:41 chat P10 [All] #43: WE WON EZ
07:59 kill P1 killed P6 (shutdown of 3-kill streak)
08:04 ping P5 (team): signals that enemies are missing
08:05 ping P5 (team): is on the way
08:13 ping P2 (team): is on the way
08:18 share P5 (team): Jinx used Flash
08:26 ping P4 (team): signals to be cautious
08:26 kill P2 killed P8
08:36 ping P4 (team): signals to be cautious
08:58 ping P2 (team): signals that enemies are missing
09:14 ping P2 (team): is on the way
09:18 ping P5 (team): is on the way
09:20 ping P2 (team): is asking for assistance
09:29 ping P6 (team): signals enemy has vision here
09:30 ping P6 (team): signals to be cautious
09:31 ping P1 (team): is on the way
09:32 objective red P7 took Voidgrubs (assist P3)
09:36 objective red P7 took Voidgrubs (assist P2,P8)
09:39 share P5 (team): Jinx used R - Super Mega Death Rocket!
09:41 kill P2 killed P7 (assist P3)
09:48 objective blue P1 took Voidgrubs (assist P2,P3,P7)
09:57 ping P4 (team): is defending the Outer Turret (Plating 5/5)
10:05 share P4 (team): Wait For R - 29s
10:08 share P5 (team): Exhaust - Ready
10:29 ping P4 (team): signals to be cautious
10:34 ping P4 (team): signals to be cautious
10:34 kill P8 killed P3
10:40 kill P7 killed P5 (assist P9,P10)
10:53 kill P8 killed P4 (assist P9,P10)
11:03 chat P10 [All] #72: THAT IS TI
11:05 ping P2 (team): is on the way
11:06 chat P10 [All] #74: IT
11:07 ping P2 (team): is on the way
11:08 ping P2 (team): is on the way
11:09 ping P2 (team): is on the way
11:10 ping P2 (team): is on the way
11:11 ping P5 (team): is on the way
11:15 share P2 (team): Smite - 5s - 1000 True Damage
11:16 share P2 (team): Smite - 4s - 1000 True Damage
11:16 ping P5 (team): is on the way
11:17 share P2 (team): Smite - 3s - 1000 True Damage
11:21 ping P5 (team): is on the way
11:22 ping P5 (team): is on the way
11:22 ping P5 (team): has targeted P8 - (Xerath)
11:23 objective red P7 took Chemtech dragon (assist P2,P8)
11:32 kill P2 killed P7 (assist P5)
11:41 ping P5 (team): signals to be cautious
11:42 ping P5 (team): signals that enemies are missing
11:44 kill P4 killed P9 (assist P3,P5)
11:57 ping P4 (team): signals to be cautious
12:00 ping P2 (team): is on the way
12:13 ping P8 (team): is defending the Outer Turret (Plating 4/5)
12:13 kill P7 killed P5 (assist P10)
12:24 share P6 (team): Mordekaiser used Flash
12:28 chat P1 [All] #97: go back
12:37 ping P5 (team): signals that enemies are missing
12:40 chat P6 [All] #99: ?
12:43 chat P6 [All] #100: ur 1/3
12:56 kill P1 killed P6
13:04 share P2 (team): Wait For R - 17s
13:05 share P2 (team): Wait For R - 16s
13:19 ping P2 (team): is on the way
13:27 ping P4 (team): has targeted P9 - (Jinx)
13:33 kill P2 killed P9 (assist P4,P5)
13:35 kill P4 killed P7 (assist P2,P5)
13:36 share P6 (team): Sejuani - Alive
13:37 share P6 (team): Sejuani - Alive
13:38 ping P5 (team): signals that enemies are missing
14:08 ping P5 (team): is on the way
14:43 ping P5 (team): is on the way
14:58 ping P6 (team): signals that enemies are missing
15:05 ping P5 (team): is on the way
15:05 ping P2 (team): is on the way
15:06 ping P5 (team): is on the way
15:19 kill P8 killed P3
15:20 ping P4 (team): signals to be cautious
15:23 kill P6 killed P5 (assist P7,P10)
15:26 kill P6 killed P2 (assist P7,P10; double kill; shutdown of 4-kill streak)
15:31 ping P3 (team): signals everyone to back away from P8 - (Xerath)
15:38 kill P7 killed P1 (assist P6,P10)
15:39 kill P1 killed P10
15:43 chat P10 [All] #124: SEEE
15:46 chat P1 [All] #125: ?
15:50 chat P1 [All] #126: you still died?
15:52 ping P5 (team): is on the way
15:55 chat P6 [All] #128: its yuumi
15:56 chat P6 [All] #129: who gaf
15:56 chat P10 [All] #130: WE TOOK LEAD
16:03 chat P10 [All] #131: IM SUP...SUPS DIE
16:07 share P4 (team): R - Ready
16:13 ping P5 (team): signals to all in
16:13 ping P5 (team): is on the way
16:14 share P10 (team): Rift Herald - Alive
16:15 share P10 (team): Rift Herald - Alive
16:19 chat P1 [All] #137: gank you can't be talking you've been hiding since I was bron
16:29 ping P5 (team): signals to be cautious
16:32 chat P10 [All] #139: LMAO OK BET
16:37 chat P6 [All] #140: keep crying
16:37 ping P5 (team): signals to be cautious
16:38 ping P5 (team): signals everyone to back away from P9 - (Jinx)
16:43 share P5 (team): Mountain Drake - Alive
16:44 objective red P7 took Herald (assist P8,P10)
16:49 ping P5 (team): is on the way
16:50 ping P5 (team): signals to all in
16:52 ping P2 (team): signals to retreat
16:52 ping P5 (team): signals to all in
16:54 ping P5 (team): is asking for vision
17:00 share P2 (team): Wait For R - 12s
17:02 ping P6 (team): is on the way
17:03 ping P1 (team): has targeted the Rift Herald (100%)
17:07 ping P2 (team): is on the way
17:08 ping P5 (team): has targeted the Outer Turret (Plating 1/5)
17:10 ping P5 (team): has targeted the Outer Turret (Plating 1/5)
17:11 ping P5 (team): has targeted the Outer Turret (Plating 1/5)
17:11 building blue P4 destroyed red bot outer tower
17:13 ping P6 (team): is on the way
17:15 ping P6 (team): signals that enemies are missing
17:15 kill P1 killed P10
17:18 ping P8 (team): is on the way
17:24 share P5 (team): Jinx used Barrier
17:24 kill P1 killed P6 (assist P2; double kill)
17:25 ping P5 (team): signals to be cautious
17:28 chat P10 [All] #165: THAT WENT BAD
17:29 chat P6 [All] #166: got meee
17:30 share P6 (team): Mordekaiser used R - Realm of Death
17:30 share P6 (team): Mordekaiser used Flash
17:30 share P6 (team): Mordekaiser used Ignite
17:31 share P6 (team): Sejuani used Primal Smite
17:31 share P6 (team): Sejuani used R - Glacial Prison
17:37 kill P4 killed P8 (assist P5; shutdown of 3-kill streak)
17:45 chat P1 [All] #173: lwk I only won cuz I killed yuumi in my ult
17:45 ping P4 (team): has targeted the Mountain Drake (100%)
17:56 share P5 (team): Jinx R
17:56 building blue P1 destroyed red top outer tower
17:57 share P5 (team): Xerath R
18:13 ping P4 (team): is defending the Outer Turret (Plating 1/5)
18:13 ping P5 (team): is on the way
18:20 ping P10 (team): wants to push forward
18:36 ping P10 (team): is asking for vision
18:37 ping P5 (team): is asking for assistance
18:39 ping P9 (team): signals enemy has vision here
18:42 ping P5 (team): signals to be cautious
18:46 share P5 (team): Jinx - Alive
18:46 kill P1 killed P6 (assist P2)
18:47 share P5 (team): Jinx - Alive
18:50 P1 has hit a new milestone on You, In Particular: 395!
18:54 kill P1 killed P10 (assist P2; double kill)
18:56 ping P4 (team): has targeted P7 - (Wukong)
19:01 ping P5 (team): signals that enemies are missing
19:03 share P6 (team): Sejuani used Ignite
19:06 share P2 (team): Sejuani has a 223G bounty
19:06 share P2 (team): Mordekaiser has a 487G bounty
19:07 share P2 (team): Miss Fortune has a 408G bounty
19:09 kill P4 killed P8
19:18 share P6 (team): Miss Fortune has a 528G bounty
19:19 ping P4 (team): has targeted the Mountain Drake (100%)
19:19 share P6 (team): Miss Fortune has a 528G bounty
19:20 ping P5 (team): is on the way
19:21 ping P2 (team): is on the way
19:22 ping P5 (team): is asking for assistance
19:23 share P2 (team): Smite - 57s - 1400 True Damage
19:24 share P2 (team): Smite - 56s - 1400 True Damage
19:24 share P2 (team): Smite - 55s - 1400 True Damage
19:29 ping P2 (team): signals that enemies are missing
19:33 share P4 (team): R - Ready
19:38 building blue P3 destroyed red mid outer tower
19:44 objective blue P2 took Mountain dragon (assist P4,P5)
19:51 kill P4 killed P7 (assist P2,P5)
19:57 kill P2 killed P9 (assist P4,P5)
20:02 kill P4 killed P10 (assist P2,P5)
20:03 kill P8 killed P4 (assist P6,P7; shutdown of 6-kill streak)
20:25 kill P1 killed P6
20:33 ping P5 (team): signals to be cautious
20:34 ping P5 (team): is on the way
20:48 ping P5 (team): is asking for assistance
20:52 ping P5 (team): is asking for assistance
20:52 ping P1 (team): is on the way
20:52 building red minions destroyed blue mid outer tower
20:59 ping P2 (team): is on the way
21:19 kill P4 killed P8 (assist P2,P5)
21:25 ping P5 (team): is on the way
21:43 ping P5 (team): is on the way
21:46 building blue P4 destroyed red mid inner tower
21:53 share P2 (team): Miss Fortune R - Ready
21:54 share P2 (team): Miss Fortune R - Ready
21:55 ping P2 (team): is on the way
21:57 ping P10 (team): is asking for vision
22:01 kill P1 killed P7 (assist P5)
22:02 kill P3 killed P9 (assist P2,P4)
22:04 kill P1 killed P6 (assist P5; double kill)
22:05 kill P4 killed P10 (assist P2,P3)
22:22 kill P8 killed P4
22:23 chat P1 [All] #235: the tables have turned my friend
22:29 chat P6 [All] #236: kk
22:36 ping P5 (team): is asking for assistance
22:38 system: Dragon has a %i:bigbounty% 1000G Enemy bounty.
22:44 ping P6 (team): signals to be cautious
22:44 ping P6 (team): is falling back from the Inhibitor Turret
22:59 ping P10 (team): is asking for assistance
23:04 ping P4 (team): is defending the Outer Turret (Plating 5/5) with a %i:bigbounty% 500G bounty
23:07 ping P10 (team): is asking for vision
23:22 share P2 (team): R - Ready
23:28 kill P2 killed P8
23:32 kill P2 killed P9 (assist P1,P5; double kill)
23:36 announcement: Objective Bounties are available soon
23:46 kill P6 killed P2 (assist P7,P10; shutdown of 3-kill streak)
23:50 kill P4 killed P10 (assist P2,P5)
23:53 kill P4 killed P6 (assist P5; double kill)
24:15 chat P10 [All] #251: GG BOT DIF
24:15 building blue P1 destroyed red bot inner tower
24:19 chat P6 [All] #253: ^
24:26 ping P5 (team): is on the way
24:39 ping P6 (team): signals enemy has vision here
24:41 ping P6 (team): signals to be cautious
24:47 ping P1 (team): is on the way
24:57 objective blue P4 took Infernal dragon (assist P2)
24:57 kill P6 killed P3 (assist P9,P10)
25:04 kill P9 killed P5 (assist P8,P10)
25:06 share P5 (team): Jinx used R - Super Mega Death Rocket!
25:07 share P5 (team): Xerath used R - Rite of the Arcane
25:14 chat P5 [All] #263: lmao
25:14 ping P2 (team): is on the way
25:17 chat P5 [All] #265: that was a lot
25:25 share P5 (team): Yuumi R
25:30 kill P7 killed P1 (assist P8,P9,P10; shutdown of 8-kill streak)
25:42 ping P2 (team): is on the way
25:46 chat P10 [All] #269: WAIT THERE IS HOPE
25:48 ping P4 (team): has targeted the Rift Scuttler (100%)
25:50 building red P6 destroyed blue top outer tower
25:51 chat P1 [All] #272: really?
25:58 ping P5 (team): is on the way
25:59 chat P1 [All] #274: I've heard that one before XD
26:29 ping P1 (team): is on the way
26:33 kill P4 killed P7 (assist P2,P5)
26:35 kill P6 killed P2 (assist P7,P9,P10)
26:36 kill P4 killed P8 (assist P2,P5; double kill)
26:39 kill P4 killed P9 (triple kill)
26:40 kill P1 killed P6 (assist P2,P4,P5)
26:41 kill P4 killed P10 (assist P1,P5; quadra kill)
26:58 chat P10 [All] #282: same
26:59 ping P4 (team): signals enemy has vision here
27:04 building blue P4 destroyed red mid base tower
27:10 chat P1 [All] #285: gg
27:13 building blue P4 destroyed red mid inhibitor
27:14 ping P5 (team): is on the way
27:17 chat P10 [All] #288: gg
27:24 building blue P1 destroyed red mid nexus tower
27:33 ping P2 (team): is on the way
27:34 ping P5 (team): signals P1 - (Mordekaiser) to fall back
27:35 ping P5 (team): signals to be cautious
27:36 ping P5 (team): signals to be cautious
27:39 kill P6 killed P1 (assist P7,P8,P9,P10)
27:39 kill P1 killed P7
27:41 building blue P4 destroyed red top inner tower
27:43 ping P2 (team): is asking for assistance
27:44 ping P2 (team): is asking for assistance
27:50 ping P2 (team): is asking for assistance
27:51 ping P2 (team): is asking for assistance
27:53 P9 disconnected
27:54 ping P10 (team): signals that enemies are missing
27:56 P9 reconnected
27:58 ping P5 (team): is on the way
27:59 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.
27:59 ping P6 (team): signals that enemies are missing
28:00 ping P6 (team): signals that enemies are missing
28:01 ping P5 (team): is asking for vision
28:02 ping P5 (team): is asking for assistance
28:22 objective blue P2 took Baron (assist P4,P5)
28:53 ping P1 (team): is on the way
28:56 ping P4 (team): is defending the Inner Turret (Plating 5/5) with a %i:bigbounty% 800G bounty
29:07 kill P2 killed P8 (assist P4)
29:22 ping P2 (team): is on the way
29:23 kill P6 killed P5 (assist P7,P10)
29:25 ping P5 (team): signals to be cautious
29:31 ping P10 (team): signals to be cautious
29:36 share P5 (team): Gangplank used R - Cannon Barrage
29:40 kill P4 killed P7 (assist P1)
29:41 kill P6 killed P1 (assist P7,P9,P10)
29:42 ping P5 (team): has targeted P6 - (Gangplank)
29:44 ping P5 (team): has targeted P6 - (Gangplank)
29:47 chat P6 [All] #323: ?
29:51 ping P10 (team): signals to retreat
29:56 kill P2 killed P6 (assist P1; shutdown of 3-kill streak)
29:58 share P1 (team): Gangplank used R - Cannon Barrage
29:58 share P1 (team): Gangplank used Flash
29:58 chat P6 [All] #328: got me
29:59 share P1 (team): Yuumi used R - Final Chapter
30:00 share P1 (team): Yuumi used Ignite
30:01 share P1 (team): Wukong used R - Cyclone
30:01 share P1 (team): Wukong used Flash
30:04 share P2 (team): Wait For R - 19s
30:05 share P2 (team): Wait For R - 19s
30:06 kill P4 killed P9
30:08 kill P4 killed P10 (double kill)
30:14 kill P4 killed P8 (triple kill)
30:19 ping P5 (team): is on the way
30:19 share P6 (team): Miss Fortune has a 700G bounty
30:20 share P6 (team): Miss Fortune has a 700G bounty
30:20 chat P5 [All] #341: gg
30:20 share P6 (team): Miss Fortune has a 700G bounty
30:20 building blue P4 destroyed red top base tower
30:21 chat P10 [All] #344: gg
30:29 ping P5 (team): is asking for vision
30:30 ping P5 (team): is asking for assistance
30:31 ping P5 (team): is asking for assistance
30:31 building blue P4 destroyed red mid nexus tower
30:32 ping P5 (team): is asking for assistance
30:35 building blue P2 destroyed red mid nexus tower
30:36 chat P6 [All] #351: maybe if my jinx n yuumi werent shit pigs
30:42 kill P4 killed P7 (assist P2)
30:43 building blue P4 destroyed red top inhibitor
30:47 ping P5 (team): has targeted the Nexus (76%)
30:48 chat P5 [All] #355: gg
30:54 P6 disconnected (at game end)
30:55 chat P1 [All] #357: gg
30:56 announcement: Objective Bounties are available soon

Task for game 5657358954: judge each of its 39 chat lines (#0, #43, #72, #74, #97, #99, #100, #124, #125, #126, #128, #129, #130, #131, #137, #139, #140, #165, #166, #173, #235, #236, #251, #253, #263, #265, #269, #272, #274, #282, #285, #288, #323, #328, #341, #344, #351, #355, #357). Output one JSON line per chat line, with "game": 5657358954.


### Game 5660408841

Game: queue Solo. Roster:
P1 blue TOP K'Sante BRONZE I
P2 blue JUNGLE Evelynn BRONZE III
P3 blue MIDDLE Malzahar SILVER IV
P4 blue BOTTOM Caitlyn SILVER IV
P5 blue UTILITY Leona BRONZE II
P6 red TOP Nasus BRONZE II
P7 red JUNGLE Kayn BRONZE IV
P8 red MIDDLE Yone SILVER IV
P9 red BOTTOM Miss Fortune SILVER III
P10 red UTILITY Aurora BRONZE II

Events:
00:31 ping P2 (team): is on the way
02:21 kill P9 killed P5 (assist P10; first blood)
02:30 ping P6 (team): is asking for assistance
02:32 ping P6 (team): has targeted P1 - (K'Sante)
02:44 ping P9 (team): is on the way
02:49 ping P10 (team): is on the way
03:15 ping P3 (team): signals that enemies are missing
03:19 ping P6 (team): is asking for assistance
03:20 ping P2 (team): signals to retreat
03:22 ping P3 (team): signals that enemies are missing
03:30 ping P2 (team): signals to retreat
03:44 share P2 (team): Yone used Ignite
04:12 ping P9 (team): signals enemy has vision here
04:20 ping P10 (team): signals to all in
04:32 kill P9 killed P5 (assist P10)
04:37 kill P2 killed P10 (assist P4)
04:40 kill P9 killed P4 (assist P10; double kill)
04:43 ping P7 (team): signals to retreat
04:45 kill P2 killed P9 (assist P4; double kill; shutdown of 3-kill streak)
04:49 ping P7 (team): is on the way
04:50 ping P7 (team): is on the way
04:51 ping P7 (team): is on the way
04:52 ping P7 (team): signals to retreat
05:25 ping P7 (team): is asking for vision
05:52 ping P5 (team): signals enemy has vision here
05:57 ping P2 (team): is asking for vision
06:06 ping P7 (team): is on the way
06:15 ping P6 (team): has targeted P1 - (K'Sante)
06:18 ping P3 (team): signals that enemies are missing
06:38 ping P8 (team): signals to all in
06:41 ping P3 (team): signals to be cautious
06:43 ping P3 (team): signals to be cautious
06:43 ping P1 (team): is asking for assistance
06:43 ping P2 (team): is asking for assistance
06:53 ping P7 (team): is on the way
06:55 kill P5 killed P9 (assist P4)
06:56 kill P5 killed P10 (assist P4; double kill)
07:01 kill P3 killed P8 (assist P2)
07:01 kill P8 killed P2
07:14 ping P2 (team): signals to all in
07:18 kill P3 killed P7
07:22 ping P2 (team): is on the way
07:27 ping P9 (team): signals enemy has vision here
07:51 kill P6 killed P1
08:02 kill P5 killed P9 (assist P4)
08:06 kill P4 killed P10 (assist P5)
08:08 share P9 (team): Leona used Flash
08:10 ping P2 (team): is on the way
08:10 share P9 (team): Leona used R - Solar Flare
08:16 ping P3 (team): signals that enemies are missing
08:18 ping P5 (team): is on the way
08:28 ping P9 (team): is on the way
08:31 objective blue P2 took Ocean dragon (assist P4)
08:39 ping P2 (team): is on the way
08:40 share P5 (team): Kayn used Flash
08:48 ping P2 (team): is on the way
08:51 share P2 (team): Voidgrubs - Alive
08:55 ping P9 (team): signals that enemies are missing
08:56 ping P8 (team): signals that enemies are missing
08:57 ping P8 (team): signals that enemies are missing
08:59 ping P3 (team): is on the way
09:00 ping P8 (team): signals to be cautious
09:06 objective blue P2 took Voidgrubs (assist P3)
09:14 objective blue P2 took Voidgrubs (assist P3)
09:17 objective blue P2 took Voidgrubs (assist P3)
09:24 ping P3 (team): signals that enemies are missing
09:25 ping P1 (team): is on the way
09:31 ping P6 (team): signals that enemies are missing
09:33 ping P6 (team): signals that enemies are missing
09:42 kill P4 killed P9
09:43 kill P5 killed P10 (assist P4)
09:44 ping P3 (team): signals to be cautious
09:44 ping P2 (team): signals to retreat
09:44 ping P3 (team): signals to be cautious
09:44 ping P2 (team): signals to retreat
09:46 ping P2 (team): signals to retreat
09:46 ping P3 (team): signals to be cautious
09:47 ping P2 (team): signals to all in
09:47 ping P8 (team): is on the way
09:49 share P3 (team): R - Ready
09:53 ping P3 (team): signals to be cautious
09:54 ping P3 (team): signals to be cautious
10:05 kill P1 killed P6 (assist P3)
10:09 ping P5 (team): signals enemy has vision here
10:12 ping P5 (team): signals enemy has vision here
10:13 kill P2 killed P7 (assist P1,P3)
10:26 kill P3 killed P8 (assist P1,P2)
10:28 share P10 (team): R - Ready
10:32 share P10 (team): Wait For W - 6s
11:02 kill P9 killed P4 (assist P10)
11:13 ping P2 (team): is asking for assistance
11:13 ping P6 (team): signals that enemies are missing
11:14 share P2 (team): Wait For Malzahar Unleashed Teleport - 226s
11:15 kill P5 killed P10
11:18 ping P2 (team): signals to all in
11:19 kill P5 killed P9 (double kill)
11:46 ping P7 (team): is on the way
11:48 share P6 (team): R - Ready
11:57 kill P7 killed P1 (assist P6)
11:59 chat P1 [All] #99: tent
12:05 ping P3 (team): signals to be cautious
12:14 ping P2 (team): signals enemy has vision here
12:33 kill P2 killed P10 (assist P4)
12:35 ping P10 (team): has targeted P2 - (Evelynn)
12:35 kill P4 killed P9 (assist P2,P5)
12:36 ping P3 (team): signals to be cautious
12:36 ping P10 (team): has targeted P5 - (Leona)
12:36 ping P3 (team): signals to be cautious
12:37 ping P2 (team): has targeted the Outer Turret (Plating 1/5)
12:43 building blue P4 destroyed red bot outer tower
12:45 ping P5 (team): signals enemy has vision here
12:54 ping P2 (team): signals to all in
12:54 kill P3 killed P7
12:57 ping P2 (team): is on the way
12:57 kill P3 killed P8 (double kill)
12:58 kill P8 killed P3 (shutdown of 5-kill streak)
12:59 ping P5 (team): has targeted the Inner Turret (Plating 5/5)
13:10 ping P2 (team): has targeted the Gromp (100%)
13:15 ping P5 (team): has targeted the Gromp (100%)
13:21 share P2 (team): Mountain Drake - Spawning in 0:11
13:34 ping P2 (team): signals enemy has vision here
13:35 share P3 (team): Wait For Malzahar Unleashed Teleport - 85s
13:37 share P9 (team): Evelynn - Alive
13:43 kill P9 killed P4 (assist P10)
13:48 ping P2 (team): is on the way
13:49 ping P7 (team): is on the way
13:53 share P9 (team): Evelynn - Alive
13:55 ping P9 (team): is on the way
14:02 kill P9 killed P2 (assist P7)
14:07 kill P5 killed P7 (assist P2)
14:10 ping P9 (team): has targeted P3 - (Malzahar)
14:10 ping P8 (team): signals to be cautious
14:10 ping P7 (team): has targeted P5 - (Leona)
14:20 kill P3 killed P9
14:23 ping P2 (team): is asking for assistance
14:23 ping P6 (team): signals that enemies are missing
14:23 kill P3 killed P10 (double kill)
14:25 ping P6 (team): signals that enemies are missing
14:26 ping P2 (team): signals to retreat
14:27 ping P4 (team): signals to be cautious
14:29 ping P5 (team): signals to all in
14:36 kill P3 killed P8 (assist P4,P5)
14:38 ping P2 (team): is on the way
14:45 ping P5 (team): is on the way
14:52 ping P2 (team): signals to all in
15:02 ping P7 (team): is on the way
15:09 ping P3 (team): signals to be cautious
15:09 objective blue P4 took Mountain dragon (assist P2,P5)
15:12 ping P2 (team): is on the way
15:17 ping P1 (team): signals to retreat
15:21 ping P2 (team): is asking for assistance
15:30 ping P2 (team): is asking for assistance
15:40 announcement: Objective Bounties are available soon
15:45 kill P4 killed P10
15:48 kill P4 killed P7 (assist P5; double kill)
15:49 ping P7 (team): signals that enemies are missing
15:50 ping P7 (team): signals that enemies are missing
15:58 ping P1 (team): is on the way
16:06 ping P2 (team): signals to all in
16:17 ping P7 (team): is on the way
16:21 ping P6 (team): signals that enemies are missing
16:22 ping P6 (team): signals that enemies are missing
16:23 building blue P5 destroyed red bot inner tower
16:24 objective blue P2 took Herald (assist P1)
16:25 ping P7 (team): is on the way
16:26 ping P7 (team): is asking for assistance
16:28 ping P7 (team): is asking for assistance
16:29 ping P7 (team): is asking for assistance
16:29 kill P3 killed P8
16:31 chat P3 [All] #169: ?
16:32 kill P9 killed P5 (assist P10; shutdown of 7-kill streak)
16:38 kill P7 killed P4 (assist P9,P10)
16:43 kill P1 killed P6 (assist P2)
16:49 ping P2 (team): is asking for assistance
17:03 building blue P1 destroyed red top outer tower
17:08 ping P2 (team): is asking for assistance
17:13 ping P6 (team): is asking for assistance
17:16 ping P7 (team): is on the way
17:18 ping P3 (team): is on the way
17:21 ping P3 (team): is asking for assistance
17:27 ping P10 (team): signals to retreat
17:32 ping P6 (team): signals to retreat
17:32 kill P3 killed P10
17:38 kill P5 killed P9 (assist P3,P4)
17:38 kill P7 killed P1 (assist P8)
17:43 ping P5 (team): wants to push forward
17:45 ping P3 (team): is on the way
17:45 ping P2 (team): is asking for assistance
17:49 kill P2 killed P7
17:54 ping P2 (team): is on the way
18:06 kill P8 killed P2 (assist P6)
18:11 system: [Party] P7 (Kayn): Aurora - Alive
18:12 system: [Party] P7 (Kayn): Aurora - Alive
18:15 ping P5 (team): is on the way
18:15 building blue P3 destroyed red mid outer tower
18:20 ping P5 (team): is asking for assistance
18:21 ping P5 (team): is on the way
18:21 ping P2 (team): is asking for assistance
18:24 share P2 (team): Chemtech Drake - Spawning in 1:46
18:26 ping P8 (team): signals to be cautious
18:28 ping P8 (team): signals to be cautious
18:28 building red P6 destroyed blue top outer tower
18:31 ping P2 (team): is asking for assistance
18:41 kill P4 killed P6 (assist P1,P5)
18:42 ping P3 (team): is on the way
18:53 ping P2 (team): is on the way
19:03 kill P1 killed P8 (assist P4,P5)
19:06 ping P8 (team): signals to all in
19:07 ping P8 (team): signals to all in
19:10 ping P8 (team): signals to all in
19:12 kill P2 killed P9
19:14 ping P3 (team): is on the way
19:18 share P2 (team): Chemtech Drake - Spawning in 0:52
19:26 building blue P1 destroyed red top inner tower
19:33 ping P2 (team): is asking for assistance
19:42 share P2 (team): Chemtech Drake - Spawning in 0:28
19:45 kill P5 killed P6 (assist P1,P4)
19:46 share P9 (team): Leona used R - Solar Flare
19:47 share P9 (team): Caitlyn used R - Ace in the Hole
19:48 kill P8 killed P5 (assist P6)
19:50 ping P5 (team): has targeted P8 - (Yone)
19:51 ping P7 (team): signals that enemies are missing
19:53 ping P7 (team): signals that enemies are missing
19:56 ping P1 (team): is on the way
19:59 kill P4 killed P9
20:04 share P3 (team): Aurora used Flash
20:04 ping P2 (team): signals to all in
20:04 ping P2 (team): is asking for assistance
20:06 share P2 (team): Chemtech Drake - Spawning in 0:03
20:09 kill P4 killed P8 (assist P1)
20:12 kill P7 killed P4 (assist P8,P9; shutdown of 3-kill streak)
20:20 kill P1 killed P7 (assist P4)
20:23 objective blue P2 took Chemtech dragon (assist P3)
20:26 ping P3 (team): is on the way
20:29 ping P2 (team): is on the way
20:30 ping P7 (team): signals to retreat
20:32 ping P7 (team): signals to retreat
20:33 ping P7 (team): signals to retreat
20:50 ping P2 (team): is on the way
21:04 share P1 (team): Aurora - Alive
21:06 share P9 (team): Evelynn used R - Last Caress
21:13 ping P2 (team): is asking for vision
21:14 ping P2 (team): is asking for assistance
21:20 ping P3 (team): signals to be cautious
21:21 ping P3 (team): signals to be cautious
21:24 ping P3 (team): signals to be cautious
21:30 ping P3 (team): is on the way
21:33 ping P2 (team): signals to all in
21:37 building blue P4 destroyed red mid inner tower
21:47 kill P3 killed P10 (assist P1,P4,P5)
21:50 kill P4 killed P7 (assist P2,P3,P5)
21:52 ping P2 (team): has targeted the Inhibitor Turret (Plating 5/5)
21:54 kill P4 killed P8 (assist P1,P3,P5; double kill)
22:07 building blue P1 destroyed red mid base tower
22:09 ping P1 (team): is asking for vision
22:12 share P7 (team): K'Sante used Flash
22:12 building blue P2 destroyed red mid inhibitor
22:14 share P7 (team): K'Sante used Flash
22:30 kill P4 killed P6 (assist P2,P3,P5)
22:32 kill P4 killed P9 (assist P3,P5; double kill)
22:34 system: [Party] P8 (Yone): Nasus - Respawning in 41s
22:34 kill P3 killed P10 (assist P4,P5)
22:40 kill P7 killed P4 (assist P6; shutdown of 4-kill streak)
22:46 ping P2 (team): signals to retreat
22:46 kill P8 killed P3 (assist P9; shutdown of 7-kill streak)
23:02 kill P1 killed P7 (assist P2,P5)
23:05 kill P8 killed P2 (assist P7)
23:10 ping P2 (team): signals to retreat
23:13 kill P1 killed P8 (assist P5)
23:23 system: [Party] P7 (Kayn): Aurora - Alive
23:23 ping P2 (team): signals to retreat
23:25 system: [Party] P7 (Kayn): Aurora - Alive
23:28 kill P9 killed P5 (assist P6,P10)
23:30 ping P3 (team): signals to be cautious
23:44 ping P2 (team): signals to all in
23:59 ping P3 (team): signals P4 - (Caitlyn) to fall back
24:00 ping P2 (team): is on the way
24:10 ping P7 (team): signals to retreat
24:17 objective blue P2 took Baron (assist P1,P3,P4)
24:18 P2 has hit a new milestone on Epic Monsters Killed: 2,220!
24:20 ping P2 (team): is asking for assistance
24:21 ping P9 (team): is on the way
24:30 share P3 (team): R - Ready
24:43 ping P7 (team): signals to retreat
24:45 ping P7 (team): signals to retreat
24:46 ping P7 (team): signals to retreat
24:52 share P2 (team): Aurora Flash
24:52 kill P3 killed P10 (assist P4)
25:02 ping P2 (team): has targeted the Nexus Turret (40%)
25:05 building blue P1 destroyed red mid nexus tower
25:11 kill P4 killed P7 (assist P2,P3,P5)
25:15 building blue P3 destroyed red mid nexus tower
25:15 kill P5 killed P9 (assist P2,P4)
25:15 kill P6 killed P5 (assist P7,P9)
25:18 ping P5 (team): has targeted the Nexus (72%)
25:20 chat P3 [All] #295: mid canyon
25:22 kill P3 killed P6 (assist P1,P4,P5)
25:24 kill P8 killed P2 (assist P9)
25:25 ping P5 (team): has targeted the Nexus (40%)
25:26 ping P2 (team): has targeted the Nexus (29%)
25:28 ping P2 (team): has targeted the Nexus (10%)
25:29 kill P4 killed P8 (assist P1,P2,P3)
25:31 chat P5 [All] #302: ggs guys

Task for game 5660408841: judge each of its 4 chat lines (#99, #169, #295, #302). Output one JSON line per chat line, with "game": 5660408841.


### Game 5660170828

Game: queue Solo. Roster:
P1 blue TOP K'Sante BRONZE IV
P2 blue JUNGLE Viego BRONZE III
P3 blue MIDDLE Riven IRON IV
P4 blue BOTTOM Jinx BRONZE III
P5 blue UTILITY Pantheon BRONZE III
P6 red TOP Dr. Mundo unranked
P7 red JUNGLE Amumu IRON II
P8 red MIDDLE Sion BRONZE III
P9 red BOTTOM Lucian BRONZE III
P10 red UTILITY Blitzcrank IRON IV

Events:
00:13 P5 purchased Oracle Lens
01:46 ping P5 (team): signals enemy has vision here
01:54 share P1 (team): Dr. Mundo used Flash
02:33 ping P8 (team): is asking for assistance
02:38 kill P3 killed P8 (assist P2; first blood)
02:44 share P5 (team): Blitzcrank used Flash
03:35 share P1 (team): Amumu - Alive
03:51 share P1 (team): Dr. Mundo Flash
04:05 ping P2 (team): is on the way
04:07 ping P2 (team): is on the way
04:07 kill P9 killed P5 (assist P10)
04:08 ping P2 (team): is on the way
04:18 kill P3 killed P8 (assist P2)
04:25 share P5 (team): Lucian Barrier
04:26 ping P5 (team): signals to be cautious
04:27 share P5 (team): Lucian used Flash
04:28 kill P4 killed P9
04:30 ping P9 (team): signals that enemies are missing
04:35 ping P1 (team): signals that enemies are missing
04:40 share P1 (team): Dr. Mundo Teleport
04:41 share P1 (team): Dr. Mundo Teleport
04:45 share P1 (team): Dr. Mundo Teleport
05:37 ping P1 (team): signals enemy has vision here
05:58 ping P1 (team): is on the way
06:05 ping P2 (team): is on the way
06:06 ping P2 (team): is on the way
06:21 share P1 (team): Dr. Mundo - Alive
06:21 share P1 (team): Dr. Mundo used R - Maximum Dosage
06:22 share P1 (team): Dr. Mundo used R - Maximum Dosage
06:45 ping P1 (team): signals enemy has vision here
07:09 ping P2 (team): signals that enemies are missing
07:59 ping P6 (team): is on the way
07:59 kill P5 killed P9 (assist P4)
08:11 ping P2 (team): is on the way
08:14 ping P1 (team): signals enemy has vision here
08:14 ping P2 (team): signals to all in
08:15 ping P2 (team): signals to all in
08:16 ping P2 (team): signals to all in
08:17 ping P3 (team): is on the way
08:19 share P5 (team): R - Ready (In range: Blitzcrank)
08:21 share P5 (team): R - Ready (In range: Blitzcrank)
08:21 ping P1 (team): signals enemy has vision here
08:21 share P5 (team): R - Ready (In range: Blitzcrank)
08:21 ping P6 (team): is asking for assistance
08:22 ping P6 (team): is asking for assistance
08:23 ping P6 (team): is asking for assistance
08:24 ping P6 (team): is asking for assistance
08:28 kill P4 killed P10
08:30 objective red P7 took Voidgrubs (assist P6)
08:33 share P5 (team): R - Ready (In range: No Targets)
08:35 objective blue P2 took Cloud dragon (assist P3)
08:36 ping P6 (team): is asking for assistance
08:38 share P5 (team): R - Ready (In range: No Targets)
08:39 share P5 (team): R - Ready (In range: No Targets)
08:39 objective red P7 took Voidgrubs (assist P6)
08:40 share P5 (team): R - Ready (In range: No Targets)
08:43 objective red P7 took Voidgrubs (assist P6)
08:49 ping P6 (team): signals to retreat
08:51 ping P3 (team): is on the way
08:53 kill P1 killed P7 (assist P5)
08:54 kill P6 killed P1 (assist P7)
08:57 share P1 (team): Dr. Mundo used Flash
08:58 share P1 (team): Amumu used R - Curse of the Sad Mummy
08:58 share P1 (team): Dr. Mundo R
09:03 kill P5 killed P6 (assist P1)
09:20 ping P5 (team): is on the way
09:33 ping P5 (team): signals that enemies are missing
09:35 ping P5 (team): signals that enemies are missing
09:47 kill P5 killed P10 (assist P2,P4)
10:06 kill P8 killed P3
10:12 chat P3 [All] #70: wp
10:23 ping P1 (team): signals that enemies are missing
10:31 share P1 (team): Amumu - Alive
10:41 ping P5 (team): signals P4 - (Jinx) to fall back
10:52 kill P2 killed P8
10:55 share P1 (team): Amumu - Alive
11:07 share P5 (team): R - 37s
11:13 ping P1 (team): signals to retreat
11:27 ping P2 (team): is on the way
11:28 ping P1 (team): is on the way
11:28 ping P2 (team): is on the way
11:29 kill P9 killed P4 (assist P10)
11:51 share P1 (team): Dr. Mundo used R - Maximum Dosage
11:51 share P2 (team): Dr. Mundo used R - Maximum Dosage
12:00 ping P1 (team): signals enemy has vision here
12:34 ping P2 (team): is asking for assistance
12:35 ping P5 (team): is on the way
12:35 ping P9 (team): has targeted P5 - (Pantheon)
12:37 ping P5 (team): is on the way
12:53 kill P9 killed P5 (assist P7,P10; shutdown of 3-kill streak)
13:09 share P9 (team): Wait For R - 5s
13:18 kill P9 killed P4 (assist P10)
13:21 share P5 (team): Jinx - Respawning in 26s
13:22 share P5 (team): Jinx - Respawning in 25s
13:45 ping P1 (team): signals to retreat
13:51 ping P6 (team): signals that enemies are missing
13:53 ping P9 (team): is on the way
14:07 objective red P7 took Chemtech dragon (assist P9,P10)
14:28 share P1 (team): Dr. Mundo used R - Maximum Dosage
14:55 ping P5 (team): signals that enemies are missing
15:00 kill P1 killed P7
15:01 ping P6 (team): signals to retreat
15:05 ping P2 (team): is on the way
15:20 ping P2 (team): is on the way
15:22 ping P2 (team): is on the way
15:32 kill P3 killed P8 (assist P2)
15:36 kill P1 killed P6
15:45 ping P2 (team): is on the way
15:49 share P1 (team): Unleashed Teleport - Ready
16:05 ping P2 (team): is asking for assistance
16:07 ping P2 (team): is asking for assistance
16:08 ping P5 (team): is on the way
16:09 ping P3 (team): is on the way
16:09 ping P5 (team): is on the way
16:11 ping P1 (team): is on the way
16:18 ping P6 (team): signals to retreat
16:18 kill P2 killed P7 (assist P1,P3)
16:23 objective blue P2 took Herald (assist P1,P3,P7)
17:00 kill P2 killed P9 (assist P4,P5; shutdown of 3-kill streak)
17:06 kill P2 killed P10 (assist P4,P5; double kill)
17:12 building red P8 destroyed blue mid outer tower
17:14 kill P8 killed P3
17:36 building blue P4 destroyed red bot outer tower
17:38 share P1 (team): Sion R
17:41 ping P8 (team): is asking for assistance
17:49 kill P5 killed P8 (assist P2)
17:57 ping P3 (team): is on the way
18:07 kill P5 killed P7 (assist P2)
18:19 ping P3 (team): signals to be cautious
18:22 building blue P3 destroyed red mid outer tower
18:25 ping P3 (team): is on the way
18:38 ping P1 (team): is on the way
18:52 share P2 (team): Dr. Mundo - Alive
18:52 share P2 (team): Dr. Mundo R
18:54 kill P9 killed P3 (assist P10)
18:55 kill P9 killed P5 (assist P10; double kill)
18:58 ping P2 (team): is on the way
18:58 ping P1 (team): is defending the Outer Turret (Plating 3/5)
19:07 kill P4 killed P10 (assist P3,P5)
19:20 ping P7 (team): has targeted the Mountain Drake (87%)
19:23 ping P7 (team): has targeted the Mountain Drake (84%)
19:29 share P5 (team): Wait For R - 10s
19:29 share P5 (team): R - 9s
19:33 ping P5 (team): is on the way
19:35 ping P5 (team): is on the way
19:37 ping P3 (team): is on the way
19:38 objective red P7 took Mountain dragon (assist P9)
19:48 ping P6 (team): signals that enemies are missing
19:51 ping P6 (team): signals that enemies are missing
20:09 ping P3 (team): wants to push forward
20:12 kill P5 killed P7 (assist P1,P2,P3)
20:23 ping P1 (team): has targeted P9 - (Lucian)
20:25 building red P6 destroyed blue top outer tower
20:26 kill P2 killed P10 (assist P3)
20:26 kill P9 killed P1 (assist P8)
20:28 ping P1 (team): has targeted P9 - (Lucian)
20:30 kill P2 killed P9 (assist P1,P3,P5; double kill; shutdown of 3-kill streak)
20:30 kill P8 killed P5
20:51 kill P2 killed P8 (assist P3)
20:54 kill P8 killed P3
21:02 ping P5 (team): is on the way
21:09 ping P5 (team): is on the way
21:17 ping P1 (team): signals enemy has vision here
21:23 share P5 (team): Dr. Mundo used Flash
21:31 ping P1 (team): signals enemy has vision here
21:50 ping P8 (team): is on the way
21:51 share P1 (team): Blitzcrank - Alive
21:53 ping P8 (team): wants to push forward
22:02 ping P10 (team): signals to be cautious
22:06 building blue P1 destroyed red top outer tower
22:11 ping P1 (team): signals to retreat
22:12 ping P10 (team): is asking for assistance
22:20 kill P2 killed P8 (assist P3)
22:21 ping P6 (team): is on the way
22:22 share P1 (team): Dr. Mundo Unleashed Teleport
22:23 share P5 (team): R - Ready (In range: No Targets)
22:25 share P5 (team): R - Ready (In range: No Targets)
22:26 share P5 (team): R - Ready (In range: No Targets)
22:29 ping P5 (team): is on the way
22:30 ping P5 (team): is on the way
22:30 ping P1 (team): signals enemy has vision here
22:32 ping P3 (team): is on the way
22:35 ping P9 (team): is defending the Inner Turret (Plating 1/5)
22:44 building blue P4 destroyed red bot inner tower
22:45 kill P7 killed P3 (assist P6)
22:49 kill P2 killed P10 (assist P1,P5)
22:56 kill P1 killed P7 (assist P2,P3,P5)
23:01 kill P2 killed P6 (assist P1,P5)
23:03 ping P2 (team): is on the way
23:03 share P1 (team): Lucian - Alive
23:03 ping P2 (team): is on the way
23:06 ping P5 (team): signals P2 - (Dr. Mundo) to fall back
23:07 ping P5 (team): signals P2 - (Dr. Mundo) to fall back
23:07 ping P1 (team): is on the way
23:07 ping P5 (team): signals P2 - (Dr. Mundo) to fall back
23:08 ping P1 (team): signals to retreat
23:13 ping P6 (team): signals that enemies are missing
23:19 share P1 (team): Sion - Alive
23:19 share P1 (team): Lucian - Alive
23:58 ping P6 (team): signals enemy has vision here
23:58 ping P8 (team): is asking for assistance
24:00 kill P3 killed P8 (assist P5)
24:18 ping P6 (team): is on the way
24:23 kill P2 killed P7
24:33 kill P2 killed P10 (assist P3,P5; double kill)
24:34 ping P6 (team): is asking for assistance
24:40 kill P5 killed P6 (assist P2,P3)
24:41 ping P6 (team): wants to push forward
24:57 objective blue P5 took Mountain dragon (assist P2,P3)
25:06 share P1 (team): Lucian - Alive
25:09 building blue P4 destroyed red mid inner tower
25:12 ping P5 (team): is on the way
25:13 ping P5 (team): is on the way
25:16 ping P1 (team): wants to push forward
25:24 ping P3 (team): is asking for vision
25:26 kill P2 killed P8 (assist P1)
25:42 ping P2 (team): is on the way
25:45 ping P1 (team): is on the way
25:48 ping P1 (team): signals enemy has vision here
25:57 ping P1 (team): is on the way
26:04 share P1 (team): Jinx - Alive
26:06 share P1 (team): Jinx - Alive
26:11 objective blue P3 took Baron (assist P1,P2)
26:19 ping P9 (team): is defending the Inhibitor Turret (Plating 5/5)
26:50 ping P3 (team): signals to be cautious
26:51 ping P3 (team): signals to be cautious
26:54 ping P9 (team): is on the way
26:55 ping P9 (team): is on the way
26:57 kill P10 killed P5 (assist P6,P7)
27:08 kill P2 killed P10 (assist P1,P4)
27:11 kill P2 killed P7 (assist P1,P4,P5; double kill)
27:12 kill P1 killed P6 (assist P2,P4)
27:17 ping P1 (team): is on the way
27:18 ping P1 (team): has targeted the Inhibitor Turret (Plating 5/5)
27:20 ping P9 (team): signals to retreat
27:23 ping P9 (team): signals to retreat
27:27 share P5 (team): R - Ready
27:28 share P5 (team): R - Ready
27:34 kill P2 killed P8 (assist P3)
27:44 chat P1 [All] #239: ff
27:46 chat P1 [All] #240: ?
27:51 share P5 (team): R - Ready (In range: No Targets)
27:55 building blue P4 destroyed red bot base tower
28:00 ping P5 (team): is on the way
28:01 ping P5 (team): is on the way
28:11 ping P5 (team): signals to be cautious
28:21 ping P6 (team): signals to all in
28:26 building blue P2 destroyed red top inner tower
28:34 ping P1 (team): signals to retreat
28:37 kill P9 killed P5 (assist P6,P8,P10)
28:41 share P4 (team): Pantheon - Respawning in 42s
28:52 kill P1 killed P10 (assist P2)
28:59 kill P9 killed P1 (assist P6,P10; shutdown of 3-kill streak)
29:01 share P1 (team): Lucian used Barrier
29:01 share P1 (team): Lucian used Flash
29:02 share P1 (team): Lucian R
29:03 announcement: Objective Bounties are available soon
29:10 kill P2 killed P7 (assist P3)
29:12 kill P9 killed P3 (assist P6,P7)
29:16 kill P2 killed P9 (double kill; shutdown of 3-kill streak)
29:24 share P5 (team): Jinx - Alive
29:25 share P5 (team): Jinx - Alive
29:26 share P5 (team): Jinx - Alive
29:29 ping P1 (team): signals that enemies are missing
29:30 ping P1 (team): signals that enemies are missing
29:32 ping P1 (team): signals that enemies are missing
29:32 ping P6 (team): is on the way
29:33 share P4 (team): Pantheon - Alive
29:34 share P1 (team): Jinx R - Ready
29:35 share P1 (team): Jinx - Alive
30:02 building red P8 destroyed blue mid inner tower
30:05 kill P2 killed P6
30:08 ping P9 (team): signals that enemies are missing
30:08 ping P3 (team): is on the way
30:23 kill P5 killed P8 (assist P1,P2,P3)
30:39 ping P10 (team): signals to be cautious
30:51 objective blue P2 took Mountain dragon
30:55 kill P1 killed P10
30:58 share P5 (team): R - Ready (In range: No Targets)
31:00 share P5 (team): R - Ready (In range: No Targets)
31:00 share P1 (team): Blitzcrank used R - Static Field
31:00 share P5 (team): R - Ready (In range: No Targets)
31:01 share P1 (team): Lucian R
31:18 kill P9 killed P5 (assist P6,P7)
31:22 share P4 (team): Pantheon - Respawning in 44s
31:49 ping P10 (team): is asking for assistance
32:08 kill P2 killed P8
32:21 share P9 (team): Wait For R - 6s
32:35 ping P1 (team): signals enemy has vision here
32:45 ping P1 (team): signals enemy has vision here
32:47 ping P9 (team): is on the way
32:51 ping P9 (team): is on the way
32:52 ping P9 (team): is on the way
32:58 ping P1 (team): signals that enemies are missing
32:59 share P1 (team): Mountain Drake - Spawning in 2:53
32:59 share P1 (team): Baron Nashor - Alive
32:59 kill P6 killed P4 (assist P9)
33:01 share P1 (team): Baron Nashor - Alive
33:17 ping P1 (team): signals to retreat
33:21 ping P1 (team): is on the way
33:23 share P5 (team): R - Ready (In range: No Targets)
33:24 share P5 (team): R - Ready (In range: No Targets)
33:32 ping P9 (team): is on the way
33:42 kill P2 killed P10 (assist P1)
33:42 kill P9 killed P1 (assist P7,P8,P10)
33:44 kill P3 killed P9 (assist P1)
33:49 kill P3 killed P7 (assist P5; double kill)
33:52 building blue minions destroyed red mid base tower
33:53 kill P2 killed P8 (assist P5)
33:56 ping P9 (team): signals that enemies are missing
34:04 ping P3 (team): is on the way
34:12 ping P5 (team): is on the way
34:12 share P1 (team): Lucian Barrier
34:12 ping P5 (team): is on the way
34:12 building blue P2 destroyed red bot inhibitor
34:13 ping P1 (team): has targeted the Nexus Turret (100%)
34:15 chat P1 [All] #316: gg
34:16 chat P1 [All] #317: wp
34:16 chat P9 [All] #318: gg
34:18 building red P6 destroyed blue top inner tower
34:20 building blue P3 destroyed red mid inhibitor
34:25 ping P8 (team): is on the way
34:25 building blue P2 destroyed red mid nexus tower
34:26 ping P8 (team): is on the way
34:28 ping P8 (team): is on the way
34:30 P3 has hit a new milestone on Structures Destroyed: 670!
34:30 building blue P3 destroyed red mid nexus tower
34:33 ping P3 (team): has targeted the Nexus (74%)
34:39 chat P9 [All] #328: reportable imo
34:44 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.

Task for game 5660170828: judge each of its 7 chat lines (#70, #239, #240, #316, #317, #318, #328). Output one JSON line per chat line, with "game": 5660170828.


Now output the JSON Lines for all 69 chat lines above, game by game, and nothing else.
