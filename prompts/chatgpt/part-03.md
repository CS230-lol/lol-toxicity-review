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

## Games in this message (6 games, 151 chat lines)

### Game 5660146997

Game: queue Solo. Roster:
P1 blue TOP Illaoi SILVER IV
P2 blue JUNGLE Rengar SILVER IV
P3 blue MIDDLE Lux BRONZE II
P4 blue BOTTOM Xayah SILVER III
P5 blue UTILITY Camille unranked
P6 red TOP Darius SILVER IV
P7 red JUNGLE Kha'Zix BRONZE I
P8 red MIDDLE Yone BRONZE III
P9 red BOTTOM Miss Fortune SILVER II
P10 red UTILITY Rell BRONZE II

Events:
00:06 P5 purchased Oracle Lens
00:15 ping P2 (team): is on the way
00:20 ping P2 (team): is asking for vision
00:28 ping P2 (team): is on the way
00:47 ping P1 (team): signals to all in
00:50 ping P2 (team): signals to retreat
01:05 ping P2 (team): signals to retreat
01:07 ping P1 (team): is asking for assistance
01:55 ping P8 (team): has targeted P3 - (Lux)
02:18 share P4 (team): Rell used Ignite
02:26 kill P3 killed P8 (first blood)
02:40 kill P7 killed P4
02:45 ping P1 (team): is asking for assistance
02:55 ping P8 (team): is asking for assistance
03:00 ping P1 (team): signals that enemies are missing
03:40 kill P1 killed P6
03:44 kill P6 killed P1
04:03 ping P4 (team): signals enemy has vision here
04:29 ping P7 (team): signals that enemies are missing
04:47 ping P7 (team): is on the way
04:49 ping P3 (team): signals to be cautious
04:49 ping P7 (team): is on the way
04:51 ping P3 (team): signals to be cautious
04:56 kill P7 killed P1 (assist P6)
04:56 kill P9 killed P5 (assist P10)
04:59 kill P4 killed P9 (assist P5)
05:02 ping P2 (team): is on the way
05:04 ping P1 (team): signals to all in
05:05 ping P1 (team): signals to all in
05:06 ping P1 (team): signals to all in
05:07 share P1 (team): Dragon - Alive
05:12 ping P2 (team): is on the way
05:18 kill P3 killed P8
05:25 ping P1 (team): signals that enemies are missing
05:31 ping P8 (team): is asking for assistance
05:41 ping P7 (team): signals that enemies are missing
05:42 ping P7 (team): signals that enemies are missing
05:43 objective blue P2 took Hextech dragon (assist P4)
06:34 ping P8 (team): is asking for assistance
06:37 ping P8 (team): is asking for assistance
06:38 ping P8 (team): is asking for assistance
06:40 ping P8 (team): is asking for assistance
06:41 ping P8 (team): is asking for assistance
06:42 ping P8 (team): is asking for assistance
06:43 ping P8 (team): is asking for assistance
06:52 ping P6 (team): is asking for assistance
07:01 kill P7 killed P3
07:04 kill P1 killed P6
07:05 ping P3 (team): signals that enemies are missing
07:28 kill P10 killed P5 (assist P9)
07:33 kill P10 killed P4 (assist P9; double kill)
07:42 share P4 (team): Miss Fortune R
07:43 share P4 (team): Rell used R - Magnet Storm
07:58 ping P4 (team): is on the way
07:59 ping P5 (team): is on the way
07:59 ping P1 (team): is asking for assistance
08:00 ping P5 (team): is on the way
08:02 ping P4 (team): signals to all in
08:04 kill P7 killed P2
08:14 ping P2 (team): signals that enemies are missing
08:15 ping P2 (team): signals that enemies are missing
08:17 ping P2 (team): signals that enemies are missing
08:19 ping P10 (team): signals enemy has vision here
08:50 ping P4 (team): signals that enemies are missing
08:51 ping P4 (team): signals that enemies are missing
09:04 share P8 (team): R - Ready
09:07 ping P8 (team): is asking for assistance
09:07 ping P7 (team): is on the way
09:11 kill P8 killed P3 (assist P7)
09:28 objective blue P2 took Voidgrubs
09:30 ping P1 (team): is on the way
09:50 ping P3 (team): signals to all in
09:50 ping P7 (team): signals that enemies are missing
09:50 objective blue P2 took Voidgrubs
09:51 ping P7 (team): signals that enemies are missing
09:58 ping P3 (team): signals that enemies are missing
10:00 ping P3 (team): signals that enemies are missing
10:01 kill P9 killed P5
10:04 kill P6 killed P2
10:05 kill P9 killed P4 (assist P10; double kill)
10:13 objective blue P1 took Voidgrubs (assist P2,P8)
10:17 ping P3 (team): signals to all in
10:18 ping P3 (team): signals to all in
10:24 ping P1 (team): signals to retreat
10:26 ping P3 (team): signals that enemies are missing
10:49 ping P10 (team): signals enemy has vision here
11:09 ping P4 (team): signals enemy has vision here
11:10 ping P2 (team): is on the way
11:15 kill P3 killed P8 (assist P2)
11:20 share P2 (team): Infernal Drake - Alive
11:21 ping P8 (team): wants to push forward
11:21 ping P8 (team): signals to retreat
11:25 ping P2 (team): is asking for assistance
11:26 ping P2 (team): is asking for assistance
11:30 P1 has hit a new milestone on Truth Revealed: 624,020!
11:36 kill P1 killed P6
11:39 ping P4 (team): signals enemy has vision here
11:41 ping P4 (team): signals enemy has vision here
11:45 ping P10 (team): signals to retreat
11:46 ping P3 (team): signals that enemies are missing
11:48 ping P3 (team): signals that enemies are missing
11:54 ping P2 (team): is asking for assistance
11:57 ping P4 (team): signals to retreat
12:03 ping P2 (team): is on the way
12:04 ping P2 (team): has targeted P9 - (Miss Fortune)
12:09 kill P9 killed P5 (assist P10)
12:11 building blue P1 destroyed red top outer tower
12:11 kill P2 killed P9 (assist P4,P5; shutdown of 3-kill streak)
12:14 kill P8 killed P3
12:24 kill P2 killed P10 (assist P4)
12:25 chat P3 [All] #110: this dudes procrastinating getting a dragon
12:25 share P9 (team): Xayah used Barrier
12:25 ping P8 (team): signals to all in
12:29 ping P6 (team): signals to all in
12:29 ping P10 (team): signals to retreat
12:29 chat P3 [All] #115: what an embarssment
12:30 ping P6 (team): is asking for assistance
12:31 ping P6 (team): is asking for assistance
12:35 ping P6 (team): is asking for assistance
12:36 kill P7 killed P2 (assist P10)
12:38 ping P10 (team): has targeted P4 - (Xayah)
12:44 share P2 (team): Infernal Drake - Alive
12:54 objective red P7 took Infernal dragon (assist P8)
13:21 ping P3 (team): signals enemy has vision here
13:26 ping P10 (team): is on the way
13:30 kill P6 killed P1 (assist P8)
13:34 ping P1 (team): signals that enemies are missing
13:43 ping P8 (team): is defending the Outer Turret (Plating 1/5)
13:47 building blue P3 destroyed red mid outer tower
13:58 kill P9 killed P5 (assist P10)
14:21 kill P2 killed P9 (assist P4)
14:33 kill P2 killed P10 (assist P4)
14:38 ping P6 (team): signals that enemies are missing
14:44 ping P2 (team): is asking for assistance
14:45 ping P2 (team): is asking for assistance
14:45 ping P1 (team): is asking for assistance
14:50 ping P2 (team): is asking for assistance
14:51 ping P2 (team): is asking for assistance
14:53 ping P2 (team): is asking for assistance
15:07 ping P2 (team): is asking for assistance
15:07 ping P8 (team): is asking for assistance
15:08 ping P8 (team): is on the way
15:08 ping P4 (team): signals to retreat
15:10 ping P1 (team): is on the way
15:14 ping P2 (team): is asking for assistance
15:15 ping P8 (team): signals that enemies are missing
15:20 chat P2 [All] #146: uiur trolling
15:20 kill P1 killed P7 (assist P2; shutdown of 5-kill streak)
15:57 ping P8 (team): signals that enemies are missing
15:57 ping P10 (team): signals that enemies are missing
15:58 ping P10 (team): signals that enemies are missing
16:03 ping P3 (team): signals that enemies are missing
16:08 share P4 (team): Wait For R - 3s
16:09 kill P3 killed P9 (assist P1)
16:14 kill P3 killed P10 (assist P1; double kill)
16:17 ping P3 (team): is asking for vision
16:17 ping P3 (team): signals to be cautious
16:20 kill P6 killed P5 (assist P8)
16:20 kill P2 killed P6 (assist P5)
16:20 building blue P1 destroyed red bot outer tower
16:40 kill P7 killed P2 (shutdown of 3-kill streak)
16:42 ping P6 (team): is on the way
16:44 ping P2 (team): is asking for assistance
16:45 ping P6 (team): is defending the Inner Turret (Plating 4/5)
16:46 ping P6 (team): is defending the Inner Turret (Plating 4/5)
16:56 ping P10 (team): is on the way
17:00 ping P10 (team): is on the way
17:02 ping P2 (team): signals to retreat
17:19 ping P7 (team): is on the way
17:25 share P4 (team): Yone used Flash
17:27 share P4 (team): Yone used Flash
17:29 kill P9 killed P5
17:31 kill P5 killed P9
17:35 kill P3 killed P8 (assist P1,P4)
17:39 kill P4 killed P10 (assist P1,P2,P3)
17:41 kill P2 killed P7 (assist P4)
17:43 share P3 (team): Mountain Drake - Spawning in 0:12
17:44 share P3 (team): Mountain Drake - Spawning in 0:10
17:44 ping P1 (team): is asking for assistance
17:44 share P3 (team): Mountain Drake - Spawning in 0:10
17:46 ping P2 (team): is on the way
17:47 share P7 (team): Yone - Respawning in 24s
17:48 share P7 (team): Yone - Respawning in 23s
17:48 ping P2 (team): is on the way
17:48 share P7 (team): Yone - Respawning in 23s
17:56 building red P6 destroyed blue top outer tower
18:03 share P2 (team): Darius used Flash
18:03 share P2 (team): Darius Ghost
18:04 ping P3 (team): signals that enemies are missing
18:05 ping P2 (team): is on the way
18:05 share P3 (team): Rengar - Alive
18:07 share P3 (team): Rengar - Alive
18:23 kill P3 killed P9
18:26 ping P8 (team): signals that enemies are missing
18:31 objective blue P2 took Herald
18:35 ping P7 (team): is on the way
18:45 ping P2 (team): is on the way
18:48 kill P7 killed P3 (assist P8,P10; shutdown of 4-kill streak)
18:51 kill P7 killed P1 (assist P6,P8,P10; double kill)
18:55 ping P10 (team): is on the way
18:55 ping P1 (team): signals to retreat
18:56 ping P1 (team): signals to retreat
18:56 ping P10 (team): is on the way
18:56 ping P1 (team): signals to retreat
18:58 chat P3 [All] #204: Whats up with illaoi and just walking by and never attacking
19:01 chat P3 [All] #205: is she ai
19:05 kill P6 killed P5 (assist P8)
19:10 kill P6 killed P4 (double kill)
19:11 kill P4 killed P6 (assist P5)
19:14 ping P7 (team): has targeted the Mountain Drake (70%)
19:16 ping P7 (team): is asking for assistance
19:16 building red P8 destroyed blue mid outer tower
19:20 ping P6 (team): has targeted the Inner Turret (Plating 5/5)
19:21 ping P6 (team): has targeted the Inner Turret (Plating 5/5)
19:21 share P4 (team): Darius used Ghost
19:21 kill P8 killed P2 (assist P10)
19:25 ping P10 (team): is on the way
19:28 objective red P7 took Mountain dragon
19:39 kill P3 killed P8
19:43 ping P7 (team): signals that enemies are missing
19:43 ping P10 (team): signals that enemies are missing
19:45 chat P2 [All] #221: ya just report lux
19:48 building red P9 destroyed blue bot outer tower
19:53 chat P3 [All] #223: im sure bro
19:58 ping P2 (team): is on the way
20:03 chat P8 [All] #225: lux ur best player
20:03 ping P10 (team): signals to retreat
20:05 ping P10 (team): signals to retreat
20:12 chat P8 [All] #228: shes cooking me
20:26 ping P9 (team): is on the way
20:30 chat P8 [All] #230: im yone i should have advantage but shes cooking
20:37 ping P4 (team): signals to retreat
20:56 ping P7 (team): is on the way
21:01 P1 has hit a new milestone on Kindness Of The Bearded Lady: 516,541!
21:02 kill P9 killed P1 (assist P8,P10)
21:09 kill P6 killed P4
21:14 ping P1 (team): signals to retreat
21:19 kill P7 killed P2
21:22 kill minions/turret killed P7
21:23 ping P1 (team): is asking for assistance
21:29 ping P4 (team): is defending the Inner Turret (Plating 3/5)
21:30 ping P1 (team): signals that enemies are missing
21:32 ping P1 (team): signals that enemies are missing
21:44 building red P10 destroyed blue mid inner tower
21:50 ping P7 (team): is asking for assistance
21:55 ping P4 (team): has targeted the Inner Turret (Plating 1/5)
22:02 ping P10 (team): signals to retreat
22:04 P4 has hit a new milestone on Spatial Awareness: 3,545!
22:15 kill P2 killed P8 (assist P1,P4)
22:23 ping P7 (team): is asking for assistance
22:32 kill P1 killed P6 (assist P3)
22:42 ping P7 (team): signals that enemies are missing
22:46 ping P2 (team): is asking for assistance
22:59 ping P6 (team): is defending the Inner Turret (Plating 5/5)
23:01 share P1 (team): Mountain Drake - Spawning in 1:28
23:06 ping P6 (team): is defending the Inner Turret (Plating 5/5)
23:06 ping P10 (team): is on the way
23:06 ping P6 (team): is defending the Inner Turret (Plating 5/5)
23:08 ping P10 (team): is on the way
23:16 building blue minions destroyed red mid inner tower
23:19 kill P4 killed P8 (assist P2,P5)
23:22 ping P6 (team): is on the way
23:23 ping P7 (team): signals that enemies are missing
23:25 ping P7 (team): signals that enemies are missing
23:28 ping P9 (team): is on the way
23:28 ping P8 (team): signals that enemies are missing
23:30 ping P8 (team): signals that enemies are missing
23:48 ping P10 (team): wants to push forward
23:49 ping P6 (team): is on the way
23:49 ping P10 (team): signals to retreat
23:51 ping P2 (team): is on the way
23:55 kill P3 killed P7 (assist P2,P5)
24:02 ping P8 (team): is asking for assistance
24:02 kill P6 killed P1 (assist P10)
24:06 ping P7 (team): signals that enemies are missing
24:06 ping P1 (team): signals to retreat
24:08 ping P1 (team): signals to retreat
24:09 kill P9 killed P5
24:10 share P2 (team): Mountain Drake - Spawning in 0:19
24:10 ping P1 (team): is asking for assistance
24:10 building blue P4 destroyed red mid base tower
24:11 ping P1 (team): signals that enemies are missing
24:11 kill P4 killed P6 (assist P1,P3)
24:18 ping P2 (team): is asking for assistance
24:24 share P1 (team): Illaoi - Respawning in 24s
24:34 ping P2 (team): is asking for assistance
24:41 ping P7 (team): signals that enemies are missing
24:47 ping P4 (team): is on the way
24:48 ping P3 (team): signals to all in
24:55 ping P1 (team): signals to all in
24:57 ping P9 (team): is on the way
25:02 kill P7 killed P3
25:07 objective blue P2 took Mountain dragon (stolen) (assist P3,P7,P8,P10)
25:07 ping P4 (team): has targeted P8 - (Yone)
25:09 kill P7 killed P2 (assist P8,P10; double kill)
25:11 kill P1 killed P8 (assist P2,P3)
25:13 ping P6 (team): is on the way
25:15 kill P9 killed P4 (assist P7,P10)
25:16 ping P3 (team): has targeted P9 - (Miss Fortune)
25:18 kill P5 killed P9 (assist P1,P4; shutdown of 3-kill streak)
25:21 ping P3 (team): has targeted P7 - (Kha'Zix)
25:22 kill P10 killed P5 (assist P7,P9)
25:25 P1 has hit a new milestone on Come On And Slam: 3,585!
25:27 kill P7 killed P1 (assist P6,P9,P10)
25:46 chat P3 [All] #304: rengar runs at the site of an enemy
25:55 chat P3 [All] #305: dude shat himself when he saw ur damn support
26:01 chat P8 [All] #306: FR LOL
26:12 ping P7 (team): signals that enemies are missing
26:13 ping P7 (team): signals that enemies are missing
26:17 chat P8 [All] #309: if wasnt for lux yall woulda been cooked
26:25 ping P10 (team): has targeted the Rift Scuttler (100%)
26:35 chat P2 [All] #311: lmao what a cuck
26:36 ping P8 (team): has targeted the Rift Scuttler (100%)
26:48 kill P2 killed P8 (assist P3,P4,P5)
26:50 ping P7 (team): signals that enemies are missing
26:51 ping P7 (team): signals that enemies are missing
27:04 ping P6 (team): signals to retreat
27:06 ping P6 (team): has targeted the Inner Turret (Plating 2/5)
27:15 ping P1 (team): is on the way
27:15 ping P6 (team): is on the way
27:16 building red P9 destroyed blue bot inner tower
27:18 ping P2 (team): is asking for assistance
27:20 ping P3 (team): signals that enemies are missing
27:31 kill P7 killed P5 (assist P6,P10)
27:41 kill P7 killed P3 (assist P10; double kill)
27:42 kill P1 killed P9 (assist P2)
27:54 chat P3 [All] #326: 3 ppl
27:55 ping P7 (team): signals that enemies are missing
27:56 chat P3 [All] #328: 3 ppl left
27:59 ping P10 (team): signals that enemies are missing
28:00 chat P3 [All] #330: to fight a miss fortune
28:01 chat P3 [All] #331: 3
28:05 chat P3 [All] #332: thats so crazy to me
28:09 ping P1 (team): is asking for assistance
28:11 ping P8 (team): is on the way
28:11 kill P7 killed P2
28:15 ping P8 (team): signals to retreat
28:15 chat P3 [All] #337: actual bronze lobotmy server
28:16 ping P8 (team): signals to all in
28:29 kill P4 killed P8 (assist P1,P5)
28:33 building red P6 destroyed blue top inner tower
28:36 kill P7 killed P5 (assist P8,P10)
28:37 kill P5 killed P7 (assist P4; shutdown of 7-kill streak)
28:49 share P4 (team): Wait For R - 30s
28:49 kill P3 killed P6
28:54 ping P3 (team): signals to all in
29:01 ping P2 (team): signals that enemies are missing
29:10 ping P8 (team): signals that enemies are missing
29:12 ping P8 (team): signals that enemies are missing
29:15 building blue P3 destroyed red mid inhibitor
29:18 ping P8 (team): signals that enemies are missing
29:18 kill P1 killed P9
29:20 ping P7 (team): signals that enemies are missing
29:22 ping P7 (team): signals that enemies are missing
29:23 ping P2 (team): is on the way
29:46 ping P3 (team): signals that enemies are missing
29:52 kill P2 killed P7
29:53 kill P3 killed P8 (assist P5)
29:59 building blue P2 destroyed red bot inner tower
30:00 ping P3 (team): signals that enemies are missing
30:02 ping P3 (team): signals that enemies are missing
30:02 ping P3 (team): is asking for vision
30:16 ping P8 (team): is asking for assistance
30:17 ping P8 (team): is asking for assistance
30:21 objective blue P2 took Mountain dragon (assist P4)
30:21 kill P1 killed P6
30:25 kill P9 killed P1 (assist P6,P10; shutdown of 3-kill streak)
30:30 ping P7 (team): is asking for assistance
30:30 ping P3 (team): signals to all in
30:31 ping P7 (team): is asking for assistance
30:31 ping P8 (team): is asking for assistance
30:33 kill P9 killed P2 (double kill)
30:35 kill P4 killed P9 (assist P1,P2)
30:36 ping P6 (team): is defending the Nexus Turret (100%)
30:38 ping P6 (team): is defending the Nexus Turret (100%)
30:43 kill P4 killed P10 (assist P2,P3; double kill)
30:50 kill P8 killed P5 (assist P7)
30:54 building blue P5 destroyed red mid nexus tower
30:55 ping P3 (team): signals everyone to back away from P7 - (Kha'Zix)
30:56 ping P6 (team): is defending the Inhibitor Turret (Plating 5/5)
31:01 ping P6 (team): is defending the Inhibitor Turret (Plating 5/5)
31:02 ping P7 (team): signals that enemies are missing
31:06 kill P3 killed P8 (assist P4)
31:14 building blue P4 destroyed red bot base tower
31:30 kill P7 killed P3 (assist P6; shutdown of 3-kill streak)
31:33 kill P7 killed P4 (double kill; shutdown of 3-kill streak)
31:48 ping P6 (team): is defending the Inner Turret (Plating 3/5)
31:50 ping P6 (team): is defending the Inner Turret (Plating 3/5)
32:15 kill P9 killed P5
32:22 ping P10 (team): signals to retreat
32:28 ping P3 (team): signals that enemies are missing
32:28 ping P10 (team): signals to retreat
32:29 ping P4 (team): signals enemy has vision here
32:30 ping P10 (team): signals to retreat
32:39 ping P3 (team): has targeted the Inner Turret (Plating 3/5)
32:46 share P8 (team): R - Ready
32:50 ping P3 (team): is on the way
32:56 ping P3 (team): signals to all in
32:56 kill P9 killed P2 (assist P8,P10)
32:59 kill P1 killed P8 (assist P2)
33:02 kill P7 killed P1 (assist P8,P9,P10)
33:07 share P7 (team): Mountain Drake - Spawning in 2:13
33:12 ping P3 (team): signals that enemies are missing
33:14 ping P3 (team): signals that enemies are missing
33:25 ping P1 (team): signals to retreat
33:35 ping P7 (team): is on the way
33:39 ping P4 (team): signals to retreat
33:41 ping P4 (team): signals to retreat
33:45 ping P7 (team): is asking for assistance
33:46 ping P3 (team): signals to be cautious
33:49 ping P7 (team): is asking for assistance
33:51 ping P3 (team): signals to be cautious
33:54 ping P6 (team): is on the way
33:57 kill P7 killed P5 (assist P9,P10)
34:02 ping P8 (team): is asking for assistance
34:09 ping P2 (team): is on the way
34:09 kill P10 killed P4 (assist P6,P9)
34:10 ping P1 (team): signals to retreat
34:12 ping P8 (team): signals to retreat
34:12 ping P1 (team): signals to retreat
34:15 kill P9 killed P2 (assist P6,P8,P10)
34:16 ping P1 (team): signals that enemies are missing
34:18 ping P7 (team): is on the way
34:20 ping P7 (team): is asking for assistance
34:20 ping P6 (team): is on the way
34:21 ping P6 (team): is on the way
34:26 ping P10 (team): is on the way
34:29 ping P10 (team): is on the way
34:40 ping P1 (team): is on the way
34:44 ping P7 (team): signals that enemies are missing
34:44 building red P8 destroyed blue mid base tower
34:45 ping P7 (team): signals that enemies are missing
34:49 kill P3 killed P6 (assist P1)
34:53 kill P8 killed P3
34:57 kill P1 killed P8 (assist P3,P5)
35:04 kill P7 killed P5 (assist P8)
35:20 ping P7 (team): is asking for assistance
35:22 ping P7 (team): is asking for assistance
35:27 ping P2 (team): is on the way
35:28 ping P1 (team): wants to push forward
35:28 ping P8 (team): is asking for assistance
35:30 ping P8 (team): is asking for assistance
35:34 objective red P7 took Mountain dragon (assist P9)
35:37 kill P9 killed P2 (assist P10)
35:41 chat P3 [All] #444: camile has 2 items
35:43 ping P6 (team): signals to retreat
35:46 chat P3 [All] #446: how is this real
35:47 kill P9 killed P1 (assist P7,P10)
35:50 ping P2 (team): signals that enemies are missing
35:52 ping P1 (team): signals to retreat
35:52 ping P6 (team): is on the way
35:58 ping P7 (team): signals that enemies are missing
36:00 ping P7 (team): signals that enemies are missing
36:03 ping P8 (team): signals that enemies are missing
36:04 ping P1 (team): signals to retreat
36:06 ping P1 (team): signals to retreat
36:06 kill P3 killed P7 (assist P4,P5; shutdown of 5-kill streak)
36:11 ping P6 (team): signals to retreat
36:15 ping P10 (team): signals to retreat
36:15 ping P8 (team): signals to retreat
36:18 kill P3 killed P9 (assist P5; shutdown of 5-kill streak)
36:33 ping P7 (team): has targeted P5 - (Camille)
36:35 kill P3 killed P10 (assist P4,P5)
36:36 kill P8 killed P5 (assist P10)
36:38 ping P10 (team): signals that enemies are missing
36:52 ping P4 (team): signals to retreat
36:52 kill P2 killed P8 (assist P3)
37:00 kill P6 killed P2
37:17 ping P3 (team): signals that enemies are missing
37:18 ping P3 (team): signals that enemies are missing
37:44 ping P3 (team): is on the way
37:44 ping P7 (team): is on the way
37:46 ping P3 (team): is asking for vision
37:47 ping P3 (team): is asking for vision
37:56 ping P6 (team): is on the way
37:59 kill P1 killed P9 (assist P3,P4)
38:06 ping P10 (team): signals to retreat
38:08 ping P10 (team): is on the way
38:09 kill P4 killed P6 (assist P1,P3,P5)
38:14 ping P6 (team): signals to retreat
38:15 kill P3 killed P8 (assist P1,P4,P5)
38:17 kill P10 killed P5 (assist P6,P7,P8)
38:20 kill P1 killed P10 (assist P3,P4,P5)
38:21 ping P6 (team): signals to retreat
38:23 ping P3 (team): signals to all in
38:26 kill P7 killed P4 (assist P8,P10)
38:34 share P4 (team): Kha'Zix used Flash
38:36 ping P3 (team): signals that enemies are missing
38:37 ping P3 (team): signals that enemies are missing
38:44 ping P2 (team): is on the way
38:44 ping P6 (team): is defending the Inhibitor (100%)
38:45 ping P2 (team): is on the way
38:47 system: [Party] P6 (Darius): Miss Fortune - Respawning in 15s
38:51 system: [Party] P6 (Darius): Miss Fortune - Respawning in 10s
39:01 building blue P3 destroyed red mid inhibitor
39:03 ping P4 (team): is defending the Inhibitor Turret (Plating 2/5)
39:05 ping P3 (team): signals to all in
39:08 kill P7 killed P3 (shutdown of 4-kill streak)
39:13 share P2 (team): Lux - Respawning in 58s
39:16 building red minions destroyed blue bot base tower
39:24 share P1 (team): Mountain Drake - Spawning in 1:10
39:26 share P1 (team): Mountain Drake - Spawning in 1:09
39:26 ping P7 (team): signals that enemies are missing
39:27 ping P7 (team): signals that enemies are missing
39:30 ping P8 (team): signals that enemies are missing
39:31 ping P8 (team): signals that enemies are missing
39:41 kill P9 killed P5 (assist P7)
39:50 ping P1 (team): signals enemy has vision here
39:50 ping P4 (team): signals enemy has vision here
39:57 ping P10 (team): signals to retreat
39:59 ping P10 (team): signals to retreat
40:00 kill P9 killed P2
40:09 kill P9 killed P4 (assist P6,P10; double kill)
40:11 kill P1 killed P8 (assist P2,P4)
40:12 kill P9 killed P1 (assist P6,P8,P10; triple kill; shutdown of 3-kill streak)
40:16 building red P6 destroyed blue mid inhibitor
40:24 kill P9 killed P3 (assist P6,P10)
40:29 building red P9 destroyed blue mid nexus tower
40:30 building red P9 destroyed blue mid nexus tower
40:31 chat P1 [All] #519: NO WAY
40:35 chat P3 [All] #520: hands down worse team ever
40:36 chat P8 [All] #521: GG EZ
40:37 P5 disconnected (at game end)

Task for game 5660146997: judge each of its 26 chat lines (#110, #115, #146, #204, #205, #221, #223, #225, #228, #230, #304, #305, #306, #309, #311, #326, #328, #330, #331, #332, #337, #444, #446, #519, #520, #521). Output one JSON line per chat line, with "game": 5660146997.


### Game 5658612493

Game: queue Solo. Roster:
P1 blue TOP Ashe SILVER III
P2 blue JUNGLE Olaf SILVER I
P3 blue MIDDLE Lux SILVER II
P4 blue BOTTOM Twitch SILVER II
P5 blue UTILITY Yuumi SILVER III
P6 red TOP Rumble GOLD III
P7 red JUNGLE Kayn SILVER II
P8 red MIDDLE LeBlanc SILVER II
P9 red BOTTOM Kai'Sa SILVER III
P10 red UTILITY Pantheon SILVER II

Events:
00:11 P3 purchased Dark Seal
00:34 share P5 (team): Ashe Heal - Ready
00:50 ping P7 (team): signals that enemies are missing
01:02 ping P7 (team): is on the way
01:46 ping P5 (team): is on the way
02:37 ping P2 (team): is on the way
02:38 ping P5 (team): signals enemy has vision here
02:40 ping P5 (team): signals enemy has vision here
02:41 ping P2 (team): is on the way
02:43 ping P7 (team): signals to be cautious
02:46 ping P8 (team): has targeted P3 - (Lux)
02:50 share P2 (team): Kai'Sa used Flash
02:51 share P2 (team): Pantheon used Flash
02:58 kill P9 killed P2 (assist P10; first blood)
03:04 kill P6 killed P1
03:07 ping P7 (team): is on the way
03:23 share P10 (team): Lux used Flash
03:28 kill P7 killed P3 (assist P8)
03:36 ping P7 (team): is asking for assistance
03:38 ping P7 (team): is asking for assistance
03:47 kill P2 killed P7
03:49 kill P8 killed P2 (assist P7)
03:53 ping P7 (team): signals to be cautious
03:54 ping P7 (team): signals to be cautious
04:20 ping P9 (team): signals that enemies are missing
04:22 ping P8 (team): has targeted P3 - (Lux)
04:24 ping P8 (team): has targeted P3 - (Lux)
04:25 ping P7 (team): is on the way
04:29 ping P3 (team): signals to be cautious
04:41 ping P3 (team): signals to be cautious
05:04 ping P4 (team): signals that enemies are missing
05:05 ping P7 (team): is on the way
05:06 ping P4 (team): signals that enemies are missing
05:08 ping P7 (team): signals that enemies are missing
05:08 share P9 (team): Twitch used Flash
05:08 ping P10 (team): is on the way
05:10 ping P10 (team): is on the way
05:12 ping P5 (team): is on the way
05:13 ping P5 (team): is on the way
05:19 ping P7 (team): signals that enemies are missing
05:23 ping P9 (team): signals that enemies are missing
05:32 ping P7 (team): signals to be cautious
05:33 ping P7 (team): is on the way
05:50 ping P5 (team): signals that enemies are missing
05:52 kill P6 killed P1
05:55 ping P9 (team): has targeted the Honeyfruit (100%)
06:00 ping P2 (team): is on the way
06:01 ping P2 (team): has targeted P10 - (Pantheon)
06:06 ping P7 (team): signals to be cautious
06:09 ping P5 (team): has targeted P10 - (Pantheon)
06:11 kill P3 killed P8
06:14 ping P5 (team): has targeted P10 - (Pantheon)
06:17 kill P2 killed P10 (assist P4,P5)
06:21 chat P3 [All] #53: ?
06:21 share P10 (team): Olaf - Alive
07:04 ping P2 (team): is on the way
07:05 ping P2 (team): is on the way
07:06 chat P6 [All] #57: sorry ashe that was pretty unlucky
07:09 ping P2 (team): is on the way
07:16 ping P5 (team): has targeted P9 - (Kai'Sa)
07:21 kill P4 killed P9 (assist P5)
07:23 kill P7 killed P1
07:25 kill P1 killed P7
07:26 ping P9 (team): signals that enemies are missing
07:44 ping P9 (team): is on the way
07:56 ping P9 (team): signals that enemies are missing
08:10 ping P7 (team): is on the way
08:12 ping P7 (team): is on the way
08:16 ping P7 (team): signals to be cautious
08:19 ping P2 (team): is asking for vision
08:20 ping P2 (team): is asking for vision
08:23 share P9 (team): Twitch Flash
08:35 ping P7 (team): signals that enemies are missing
08:37 ping P3 (team): signals that enemies are missing
08:38 ping P3 (team): signals that enemies are missing
08:38 ping P9 (team): is on the way
08:39 ping P10 (team): is on the way
08:40 ping P5 (team): signals that enemies are missing
08:42 ping P5 (team): signals enemy has vision here
08:45 ping P7 (team): signals enemy has vision here
08:52 objective red P7 took Infernal dragon (assist P9,P10)
08:56 ping P5 (team): is on the way
09:01 ping P7 (team): is on the way
09:21 ping P3 (team): signals enemy has vision here
09:21 ping P8 (team): is asking for assistance
09:29 ping P5 (team): signals that enemies are missing
09:36 ping P5 (team): signals that enemies are missing
09:37 ping P2 (team): is on the way
09:39 share P2 (team): LeBlanc Flash
09:39 share P2 (team): Kayn Flash
09:45 ping P7 (team): is on the way
09:50 kill P3 killed P6
09:53 objective red P7 took Voidgrubs (assist P1,P2)
09:57 kill P4 killed P10 (assist P5)
09:59 ping P5 (team): is on the way
10:00 kill P2 killed P7 (assist P1)
10:09 objective blue P2 took Voidgrubs (assist P1)
10:12 share P10 (team): Twitch used Flash
10:16 objective blue P2 took Voidgrubs (assist P1)
10:17 share P9 (team): Twitch used Flash
10:41 ping P9 (team): signals that enemies are missing
10:45 ping P10 (team): is on the way
10:48 ping P7 (team): is asking for assistance
10:49 ping P3 (team): signals that enemies are missing
10:51 ping P10 (team): is on the way
10:52 ping P10 (team): is on the way
10:58 kill P2 killed P7
11:01 kill P7 killed P2 (shutdown of 3-kill streak)
11:07 ping P9 (team): signals that enemies are missing
11:32 ping P4 (team): is on the way
11:34 ping P7 (team): is on the way
11:47 share P10 (team): Ashe used Flash
11:49 ping P5 (team): signals enemy has vision here
11:49 kill P6 killed P1
12:02 ping P10 (team): is on the way
12:03 ping P10 (team): is on the way
12:03 ping P5 (team): signals to retreat
12:04 share P5 (team): Pantheon - Alive
12:07 ping P9 (team): is on the way
12:09 ping P7 (team): signals P10 - (Pantheon) to fall back
12:11 ping P7 (team): is on the way
12:11 ping P5 (team): signals to retreat
12:14 ping P9 (team): is on the way
12:20 ping P6 (team): is on the way
12:20 ping P1 (team): signals to be cautious
12:21 ping P1 (team): signals to be cautious
12:21 kill P10 killed P2 (assist P7,P8,P9)
12:53 share P10 (team): Yuumi used Heal
12:55 ping P6 (team): signals to retreat
13:23 ping P7 (team): is on the way
13:25 ping P7 (team): is on the way
13:26 share P4 (team): Kai'Sa - Alive
13:27 ping P6 (team): is on the way
13:34 ping P2 (team): is on the way
13:35 kill P7 killed P1
13:37 ping P10 (team): signals to retreat
13:38 ping P10 (team): signals to retreat
13:40 ping P9 (team): is on the way
13:48 ping P9 (team): is on the way
13:51 share P9 (team): Pantheon R - Ready
13:52 ping P4 (team): signals that enemies are missing
13:52 ping P7 (team): signals to be cautious
13:53 ping P4 (team): signals that enemies are missing
13:54 ping P5 (team): signals that enemies are missing
13:55 ping P9 (team): is asking for assistance
13:55 ping P5 (team): signals enemy has vision here
13:55 ping P9 (team): is asking for assistance
13:56 share P4 (team): Cloud Drake - Alive
13:57 ping P6 (team): is on the way
13:59 share P7 (team): Shadow Assassin - ready to transform!
14:00 ping P9 (team): is asking for vision
14:00 share P7 (team): Shadow Assassin - ready to transform!
14:05 ping P10 (team): signals that enemies are missing
14:13 ping P6 (team): is on the way
14:25 ping P5 (team): signals enemy has vision here
14:27 share P5 (team): Pantheon R
14:28 share P5 (team): Pantheon used Ignite
14:28 ping P6 (team): is on the way
14:29 ping P6 (team): is asking for assistance
14:35 ping P2 (team): is asking for assistance
14:36 ping P2 (team): is asking for assistance
14:37 ping P2 (team): is asking for assistance
14:40 ping P2 (team): is asking for assistance
14:41 ping P2 (team): is asking for assistance
14:42 ping P2 (team): is asking for assistance
14:44 ping P1 (team): is on the way
14:45 ping P2 (team): is asking for assistance
14:46 share P9 (team): Twitch R
14:47 share P9 (team): Twitch R
14:50 objective red P7 took Cloud dragon (assist P1,P3,P6,P10)
14:50 ping P5 (team): has targeted the Cloud Drake (20%)
14:53 ping P9 (team): signals to all in
14:54 ping P9 (team): has targeted P4 - (Twitch)
14:54 ping P5 (team): is on the way
14:55 kill P2 killed P6 (assist P1,P3,P4,P5)
14:56 kill P7 killed P4 (assist P6,P8)
14:57 building blue P1 destroyed red top outer tower
14:57 kill P7 killed P5 (assist P6,P8; double kill)
14:59 kill P2 killed P10 (assist P1,P4; double kill)
15:00 kill P8 killed P2 (assist P6,P7,P10)
15:00 kill P7 killed P3 (assist P6,P8,P9; triple kill)
15:25 ping P10 (team): is on the way
15:33 ping P10 (team): is asking for assistance
15:44 chat P1 [All] #183: plz report olaf
15:51 chat P7 [All] #184: hes 6/5
15:55 ping P9 (team): is asking for assistance
15:57 ping P9 (team): is asking for assistance
16:00 ping P10 (team): is on the way
16:02 kill P10 killed P1 (assist P8)
16:04 kill P3 killed P8 (assist P1,P2)
16:12 kill P2 killed P10 (assist P1,P3)
16:16 kill P7 killed P3
16:18 ping P3 (team): signals that enemies are missing
16:23 P7 has hit a new milestone on Takedowns: 215!
16:23 kill P6 killed P2 (assist P7,P10)
16:45 share P10 (team): R - 5s
16:49 ping P7 (team): is on the way
16:52 objective red P7 took Herald (assist P6)
16:55 ping P6 (team): is asking for assistance
16:55 ping P9 (team): signals that enemies are missing
16:58 ping P7 (team): is on the way
17:01 kill P1 killed P6
17:02 ping P9 (team): is asking for assistance
17:08 kill P7 killed P1 (assist P6)
17:10 ping P9 (team): is on the way
17:12 ping P9 (team): is asking for assistance
17:16 ping P3 (team): signals that enemies are missing
17:17 ping P3 (team): signals to be cautious
17:17 ping P10 (team): is on the way
17:18 building red P7 destroyed blue top outer tower
17:22 chat P1 [All] #210: 0 gank hes crying
17:36 ping P10 (team): signals that enemies are missing
17:47 chat P1 [All] #212: report him because he is crying so much
17:51 ping P7 (team): is asking for assistance
18:00 kill P7 killed P2 (assist P8)
18:06 share P3 (team): Ashe R - Ready
18:07 share P3 (team): Ashe R - Ready
18:07 ping P5 (team): signals that enemies are missing
18:08 share P5 (team): Pantheon - Alive
18:09 ping P5 (team): signals to retreat
18:10 chat P6 [All] #220: i mean ashe top kinda troll
18:11 ping P4 (team): is on the way
18:13 ping P4 (team): is asking for vision
18:16 ping P5 (team): signals enemy has vision here
18:16 ping P4 (team): is asking for assistance
18:20 ping P5 (team): signals enemy has vision here
18:21 ping P5 (team): signals to retreat
18:24 ping P10 (team): is on the way
18:24 ping P8 (team): signals to be cautious
18:27 ping P9 (team): signals that enemies are missing
18:28 chat P3 [All] #230: very troll
18:38 kill P1 killed P10 (assist P4,P5)
18:39 kill P8 killed P4 (assist P9,P10)
18:44 ping P5 (team): has targeted P9 - (Kai'Sa)
18:44 kill P1 killed P8 (assist P5; double kill)
18:45 kill P9 killed P1 (assist P8,P10)
18:47 building blue P3 destroyed red mid outer tower
18:52 kill P9 killed P5 (assist P8; double kill)
19:01 building red P9 destroyed blue bot outer tower
19:12 kill P7 killed P3
19:22 kill P2 killed P6
19:26 ping P1 (team): is on the way
19:32 chat P3 [All] #242: she is just dying on repeat and never using ult
19:38 kill P7 killed P4
19:40 kill P7 killed P5 (double kill)
19:41 chat P3 [All] #245: well never using ult well
19:42 ping P9 (team): wants to push forward
19:43 ping P3 (team): signals that enemies are missing
19:44 ping P3 (team): signals that enemies are missing
19:51 chat P3 [All] #249: wtf w asthat
19:54 share P5 (team): Kayn has a 700G bounty
19:55 share P5 (team): Kayn has a 700G bounty
19:56 share P5 (team): Kayn has a 700G bounty
20:02 kill P8 killed P1 (assist P10)
20:06 kill P7 killed P2 (assist P8)
20:09 chat P6 [All] #255: I mean she trying to be fair. not her fault she against a really good rumble
20:20 building red P10 destroyed blue mid outer tower
20:23 share P10 (team): Ocean Drake - Alive
20:29 announcement: Objective Bounties are available soon
20:32 chat P4 [All] #259: no, the rumber is against a very bad ashe
20:34 kill P7 killed P3
20:36 ping P7 (team): is asking for assistance
20:37 kill P4 killed P7 (assist P5; shutdown of 13-kill streak)
20:42 ping P3 (team): signals that enemies are missing
20:43 kill P9 killed P4 (assist P8,P10)
20:56 chat P6 [All] #265: im 17 mil mastery
21:01 chat P6 [All] #266: 1.7 *
21:02 building red P10 destroyed blue mid inner tower
21:05 ping P9 (team): is on the way
21:19 objective red P6 took Ocean dragon (assist P9,P10)
21:45 ping P7 (team): is on the way
21:53 kill P7 killed P4
21:58 kill P7 killed P5 (double kill)
22:07 chat P1 [All] #273: i got ganked like 5 times im doing good cosidering it
22:11 chat P5 [All] #274: let me live bub
22:12 kill P6 killed P1 (assist P9,P10)
22:15 chat P5 [All] #276: im just a lil guy
22:18 building red P7 destroyed blue bot inner tower
22:23 chat P1 [All] #278: while 0 ganking
22:31 chat P6 [All] #279: fairs tbh
22:42 kill P10 killed P2 (assist P6,P9)
22:48 ping P7 (team): is asking for assistance
22:49 ping P7 (team): is on the way
22:50 ping P7 (team): is on the way
22:52 ping P7 (team): is on the way
22:54 P8 has hit a new milestone on Deadly Distortions: 985!
22:54 kill P8 killed P3
22:56 building red P10 destroyed blue top inner tower
22:59 kill P4 killed P8 (assist P5)
23:08 ping P5 (team): signals to retreat
23:17 chat P5 [All] #290: thanks
23:26 kill P7 killed P4
23:36 chat P5 [All] #292: i personally would K a cat
23:43 chat P5 [All] #293: wouldnt*** omg
23:49 ping P1 (team): is on the way
23:50 ping P1 (team): is on the way
23:53 ping P3 (team): signals that enemies are missing
23:54 ping P3 (team): signals that enemies are missing
23:58 ping P7 (team): is on the way
24:06 kill P6 killed P1 (assist P7)
24:07 kill P7 killed P3 (assist P6)
24:08 ping P4 (team): is on the way
24:10 kill P7 killed P5 (assist P6; double kill)
24:12 chat P5 [All] #303: darn
24:15 kill P7 killed P2 (assist P6,P10; triple kill)
24:18 kill P7 killed P4 (quadra kill)
24:20 kill P4 killed P7 (assist P5; shutdown of 7-kill streak)
24:29 chat P7 [All] #307: ff?
24:33 chat P4 [All] #308: no
24:33 building red P8 destroyed blue mid base tower
24:36 chat P2 [All] #310: no they waste time brotha
24:38 chat P4 [All] #311: they need to learn
24:38 chat P5 [All] #312: just let us win
24:41 building red P8 destroyed blue mid inhibitor
24:42 chat P5 [All] #314: twin
24:45 chat P7 [All] #315: ashe top
24:47 chat P7 [All] #316: lolol
24:51 chat P7 [All] #317: maybe play bruiser
24:51 building red P9 destroyed blue mid nexus tower
24:53 chat P5 [All] #319: open top let me push it
24:55 chat P7 [All] #320: so an assasin doesnt perma oneshot
24:55 ping P1 (team): is on the way
24:58 ping P9 (team): signals to be cautious
25:00 kill P8 killed P1 (assist P10)
25:01 ping P3 (team): signals that enemies are missing
25:02 ping P3 (team): signals that enemies are missing
25:03 ping P3 (team): signals that enemies are missing
25:05 building red P6 destroyed blue top base tower
25:13 ping P7 (team): is on the way
25:15 ping P7 (team): is on the way
25:15 ping P9 (team): has targeted the Rift Scuttler (100%)
25:30 chat P9 [All] #331: ash bro
25:35 ping P9 (team): signals to be cautious
25:41 kill P7 killed P3
25:51 kill P7 killed P2 (assist P8; double kill)
25:59 chat P3 [All] #335: jungle canyon gg
26:00 ping P6 (team): is on the way
26:15 chat P5 [All] #337: can u guys all agree to never kill yuumi and let the yuumi push top for the funny win?
26:16 share P8 (team): Ocean Drake - Spawning in 0:03
26:22 building red P7 destroyed blue top inhibitor
26:29 kill P7 killed P4 (assist P9)
26:30 kill P5 killed P9 (assist P1,P3,P4; shutdown of 3-kill streak)
26:36 building red P10 destroyed blue mid nexus tower
26:46 kill P10 killed P2 (assist P7)
26:47 building red P8 destroyed blue bot base tower
26:52 ping P9 (team): has targeted the Nexus (97%)
27:00 building red P6 destroyed blue bot inhibitor
27:02 kill P8 killed P1 (assist P10)

Task for game 5658612493: judge each of its 38 chat lines (#53, #57, #183, #184, #210, #212, #220, #230, #242, #245, #249, #255, #259, #265, #266, #273, #274, #276, #278, #279, #290, #292, #293, #303, #307, #308, #310, #311, #312, #314, #315, #316, #317, #319, #320, #331, #335, #337). Output one JSON line per chat line, with "game": 5658612493.


### Game 5660065789

Game: queue Solo. Roster:
P1 blue TOP Yone SILVER I
P2 blue JUNGLE Ekko SILVER IV
P3 blue MIDDLE Syndra SILVER I
P4 blue BOTTOM Veigar SILVER II
P5 blue UTILITY Thresh SILVER I
P6 red TOP Tryndamere GOLD IV
P7 red JUNGLE Talon SILVER III
P8 red MIDDLE Yasuo SILVER II
P9 red BOTTOM Ashe SILVER I
P10 red UTILITY Lux SILVER IV

Events:
00:22 share P6 (team): Yone Exhaust
01:02 ping P2 (team): is asking for assistance
01:07 ping P2 (team): is asking for assistance
01:23 kill P1 killed P6 (first blood)
01:23 kill P6 killed P1
01:27 ping P2 (team): is asking for assistance
01:27 share P6 (team): Yone used Exhaust
01:32 kill P2 killed P7
01:41 share P2 (team): Talon used Flash
02:15 kill P10 killed P5 (assist P9)
02:28 ping P7 (team): signals to be cautious
02:29 ping P7 (team): signals to be cautious
02:41 ping P2 (team): is on the way
03:00 kill P9 killed P2 (assist P10)
03:03 kill P4 killed P9 (assist P2)
03:11 share P2 (team): Lux Ignite
03:11 share P2 (team): Ashe Flash
03:11 kill P4 killed P10 (assist P5; double kill)
03:12 share P2 (team): Lux Flash
03:37 ping P3 (team): has targeted P7 - (Talon)
03:42 ping P4 (team): is on the way
03:46 ping P7 (team): is asking for assistance
03:46 ping P7 (team): is on the way
03:47 ping P7 (team): is on the way
03:50 ping P3 (team): has targeted P8 - (Yasuo)
03:52 ping P3 (team): has targeted P8 - (Yasuo)
03:52 ping P2 (team): signals enemy has vision here
03:58 ping P7 (team): signals to be cautious
04:07 kill P8 killed P3
04:10 ping P7 (team): signals to be cautious
04:10 ping P3 (team): is asking for assistance
04:10 ping P7 (team): signals to be cautious
04:10 ping P3 (team): is asking for assistance
04:10 ping P7 (team): signals to be cautious
04:11 ping P3 (team): is asking for assistance
04:15 share P3 (team): Yasuo used Exhaust
04:24 ping P2 (team): is on the way
04:57 ping P7 (team): signals to be cautious
04:58 ping P7 (team): signals to be cautious
05:07 ping P3 (team): signals to all in
05:09 ping P3 (team): wants to push forward
05:11 ping P3 (team): wants to push forward
05:14 ping P3 (team): wants to push forward
05:15 ping P3 (team): wants to push forward
05:18 kill P4 killed P10 (assist P5)
05:19 ping P8 (team): signals that enemies are missing
05:23 kill P3 killed P9 (assist P4,P5)
05:26 ping P2 (team): is on the way
05:29 share P1 (team): Tryndamere R
05:37 ping P2 (team): is on the way
05:44 ping P2 (team): signals to be cautious
06:12 kill P6 killed P1
06:16 share P2 (team): Tryndamere used Flash
06:19 ping P7 (team): signals to be cautious
06:20 ping P7 (team): signals to be cautious
06:26 ping P7 (team): is on the way
06:27 ping P7 (team): is asking for vision
06:29 ping P10 (team): is on the way
06:34 ping P7 (team): signals to be cautious
06:34 ping P2 (team): signals to be cautious
06:55 objective red P7 took Ocean dragon (assist P9,P10)
07:01 ping P7 (team): signals to be cautious
07:13 ping P7 (team): signals to be cautious
07:20 ping P9 (team): signals to retreat
07:32 ping P7 (team): is on the way
07:33 ping P8 (team): signals that enemies are missing
07:40 kill P4 killed P10 (assist P5)
07:45 share P2 (team): Talon used R - Shadow Assault
07:45 kill P7 killed P4 (assist P9; shutdown of 4-kill streak)
07:46 share P2 (team): Talon used Flash
07:51 ping P3 (team): is on the way
07:51 ping P3 (team): has targeted P8 - (Yasuo)
08:03 ping P10 (team): signals to be cautious
08:06 kill P2 killed P8 (assist P3)
08:09 share P2 (team): Yasuo used R - Last Breath
08:10 share P2 (team): Yasuo Flash
08:13 ping P3 (team): is on the way
08:15 ping P3 (team): is on the way
08:18 ping P1 (team): signals to retreat
08:20 ping P7 (team): is on the way
08:20 ping P3 (team): wants to push forward
08:21 ping P7 (team): is on the way
08:21 ping P3 (team): is asking for assistance
08:21 ping P6 (team): is asking for assistance
08:21 objective blue P2 took Voidgrubs (assist P3,P5)
08:31 share P5 (team): Wait For Q - 4s
08:34 ping P2 (team): is asking for assistance
08:36 ping P9 (team): is on the way
08:36 ping P3 (team): wants to push forward
08:37 ping P3 (team): wants to push forward
08:38 kill P6 killed P2 (assist P7)
08:42 kill P3 killed P7 (assist P2,P5)
08:43 kill P6 killed P3 (assist P7,P9; double kill)
08:46 ping P3 (team): has targeted P6 - (Tryndamere)
08:48 share P2 (team): Ashe R
08:49 share P2 (team): Tryndamere used R - Undying Rage
08:50 ping P2 (team): is on the way
08:53 ping P7 (team): wants to push forward
08:54 ping P7 (team): is asking for vision
08:56 ping P7 (team): signals that enemies are missing
08:56 ping P4 (team): is on the way
08:57 ping P4 (team): is on the way
08:57 kill P6 killed P1 (assist P9)
09:05 ping P2 (team): is on the way
09:06 ping P7 (team): is on the way
09:07 ping P7 (team): is asking for assistance
09:09 ping P7 (team): wants to push forward
09:18 ping P9 (team): is on the way
09:18 ping P7 (team): signals that enemies are missing
09:21 ping P6 (team): is on the way
09:24 ping P4 (team): is on the way
09:24 ping P10 (team): signals to be cautious
09:25 ping P3 (team): wants to push forward
09:25 ping P10 (team): signals that enemies are missing
09:28 ping P3 (team): has targeted P8 - (Yasuo)
09:28 objective blue P2 took Voidgrubs (assist P7)
09:32 P2 has hit a new milestone on Chronobroken: 805!
09:37 ping P10 (team): signals to be cautious
09:37 share P2 (team): Talon used R - Shadow Assault
09:37 objective red P7 took Voidgrubs (assist P2,P3)
09:39 ping P10 (team): signals that enemies are missing
09:39 share P6 (team): Wait For R - 50s
09:46 kill P3 killed P8 (assist P2,P4,P5)
09:48 ping P10 (team): signals to be cautious
09:55 ping P4 (team): is on the way
10:55 ping P4 (team): signals to be cautious
10:59 share P4 (team): Ashe used R - Enchanted Crystal Arrow
11:11 share P2 (team): Cloud Drake - Spawning in 0:45
11:11 share P2 (team): Smite - 15s - 1000 True Damage
11:14 kill P4 killed P9 (assist P5)
11:18 ping P8 (team): signals that enemies are missing
11:19 ping P8 (team): signals that enemies are missing
11:22 ping P2 (team): is on the way
11:23 ping P8 (team): signals that enemies are missing
11:23 ping P2 (team): is on the way
11:29 kill P4 killed P7 (assist P5)
11:36 ping P2 (team): is on the way
11:37 kill P8 killed P3
11:39 ping P3 (team): has targeted P8 - (Yasuo)
11:40 share P3 (team): Yasuo used Exhaust
11:42 share P3 (team): Yasuo used Exhaust
11:43 kill P6 killed P1
11:44 ping P3 (team): is asking for assistance
11:45 ping P3 (team): is asking for assistance
11:47 ping P7 (team): is on the way
11:56 ping P2 (team): signals to be cautious
11:57 ping P5 (team): is on the way
11:57 ping P2 (team): signals to be cautious
11:59 ping P4 (team): is on the way
12:02 chat P3 [All] #149: exhaust is such a lame cop out
12:03 ping P2 (team): is asking for assistance
12:10 ping P2 (team): is on the way
12:13 ping P7 (team): is asking for vision
12:13 ping P7 (team): signals that enemies are missing
12:14 ping P7 (team): is asking for assistance
12:15 ping P4 (team): is on the way
12:18 ping P3 (team): wants to push forward
12:23 ping P8 (team): signals to retreat
12:24 ping P3 (team): wants to push forward
12:27 ping P3 (team): wants to push forward
12:36 kill P3 killed P10 (assist P4,P5)
12:41 ping P3 (team): has targeted P7 - (Talon)
12:41 objective blue P2 took Cloud dragon (assist P4,P9)
12:42 kill P4 killed P7 (assist P3)
13:12 kill P1 killed P6 (shutdown of 6-kill streak)
13:15 kill P6 killed P1
13:19 ping P4 (team): is on the way
13:22 ping P4 (team): is on the way
13:27 ping P7 (team): signals to be cautious
13:29 ping P7 (team): signals to be cautious
13:29 building red P9 destroyed blue bot outer tower
13:33 kill P5 killed P9 (assist P4)
13:59 ping P3 (team): is asking for assistance
14:02 ping P8 (team): signals to all in
14:15 ping P7 (team): is on the way
14:21 ping P2 (team): is on the way
14:22 ping P7 (team): is asking for assistance
14:22 ping P3 (team): signals that enemies are missing
14:23 ping P3 (team): signals that enemies are missing
14:24 share P2 (team): Ashe used R - Enchanted Crystal Arrow
14:24 ping P3 (team): signals that enemies are missing
14:25 kill P7 killed P4 (assist P9,P10; shutdown of 3-kill streak)
14:29 ping P8 (team): signals enemy has vision here
14:29 ping P2 (team): is on the way
14:31 kill P10 killed P5 (assist P7,P9)
14:32 ping P8 (team): signals that enemies are missing
14:34 ping P7 (team): signals to be cautious
14:36 ping P8 (team): signals that enemies are missing
14:36 ping P7 (team): signals to be cautious
14:37 ping P7 (team): signals to be cautious
14:39 ping P8 (team): signals to retreat
14:39 share P4 (team): Talon - Alive
14:43 share P4 (team): Talon R
14:44 share P4 (team): Talon R
14:59 ping P4 (team): signals that enemies are missing
15:01 ping P7 (team): signals to be cautious
15:03 ping P7 (team): signals to be cautious
15:03 ping P2 (team): is on the way
15:05 ping P8 (team): signals that enemies are missing
15:06 kill P6 killed P1
15:19 share P2 (team): Rift Herald - Alive
15:19 ping P8 (team): signals that enemies are missing
15:31 building red P6 destroyed blue top outer tower
15:46 ping P1 (team): signals to retreat
15:56 ping P1 (team): signals to be cautious
16:04 ping P1 (team): signals everyone to back away from P6 - (Tryndamere)
16:04 ping P7 (team): is on the way
16:06 ping P10 (team): is on the way
16:12 kill P8 killed P4 (assist P10)
16:12 objective blue P2 took Herald (assist P7)
16:14 kill P5 killed P10 (assist P4)
16:15 ping P3 (team): signals to retreat
16:17 ping P3 (team): signals to retreat
16:18 building red P9 destroyed blue mid outer tower
16:18 kill P7 killed P1 (assist P6)
16:23 kill P8 killed P5 (assist P9)
16:23 building blue P3 destroyed red bot outer tower
16:34 share P4 (team): Lux - Respawning in 9s
16:38 ping P3 (team): is defending the Inner Turret (Plating 5/5)
16:40 ping P8 (team): is asking for assistance
16:41 ping P8 (team): is asking for assistance
16:55 share P7 (team): Mountain Drake - Spawning in 0:46
16:56 ping P7 (team): is on the way
17:06 ping P3 (team): wants to push forward
17:20 ping P2 (team): is on the way
17:23 kill P3 killed P6 (assist P1,P5)
17:23 share P2 (team): Tryndamere used R - Undying Rage
17:28 kill P4 killed P9 (assist P2)
17:29 ping P3 (team): signals to retreat
17:29 ping P1 (team): signals P3 - (Syndra) to fall back
17:32 ping P3 (team): is on the way
17:34 ping P9 (team): is asking for assistance
17:34 ping P3 (team): is asking for assistance
17:36 ping P9 (team): is asking for assistance
17:36 share P3 (team): Mountain Drake - Spawning in 0:05
17:37 share P3 (team): Mountain Drake - Spawning in 0:04
17:37 building blue P2 destroyed red mid outer tower
17:39 ping P9 (team): has targeted P2 - (Ekko)
17:54 ping P4 (team): is on the way
18:01 kill P4 killed P10 (assist P3)
18:03 ping P7 (team): signals to be cautious
18:11 objective blue P2 took Mountain dragon (assist P3,P4,P5)
18:15 ping P8 (team): is asking for assistance
18:16 ping P4 (team): is on the way
18:20 ping P5 (team): signals to retreat
18:20 ping P4 (team): signals to be cautious
18:22 ping P5 (team): signals to retreat
18:24 ping P3 (team): signals to retreat
18:28 ping P3 (team): is on the way
18:30 kill P8 killed P1 (assist P7,P9)
18:42 chat P2 [All] #250: give the yone a break man
18:42 ping P3 (team): signals to retreat
18:49 chat P2 [All] #252: cant you see hes already down
19:02 ping P3 (team): is defending the Inner Turret (Plating 1/5)
19:08 chat P8 [All] #254: ew
19:10 chat P2 [All] #255: ew
19:13 ping P3 (team): is on the way
19:13 ping P3 (team): is defending the Inner Turret (Plating 2/5)
19:14 ping P4 (team): is on the way
19:15 kill P6 killed P5 (assist P7,P9)
19:17 ping P3 (team): is asking for assistance
19:19 ping P4 (team): is on the way
19:28 ping P3 (team): is defending the Inner Turret (Plating 2/5)
19:30 ping P3 (team): is defending the Inner Turret (Plating 2/5)
19:36 building red P8 destroyed blue mid inner tower
19:46 building blue P3 destroyed red bot inner tower
19:47 ping P7 (team): is asking for assistance
19:59 ping P3 (team): is on the way
20:00 kill P7 killed P2
20:01 share P2 (team): Talon used R - Shadow Assault
20:03 share P2 (team): Talon used Flash
20:05 ping P6 (team): signals that enemies are missing
20:05 ping P10 (team): is on the way
20:07 kill P8 killed P1
20:11 ping P2 (team): signals that enemies are missing
20:12 ping P2 (team): signals that enemies are missing
20:17 ping P7 (team): is on the way
20:50 ping P3 (team): wants to push forward
20:51 ping P1 (team): is on the way
20:55 ping P3 (team): wants to push forward
21:00 ping P3 (team): wants to push forward
21:02 ping P3 (team): wants to push forward
21:04 ping P2 (team): is on the way
21:08 kill P1 killed P8 (assist P5; shutdown of 5-kill streak)
21:24 ping P7 (team): is on the way
21:26 ping P3 (team): signals enemy has vision here
21:30 chat P8 [All] #286: thresh is a full blown ped
21:34 ping P3 (team): signals enemy has vision here
21:35 chat P2 [All] #288: what now?
21:40 ping P4 (team): is on the way
21:43 ping P3 (team): is asking for assistance
21:43 share P2 (team): Mountain Drake - Spawning in 1:29
21:50 ping P3 (team): is asking for assistance
21:52 ping P3 (team): is asking for assistance
21:53 chat P8 [All] #294: look at ur champ lmao
21:56 chat P2 [All] #295: ?
22:02 chat P8 [All] #296: disgusting lmao
22:09 chat P2 [All] #297: what are you talking about you single P8
22:10 building blue P1 destroyed red top outer tower
22:15 ping P3 (team): signals to retreat
22:16 ping P3 (team): signals to retreat
22:16 ping P4 (team): is on the way
22:19 ping P3 (team): signals to retreat
22:25 kill P2 killed P9
22:29 ping P3 (team): wants to push forward
22:30 ping P3 (team): wants to push forward
22:32 ping P3 (team): wants to push forward
22:36 share P2 (team): Ashe used Ghost
22:37 share P2 (team): Ashe used R - Enchanted Crystal Arrow
22:39 ping P4 (team): is on the way
22:39 kill P8 killed P1
22:42 kill P3 killed P8 (assist P1)
22:45 ping P7 (team): is asking for vision
22:50 kill P2 killed P7 (shutdown of 3-kill streak)
22:51 chat P8 [All] #314: tf that even mean
22:53 kill P4 killed P6 (assist P5)
22:54 chat P8 [All] #316: ?
22:54 ping P7 (team): signals to be cautious
23:00 ping P2 (team): signals enemy has vision here
23:03 chat P3 [All] #319: that you're bad
23:08 chat P3 [All] #320: go get kills off everyone else
23:16 ping P4 (team): is on the way
23:17 chat P2 [All] #322: read a book yas
23:20 ping P7 (team): is on the way
23:21 ping P7 (team): is on the way
23:26 kill P10 killed P5 (assist P9)
23:29 P5 has hit a new milestone on Epic Monsters Killed: 3!
23:29 objective blue P2 took Mountain dragon (assist P4,P5,P9,P10)
23:31 ping P7 (team): signals to be cautious
23:49 ping P3 (team): is on the way
23:53 ping P10 (team): signals to be cautious
23:54 ping P6 (team): signals to retreat
23:55 ping P6 (team): signals to retreat
24:00 chat P8 [All] #333: yall god awful
24:02 ping P9 (team): has targeted the Blue Sentinel (37%)
24:07 kill P7 killed P1 (assist P8,P9)
24:09 kill P2 killed P8 (assist P1,P3,P4)
24:13 ping P1 (team): signals to be cautious
24:15 ping P1 (team): signals to be cautious
24:15 ping P6 (team): is on the way
24:16 ping P3 (team): is asking for assistance
24:16 chat P2 [All] #341: youre dead again
24:19 kill P2 killed P9 (assist P3,P4; double kill)
24:21 kill P4 killed P7 (assist P1,P3)
24:23 ping P7 (team): signals that enemies are missing
24:24 ping P3 (team): is asking for assistance
24:26 ping P9 (team): has targeted P3 - (Syndra)
24:26 kill P6 killed P3 (assist P7,P10; shutdown of 3-kill streak)
24:27 ping P3 (team): is asking for assistance
24:27 ping P9 (team): has targeted P4 - (Veigar)
24:28 kill P6 killed P4 (assist P7,P9,P10; double kill; shutdown of 4-kill streak)
24:31 kill P5 killed P10 (assist P2)
24:32 chat P8 [All] #352: look at ur champion ur chronically online
24:32 ping P9 (team): is asking for assistance
24:38 chat P2 [All] #354: ???????????
24:40 chat P8 [All] #355: i bet over lvl 150
24:42 chat P2 [All] #356: what does that even mean you sped kid
24:46 ping P3 (team): signals enemy has vision here
24:51 ping P7 (team): is on the way
24:55 chat P8 [All] #359: if i was you bro
25:01 chat P8 [All] #360: id buyb a rope
25:02 chat P6 [All] #361: ur just extra thresh
25:02 ping P7 (team): is on the way
25:07 ping P1 (team): signals that enemies are missing
25:13 chat P3 [All] #364: our thresh literally gaps you all
25:16 chat P2 [All] #365: youre projecting yas
25:20 ping P3 (team): wants to push forward
25:23 ping P3 (team): wants to push forward
25:24 ping P1 (team): is on the way
25:24 ping P3 (team): is asking for assistance
25:25 ping P4 (team): is on the way
25:25 ping P3 (team): is asking for assistance
25:25 ping P5 (team): is on the way
25:29 ping P4 (team): is on the way
25:29 kill P7 killed P2 (assist P6; shutdown of 4-kill streak)
25:32 ping P7 (team): is asking for assistance
25:34 share P2 (team): Talon used R - Shadow Assault
25:35 chat P8 [All] #377: ur so  bunz ahha
25:37 kill P6 killed P3
25:39 ping P3 (team): has targeted P6 - (Tryndamere)
25:40 kill P4 killed P6 (assist P1,P2,P3,P5; shutdown of 3-kill streak)
25:42 ping P3 (team): has targeted P7 - (Talon)
25:43 kill P1 killed P7 (assist P2,P4)
25:46 ping P9 (team): has targeted P5 - (Thresh)
25:46 chat P2 [All] #384: waiting for yas to be dead again
25:46 ping P3 (team): is asking for assistance
25:49 share P2 (team): Tryndamere used R - Undying Rage
25:50 kill P4 killed P8 (assist P1,P5; double kill)
25:52 chat P2 [All] #388: ope there it is
26:01 ping P10 (team): is on the way
26:03 ping P10 (team): is on the way
26:04 ping P10 (team): signals to be cautious
26:14 chat P8 [All] #392: lmao ok wtv u say ape
26:23 chat P2 [All] #393: yas you live in gray screen
26:38 chat P8 [All] #394: sorry i dont live on the internet
26:38 share P3 (team): Mountain Drake - Spawning in 1:51
26:44 chat P2 [All] #396: youre still projecting
26:48 chat P8 [All] #397: sit playing ll all day ahhaha
26:54 chat P4 [All] #398: look at the bromance
27:05 chat P2 [All] #399: idk yas im employed im sure you dont know what thats like
27:07 chat P4 [All] #400: what yall fightin bout
27:08 ping P7 (team): signals that enemies are missing
27:18 ping P7 (team): signals enemy has vision here
27:21 chat P2 [All] #403: idk yas wants some good dick ig so hes trying to get my attention
27:32 ping P3 (team): is asking for vision
27:32 ping P2 (team): signals to be cautious
27:33 ping P3 (team): is asking for vision
27:33 ping P2 (team): signals to be cautious
27:33 ping P3 (team): is asking for vision
27:35 share P7 (team): Mountain Drake - Spawning in 0:54
27:37 share P7 (team): Mountain Drake - Spawning in 0:52
27:38 ping P7 (team): is on the way
27:39 kill P3 killed P9
27:48 ping P2 (team): signals enemy has vision here
27:54 ping P7 (team): is on the way
27:58 kill P1 killed P10 (assist P3)
27:59 share P2 (team): Lux used Flash
28:01 kill P4 killed P7 (assist P2,P3)
28:04 ping P3 (team): is on the way
28:06 ping P8 (team): wants to push forward
28:06 share P2 (team): Mountain Drake - Spawning in 0:23
28:07 ping P8 (team): signals to retreat
28:09 ping P3 (team): has targeted the Baron Nashor (100%)
28:10 ping P3 (team): has targeted the Baron Nashor (97%)
28:11 share P2 (team): Mountain Drake - Spawning in 0:18
28:13 share P2 (team): Mountain Drake - Spawning in 0:17
28:19 share P7 (team): Mountain Drake - Spawning in 0:10
28:22 ping P9 (team): is on the way
28:22 objective blue P2 took Baron (assist P1,P3,P4,P5)
28:23 ping P9 (team): is on the way
28:24 ping P2 (team): is on the way
28:26 ping P1 (team): is on the way
28:27 share P4 (team): Unleashed Teleport - Ready
28:27 share P7 (team): Veigar has a 423G bounty
28:28 share P2 (team): Talon - Respawning in 20s
28:28 share P7 (team): Ekko has a 349G bounty
28:28 share P2 (team): Talon - Respawning in 20s
28:29 share P2 (team): Smite - 8s - 1400 True Damage
28:34 ping P4 (team): is on the way
28:36 chat P8 [All] #439: ekko and syndra have to be AI
28:37 chat P8 [All] #440: lmao
28:42 ping P7 (team): signals that enemies are missing
28:43 ping P10 (team): is on the way
28:43 ping P7 (team): signals that enemies are missing
28:43 chat P2 [All] #444: ?
28:54 objective blue P2 took Mountain dragon (assist P1,P3,P4,P5,P6)
28:54 objective blue team claimed dragon soul
28:54 kill P5 killed P6 (assist P1,P4)
29:04 kill P3 killed P8 (assist P1,P4,P5)
29:08 kill P7 killed P1 (assist P8,P10)
29:11 chat P2 [All] #450: cause you keep dying to us?
29:13 kill P5 killed P7 (assist P3)
29:20 kill P3 killed P10 (assist P2)
29:27 chat P8 [All] #453: how that bootlicking going
29:38 chat P2 [All] #454: youre just saying buzz words big dog
29:39 chat P4 [All] #455: xd
29:39 chat P8 [All] #456: oh ik ur intelligent
29:40 kill P5 killed P9
29:43 building blue P3 destroyed red mid inner tower
29:45 chat P3 [All] #459: this thresh is a god
29:47 ping P1 (team): is asking for assistance
29:54 ping P4 (team): is on the way
30:01 share P3 (team): Thresh - Alive
30:02 share P3 (team): Thresh - Alive
30:28 announcement: Objective Bounties are available soon
30:52 ping P9 (team): is on the way
30:53 building blue P2 destroyed red bot base tower
30:54 P2 has hit a new milestone on Batter Up: 450,280!
30:58 kill P6 killed P2 (assist P8)
31:01 chat P8 [All] #469: ty
31:01 kill P4 killed P10 (assist P3)
31:07 building blue P4 destroyed red mid base tower
31:09 chat P2 [All] #472: no no thank you for the tower
31:13 chat P2 [All] #473: towers***
31:15 kill P3 killed P9 (assist P5)
31:16 building blue P4 destroyed red mid inhibitor
31:18 chat P2 [All] #476: and the ults
31:20 share P2 (team): Tryndamere R
31:20 share P2 (team): Yasuo R
31:35 ping P9 (team): has targeted P5 - (Thresh)
31:39 building blue P1 destroyed red top inner tower
31:41 share P2 (team): Tryndamere used Flash
31:43 ping P7 (team): is asking for vision
31:44 ping P7 (team): signals P6 - (Tryndamere) to fall back
31:52 chat P3 [All] #484: loser
31:54 chat P3 [All] #485: lay of
31:55 chat P3 [All] #486: lay off me
32:03 share P2 (team): Talon used R - Shadow Assault
32:03 kill P4 killed P10
32:08 kill P8 killed P4 (assist P6,P10; shutdown of 5-kill streak)
32:11 ping P9 (team): has targeted P1 - (Yone)
32:11 ping P7 (team): signals that enemies are missing
32:12 ping P7 (team): signals that enemies are missing
32:19 ping P3 (team): is asking for assistance
32:20 ping P3 (team): is asking for assistance
32:35 ping P8 (team): is asking for assistance
32:39 kill P2 killed P7
32:50 kill P6 killed P5 (assist P8,P9; shutdown of 4-kill streak)
32:51 kill P2 killed P6 (assist P5)
32:51 kill P2 killed P8 (assist P1,P5; double kill)
32:56 kill P1 killed P9 (assist P2,P5)
32:57 P5 has hit a new milestone on Takedowns: 25!
32:57 chat P3 [All] #502: baited
32:58 chat P2 [All] #503: ?
33:04 chat P2 [All] #504: whered you go
33:05 building blue minions destroyed red bot inhibitor
33:12 chat P8 [All] #506: holy carrried
33:14 building blue P1 destroyed red top base tower
33:17 chat P8 [All] #508: thresh doff
33:18 chat P8 [All] #509: diff
33:20 building blue P2 destroyed red top inhibitor
33:23 building blue P3 destroyed red mid nexus tower
33:26 building blue P4 destroyed red mid nexus tower
33:27 chat P8 [All] #513: supp diff
33:30 chat P8 [All] #514: to the mon
33:30 kill P4 killed P10 (assist P1,P3)
33:33 chat P2 [All] #516: ggs
33:34 chat P8 [All] #517: gw luc

Task for game 5660065789: judge each of its 65 chat lines (#149, #250, #252, #254, #255, #286, #288, #294, #295, #296, #297, #314, #316, #319, #320, #322, #333, #341, #352, #354, #355, #356, #359, #360, #361, #364, #365, #377, #384, #388, #392, #393, #394, #396, #397, #398, #399, #400, #403, #439, #440, #444, #450, #453, #454, #455, #456, #459, #469, #472, #473, #476, #484, #485, #486, #502, #503, #504, #506, #508, #509, #513, #514, #516, #517). Output one JSON line per chat line, with "game": 5660065789.


### Game 5658876434

Game: queue Normal. Roster:
P1 blue TOP Illaoi SILVER II
P2 blue JUNGLE Sylas GOLD IV
P3 blue MIDDLE Ryze PLATINUM I
P4 blue BOTTOM Caitlyn PLATINUM II
P5 blue UTILITY Nautilus unranked
P6 red TOP Ambessa GOLD I
P7 red JUNGLE Viego SILVER IV
P8 red MIDDLE Aurelion Sol DIAMOND IV
P9 red BOTTOM Smolder SILVER II
P10 red UTILITY Pantheon SILVER III

Events:
00:10 share P6 (team): Illaoi Teleport
00:11 share P6 (team): Illaoi Teleport
00:41 ping P3 (team): signals enemy has vision here
00:49 ping P5 (team): signals enemy has vision here
00:49 ping P7 (team): has targeted P2 - (Sylas)
01:04 ping P5 (team): signals enemy has vision here
01:04 ping P4 (team): signals enemy has vision here
01:05 ping P6 (team): signals that enemies are missing
01:06 ping P8 (team): signals that enemies are missing
01:07 ping P8 (team): signals that enemies are missing
01:55 kill P1 killed P6 (first blood)
02:12 kill P10 killed P4 (assist P9)
02:13 ping P2 (team): is on the way
02:16 share P5 (team): Smolder used Flash
02:17 share P5 (team): Pantheon used Ignite
02:18 share P1 (team): Ambessa Ignite
02:22 share P6 (team): Illaoi Flash
02:23 kill P7 killed P3 (assist P8)
02:26 kill P2 killed P8 (assist P3)
02:29 share P3 (team): Aurelion Sol used Exhaust
02:31 share P8 (team): Sylas used Flash
02:41 ping P5 (team): signals enemy has vision here
02:47 share P7 (team): Ryze Teleport
02:48 ping P4 (team): is on the way
02:56 ping P9 (team): signals to be cautious
03:50 kill P3 killed P8
03:58 ping P2 (team): is on the way
04:06 ping P8 (team): signals enemy has vision here
04:37 ping P5 (team): signals enemy has vision here
04:43 ping P2 (team): is on the way
05:19 ping P7 (team): signals to retreat
05:33 ping P9 (team): is on the way
05:38 ping P2 (team): is on the way
05:43 ping P8 (team): signals that enemies are missing
05:44 kill P2 killed P10 (assist P4,P5)
05:45 ping P8 (team): signals to retreat
05:45 kill P9 killed P4 (assist P10)
05:46 ping P8 (team): signals to retreat
05:46 kill P5 killed P9 (assist P2,P4)
05:50 ping P3 (team): signals that enemies are missing
05:52 kill P1 killed P6
05:53 ping P2 (team): is on the way
06:06 ping P2 (team): signals that enemies are missing
06:07 ping P2 (team): is asking for assistance
06:11 ping P3 (team): is on the way
06:17 ping P4 (team): is on the way
06:19 ping P5 (team): is on the way
06:23 ping P2 (team): has targeted the Cloud Drake (47%)
06:26 ping P3 (team): signals enemy has vision here
06:30 objective blue P2 took Cloud dragon (assist P3,P7)
06:36 kill P3 killed P10 (assist P2,P4,P5)
07:07 ping P3 (team): is on the way
07:21 share P7 (team): Ryze R
07:27 kill P3 killed P6 (assist P1)
07:28 ping P3 (team): signals enemy has vision here
07:29 share P6 (team): Ryze used Flash
07:30 share P6 (team): Ryze used Flash
07:35 ping P3 (team): is on the way
07:47 kill P8 killed P2
07:51 ping P2 (team): signals that enemies are missing
07:52 ping P6 (team): signals that enemies are missing
07:52 kill P4 killed P10 (assist P5)
07:56 ping P2 (team): is asking for assistance
07:57 ping P2 (team): is asking for assistance
07:57 ping P3 (team): is asking for assistance
07:58 ping P3 (team): is asking for assistance
07:58 share P7 (team): Voidgrubs - Spawning in 0:02
07:59 ping P5 (team): signals enemy has vision here
08:08 kill P3 killed P9 (assist P4,P5)
08:09 ping P3 (team): signals enemy has vision here
08:10 share P6 (team): Nautilus used Flash
08:11 share P6 (team): Nautilus used Flash
08:13 share P7 (team): Voidgrubs - Alive
08:14 share P7 (team): Voidgrubs - Alive
08:19 ping P2 (team): is on the way
08:21 ping P8 (team): signals that enemies are missing
08:21 ping P2 (team): signals that enemies are missing
08:22 ping P1 (team): signals that enemies are missing
08:25 ping P5 (team): is on the way
08:25 ping P2 (team): is on the way
08:25 ping P5 (team): is on the way
08:26 ping P2 (team): is on the way
08:28 ping P7 (team): has targeted P1 - (Illaoi)
08:30 ping P6 (team): is on the way
08:31 kill P10 killed P3 (assist P8; shutdown of 4-kill streak)
08:35 ping P9 (team): is on the way
08:39 ping P2 (team): is on the way
08:44 kill P10 killed P5 (assist P8,P9)
08:48 ping P8 (team): signals that enemies are missing
08:49 ping P8 (team): signals that enemies are missing
08:50 system: [Party] P4 (Caitlyn): Nautilus R - Ready
08:53 share P8 (team): Viego R - Ready
08:55 ping P2 (team): is asking for assistance
09:05 kill P1 killed P7 (assist P2)
09:06 kill P6 killed P2 (assist P7)
09:10 share P7 (team): Sylas used Unleashed Smite
09:10 share P7 (team): Illaoi used R - Leap of Faith
09:21 ping P6 (team): signals that enemies are missing
09:22 kill P3 killed P6 (assist P1)
09:30 share P7 (team): Sylas - Alive
09:31 share P7 (team): Sylas - Alive
09:32 ping P2 (team): is on the way
09:32 share P7 (team): Illaoi - Alive
09:33 share P7 (team): Ryze - Alive
09:33 share P6 (team): Ryze - Alive
09:33 share P7 (team): Ryze - Alive
09:33 share P6 (team): Ryze - Alive
09:34 share P6 (team): Ryze - Alive
09:34 kill P4 killed P9 (assist P5)
09:40 kill P10 killed P5 (assist P9)
09:45 kill P4 killed P10 (assist P5; shutdown of 3-kill streak)
09:47 ping P2 (team): is asking for assistance
09:48 ping P3 (team): is on the way
09:49 ping P8 (team): is on the way
09:53 kill P2 killed P7 (assist P3)
09:57 kill P8 killed P2 (assist P7)
10:02 ping P6 (team): is on the way
10:05 ping P2 (team): is on the way
10:05 ping P7 (team): has targeted P3 - (Ryze)
10:06 ping P6 (team): is on the way
10:13 objective blue P1 took Voidgrubs
10:18 kill P6 killed P3 (assist P8)
10:22 kill P6 killed P1 (assist P8; double kill; shutdown of 3-kill streak)
10:33 objective red P6 took Voidgrubs
10:48 ping P2 (team): is asking for assistance
10:49 ping P3 (team): is on the way
10:49 objective red P7 took Voidgrubs
10:54 share P8 (team): Wait For Viego R - 8s
10:54 ping P6 (team): is on the way
11:03 ping P2 (team): is on the way
11:08 kill P3 killed P7 (assist P1,P2)
11:11 share P7 (team): Ryze used R - Realm Warp
11:12 share P7 (team): Ryze used R - Realm Warp
11:15 ping P3 (team): signals that enemies are missing
11:21 ping P5 (team): signals enemy has vision here
11:25 ping P4 (team): signals enemy has vision here
11:50 kill P5 killed P10 (assist P4)
12:03 kill P8 killed P3
12:14 ping P8 (team): is on the way
12:15 ping P5 (team): signals that enemies are missing
12:16 ping P5 (team): signals that enemies are missing
12:20 ping P3 (team): signals that enemies are missing
12:23 kill P1 killed P6
12:28 ping P2 (team): is on the way
12:44 kill P7 killed P1
12:55 ping P2 (team): is asking for assistance
12:58 ping P2 (team): signals that enemies are missing
13:06 ping P5 (team): signals enemy has vision here
13:11 objective blue P2 took Chemtech dragon (assist P3)
13:19 ping P3 (team): signals that enemies are missing
13:20 ping P3 (team): signals that enemies are missing
13:40 share P8 (team): Ryze used Flash
13:45 ping P3 (team): signals that enemies are missing
13:51 ping P3 (team): signals that enemies are missing
13:52 ping P3 (team): signals that enemies are missing
13:54 ping P3 (team): signals to retreat
13:55 share P8 (team): Caitlyn Flash
13:57 ping P4 (team): signals enemy has vision here
14:00 ping P5 (team): signals enemy has vision here
14:15 ping P2 (team): is on the way
14:19 kill P8 killed P3
14:23 kill P5 killed P9 (assist P2)
14:23 kill P4 killed P7 (assist P2,P5)
14:28 kill P4 killed P10 (assist P2,P5; double kill)
14:37 ping P3 (team): signals that enemies are missing
14:38 ping P3 (team): signals that enemies are missing
14:38 share P7 (team): Nautilus used Ignite
14:39 share P7 (team): Nautilus used R - Depth Charge
14:39 share P7 (team): Sylas used R - Hijack
14:39 share P7 (team): Sylas used Flash
14:40 share P7 (team): Sylas used R - Hijack
14:41 building blue P4 destroyed red bot outer tower
14:41 ping P3 (team): signals to retreat
14:45 ping P3 (team): signals to retreat
15:19 kill P6 killed P1 (assist P10)
15:25 ping P8 (team): is on the way
15:33 kill P8 killed P3 (assist P7)
15:40 kill P2 killed P6
15:43 ping P1 (team): signals to be cautious
16:05 kill P8 killed P2 (assist P10)
16:06 ping P2 (team): signals that enemies are missing
16:10 objective red P7 took Herald
16:19 ping P3 (team): is on the way
16:26 kill P8 killed P1 (assist P10)
16:32 share P8 (team): Ryze Unleashed Teleport
16:33 share P7 (team): Ryze Unleashed Teleport
16:34 share P7 (team): Ryze Unleashed Teleport
16:41 ping P5 (team): is on the way
16:44 ping P5 (team): is on the way
16:49 kill P3 killed P7 (assist P5)
16:51 ping P5 (team): is on the way
16:51 building red P9 destroyed blue top outer tower
16:52 ping P5 (team): is on the way
17:05 ping P8 (team): signals enemy has vision here
17:05 kill P3 killed P9 (assist P5)
17:07 share P7 (team): Ryze used Unleashed Teleport
17:08 share P7 (team): Ryze used Unleashed Teleport
17:09 ping P4 (team): signals that enemies are missing
17:09 share P9 (team): Nautilus used R - Depth Charge
17:10 ping P4 (team): signals that enemies are missing
17:10 share P9 (team): Nautilus used Ignite
17:11 share P4 (team): Aurelion Sol - Alive
17:17 ping P2 (team): signals to all in
17:21 ping P2 (team): signals that enemies are missing
17:26 ping P5 (team): signals enemy has vision here
17:29 ping P8 (team): is on the way
17:29 ping P4 (team): signals that enemies are missing
17:35 ping P2 (team): signals that enemies are missing
17:35 ping P2 (team): signals to retreat
17:39 ping P4 (team): signals to retreat
17:43 share P7 (team): Mountain Drake - Spawning in 0:29
17:43 share P7 (team): Mountain Drake - Spawning in 0:28
17:46 ping P1 (team): signals to be cautious
17:47 ping P1 (team): signals to be cautious
17:48 ping P3 (team): signals to retreat
17:53 share P3 (team): Mountain Drake - Spawning in 0:19
17:53 share P3 (team): Mountain Drake - Spawning in 0:18
17:55 ping P8 (team): signals enemy has vision here
17:55 ping P3 (team): is on the way
18:02 ping P8 (team): signals that enemies are missing
18:10 ping P5 (team): signals enemy has vision here
18:10 ping P1 (team): signals enemy has vision here
18:10 kill P8 killed P4 (shutdown of 5-kill streak)
18:18 ping P5 (team): is on the way
18:20 kill P3 killed P8 (assist P2,P4; shutdown of 8-kill streak)
18:23 kill P10 killed P2 (assist P7,P8)
18:25 ping P6 (team): is on the way
18:30 building red P7 destroyed blue mid outer tower
18:33 kill P10 killed P3 (assist P8; double kill; shutdown of 3-kill streak)
18:36 kill P3 killed P10 (assist P2)
18:39 ping P7 (team): signals to all in
18:40 ping P8 (team): is on the way
18:40 ping P7 (team): is on the way
18:41 ping P9 (team): signals to be cautious
18:41 ping P7 (team): is on the way
18:42 ping P9 (team): signals to be cautious
18:42 share P9 (team): Illaoi - Alive
18:44 share P9 (team): Nautilus - Alive
18:53 ping P3 (team): signals to retreat
18:56 objective red P7 took Mountain dragon (assist P6,P9)
19:22 ping P2 (team): is on the way
19:25 kill P1 killed P6 (assist P2,P5)
19:45 share P7 (team): Baron Nashor - Spawning in 0:15
19:47 building blue P4 destroyed red top outer tower
19:55 kill P3 killed P9
20:04 ping P3 (team): signals enemy has vision here
20:05 ping P6 (team): is on the way
20:12 kill P8 killed P3 (assist P9)
20:24 ping P5 (team): is on the way
20:26 ping P1 (team): signals that enemies are missing
20:33 building blue P4 destroyed red mid outer tower
20:37 ping P6 (team): is on the way
20:37 ping P9 (team): is on the way
20:41 kill P2 killed P10 (assist P1,P5)
20:42 kill P8 killed P4
20:48 ping P5 (team): signals that enemies are missing
20:48 ping P2 (team): signals that enemies are missing
20:50 share P5 (team): Aurelion Sol - Alive
20:51 share P5 (team): Aurelion Sol - Alive
21:24 ping P2 (team): is on the way
21:39 kill P2 killed P9 (assist P5)
21:40 share P5 (team): Smolder used Barrier
21:40 kill P8 killed P3
21:41 share P5 (team): Smolder used Flash
21:43 ping P5 (team): signals that enemies are missing
21:44 share P9 (team): Sylas used Primal Smite
21:44 kill P3 killed P8 (shutdown of 3-kill streak)
21:45 share P9 (team): Sylas used R - Hijack
21:47 ping P5 (team): is on the way
21:48 share P8 (team): Ryze used Flash
21:51 chat P3 [All] #270: WINIONS
21:53 ping P4 (team): is asking for assistance
21:54 ping P4 (team): is on the way
21:54 ping P4 (team): is asking for assistance
22:00 ping P1 (team): signals to be cautious
22:03 ping P4 (team): has targeted the Baron Nashor (100%)
22:03 ping P6 (team): signals enemy has vision here
22:08 ping P2 (team): is on the way
22:14 ping P2 (team): is on the way
22:32 objective blue P2 took Baron (assist P1,P4,P5)
22:34 ping P5 (team): is on the way
22:39 ping P5 (team): signals enemy has vision here
22:40 ping P8 (team): signals enemy has vision here
22:54 ping P3 (team): is on the way
23:01 share P5 (team): Mountain Drake - Spawning in 0:56
23:12 kill P3 killed P9
23:14 ping P2 (team): is on the way
23:17 ping P4 (team): is on the way
23:18 kill P3 killed P10 (double kill)
23:21 ping P5 (team): is on the way
23:23 share P3 (team): Unleashed Teleport - Ready
23:30 ping P8 (team): signals to all in
23:30 share P1 (team): Unleashed Teleport - Ready
23:31 ping P8 (team): signals to all in
23:46 ping P6 (team): is on the way
23:46 ping P2 (team): is on the way
23:48 ping P6 (team): is on the way
23:50 ping P3 (team): signals enemy has vision here
23:52 ping P6 (team): is on the way
23:58 ping P6 (team): is on the way
24:02 kill P4 killed P7 (assist P5)
24:06 kill P2 killed P6 (assist P3,P5)
24:06 share P7 (team): Caitlyn used R - Ace in the Hole
24:07 share P7 (team): Caitlyn used Heal
24:08 share P7 (team): Caitlyn used Flash
24:09 share P7 (team): Nautilus used Flash
24:09 ping P3 (team): has targeted the Mountain Drake (100%)
24:09 share P7 (team): Nautilus used R - Depth Charge
24:10 share P7 (team): Nautilus used Ignite
24:11 share P5 (team): Aurelion Sol used Flash
24:23 objective blue P2 took Mountain dragon (assist P3,P5)
24:28 ping P4 (team): has targeted the Blue Sentinel (56%)
24:45 ping P8 (team): is asking for assistance
25:00 ping P3 (team): signals enemy has vision here
25:21 ping P8 (team): signals that enemies are missing
25:29 ping P6 (team): is on the way
25:33 ping P8 (team): signals that enemies are missing
25:39 ping P3 (team): is on the way
25:40 ping P3 (team): has targeted P8 - (Aurelion Sol)
25:43 ping P7 (team): signals that enemies are missing
25:43 ping P4 (team): signals enemy has vision here
25:47 ping P5 (team): signals enemy has vision here
25:50 ping P8 (team): signals enemy has vision here
25:53 ping P9 (team): is on the way
25:54 ping P5 (team): is on the way
25:58 ping P3 (team): signals to retreat
25:58 ping P4 (team): signals that enemies are missing
26:19 ping P2 (team): is on the way
26:22 kill P4 killed P7 (assist P5)
26:24 kill P1 killed P10
26:27 share P7 (team): Nautilus used R - Depth Charge
26:27 kill P9 killed P1 (assist P10)
26:34 kill P2 killed P6
26:37 share P1 (team): Pantheon used Ignite
26:38 share P1 (team): Pantheon used Flash
26:51 building blue P3 destroyed red bot inner tower
27:11 kill P3 killed P8 (assist P5)
27:14 kill P3 killed P10 (assist P2; double kill)
27:17 kill P3 killed P9 (assist P2; triple kill)
27:21 share P8 (team): Ryze used Flash
27:23 ping P8 (team): signals enemy has vision here
27:25 share P9 (team): Ryze used Flash
27:25 share P9 (team): Sylas used R - Hijack
27:26 share P10 (team): Ryze used Flash
27:26 share P9 (team): Sylas used Primal Smite
27:27 share P9 (team): Sylas used R - Hijack
27:29 building blue P4 destroyed red mid inner tower
27:31 share P3 (team): Unleashed Teleport - Ready
27:43 ping P5 (team): signals enemy has vision here
27:49 ping P2 (team): has targeted the Inhibitor Turret (Plating 3/5)
27:57 building blue P1 destroyed red bot base tower
27:59 announcement: Objective Bounties are available soon
27:59 kill P4 killed P6 (assist P1,P3,P5)
28:04 building blue P2 destroyed red mid base tower
28:10 kill P3 killed P10 (assist P4,P5)
28:11 kill P7 killed P4 (assist P8,P9,P10; shutdown of 3-kill streak)
28:14 kill P8 killed P1 (assist P7,P9)
28:20 building blue P1 destroyed red bot inhibitor
28:22 kill P3 killed P7 (assist P2,P4,P5)
28:24 ping P7 (team): has targeted P2 - (Sylas)
28:26 building blue P2 destroyed red mid inhibitor
28:32 ping P5 (team): has targeted P9 - (Smolder)
28:32 kill P3 killed P9
28:33 kill P8 killed P3 (assist P9; shutdown of 9-kill streak)
28:38 share P2 (team): Mountain Drake - Spawning in 0:46
28:42 ping P6 (team): signals enemy has vision here
28:55 share P7 (team): Mountain Drake - Spawning in 0:29
28:55 share P7 (team): Mountain Drake - Spawning in 0:28
29:06 ping P2 (team): signals that enemies are missing
29:19 ping P2 (team): signals that enemies are missing
29:19 share P8 (team): The Skies Descend - 19s
29:25 ping P2 (team): has targeted P8 - (Aurelion Sol)
29:27 ping P4 (team): signals enemy has vision here
29:28 ping P7 (team): is on the way
29:29 ping P5 (team): signals enemy has vision here
29:29 ping P9 (team): is on the way
29:33 ping P5 (team): signals that enemies are missing
29:42 objective blue P2 took Mountain dragon (assist P6,P7,P8,P10)
29:42 objective blue team claimed dragon soul
29:43 kill P8 killed P2 (assist P6,P7,P10; shutdown of 4-kill streak)
29:45 share P5 (team): Sylas - Respawning in 52s
29:48 share P3 (team): Sylas - Respawning in 49s
29:51 ping P9 (team): is on the way
29:52 kill P8 killed P4 (double kill)
29:52 ping P9 (team): is on the way
29:53 P1 has hit a new milestone on Structures Destroyed: 20!
29:53 building blue P1 destroyed red top inner tower
29:56 kill P3 killed P8 (assist P2,P4; shutdown of 4-kill streak)
29:58 ping P5 (team): is on the way
29:59 kill P3 killed P7 (assist P2; double kill)
30:02 kill P10 killed P3 (assist P6,P7)
30:09 ping P8 (team): signals to retreat
30:10 ping P8 (team): signals to retreat
30:20 kill P1 killed P9
30:22 kill P10 killed P1 (assist P9)
30:24 building blue minions destroyed red mid nexus tower
30:39 ping P8 (team): signals enemy has vision here
30:41 ping P2 (team): is on the way
30:52 kill P2 killed P6 (assist P5)
31:04 share P2 (team): Baron Nashor - Alive
31:26 objective blue P2 took Baron (assist P3,P4)
31:44 ping P4 (team): is on the way
31:44 ping P4 (team): is asking for assistance
31:47 ping P6 (team): is on the way
31:53 ping P9 (team): is asking for assistance
31:53 kill P4 killed P10 (assist P1,P5)
31:58 kill P4 killed P6 (assist P3,P5; double kill)
32:00 building blue P4 destroyed red top base tower
32:13 building blue P1 destroyed red top inhibitor
32:14 building blue P3 destroyed red mid nexus tower
32:17 ping P2 (team): is on the way
32:17 share P3 (team): Unleashed Teleport - Ready
32:23 kill P4 killed P9 (assist P1)
32:24 kill P1 killed P8 (assist P4)
32:25 ping P9 (team): has targeted P4 - (Caitlyn)
32:25 kill P1 killed P7 (assist P4; double kill)
32:26 ping P9 (team): has targeted P4 - (Caitlyn)
32:32 chat P3 [All] #417: gg
32:33 P9 disconnected (at game end)
32:34 chat P1 [All] #419: ggwp

Task for game 5658876434: judge each of its 3 chat lines (#270, #417, #419). Output one JSON line per chat line, with "game": 5658876434.


### Game 5660167833

Game: queue Solo. Roster:
P1 blue TOP Singed EMERALD II
P2 blue JUNGLE Qiyana DIAMOND IV
P3 blue MIDDLE Sylas PLATINUM IV
P4 blue BOTTOM Ashe DIAMOND IV
P5 blue UTILITY Karma DIAMOND IV
P6 red TOP Illaoi EMERALD I
P7 red JUNGLE Lillia EMERALD II
P8 red MIDDLE Ahri EMERALD II
P9 red BOTTOM Vayne EMERALD II
P10 red UTILITY Sona EMERALD II

Events:
00:07 P2 purchased Oracle Lens
00:34 ping P10 (team): signals enemy has vision here
00:34 ping P5 (team): signals enemy has vision here
01:37 ping P1 (team): signals enemy has vision here
02:00 ping P7 (team): signals to retreat
02:03 ping P7 (team): signals to retreat
02:03 kill P3 killed P8 (first blood)
02:16 ping P2 (team): signals to be cautious
02:16 chat P3 [All] #8: Ñ
02:33 ping P7 (team): signals to retreat
02:33 ping P2 (team): signals that enemies are missing
02:33 kill P1 killed P6
02:34 share P6 (team): Singed used Flash
02:34 share P6 (team): Singed used Ignite
02:39 ping P7 (team): signals to retreat
02:40 ping P7 (team): signals to retreat
02:43 ping P2 (team): signals to all in
02:44 ping P2 (team): signals to all in
02:52 ping P3 (team): is asking for vision
02:53 ping P1 (team): signals to retreat
03:01 ping P7 (team): signals to retreat
03:12 ping P2 (team): is on the way
03:13 ping P7 (team): signals to retreat
03:14 ping P7 (team): signals to retreat
03:14 ping P3 (team): is on the way
03:21 ping P3 (team): is on the way
03:28 share P1 (team): Ahri used Flash
03:38 ping P2 (team): is on the way
03:45 ping P2 (team): is on the way
03:52 share P2 (team): Sona Flash
03:54 share P2 (team): Vayne used Barrier
03:54 share P2 (team): Vayne used Flash
03:55 share P10 (team): Qiyana used Flash
03:55 share P2 (team): Sona used Heal
04:00 kill P8 killed P3
04:48 ping P8 (team): signals that enemies are missing
04:51 ping P3 (team): is on the way
04:53 ping P8 (team): signals to retreat
05:03 ping P9 (team): signals that enemies are missing
05:04 ping P9 (team): signals that enemies are missing
05:05 kill P3 killed P6 (assist P1)
05:08 ping P8 (team): is on the way
05:10 ping P5 (team): is on the way
05:11 ping P3 (team): signals P2 - (Qiyana) to fall back
05:13 ping P7 (team): is on the way
05:13 ping P5 (team): is on the way
05:14 ping P9 (team): signals that enemies are missing
05:15 ping P9 (team): signals to retreat
05:15 ping P2 (team): signals enemy has vision here
05:20 kill P8 killed P2 (assist P7)
05:21 share P5 (team): Wait For E - 0s
05:23 ping P2 (team): signals enemy has vision here
05:29 share P5 (team): Ahri used R - Spirit Rush
05:38 ping P3 (team): is on the way
05:43 objective red P7 took Chemtech dragon (assist P8)
06:10 ping P2 (team): has targeted P7 - (Lillia)
06:12 ping P5 (team): signals to be cautious
06:16 ping P2 (team): signals to retreat
06:17 ping P2 (team): is on the way
06:18 ping P5 (team): signals to be cautious
06:19 ping P5 (team): signals to be cautious
06:25 ping P1 (team): signals that enemies are missing
06:26 ping P3 (team): signals that enemies are missing
06:31 kill P3 killed P10
06:33 kill P3 killed P8 (double kill)
06:36 ping P5 (team): signals that enemies are missing
06:36 share P8 (team): Sona - Respawning in 8s
06:36 share P8 (team): Sona - Respawning in 7s
06:37 share P8 (team): Sona - Respawning in 7s
06:45 kill P7 killed P3 (assist P8; shutdown of 3-kill streak)
06:46 share P5 (team): Lillia used Flash
06:48 share P3 (team): Lillia used Flash
06:52 ping P5 (team): signals enemy has vision here
07:10 share P3 (team): Sona Heal
07:20 kill P4 killed P10 (assist P5)
07:22 share P10 (team): Ashe used Flash
07:24 share P5 (team): Sona used Flash
07:25 ping P7 (team): signals to retreat
07:26 ping P7 (team): signals to retreat
07:27 ping P3 (team): signals that enemies are missing
07:33 share P6 (team): Singed used R - Insanity Potion
07:50 ping P2 (team): is on the way
08:15 ping P5 (team): signals that enemies are missing
08:15 ping P7 (team): signals to retreat
08:16 ping P7 (team): signals to retreat
08:20 share P6 (team): Singed used Flash
08:24 ping P7 (team): is on the way
08:25 objective blue P2 took Voidgrubs
08:28 ping P5 (team): signals to be cautious
08:31 ping P5 (team): is on the way
08:32 ping P5 (team): is on the way
08:36 ping P2 (team): is asking for assistance
08:38 objective blue P2 took Voidgrubs
08:39 ping P3 (team): is on the way
08:44 objective blue P2 took Voidgrubs
08:47 ping P2 (team): signals that enemies are missing
08:50 ping P3 (team): is on the way
08:53 kill P5 killed P7 (assist P3)
08:57 kill P2 killed P8 (assist P3)
08:58 ping P5 (team): signals to all in
08:58 kill P8 killed P2
08:59 ping P5 (team): signals to all in
09:00 ping P3 (team): is on the way
09:01 ping P3 (team): is on the way
09:02 ping P2 (team): signals to all in
09:04 share P2 (team): Sona used Heal
09:06 ping P2 (team): signals that enemies are missing
09:06 kill P3 killed P10 (assist P4,P5)
09:08 share P8 (team): Sona - Respawning in 12s
09:11 share P9 (team): Ashe used R - Enchanted Crystal Arrow
09:11 share P4 (team): Vayne used Flash
09:11 share P2 (team): Vayne used Flash
09:11 share P4 (team): Vayne used Flash
09:46 ping P5 (team): signals enemy has vision here
10:10 ping P3 (team): is on the way
10:16 chat P3 [All] #115: ñ
10:23 share P7 (team): R - 8s
10:24 ping P7 (team): signals to retreat
10:25 share P7 (team): R - 6s
10:26 share P4 (team): Lillia - Alive
10:28 share P4 (team): Infernal Drake - Spawning in 0:16
10:38 ping P7 (team): is on the way
10:45 ping P8 (team): signals to retreat
10:45 ping P2 (team): is on the way
10:46 share P8 (team): Sylas - Alive
10:47 share P8 (team): Sylas - Alive
10:48 ping P8 (team): signals to retreat
10:48 ping P5 (team): signals enemy has vision here
10:53 ping P2 (team): signals enemy has vision here
11:05 ping P3 (team): signals that enemies are missing
11:11 ping P2 (team): has targeted the Infernal Drake (76%)
11:30 P2 has hit a new milestone on Epic Monsters Killed: 690!
11:30 objective blue P4 took Infernal dragon (assist P2,P5)
11:44 kill P8 killed P3 (assist P7)
11:49 kill P7 killed P5 (assist P8)
11:50 ping P2 (team): is on the way
11:52 ping P3 (team): signals that enemies are missing
11:53 ping P3 (team): signals that enemies are missing
11:56 kill P2 killed P10 (assist P4)
11:57 kill P4 killed P7 (assist P2,P3,P5)
12:00 kill P2 killed P8 (assist P4; double kill)
12:03 share P2 (team): Sylas - Respawning in 9s
12:27 ping P3 (team): wants to push forward
12:27 ping P7 (team): is asking for assistance
12:28 ping P7 (team): is asking for assistance
12:28 share P3 (team): Qiyana R - Ready
12:44 ping P8 (team): signals to retreat
12:51 ping P8 (team): signals to retreat
13:00 ping P6 (team): is asking for assistance
13:01 ping P6 (team): is asking for assistance
13:02 ping P6 (team): is asking for assistance
13:12 ping P3 (team): signals that enemies are missing
13:13 ping P3 (team): signals that enemies are missing
13:14 ping P2 (team): signals to retreat
13:14 kill P4 killed P10 (assist P5)
13:15 share P2 (team): Lillia - Alive
13:16 share P10 (team): Vayne R - Ready
13:35 ping P3 (team): signals that enemies are missing
13:41 kill P1 killed P6
13:45 ping P2 (team): is on the way
13:47 share P6 (team): Lillia - Alive
13:48 share P6 (team): Lillia - Alive
13:49 ping P2 (team): is on the way
13:52 ping P2 (team): is on the way
13:54 ping P7 (team): signals to retreat
13:56 ping P10 (team): signals that enemies are missing
13:57 ping P10 (team): signals that enemies are missing
13:57 kill P2 killed P10 (assist P4,P5)
14:01 chat P2 [All] #168: oh thanks
14:10 ping P2 (team): wants to push forward
14:16 building blue P5 destroyed red bot outer tower
14:20 building blue P1 destroyed red top outer tower
14:47 kill P3 killed P8 (assist P5)
14:52 kill P4 killed P10
14:54 share P8 (team): Sona - Respawning in 15s
15:05 ping P2 (team): is on the way
15:28 ping P2 (team): is on the way
15:28 ping P7 (team): signals to retreat
15:29 ping P7 (team): signals to retreat
15:29 ping P2 (team): signals P1 - (Singed) to fall back
15:32 ping P2 (team): signals to be cautious
15:39 kill P1 killed P6 (assist P2)
15:43 ping P7 (team): is on the way
15:44 ping P7 (team): wants to push forward
15:45 ping P7 (team): is on the way
15:45 ping P2 (team): signals to retreat
15:45 ping P10 (team): signals that enemies are missing
15:45 ping P2 (team): signals to retreat
15:46 ping P2 (team): signals to retreat
15:51 ping P2 (team): is on the way
15:52 share P5 (team): Vayne used Flash
15:55 ping P2 (team): signals to retreat
15:55 ping P10 (team): is on the way
15:56 announcement: Objective Bounties are available soon
15:57 ping P2 (team): signals that enemies are missing
16:00 ping P10 (team): signals that enemies are missing
16:01 ping P10 (team): signals that enemies are missing
16:02 kill P7 killed P4 (assist P10; shutdown of 4-kill streak)
16:03 ping P4 (team): signals that enemies are missing
16:04 share P5 (team): Wait For E - 1s
16:07 ping P7 (team): signals to retreat
16:14 objective blue P2 took Herald
16:24 ping P5 (team): signals to be cautious
16:36 ping P2 (team): is on the way
16:38 kill P3 killed P8
16:41 kill P7 killed P3 (assist P8)
16:41 P8 has hit a new milestone on Takedowns: 700!
16:44 share P2 (team): Lillia Flash
16:50 ping P5 (team): signals that enemies are missing
16:54 ping P9 (team): signals to retreat
17:06 building blue P4 destroyed red mid outer tower
17:13 objective blue P2 took Ocean dragon
17:32 ping P3 (team): is on the way
17:35 ping P3 (team): signals to be cautious
17:36 ping P3 (team): is on the way
17:37 ping P3 (team): is on the way
17:40 ping P3 (team): is on the way
17:40 ping P6 (team): signals enemy has vision here
17:40 ping P8 (team): signals enemy has vision here
17:44 ping P5 (team): has targeted P6 - (Illaoi)
17:54 kill P3 killed P8 (assist P1)
17:57 ping P3 (team): is on the way
17:58 ping P10 (team): is on the way
17:59 ping P2 (team): is on the way
18:00 ping P9 (team): signals to retreat
18:00 ping P10 (team): signals that enemies are missing
18:07 kill P9 killed P4 (assist P10)
18:08 kill P2 killed P9 (assist P4)
18:13 ping P3 (team): is on the way
18:14 ping P3 (team): is on the way
18:15 kill P2 killed P10 (assist P4; double kill)
18:36 ping P3 (team): is on the way
18:56 building blue P3 destroyed red mid inner tower
19:03 kill P4 killed P10 (assist P2,P3,P5)
19:05 ping P10 (team): signals that enemies are missing
19:23 ping P3 (team): is on the way
19:40 ping P5 (team): is on the way
19:42 ping P3 (team): is on the way
19:44 kill P8 killed P2 (assist P7; shutdown of 5-kill streak)
19:46 share P2 (team): Lillia used R - Lilting Lullaby
19:50 ping P5 (team): is on the way
19:52 ping P10 (team): wants to push forward
19:53 ping P10 (team): signals to retreat
19:54 share P10 (team): Ashe used Flash
19:58 share P2 (team): Ahri used Flash
19:59 share P2 (team): Ahri used Flash
20:00 kill P3 killed P8
20:06 ping P10 (team): signals that enemies are missing
20:07 ping P2 (team): signals that enemies are missing
20:10 ping P5 (team): signals that enemies are missing
20:11 ping P2 (team): signals that enemies are missing
20:14 share P2 (team): Lillia - Alive
20:18 share P3 (team): Ping is 101 ms
20:26 share P3 (team): Ping is 100 ms
20:35 ping P7 (team): is on the way
20:38 ping P2 (team): is asking for assistance
20:44 ping P10 (team): is on the way
20:50 ping P3 (team): is on the way
20:54 ping P3 (team): is on the way
20:57 ping P3 (team): is on the way
21:00 kill P3 killed P7 (assist P1)
21:05 ping P3 (team): is on the way
21:11 kill P3 killed P6 (assist P1)
21:25 kill P3 killed P10 (assist P5)
21:27 share P8 (team): Sona - Respawning in 32s
21:28 share P8 (team): Sona - Respawning in 32s
21:34 kill P3 killed P9 (assist P2,P5; double kill)
21:35 ping P9 (team): signals that enemies are missing
21:35 building blue P1 destroyed red top inner tower
21:36 ping P9 (team): signals that enemies are missing
21:40 kill P2 killed P8 (assist P3,P5)
21:41 ping P6 (team): signals enemy has vision here
21:45 building blue P2 destroyed red mid base tower
21:51 building blue P2 destroyed red mid inhibitor
21:52 share P10 (team): Sylas used Flash
21:52 share P10 (team): Sylas used Ignite
21:54 ping P3 (team): is on the way
21:58 ping P3 (team): is on the way
22:05 kill P3 killed P7 (assist P1,P4,P5)
22:09 ping P2 (team): signals to retreat
22:10 ping P2 (team): is on the way
22:32 objective blue P2 took Ocean dragon
22:41 ping P1 (team): is defending the Outer Turret (Plating 3/5) with a %i:bigbounty% 500G bounty
22:56 chat P2 [All] #283: do yall think ur gonna win this im confuised
23:14 ping P5 (team): signals to all in
23:19 ping P2 (team): signals enemy has vision here
23:23 ping P5 (team): signals everyone to back away from P10 - (Sona)
23:35 building blue P1 destroyed red bot inner tower
23:36 building red P6 destroyed blue top outer tower
23:45 kill P9 killed P4 (assist P8,P10)
23:48 ping P4 (team): signals that enemies are missing
23:56 chat P2 [All] #291: ok
23:56 kill P1 killed P9 (assist P3,P5)
23:57 ping P3 (team): is on the way
23:57 building blue P2 destroyed red mid nexus tower
24:03 building blue P2 destroyed red mid nexus tower
24:04 kill P1 killed P10 (assist P3,P5; double kill)
24:05 kill P3 killed P7 (assist P1,P5)
24:12 kill P3 killed P8 (assist P1,P5; double kill)
24:16 chat P10 [All] #299: gg
24:21 P10 disconnected (at game end)
24:22 P8 disconnected (at game end)
24:23 P6 disconnected (at game end)
24:23 P9 disconnected (at game end)
24:24 chat P2 [All] #304: jg gap

Task for game 5660167833: judge each of its 7 chat lines (#8, #115, #168, #283, #291, #299, #304). Output one JSON line per chat line, with "game": 5660167833.


### Game 5660282098

Game: queue Flex. Roster:
P1 blue TOP Varus PLATINUM III
P2 blue JUNGLE Viego EMERALD III
P3 blue MIDDLE Brand IRON III
P4 blue BOTTOM Jinx EMERALD III
P5 blue UTILITY Neeko PLATINUM III
P6 red TOP Trundle PLATINUM IV
P7 red JUNGLE Master Yi SILVER III
P8 red MIDDLE Syndra SILVER II
P9 red BOTTOM Jhin BRONZE I
P10 red UTILITY Lux BRONZE I

Events:
00:18 chat P9 [All] #0: is syndra maga
00:36 ping P10 (team): signals enemy has vision here
00:39 share P10 (team): Neeko - Alive
00:40 share P10 (team): Neeko - Alive
01:48 kill P9 killed P4 (assist P10; first blood)
02:18 ping P7 (team): signals to be cautious
02:18 kill P8 killed P3
03:01 ping P2 (team): is on the way
03:02 ping P2 (team): is on the way
03:12 share P10 (team): Viego - Alive
03:16 kill P1 killed P6
03:22 kill P7 killed P1 (assist P6)
03:36 share P2 (team): Master Yi - Alive
03:36 ping P5 (team): signals that enemies are missing
04:05 share P8 (team): Brand used Flash
04:06 share P7 (team): Dragon - Spawning in 0:54
04:24 kill P7 killed P1 (assist P6)
04:31 ping P7 (team): signals to be cautious
04:32 ping P7 (team): signals to be cautious
04:54 ping P2 (team): is on the way
04:54 ping P7 (team): signals to be cautious
04:55 ping P7 (team): is on the way
05:05 ping P9 (team): signals to retreat
05:07 ping P9 (team): signals to be cautious
05:07 ping P6 (team): signals enemy has vision here
05:07 ping P7 (team): signals enemy has vision here
05:08 ping P2 (team): is on the way
05:12 ping P10 (team): signals that enemies are missing
05:13 ping P7 (team): signals to be cautious
05:15 ping P7 (team): signals that enemies are missing
05:20 share P10 (team): Dragon - Alive
05:21 system: [Party] P9 (Jhin): Master Yi - Alive
05:23 share P7 (team): Dragon - Alive
05:24 share P10 (team): Master Yi - Alive
05:24 ping P7 (team): is on the way
05:24 share P10 (team): Master Yi - Alive
05:49 ping P7 (team): has targeted the Hextech Drake (77%)
05:56 kill P1 killed P6
06:08 objective red P7 took Hextech dragon
06:35 ping P5 (team): signals to be cautious
06:38 share P7 (team): Voidgrubs - Spawning in 1:22
07:00 ping P7 (team): signals to be cautious
07:18 ping P7 (team): signals enemy has vision here
07:20 ping P1 (team): signals that enemies are missing
07:25 ping P7 (team): signals to be cautious
07:29 ping P1 (team): signals that enemies are missing
07:42 kill P4 killed P9 (assist P5)
07:49 ping P2 (team): is on the way
07:51 ping P2 (team): is on the way
08:08 P8 has hit a new milestone on One Question: 430!
08:21 kill P1 killed P6
08:30 kill P7 killed P1 (assist P6)
08:40 share P4 (team): Wait For Varus Exhaust - 70s
08:57 ping P7 (team): is asking for vision
08:57 kill P9 killed P5 (assist P10)
09:12 ping P10 (team): has targeted P2 - (Viego)
09:19 ping P10 (team): signals to be cautious
09:21 ping P10 (team): signals to be cautious
09:24 objective red P7 took Voidgrubs
09:32 objective red P7 took Voidgrubs
09:34 objective red P7 took Voidgrubs
09:41 ping P10 (team): is on the way
10:03 share P7 (team): Cloud Drake - Spawning in 1:06
10:06 ping P7 (team): signals to be cautious
10:31 kill P5 killed P10 (assist P4)
10:48 kill P6 killed P1 (assist P7)
10:53 share P10 (team): Cloud Drake - Spawning in 0:16
10:57 ping P7 (team): is on the way
11:16 ping P9 (team): signals to be cautious
11:18 share P9 (team): R - Ready (In range: No Targets)
11:23 share P9 (team): R - Ready (In range: No Targets)
11:53 ping P7 (team): signals everyone to back away from P2 - (Viego)
11:53 ping P7 (team): signals to be cautious
11:54 ping P7 (team): signals to all in
11:56 ping P7 (team): signals to be cautious
11:59 kill P8 killed P3
12:00 objective red P7 took Cloud dragon (assist P9,P10)
12:01 kill P2 killed P8 (assist P3)
12:03 ping P7 (team): is asking for assistance
12:06 ping P7 (team): is on the way
12:07 ping P7 (team): signals to be cautious
12:08 ping P5 (team): signals to be cautious
12:14 ping P7 (team): is asking for assistance
12:15 ping P7 (team): is asking for assistance
12:19 kill P7 killed P2 (assist P10)
12:34 kill P4 killed P10 (assist P5)
12:36 kill P5 killed P9 (assist P4)
12:45 ping P7 (team): is on the way
13:10 building blue P4 destroyed red bot outer tower
13:21 ping P7 (team): signals to be cautious
13:21 ping P7 (team): is on the way
13:23 kill P1 killed P6
13:26 kill P4 killed P10 (assist P5)
13:51 kill P4 killed P7 (assist P5; shutdown of 4-kill streak)
14:13 share P9 (team): R - 76s
14:20 kill P8 killed P4 (shutdown of 4-kill streak)
14:26 kill P9 killed P5 (assist P8,P10)
14:35 ping P10 (team): is on the way
14:46 share P7 (team): Wait For R - 13s
15:02 ping P6 (team): signals to retreat
15:09 ping P7 (team): signals that enemies are missing
15:19 ping P10 (team): is on the way
15:19 ping P6 (team): is on the way
15:19 building red P9 destroyed blue mid outer tower
15:28 ping P7 (team): is on the way
15:37 objective red P7 took Herald (assist P6,P9,P10)
15:43 ping P6 (team): is on the way
15:43 ping P7 (team): is on the way
15:53 kill P7 killed P1 (assist P6)
15:59 ping P2 (team): is on the way
16:12 building red P6 destroyed blue top outer tower
16:20 ping P10 (team): has targeted P5 - (Neeko)
16:27 ping P6 (team): is on the way
16:27 kill P8 killed P2
16:31 chat P2 [All] #114: lol what
16:31 kill P9 killed P5 (assist P10)
16:33 ping P6 (team): is on the way
16:41 share P7 (team): Chemtech Drake - Spawning in 0:20
16:42 share P2 (team): Syndra used R - Unleashed Power
16:51 kill P4 killed P9 (assist P3)
16:54 ping P7 (team): is on the way
16:59 ping P7 (team): is on the way
17:08 kill P4 killed P6 (assist P3)
17:12 ping P7 (team): is asking for assistance
17:23 ping P5 (team): is on the way
17:31 objective red P7 took Chemtech dragon (assist P2,P10)
17:34 kill P10 killed P2 (assist P7)
17:36 ping P10 (team): has targeted P5 - (Neeko)
17:36 chat P6 [All] #128: jg diff
17:38 ping P7 (team): signals to retreat
17:38 ping P6 (team): is asking for assistance
17:55 ping P10 (team): is asking for assistance
18:02 share P7 (team): Chemtech Drake - Spawning in 4:30
18:02 share P7 (team): Baron Nashor - Spawning in 1:58
18:09 kill P8 killed P5
18:24 ping P1 (team): signals enemy has vision here
18:29 ping P7 (team): signals to retreat
18:45 ping P7 (team): signals to be cautious
18:46 ping P7 (team): signals to be cautious
19:10 ping P7 (team): signals to be cautious
19:10 ping P10 (team): signals everyone to back away from P5 - (Neeko)
19:12 ping P7 (team): signals enemy has vision here
19:14 ping P7 (team): is on the way
19:18 ping P1 (team): signals that enemies are missing
19:25 ping P1 (team): signals that enemies are missing
19:28 ping P1 (team): signals that enemies are missing
19:32 kill P4 killed P8 (assist P5; shutdown of 3-kill streak)
19:33 share P9 (team): R - Ready (In range: Viego, Brand)
19:33 kill P8 killed P4 (assist P10; shutdown of 3-kill streak)
19:40 kill P7 killed P2 (assist P9)
19:42 kill P6 killed P5 (assist P10)
19:48 kill P7 killed P3 (double kill)
19:52 ping P6 (team): signals that enemies are missing
20:00 ping P7 (team): signals to all in
20:17 ping P7 (team): is asking for assistance
20:19 kill P1 killed P7 (shutdown of 3-kill streak)
20:26 ping P5 (team): is on the way
20:57 building red P8 destroyed blue bot outer tower
20:58 ping P5 (team): is on the way
20:59 ping P1 (team): signals that enemies are missing
21:00 kill P8 killed P3
21:07 ping P7 (team): is asking for vision
21:12 ping P7 (team): signals to be cautious
21:12 ping P10 (team): is on the way
21:22 ping P4 (team): has targeted the Baron Nashor (84%)
21:22 ping P1 (team): signals enemy has vision here
21:24 ping P1 (team): signals enemy has vision here
21:29 ping P5 (team): signals to be cautious
21:30 kill P4 killed P6 (assist P2)
21:30 kill P7 killed P2 (assist P6,P10)
21:34 ping P2 (team): has targeted P7 - (Master Yi)
21:38 kill P8 killed P4 (assist P6,P9,P10)
21:43 ping P7 (team): signals to be cautious
21:46 share P4 (team): Master Yi used Flash
21:46 share P7 (team): Chemtech Drake - Spawning in 0:46
21:46 share P4 (team): Master Yi used Flash
21:46 share P7 (team): Chemtech Drake - Spawning in 0:46
21:47 share P7 (team): Chemtech Drake - Spawning in 0:45
21:51 kill P9 killed P5 (assist P8,P10)
21:59 ping P7 (team): is on the way
22:03 ping P7 (team): is on the way
22:10 ping P6 (team): is on the way
22:21 building red P9 destroyed blue mid inner tower
22:27 ping P2 (team): is on the way
22:28 ping P2 (team): is on the way
22:30 ping P7 (team): signals to be cautious
22:37 chat P7 [All] #186: ty for soul
22:41 objective red P7 took Chemtech dragon (assist P6,P9,P10)
22:41 objective red team claimed dragon soul
22:50 ping P6 (team): signals enemy has vision here
22:59 ping P6 (team): signals enemy has vision here
23:06 ping P7 (team): is on the way
23:06 building blue P1 destroyed red top outer tower
23:15 ping P6 (team): is asking for assistance
23:18 kill P7 killed P5 (assist P9,P10)
23:20 kill P4 killed P7 (assist P2,P3,P5)
23:21 ping P1 (team): is on the way
23:23 ping P1 (team): is on the way
23:24 kill P8 killed P4
23:25 kill P2 killed P9 (assist P3,P4)
23:25 ping P1 (team): is on the way
23:29 kill P10 killed P2 (assist P6,P9)
23:29 kill P8 killed P3 (assist P6,P7,P10; double kill)
23:31 kill P1 killed P10
23:33 ping P7 (team): has targeted P1 - (Varus)
23:35 ping P7 (team): signals to be cautious
23:42 chat P10 [All] #206: nice flash varus
23:43 kill P8 killed P1 (assist P10)
23:45 share P7 (team): Varus used Flash
23:53 ping P7 (team): is asking for assistance
23:58 ping P7 (team): signals to be cautious
24:00 building red P6 destroyed blue mid base tower
24:15 ping P10 (team): is asking for vision
24:15 ping P7 (team): is asking for assistance
24:16 ping P7 (team): signals to all in
24:17 ping P10 (team): is on the way
24:25 ping P8 (team): signals that enemies are missing
24:30 ping P6 (team): is on the way
24:43 ping P7 (team): signals to be cautious
24:48 objective red P7 took Baron (assist P6,P9,P10)
24:54 chat P7 [All] #220: ty for baron?
24:59 chat P2 [All] #221: YW
25:02 chat P7 [All] #222: <3
25:06 share P7 (team): Elder Dragon - Spawning in 3:35
25:14 ping P5 (team): is on the way
25:19 ping P9 (team): signals to retreat
25:23 building red P6 destroyed blue top inner tower
25:26 kill P7 killed P1 (assist P6)
25:35 ping P7 (team): is on the way
25:43 kill P2 killed P6 (assist P4)
25:44 building red P10 destroyed blue mid inhibitor
25:48 ping P7 (team): signals to be cautious
25:54 ping P7 (team): signals to retreat
25:56 ping P7 (team): is asking for assistance
26:17 ping P7 (team): signals to be cautious
26:19 kill P8 killed P5 (assist P10)
26:23 ping P7 (team): is on the way
26:23 ping P7 (team): is asking for assistance
26:24 announcement: Objective Bounties are available soon
26:25 share P5 (team): Lux R
26:29 ping P6 (team): is defending the Inner Turret (Plating 4/5) with a %i:bigbounty% 800G bounty
26:31 ping P9 (team): is on the way
26:40 ping P7 (team): is on the way
26:41 ping P7 (team): signals to be cautious
26:53 share P8 (team): Elder Dragon - Spawning in 1:48
26:53 ping P10 (team): is on the way
26:54 share P8 (team): Elder Dragon - Spawning in 1:47
26:55 ping P7 (team): is on the way
26:57 ping P7 (team): has targeted the Inner Turret (Plating 5/5)
27:01 ping P7 (team): is on the way
27:12 share P10 (team): Elder Dragon - Spawning in 1:29
27:13 share P10 (team): Elder Dragon - Spawning in 1:27
27:17 chat P7 [All] #252: ruuuun
27:29 ping P7 (team): is on the way
27:30 share P7 (team): Elder Dragon - Spawning in 1:11
27:39 P6 has hit a new milestone on Structures Destroyed: 160!
27:39 building red P6 destroyed blue bot inner tower
27:42 ping P6 (team): is on the way
27:59 ping P1 (team): signals enemy has vision here
28:02 ping P7 (team): signals enemy has vision here
28:04 ping P7 (team): is on the way
28:05 ping P7 (team): signals enemy has vision here
28:09 kill P8 killed P3 (assist P6,P10)
28:11 building blue P4 destroyed red mid outer tower
28:16 ping P9 (team): is on the way
28:16 ping P6 (team): is on the way
28:16 ping P7 (team): is asking for assistance
28:16 ping P10 (team): has targeted P4 - (Jinx)
28:17 ping P7 (team): signals to all in
28:27 ping P7 (team): signals to be cautious
28:33 kill P2 killed P6 (assist P1,P4)
28:34 kill P9 killed P1 (assist P6)
28:40 ping P7 (team): is on the way
28:41 kill P2 killed P9 (double kill)
28:46 building blue P4 destroyed red mid inner tower
28:50 ping P7 (team): has targeted the Elder Dragon (84%) with a %i:bigbounty% 1000G bounty
28:50 ping P5 (team): signals to be cautious
28:56 building red P8 destroyed blue bot base tower
29:03 objective red P7 took Elder dragon (assist P10)
29:03 building blue P4 destroyed red mid base tower
29:04 ping P2 (team): signals to be cautious
29:04 ping P2 (team): is on the way
29:05 ping P10 (team): is on the way
29:07 ping P7 (team): signals to be cautious
29:08 ping P7 (team): is on the way
29:08 kill P8 killed P2 (shutdown of 3-kill streak)
29:09 building blue P4 destroyed red mid inhibitor
29:11 kill P8 killed P3 (double kill)
29:12 ping P7 (team): signals to be cautious
29:17 kill P8 killed P5 (triple kill)
29:24 ping P6 (team): is on the way
29:25 ping P7 (team): signals to all in
29:25 ping P6 (team): is asking for assistance
29:26 ping P6 (team): is asking for assistance
29:41 ping P6 (team): is on the way
29:46 ping P8 (team): is on the way
29:47 ping P8 (team): is on the way
30:05 ping P1 (team): signals enemy has vision here
30:10 kill P4 killed P7 (assist P1,P3,P5)
30:11 kill P8 killed P5
30:14 kill P3 killed P8 (assist P4,P5; shutdown of 12-kill streak)
30:14 kill P8 killed P4 (assist P9,P10; double kill)
30:18 building red P6 destroyed blue top base tower
30:24 kill P2 killed P10
30:25 kill P10 killed P1 (assist P6,P9)
30:29 kill P9 killed P2 (assist P6,P10)
30:32 kill P6 killed P3 (assist P9,P10)
30:37 chat P10 [All] #307: ggs
30:43 chat P10 [All] #308: raghav you need to get better at brand
30:44 building red P6 destroyed blue top inhibitor
30:50 building red P6 destroyed blue mid nexus tower
30:54 building red P6 destroyed blue mid nexus tower
31:02 P6 has hit a new personal best on Structures Destroyed: 9!
31:02 P1 disconnected (at game end)
31:03 chat P6 [All] #314: gg

Task for game 5660282098: judge each of its 12 chat lines (#0, #114, #128, #186, #206, #220, #221, #222, #252, #307, #308, #314). Output one JSON line per chat line, with "game": 5660282098.


Now output the JSON Lines for all 151 chat lines above, game by game, and nothing else.
