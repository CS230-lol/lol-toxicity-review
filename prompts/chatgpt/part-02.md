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

## Games in this message (5 games, 144 chat lines)

### Game 5659494125

Game: queue Solo. Roster:
P1 blue TOP Jax BRONZE I
P2 blue JUNGLE Ekko BRONZE I
P3 blue MIDDLE Aphelios BRONZE III
P4 blue BOTTOM Lucian BRONZE II
P5 blue UTILITY Swain BRONZE IV
P6 red TOP Sion BRONZE II
P7 red JUNGLE Rengar SILVER IV
P8 red MIDDLE Irelia SILVER IV
P9 red BOTTOM Ezreal IRON II
P10 red UTILITY Morgana SILVER II

Events:
00:05 P7 purchased Oracle Lens
00:07 ping P2 (team): is on the way
00:08 ping P2 (team): is asking for assistance
00:09 ping P2 (team): is asking for assistance
00:10 ping P2 (team): is asking for assistance
00:22 ping P2 (team): is asking for assistance
00:23 ping P2 (team): is on the way
00:34 ping P2 (team): is asking for assistance
00:35 ping P2 (team): is on the way
00:36 ping P2 (team): is on the way
00:37 ping P2 (team): is on the way
00:40 ping P1 (team): is on the way
00:41 ping P6 (team): is on the way
00:41 ping P7 (team): has targeted P2 - (Ekko)
00:46 ping P6 (team): signals to all in
00:48 ping P1 (team): has targeted P6 - (Sion)
00:50 ping P8 (team): is on the way
00:51 ping P6 (team): signals to all in
00:54 kill P2 killed P6 (assist P1,P3; first blood)
00:55 ping P8 (team): is on the way
00:58 kill P6 killed P2 (assist P7)
00:59 ping P2 (team): signals that enemies are missing
01:00 ping P2 (team): signals that enemies are missing
01:08 share P3 (team): Ekko - Alive
01:19 ping P2 (team): signals that enemies are missing
01:21 ping P2 (team): signals that enemies are missing
01:34 ping P6 (team): is asking for assistance
01:58 ping P2 (team): is asking for assistance
01:59 ping P2 (team): is asking for assistance
02:00 ping P2 (team): is asking for assistance
02:01 ping P2 (team): is asking for assistance
02:02 ping P2 (team): is asking for assistance
02:03 ping P2 (team): is asking for assistance
02:03 share P3 (team): Ekko - Alive
02:08 ping P10 (team): signals enemy has vision here
02:09 ping P2 (team): is asking for assistance
02:10 ping P2 (team): is asking for assistance
02:11 ping P2 (team): is asking for assistance
02:12 ping P2 (team): is asking for assistance
02:17 ping P2 (team): is asking for assistance
02:18 ping P2 (team): is asking for assistance
02:19 ping P2 (team): is asking for assistance
02:48 ping P2 (team): is asking for assistance
02:49 ping P2 (team): is asking for assistance
02:49 kill P3 killed P8
02:50 ping P2 (team): is asking for assistance
02:53 ping P2 (team): is asking for assistance
02:54 ping P2 (team): is asking for assistance
02:55 ping P2 (team): is asking for assistance
02:56 ping P2 (team): is asking for assistance
02:57 ping P2 (team): is asking for assistance
02:58 ping P2 (team): is asking for assistance
03:03 ping P2 (team): is asking for assistance
03:05 ping P2 (team): is asking for assistance
03:06 ping P2 (team): is asking for assistance
03:07 ping P2 (team): is asking for assistance
03:08 ping P2 (team): is asking for assistance
03:09 ping P2 (team): is asking for assistance
03:10 ping P2 (team): is asking for assistance
03:11 ping P2 (team): is asking for assistance
03:15 ping P3 (team): signals that enemies are missing
03:26 ping P7 (team): signals that enemies are missing
03:26 ping P10 (team): signals enemy has vision here
03:48 ping P3 (team): signals to retreat
03:48 kill P10 killed P4 (assist P7,P9)
03:55 share P10 (team): Lucian used Flash
04:17 kill P1 killed P6
04:21 ping P4 (team): signals that enemies are missing
04:27 ping P4 (team): signals that enemies are missing
04:39 ping P4 (team): signals that enemies are missing
05:10 ping P7 (team): signals that enemies are missing
05:11 ping P7 (team): signals that enemies are missing
05:15 kill P8 killed P3
05:16 ping P7 (team): is on the way
05:17 ping P7 (team): is on the way
05:21 ping P7 (team): is on the way
05:22 ping P7 (team): is on the way
05:24 ping P2 (team): is on the way
05:25 ping P7 (team): is on the way
05:26 ping P7 (team): is on the way
05:26 share P7 (team): Sion - Alive
05:27 ping P2 (team): signals that enemies are missing
05:28 ping P1 (team): is asking for assistance
05:33 ping P2 (team): is asking for assistance
05:34 ping P2 (team): is asking for assistance
05:35 ping P2 (team): is asking for assistance
05:36 ping P2 (team): is asking for assistance
05:40 ping P2 (team): is asking for assistance
05:41 ping P2 (team): is asking for assistance
05:42 ping P2 (team): is asking for assistance
05:43 ping P2 (team): is asking for assistance
05:44 ping P2 (team): is asking for assistance
05:44 ping P7 (team): signals that enemies are missing
05:45 ping P7 (team): signals that enemies are missing
06:08 kill P1 killed P6
06:12 kill P6 killed P1 (assist P7)
06:14 ping P2 (team): signals that enemies are missing
06:18 ping P2 (team): is asking for assistance
06:19 kill P3 killed P8
06:20 ping P10 (team): signals enemy has vision here
06:22 ping P2 (team): is asking for assistance
06:23 ping P2 (team): is asking for assistance
06:23 share P3 (team): Irelia used R - Vanguard's Edge
06:24 ping P2 (team): is asking for assistance
06:25 ping P2 (team): is asking for assistance
06:36 ping P2 (team): is asking for assistance
06:37 ping P2 (team): is asking for assistance
06:39 ping P2 (team): is asking for assistance
06:39 ping P3 (team): signals to retreat
06:39 ping P2 (team): is asking for assistance
06:40 ping P2 (team): is asking for assistance
06:45 objective blue P2 took Ocean dragon (assist P4,P5)
07:26 ping P3 (team): signals that enemies are missing
07:29 kill P1 killed P6
07:56 ping P2 (team): wants to push forward
07:57 ping P2 (team): is asking for assistance
07:58 ping P2 (team): is asking for assistance
07:59 ping P2 (team): is asking for assistance
08:00 ping P2 (team): is asking for assistance
08:06 ping P2 (team): is on the way
08:07 ping P2 (team): is asking for assistance
08:08 ping P2 (team): is asking for assistance
08:09 ping P2 (team): is asking for assistance
08:10 share P6 (team): Voidgrubs - Alive
08:12 ping P7 (team): is on the way
08:15 ping P2 (team): is asking for assistance
08:16 ping P2 (team): is asking for assistance
08:18 ping P2 (team): is asking for assistance
08:19 ping P2 (team): is asking for assistance
08:20 ping P2 (team): is asking for assistance
08:21 ping P2 (team): is asking for assistance
08:22 ping P7 (team): is on the way
08:22 ping P2 (team): is asking for assistance
08:23 ping P2 (team): is asking for assistance
08:23 ping P3 (team): signals that enemies are missing
08:24 ping P2 (team): is asking for assistance
08:25 ping P3 (team): signals to retreat
08:27 ping P2 (team): is asking for assistance
08:28 ping P2 (team): is asking for assistance
08:41 ping P6 (team): is on the way
08:42 ping P2 (team): is asking for assistance
08:43 ping P2 (team): is asking for assistance
08:44 ping P2 (team): is asking for assistance
08:45 ping P2 (team): is on the way
08:46 ping P2 (team): is on the way
08:51 objective red P6 took Voidgrubs (assist P7,P10)
08:54 ping P4 (team): signals that enemies are missing
08:54 objective blue P2 took Voidgrubs (assist P5,P6,P7,P10)
08:56 kill P8 killed P3
08:58 objective red P7 took Voidgrubs (assist P2,P6,P10)
09:00 kill P7 killed P2 (assist P6,P10)
09:25 chat P2 [All] #151: FREE WIN FOR YOU NO TEAM
09:27 ping P2 (team): is asking for assistance
09:31 chat P2 [All] #153: MY TEAM BIG STUPID
09:33 ping P2 (team): is asking for assistance
09:34 ping P2 (team): is asking for assistance
09:35 ping P2 (team): is asking for assistance
09:37 ping P2 (team): is asking for assistance
09:38 ping P2 (team): is asking for assistance
09:40 ping P2 (team): is asking for assistance
09:40 kill P1 killed P6
09:41 ping P2 (team): is asking for assistance
09:42 ping P2 (team): is asking for assistance
09:43 ping P2 (team): is asking for assistance
09:44 ping P2 (team): is asking for assistance
09:45 ping P2 (team): is asking for assistance
09:46 ping P2 (team): is asking for assistance
09:46 ping P7 (team): is on the way
09:47 ping P2 (team): is asking for assistance
09:48 ping P2 (team): is asking for assistance
09:55 ping P7 (team): is on the way
09:56 ping P7 (team): is on the way
10:10 kill P7 killed P2 (assist P8)
10:12 ping P2 (team): is asking for assistance
10:13 ping P2 (team): is asking for assistance
10:14 ping P2 (team): is asking for assistance
10:15 ping P2 (team): is asking for assistance
10:16 ping P2 (team): is asking for assistance
10:17 chat P2 [All] #178: REPORT
10:20 chat P2 [All] #179: STUPID TEAM
10:29 chat P2 [All] #180: ENJOY +28 LP
10:33 chat P7 [All] #181: stay in ur jng and ur fine
10:33 chat P2 [All] #182: MY TEAM BIG STUPID
10:41 chat P6 [All] #183: 28?
10:42 chat P2 [All] #184: MY TEAM TRASH
10:51 share P10 (team): Infernal Drake - Spawning in 0:54
11:06 chat P2 [All] #186: SO MUCH EGO AND TRASH
11:08 ping P2 (team): is asking for assistance
11:09 ping P2 (team): is asking for vision
11:11 ping P2 (team): is asking for assistance
11:12 ping P2 (team): is asking for vision
11:13 ping P2 (team): is asking for assistance
11:14 ping P2 (team): is asking for assistance
11:15 kill P9 killed P5 (assist P10)
11:23 share P10 (team): Swain used R - Demonic Ascension
11:26 kill P1 killed P6
11:27 ping P2 (team): is on the way
11:28 ping P2 (team): is on the way
11:29 ping P7 (team): is on the way
11:31 ping P2 (team): is asking for assistance
11:43 ping P3 (team): signals to retreat
11:44 ping P3 (team): signals to retreat
11:45 kill P2 killed P10 (assist P4)
11:48 kill P7 killed P2 (assist P8,P9,P10)
11:52 chat P2 [All] #204: TEAM TRASH+}}}
12:07 ping P2 (team): is asking for assistance
12:08 ping P2 (team): is asking for assistance
12:11 chat P2 [All] #207: TEAM 0 IQ
12:13 ping P2 (team): is asking for assistance
12:14 ping P2 (team): is asking for assistance
12:15 ping P2 (team): is asking for assistance
12:16 ping P2 (team): is asking for assistance
12:17 ping P2 (team): is asking for assistance
12:23 objective blue P5 took Infernal dragon (stolen) (assist P7,P8,P9)
12:26 ping P10 (team): signals that enemies are missing
12:27 ping P10 (team): signals that enemies are missing
12:29 chat P2 [All] #216: NICE SMITE
12:38 system: [Party] P9 (Ezreal): Wait For Rengar Unleashed Smite - 35s
12:39 system: [Party] P9 (Ezreal): Wait For Rengar Unleashed Smite - 35s
12:46 ping P9 (team): signals to be cautious
12:47 ping P9 (team): signals to be cautious
12:52 share P10 (team): Wait For R - 15s
12:52 building red P6 destroyed blue top outer tower
12:56 ping P2 (team): is asking for assistance
12:57 ping P2 (team): is asking for assistance
12:58 ping P2 (team): is asking for assistance
13:00 ping P2 (team): is asking for assistance
13:00 ping P2 (team): has targeted the Blue Sentinel (65%)
13:01 ping P2 (team): is asking for assistance
13:04 ping P10 (team): signals to all in
13:05 ping P10 (team): signals to all in
13:06 ping P2 (team): is asking for assistance
13:07 ping P2 (team): is asking for assistance
13:08 ping P2 (team): is asking for assistance
13:19 ping P7 (team): signals to retreat
13:22 ping P2 (team): is asking for vision
13:23 ping P2 (team): is asking for vision
13:26 ping P7 (team): signals to retreat
13:32 kill P7 killed P3 (assist P8)
13:34 share P3 (team): Rengar used R - Thrill of the Hunt
13:39 kill P2 killed P10 (assist P4,P5)
13:42 share P10 (team): Lucian used Flash
13:43 share P10 (team): Lucian used R - The Culling
13:43 share P10 (team): Swain used R - Demonic Ascension
13:44 share P10 (team): Swain used R - Demonic Ascension
13:47 share P10 (team): Aphelios Flash
13:49 share P10 (team): Lucian used Flash
13:50 share P10 (team): Swain Flash
14:00 ping P10 (team): signals enemy has vision here
14:13 ping P2 (team): signals that enemies are missing
14:21 kill P8 killed P3
14:22 ping P2 (team): signals that enemies are missing
14:23 ping P2 (team): signals that enemies are missing
14:38 ping P7 (team): signals to all in
14:42 building red P8 destroyed blue mid outer tower
14:46 share P7 (team): Lucian - Alive
14:46 kill P1 killed P6
14:54 ping P7 (team): signals to all in
15:00 ping P2 (team): is asking for assistance
15:00 kill P7 killed P5 (assist P9,P10)
15:01 ping P2 (team): is asking for assistance
15:02 ping P2 (team): is asking for assistance
15:19 ping P7 (team): signals to retreat
15:36 ping P2 (team): is asking for assistance
15:37 ping P2 (team): is asking for assistance
15:37 ping P4 (team): signals that enemies are missing
15:38 ping P2 (team): is asking for assistance
15:39 ping P2 (team): is asking for assistance
15:40 ping P2 (team): is asking for assistance
15:41 kill P8 killed P3
15:47 chat P2 [All] #270: TEAM TRSH
15:52 share P6 (team): Rift Herald - Alive
15:57 ping P6 (team): is on the way
15:59 ping P2 (team): is on the way
16:00 ping P2 (team): signals to all in
16:01 ping P2 (team): wants to push forward
16:07 ping P6 (team): signals enemy has vision here
16:07 ping P1 (team): signals enemy has vision here
16:17 share P10 (team): Swain used Flash
16:25 kill P2 killed P8 (assist P5; shutdown of 3-kill streak)
16:32 ping P6 (team): is asking for assistance
16:38 ping P10 (team): signals enemy has vision here
16:43 ping P3 (team): is on the way
16:50 ping P2 (team): signals to all in
16:51 ping P2 (team): is asking for assistance
16:52 ping P2 (team): is asking for assistance
16:53 ping P2 (team): is asking for assistance
16:54 ping P2 (team): is asking for assistance
16:58 ping P6 (team): signals enemy has vision here
16:58 ping P1 (team): signals enemy has vision here
17:08 kill P7 killed P3 (assist P10)
17:15 kill P1 killed P10 (assist P2,P5)
17:17 share P10 (team): Ekko used Primal Smite
17:17 kill P10 killed P2 (assist P6)
17:18 share P10 (team): Ekko used Primal Smite
17:18 ping P2 (team): signals that enemies are missing
17:20 chat P2 [All] #296: REPORT TEAM
17:21 chat P2 [All] #297: TRASJ
17:24 kill P1 killed P6 (assist P2,P5; double kill)
17:28 ping P2 (team): signals that enemies are missing
17:29 ping P2 (team): signals enemy has vision here
17:29 ping P2 (team): signals that enemies are missing
17:30 ping P2 (team): signals that enemies are missing
17:30 kill P6 killed P1 (shutdown of 6-kill streak)
17:31 ping P2 (team): signals that enemies are missing
17:36 ping P2 (team): signals that enemies are missing
17:37 share P3 (team): Irelia used Flash
17:38 ping P7 (team): is on the way
17:38 chat P2 [All] #308: STUPID TEAM
17:38 share P3 (team): Irelia used Ignite
17:43 share P6 (team): Hextech Drake - Alive
17:45 ping P7 (team): is on the way
17:45 share P10 (team): Hextech Drake - Alive
17:48 share P7 (team): Ekko - Respawning in 2s
17:49 ping P10 (team): signals enemy has vision here
17:50 ping P2 (team): is asking for assistance
17:51 ping P2 (team): is asking for assistance
17:52 ping P2 (team): is asking for assistance
17:53 ping P2 (team): signals that enemies are missing
17:57 ping P2 (team): is asking for assistance
17:58 ping P2 (team): is asking for assistance
18:03 ping P9 (team): signals that enemies are missing
18:05 ping P2 (team): is asking for assistance
18:10 objective red P7 took Hextech dragon (assist P8)
18:11 kill P2 killed P10 (assist P4)
18:16 ping P8 (team): is asking for assistance
18:18 share P8 (team): @CampName@ - Spawning in @Timer@
18:21 ping P2 (team): is asking for assistance
18:21 ping P8 (team): is asking for assistance
18:22 ping P2 (team): is asking for assistance
18:22 ping P8 (team): is asking for assistance
18:23 ping P2 (team): is asking for assistance
18:24 share P8 (team): @CampName@ - Spawning in @Timer@
18:31 kill P2 killed P7 (shutdown of 6-kill streak)
18:33 ping P7 (team): signals that enemies are missing
18:33 building blue P4 destroyed red bot outer tower
18:41 ping P6 (team): is asking for assistance
18:43 ping P6 (team): signals to all in
18:45 ping P6 (team): is asking for assistance
18:57 kill P6 killed P3 (assist P8)
19:04 ping P2 (team): is on the way
19:05 ping P2 (team): is on the way
19:06 ping P2 (team): is on the way
19:07 ping P2 (team): is on the way
19:08 ping P2 (team): is on the way
19:08 objective red P8 took Herald (assist P6)
19:15 building blue P1 destroyed red top outer tower
19:18 ping P6 (team): signals that enemies are missing
19:19 ping P10 (team): signals enemy has vision here
19:30 kill P2 killed P6 (assist P1)
19:42 ping P1 (team): has targeted P7 - (Rengar)
19:51 share P10 (team): Lucian Flash
19:53 ping P2 (team): is asking for assistance
19:54 ping P2 (team): is asking for vision
19:55 ping P2 (team): is asking for assistance
19:56 ping P2 (team): is asking for assistance
19:59 ping P10 (team): signals enemy has vision here
20:01 kill P2 killed P7 (assist P1)
20:03 ping P10 (team): signals that enemies are missing
20:24 ping P4 (team): is on the way
20:37 ping P3 (team): signals to retreat
20:54 ping P2 (team): is on the way
20:55 ping P2 (team): is on the way
20:56 ping P2 (team): is on the way
20:57 ping P2 (team): is on the way
20:57 ping P2 (team): signals to all in
20:58 ping P2 (team): signals to all in
21:05 kill P5 killed P10 (assist P1,P2)
21:08 kill P1 killed P9 (assist P2,P4,P5)
21:10 ping P9 (team): signals that enemies are missing
21:10 share P10 (team): Swain used R - Demonflare
21:10 ping P9 (team): signals that enemies are missing
21:11 ping P9 (team): signals that enemies are missing
21:12 share P10 (team): Lucian Flash
21:13 share P10 (team): Swain Flash
21:15 share P10 (team): Aphelios Flash
21:15 share P10 (team): Ekko Flash
21:16 share P10 (team): Jax Flash
21:21 kill P7 killed P4 (assist P8)
21:23 building red P6 destroyed blue top inner tower
21:43 kill P1 killed P6 (assist P2)
22:09 ping P2 (team): is on the way
22:11 ping P4 (team): is on the way
22:11 ping P2 (team): is on the way
22:15 ping P2 (team): is on the way
22:16 ping P2 (team): signals to all in
22:17 ping P2 (team): is on the way
22:19 ping P2 (team): is on the way
22:20 ping P2 (team): is on the way
22:20 ping P2 (team): signals to all in
22:22 ping P2 (team): is asking for assistance
22:23 ping P2 (team): is asking for assistance
22:29 kill P4 killed P9 (assist P2,P3)
22:30 kill P1 killed P8 (assist P3)
22:35 ping P10 (team): signals that enemies are missing
22:35 kill P3 killed P7 (assist P2,P4)
22:36 ping P10 (team): signals that enemies are missing
22:36 ping P10 (team): is asking for vision
22:40 ping P6 (team): is defending the Outer Turret (Plating 2/5)
22:46 ping P10 (team): signals that enemies are missing
22:48 ping P2 (team): is asking for assistance
22:48 building blue P1 destroyed red mid outer tower
22:51 ping P2 (team): is asking for assistance
22:52 ping P2 (team): is asking for assistance
22:54 ping P2 (team): is asking for assistance
22:55 ping P2 (team): is asking for assistance
22:57 ping P10 (team): signals to retreat
23:06 ping P2 (team): is on the way
23:08 ping P4 (team): is asking for assistance
23:09 ping P2 (team): is asking for assistance
23:10 ping P2 (team): is asking for assistance
23:11 ping P1 (team): is on the way
23:13 ping P7 (team): signals to retreat
23:23 objective blue P5 took Hextech dragon (assist P2,P3,P4)
23:27 ping P2 (team): signals to all in
23:28 ping P4 (team): is on the way
23:40 ping P6 (team): is asking for assistance
23:41 ping P2 (team): signals to all in
23:44 ping P4 (team): is on the way
23:46 ping P6 (team): is asking for assistance
23:48 ping P10 (team): signals to all in
23:50 ping P2 (team): is asking for assistance
23:51 ping P2 (team): signals to all in
23:51 ping P2 (team): is asking for assistance
23:52 kill P1 killed P7
23:53 ping P7 (team): signals that enemies are missing
23:54 ping P2 (team): is asking for assistance
23:55 ping P10 (team): signals that enemies are missing
23:55 ping P2 (team): signals that enemies are missing
23:56 ping P2 (team): is on the way
23:57 ping P2 (team): is on the way
23:58 ping P2 (team): is on the way
23:58 kill P8 killed P1 (assist P6,P7; shutdown of 4-kill streak)
23:59 ping P2 (team): signals to all in
24:05 ping P2 (team): is asking for assistance
24:06 ping P2 (team): is asking for assistance
24:07 ping P2 (team): is asking for assistance
24:07 kill P3 killed P9
24:08 ping P2 (team): is asking for assistance
24:19 chat P9 [All] #439: fuckin rat
24:32 ping P10 (team): has targeted P2 - (Ekko)
24:33 kill P4 killed P10 (assist P2)
24:34 kill P8 killed P2 (assist P10; shutdown of 4-kill streak)
24:35 ping P2 (team): is asking for assistance
24:36 ping P2 (team): is asking for assistance
24:37 ping P2 (team): is asking for assistance
24:38 ping P2 (team): signals to all in
24:39 ping P2 (team): is asking for assistance
24:40 ping P2 (team): is asking for assistance
24:40 kill P5 killed P8 (assist P2,P4)
24:46 kill P6 killed P3
25:04 share P10 (team): Lucian used R - The Culling
25:04 share P10 (team): Ekko used R - Chronobreak
25:08 share P6 (team): Baron Nashor - Alive
25:20 ping P10 (team): is defending the Inner Turret (Plating 5/5)
25:21 ping P1 (team): signals that enemies are missing
25:22 ping P1 (team): signals that enemies are missing
25:24 ping P4 (team): has targeted the Inner Turret (Plating 5/5)
25:28 ping P6 (team): signals that enemies are missing
25:28 ping P6 (team): is asking for vision
25:30 P6 has hit a new milestone on Structures Destroyed: 280!
25:30 building red P6 destroyed blue bot outer tower
25:36 kill P1 killed P10 (assist P4,P5)
25:40 share P10 (team): Swain used R - Demonflare
25:45 ping P2 (team): is asking for assistance
25:45 kill P1 killed P9 (assist P5; double kill)
25:47 kill P7 killed P4 (assist P10)
25:57 kill P1 killed P8 (assist P5)
26:17 ping P2 (team): is on the way
26:18 ping P2 (team): is on the way
26:18 ping P10 (team): signals enemy has vision here
26:19 ping P2 (team): is on the way
26:30 ping P6 (team): is defending the Inner Turret (Plating 2/5)
26:46 ping P6 (team): signals enemy has vision here
26:53 ping P2 (team): signals that enemies are missing
26:56 ping P2 (team): signals to all in
26:56 ping P10 (team): signals enemy has vision here
26:57 ping P2 (team): is asking for assistance
26:57 ping P2 (team): signals to all in
26:58 ping P2 (team): signals to all in
26:59 ping P2 (team): is asking for assistance
27:00 ping P2 (team): is on the way
27:01 ping P2 (team): is on the way
27:07 ping P2 (team): is asking for assistance
27:17 kill P2 killed P6 (assist P1,P4,P5)
27:34 kill P8 killed P3
27:35 ping P10 (team): signals to retreat
27:36 ping P10 (team): has targeted the Inner Turret (Plating 1/5)
27:38 ping P6 (team): is asking for vision
27:44 ping P10 (team): signals enemy has vision here
27:50 kill P8 killed P2
27:51 ping P2 (team): signals that enemies are missing
27:52 P4 has hit a new milestone on Light 'em Up: 51!
27:52 ping P2 (team): signals that enemies are missing
27:52 kill P4 killed P8 (assist P2,P5)
27:53 ping P2 (team): signals that enemies are missing
27:56 kill P7 killed P4 (assist P8)
28:00 ping P2 (team): signals that enemies are missing
28:00 kill P9 killed P5 (assist P7,P8)
28:07 share P10 (team): Hextech Drake - Spawning in 0:16
28:08 share P10 (team): Hextech Drake - Spawning in 0:16
28:11 ping P7 (team): is on the way
28:12 building red P9 destroyed blue mid inner tower
28:14 building blue P1 destroyed red top inner tower
28:16 ping P7 (team): signals to retreat
28:17 ping P7 (team): is on the way
28:19 ping P2 (team): signals that enemies are missing
28:21 ping P2 (team): signals that enemies are missing
28:30 ping P2 (team): is asking for assistance
28:31 ping P2 (team): is asking for assistance
28:32 ping P2 (team): is asking for assistance
28:33 ping P2 (team): is asking for assistance
28:38 share P6 (team): Unleashed Teleport - Ready
28:39 ping P2 (team): is asking for assistance
28:40 ping P2 (team): is asking for assistance
28:41 ping P2 (team): is asking for assistance
28:43 ping P2 (team): is asking for assistance
28:44 ping P4 (team): is on the way
28:44 objective red P7 took Hextech dragon (assist P9)
29:00 ping P4 (team): is asking for assistance
29:15 share P10 (team): Ekko used Flash
29:36 kill P4 killed P6 (assist P2,P5)
29:39 ping P10 (team): signals to all in
29:41 ping P10 (team): signals to all in
29:43 building blue P1 destroyed red mid inner tower
29:54 kill P1 killed P10
29:59 kill P8 killed P1 (assist P9,P10; shutdown of 4-kill streak)
29:59 ping P2 (team): signals that enemies are missing
30:00 ping P2 (team): signals that enemies are missing
30:24 ping P2 (team): is asking for assistance
30:25 ping P4 (team): is on the way
30:27 ping P2 (team): is asking for assistance
30:30 ping P4 (team): is on the way
30:37 ping P7 (team): is on the way
30:49 ping P2 (team): signals that enemies are missing
30:51 ping P2 (team): is asking for assistance
30:54 ping P2 (team): is on the way
30:55 ping P2 (team): is asking for assistance
30:56 ping P2 (team): is asking for assistance
30:57 ping P2 (team): is asking for assistance
30:58 ping P2 (team): is asking for assistance
30:58 ping P1 (team): is on the way
30:58 ping P2 (team): is asking for assistance
30:58 ping P1 (team): is on the way
30:59 ping P2 (team): is asking for assistance
31:08 ping P6 (team): signals enemy has vision here
31:09 ping P6 (team): signals to all in
31:10 ping P1 (team): signals enemy has vision here
31:11 ping P7 (team): signals to all in
31:12 ping P7 (team): signals to all in
31:15 ping P1 (team): has targeted the Baron Nashor (99%)
31:21 ping P8 (team): is on the way
31:28 kill P9 killed P3 (assist P10)
31:29 kill P2 killed P6 (assist P1,P4,P5)
31:32 kill P4 killed P8 (assist P1,P2,P5)
31:42 ping P1 (team): has targeted the Baron Nashor (100%)
31:43 ping P2 (team): is on the way
31:43 ping P1 (team): has targeted the Baron Nashor (100%)
31:43 ping P2 (team): is on the way
31:44 ping P1 (team): has targeted the Baron Nashor (100%)
31:45 ping P2 (team): is on the way
31:46 ping P1 (team): is asking for vision
31:46 ping P2 (team): is on the way
31:46 ping P1 (team): is asking for vision
31:47 ping P1 (team): is asking for assistance
31:48 ping P1 (team): is asking for assistance
31:49 ping P1 (team): is asking for assistance
31:49 ping P4 (team): is on the way
31:50 ping P1 (team): is asking for assistance
31:57 ping P1 (team): has targeted the Baron Nashor (100%)
32:14 objective blue P2 took Baron (assist P1,P4,P5)
32:25 ping P2 (team): signals that enemies are missing
32:27 ping P4 (team): is asking for assistance
32:32 ping P10 (team): signals to retreat
32:35 ping P2 (team): is asking for assistance
32:38 ping P4 (team): is asking for assistance
32:42 ping P4 (team): is asking for assistance
32:49 share P10 (team): Hextech Drake - Spawning in 0:56
32:49 share P10 (team): Hextech Drake - Spawning in 0:55
32:51 ping P2 (team): is asking for assistance
32:57 kill P3 killed P6 (assist P1,P4,P5)
32:59 kill P6 killed P3
33:11 share P10 (team): Hextech Drake - Spawning in 0:33
33:22 ping P7 (team): signals that enemies are missing
33:23 ping P7 (team): is on the way
33:28 ping P2 (team): is asking for assistance
33:29 ping P2 (team): is asking for assistance
33:30 ping P2 (team): is asking for assistance
33:31 ping P2 (team): is asking for assistance
33:32 ping P2 (team): is asking for vision
33:32 ping P2 (team): is asking for assistance
33:32 P6 disconnected
33:35 P6 reconnected
33:37 ping P4 (team): is on the way
33:50 ping P6 (team): signals that enemies are missing
33:51 ping P6 (team): signals that enemies are missing
33:52 ping P10 (team): signals that enemies are missing
33:53 ping P10 (team): signals that enemies are missing
33:55 P5 has hit a new personal best on Epic Monsters Killed: 6!
33:55 objective blue P2 took Hextech dragon (assist P4,P5)
33:55 objective blue team claimed dragon soul
33:57 kill P1 killed P8
34:06 building blue minions destroyed red bot inner tower
34:07 kill P2 killed P10 (assist P4,P5)
34:11 share P10 (team): Ekko used Flash
34:11 share P10 (team): Swain used R - Demonic Ascension
34:21 ping P2 (team): is on the way
34:22 ping P2 (team): is on the way
34:23 ping P2 (team): is on the way
34:26 kill P6 killed P5 (assist P10)
34:30 ping P7 (team): signals to all in
34:31 ping P7 (team): signals that enemies are missing
34:33 ping P7 (team): is on the way
34:33 ping P2 (team): is asking for assistance
34:33 ping P7 (team): is on the way
34:41 kill P3 killed P6 (assist P2,P4)
34:42 kill P9 killed P4 (assist P6,P7)
34:43 P7 has hit a new milestone on Savage: 10,328!
34:43 kill P3 killed P7 (assist P2,P4; double kill)
34:54 kill P3 killed P9 (assist P2; shutdown of 3-kill streak)
34:56 ping P6 (team): signals that enemies are missing
34:57 ping P6 (team): signals that enemies are missing
34:58 system: [Party] P10 (Morgana): Rengar - Respawning in 43s
34:59 system: [Party] P10 (Morgana): Rengar - Respawning in 42s
35:11 building blue P1 destroyed red top base tower
35:43 ping P2 (team): is on the way
35:44 ping P2 (team): is on the way
35:45 ping P2 (team): is on the way
35:53 kill P2 killed P10 (assist P3)
35:54 ping P4 (team): is on the way
35:55 ping P10 (team): signals that enemies are missing
35:56 ping P10 (team): signals enemy has vision here
35:57 ping P10 (team): is asking for vision
35:57 ping P10 (team): signals enemy has vision here
35:58 ping P10 (team): signals that enemies are missing
35:59 ping P10 (team): signals that enemies are missing
36:01 share P10 (team): Ekko used R - Chronobreak
36:01 share P10 (team): Ekko used Primal Smite
36:05 ping P9 (team): signals that enemies are missing
36:05 kill P1 killed P7 (assist P2,P5)
36:06 ping P9 (team): signals that enemies are missing
36:07 ping P6 (team): signals that enemies are missing
36:07 ping P10 (team): signals that enemies are missing
36:08 ping P10 (team): signals that enemies are missing
36:16 ping P6 (team): has targeted P2 - (Ekko)
36:36 ping P2 (team): is on the way
36:37 ping P2 (team): is on the way
36:37 ping P2 (team): signals to all in
36:45 kill P3 killed P8 (assist P1)
36:53 ping P2 (team): is on the way
37:03 ping P2 (team): is on the way
37:04 ping P2 (team): is on the way
37:05 ping P2 (team): is asking for assistance
37:12 ping P2 (team): is asking for assistance
37:12 building red P6 destroyed blue top base tower
37:13 ping P2 (team): is asking for assistance
37:17 ping P4 (team): is on the way
37:17 ping P7 (team): signals that enemies are missing
37:17 building blue P1 destroyed red mid base tower
37:28 building red P6 destroyed blue top inhibitor
37:28 P4 has hit a new milestone on Ashes and Dust: 25!
37:28 kill P4 killed P6 (assist P2,P5)
37:46 ping P2 (team): is asking for assistance
37:47 ping P2 (team): has targeted the Inhibitor (100%)
37:48 ping P2 (team): has targeted the Inhibitor (100%)
37:51 ping P4 (team): is on the way
38:09 ping P2 (team): signals that enemies are missing
38:25 ping P2 (team): is on the way
38:26 ping P7 (team): signals that enemies are missing
38:28 ping P7 (team): signals that enemies are missing
38:28 ping P10 (team): signals that enemies are missing
38:31 ping P9 (team): signals to be cautious
38:42 share P3 (team): Sion Unleashed Teleport
38:47 building blue P2 destroyed red mid inhibitor
38:48 ping P2 (team): is asking for assistance
38:52 kill P8 killed P5 (assist P9,P10)
38:59 share P6 (team): Elder Dragon - Spawning in 0:57
39:00 share P6 (team): Elder Dragon - Spawning in 0:56
39:00 P2 has hit a new milestone on Structures Destroyed: 745!
39:00 building blue P2 destroyed red top inhibitor
39:04 ping P2 (team): is asking for assistance
39:05 kill P4 killed P10 (assist P2,P5)
39:07 building red P6 destroyed blue bot inner tower
39:07 kill P4 killed P8 (assist P2,P5; double kill)
39:08 kill P4 killed P9 (assist P2,P5; triple kill)
39:09 ping P10 (team): signals that enemies are missing
39:10 kill P7 killed P2 (assist P8,P10; shutdown of 3-kill streak)
39:12 ping P2 (team): signals to all in
39:12 ping P2 (team): is asking for assistance
39:12 kill P4 killed P7 (assist P2; quadra kill)
39:13 ping P7 (team): signals that enemies are missing
39:14 ping P7 (team): signals that enemies are missing
39:14 ping P1 (team): is on the way
39:14 ping P7 (team): signals that enemies are missing
39:15 ping P1 (team): signals that enemies are missing
39:15 ping P1 (team): is on the way
39:16 ping P2 (team): is asking for assistance
39:17 ping P2 (team): is asking for assistance
39:17 ping P3 (team): signals to retreat
39:18 ping P2 (team): is asking for assistance
39:20 share P10 (team): Ekko used Flash
39:21 share P10 (team): Ekko used R - Chronobreak
39:21 share P10 (team): Lucian used R - The Culling
39:22 share P10 (team): Swain used R - Demonic Ascension
39:22 ping P3 (team): is on the way
39:22 share P10 (team): Swain used R - Demonic Ascension
39:23 kill P6 killed P3 (shutdown of 4-kill streak)
39:24 chat P2 [All] #707: NOOBS
39:28 building blue P1 destroyed red mid nexus tower
39:32 building blue P4 destroyed red mid nexus tower
39:38 chat P1 [All] #710: gg
39:38 chat P7 [All] #711: team so disorganzied

Task for game 5659494125: judge each of its 21 chat lines (#151, #153, #178, #179, #180, #181, #182, #183, #184, #186, #204, #207, #216, #270, #296, #297, #308, #439, #707, #710, #711). Output one JSON line per chat line, with "game": 5659494125.


### Game 5658999531

Game: queue Solo. Roster:
P1 blue TOP Galio BRONZE IV
P2 blue JUNGLE Master Yi BRONZE IV
P3 blue MIDDLE Yone BRONZE IV
P4 blue BOTTOM Sivir IRON IV
P5 blue UTILITY Taric BRONZE IV
P6 red TOP Caitlyn IRON II
P7 red JUNGLE Cho'Gath BRONZE IV
P8 red MIDDLE Miss Fortune IRON II
P9 red BOTTOM Jinx IRON IV
P10 red UTILITY Leona BRONZE IV

Events:
00:03 chat P8 [All] #0: glhf <3
00:12 chat P4 [All] #1: glhf
00:13 P6 reconnected
00:19 chat P3 [All] #3: too
00:26 chat P3 [All] #4: but im little scare
00:32 chat P5 [All] #5: no fun allowed
00:35 chat P8 [All] #6: :c
00:39 chat P5 [All] #7: jk
01:29 kill P8 killed P3 (first blood)
01:34 chat P3 [All] #9: GGwp
01:41 chat P8 [All] #10: <3
01:47 P6 has hit a new milestone on Long Arm of the Law: 3,215!
01:52 ping P4 (team): is asking for vision
02:25 kill P6 killed P1
02:38 ping P10 (team): is asking for assistance
02:40 ping P10 (team): is asking for assistance
02:41 ping P10 (team): is asking for assistance
02:43 ping P10 (team): signals that enemies are missing
02:45 ping P4 (team): signals to be cautious
03:02 kill P8 killed P3
03:09 share P3 (team): Miss Fortune has a 120G bounty
03:38 kill P2 killed P8
04:05 ping P10 (team): signals that enemies are missing
04:07 ping P10 (team): signals that enemies are missing
04:14 ping P8 (team): signals that enemies are missing
04:15 ping P5 (team): is on the way
05:05 ping P7 (team): is asking for vision
05:13 ping P7 (team): signals that enemies are missing
05:15 ping P5 (team): is on the way
05:17 kill P8 killed P3
05:19 ping P7 (team): signals that enemies are missing
05:21 ping P7 (team): signals that enemies are missing
05:30 ping P7 (team): is asking for assistance
05:31 ping P7 (team): is on the way
05:37 ping P10 (team): is asking for assistance
05:38 ping P10 (team): is asking for assistance
05:48 ping P2 (team): is on the way
06:01 objective red P8 took Infernal dragon (assist P7)
06:05 ping P4 (team): signals to be cautious
06:05 ping P8 (team): is asking for assistance
06:10 kill P2 killed P8
06:12 share P8 (team): Master Yi used Flash
06:12 ping P3 (team): signals to all in
06:20 kill P2 killed P7 (assist P3)
06:48 kill P6 killed P1
07:12 ping P1 (team): has targeted P6 - (Caitlyn)
07:27 kill P8 killed P3
08:44 kill P6 killed P1
08:46 ping P1 (team): is asking for assistance
08:53 ping P7 (team): is on the way
08:55 chat P1 [All] #50: ganks would help
08:58 ping P4 (team): signals that enemies are missing
08:59 ping P4 (team): signals to be cautious
09:01 ping P7 (team): is asking for assistance
09:02 kill P2 killed P6 (shutdown of 3-kill streak)
09:02 P8 has hit a new milestone on 2-for-1 Specials: 1,440!
09:08 ping P7 (team): is asking for assistance
09:09 objective red P7 took Voidgrubs
09:10 ping P5 (team): signals that enemies are missing
09:11 ping P5 (team): signals that enemies are missing
09:13 ping P3 (team): signals to retreat
09:13 share P1 (team): R - Ready (In range: Yone)
09:13 ping P3 (team): signals to retreat
09:15 share P3 (team): Wait For R - 111s
09:17 share P3 (team): Wait For E - 13s
09:18 kill P7 killed P2 (assist P8; shutdown of 4-kill streak)
09:20 kill P1 killed P7 (assist P2)
09:30 kill P1 killed P8 (assist P3)
09:36 ping P4 (team): wants to push forward
09:46 ping P7 (team): is on the way
09:51 chat P1 [All] #70: np
09:53 chat P1 [All] #71: teamwork
09:59 ping P5 (team): signals that enemies are missing
10:09 ping P7 (team): is asking for assistance
10:11 ping P1 (team): is on the way
10:11 ping P3 (team): is on the way
10:12 ping P3 (team): is on the way
10:12 ping P3 (team): signals to retreat
10:14 ping P3 (team): signals to retreat
10:23 ping P10 (team): signals that enemies are missing
10:28 kill P6 killed P2 (assist P7)
10:31 kill P3 killed P7 (assist P1)
10:32 kill P1 killed P8 (assist P3)
10:33 kill P6 killed P1 (assist P8; double kill; shutdown of 3-kill streak)
10:37 kill P3 killed P6 (double kill)
10:50 kill P9 killed P5 (assist P10)
10:51 ping P7 (team): is on the way
10:55 objective blue P3 took Voidgrubs
11:01 kill P9 killed P4 (assist P10)
11:03 ping P7 (team): is on the way
11:04 ping P7 (team): is on the way
11:05 ping P7 (team): is on the way
11:10 ping P7 (team): is asking for assistance
11:13 objective blue P3 took Voidgrubs
11:14 ping P1 (team): is on the way
11:16 ping P10 (team): signals to retreat
11:16 ping P1 (team): is on the way
11:17 ping P7 (team): is on the way
11:18 ping P7 (team): is on the way
11:19 ping P10 (team): is asking for assistance
11:19 ping P7 (team): is on the way
11:21 ping P7 (team): has targeted P1 - (Galio)
11:23 kill P2 killed P9
11:27 ping P4 (team): is on the way
11:30 kill P2 killed P10 (assist P1; double kill)
11:34 ping P4 (team): is on the way
11:35 ping P10 (team): signals that enemies are missing
11:36 ping P10 (team): signals that enemies are missing
11:36 kill P1 killed P7 (assist P2)
11:37 ping P10 (team): signals that enemies are missing
11:40 ping P3 (team): signals that enemies are missing
11:41 ping P3 (team): signals that enemies are missing
11:41 ping P5 (team): is on the way
11:44 ping P7 (team): is asking for assistance
11:45 ping P7 (team): is asking for assistance
11:49 building red P6 destroyed blue top outer tower
11:52 share P7 (team): Master Yi - Alive
11:53 share P7 (team): Master Yi - Alive
11:53 objective blue P2 took Ocean dragon (assist P1,P5)
11:58 share P1 (team): R - Ready (In range: Master Yi, Yone, Taric)
12:02 ping P1 (team): is on the way
12:08 ping P3 (team): signals to retreat
12:12 ping P5 (team): signals that enemies are missing
12:14 ping P1 (team): is on the way
12:18 share P1 (team): R - Ready (In range: No Targets)
12:37 ping P7 (team): signals to be cautious
12:38 ping P7 (team): signals to be cautious
12:38 ping P1 (team): wants to push forward
12:38 ping P7 (team): signals to be cautious
12:39 ping P7 (team): signals to be cautious
12:44 ping P7 (team): is on the way
12:44 ping P5 (team): signals that enemies are missing
12:45 ping P7 (team): is on the way
12:45 ping P7 (team): is asking for assistance
12:45 ping P7 (team): has targeted P2 - (Master Yi)
12:46 ping P4 (team): signals that enemies are missing
12:46 ping P7 (team): has targeted P2 - (Master Yi)
12:47 ping P7 (team): has targeted P2 - (Master Yi)
12:48 ping P7 (team): is on the way
12:52 ping P1 (team): is on the way
12:54 ping P7 (team): is asking for assistance
12:56 ping P7 (team): signals to all in
12:56 ping P7 (team): is asking for assistance
12:57 ping P7 (team): is asking for assistance
12:58 ping P10 (team): has targeted P2 - (Master Yi)
12:58 kill P5 killed P10 (assist P2)
12:59 ping P10 (team): has targeted P2 - (Master Yi)
13:02 kill P2 killed P9 (assist P4,P5)
13:03 building red P6 destroyed blue top inner tower
13:06 kill minions/turret killed P4
13:09 ping P7 (team): has targeted P2 - (Master Yi)
13:12 ping P1 (team): is asking for assistance
13:14 building red P8 destroyed blue mid outer tower
13:15 kill P7 killed P2 (shutdown of 3-kill streak)
13:17 share P1 (team): R - Ready (In range: Yone)
13:18 ping P1 (team): is on the way
13:25 kill P6 killed P1
13:26 kill P1 killed P6 (assist P3)
14:02 ping P7 (team): signals that enemies are missing
14:06 ping P5 (team): signals that enemies are missing
14:09 ping P7 (team): signals that enemies are missing
14:15 ping P6 (team): has targeted P4 - (Sivir)
14:18 ping P6 (team): has targeted P4 - (Sivir)
14:26 kill P6 killed P4 (assist P10)
14:29 kill P6 killed P5 (assist P10; double kill)
14:40 ping P5 (team): signals that enemies are missing
14:43 ping P7 (team): is on the way
14:50 kill P2 killed P8
14:57 ping P4 (team): is on the way
14:58 ping P4 (team): is on the way
15:00 building red P9 destroyed blue bot outer tower
15:00 ping P4 (team): signals to be cautious
15:04 kill P3 killed P7
15:15 ping P1 (team): is on the way
15:19 ping P10 (team): signals to retreat
15:28 share P1 (team): R - 6s
15:34 ping P8 (team): signals to retreat
15:35 ping P8 (team): signals to retreat
15:35 ping P7 (team): is on the way
15:35 share P1 (team): R - Ready (In range: Sivir, Taric)
15:44 ping P8 (team): is on the way
15:48 kill P1 killed P6 (assist P4,P5)
15:50 objective blue P2 took Herald (assist P3)
15:53 P10 has hit a new milestone on Solar Smackdowns: 245!
15:53 kill P8 killed P4 (assist P6,P9,P10)
15:54 kill P10 killed P5 (assist P6,P8,P9)
16:00 kill P9 killed P1 (assist P6,P8,P10)
16:03 ping P6 (team): has targeted the Inner Turret (Plating 5/5)
16:19 building blue P3 destroyed red top outer tower
16:25 building red P8 destroyed blue bot inner tower
16:26 ping P5 (team): signals to be cautious
16:27 ping P5 (team): signals to be cautious
16:30 ping P7 (team): is on the way
16:31 ping P7 (team): has targeted the Rift Herald (12%)
16:42 kill P7 killed P2
16:48 ping P10 (team): is on the way
16:49 ping P10 (team): is on the way
16:51 share P10 (team): Master Yi - Respawning in 30s
16:55 ping P7 (team): is on the way
17:01 ping P7 (team): is on the way
17:05 kill P3 killed P6
17:16 kill P9 killed P4 (assist P7,P8,P10)
17:19 ping P7 (team): signals everyone to back away from P5 - (Taric)
17:19 kill P9 killed P5 (assist P7,P8,P10; double kill)
17:20 kill P8 killed P1 (assist P9,P10)
17:23 ping P7 (team): is on the way
17:31 ping P10 (team): is on the way
17:36 objective red P7 took Cloud dragon (assist P8,P10)
17:49 ping P10 (team): signals that enemies are missing
17:56 kill P2 killed P8
18:00 ping P3 (team): signals to retreat
18:04 ping P3 (team): signals to retreat
18:05 ping P3 (team): signals to retreat
18:06 ping P3 (team): is asking for vision
18:18 kill P6 killed P3 (assist P10; shutdown of 4-kill streak)
18:22 kill P6 killed P1 (assist P10; double kill)
18:36 building blue P4 destroyed red mid outer tower
18:44 ping P5 (team): signals to be cautious
18:47 ping P3 (team): signals to retreat
18:48 ping P3 (team): signals to retreat
18:49 ping P4 (team): signals to be cautious
18:49 ping P3 (team): signals to retreat
18:50 ping P3 (team): signals to retreat
18:53 ping P10 (team): signals that enemies are missing
18:54 ping P8 (team): signals to retreat
18:55 ping P7 (team): signals to be cautious
18:56 ping P7 (team): signals to be cautious
19:07 ping P7 (team): is on the way
19:18 kill P4 killed P9 (assist P5; shutdown of 3-kill streak)
19:19 kill P2 killed P8 (assist P4,P5)
19:20 ping P10 (team): has targeted P2 - (Master Yi)
19:23 kill P3 killed P6
19:24 kill P2 killed P10 (assist P4,P5; double kill)
19:28 kill P2 killed P7 (assist P4,P5; triple kill)
19:58 P3 has hit a new milestone on Structures Destroyed: 45!
19:58 building blue P3 destroyed red top inner tower
20:05 ping P7 (team): is on the way
20:05 building blue P5 destroyed red mid inner tower
20:09 ping P2 (team): signals to retreat
20:10 ping P2 (team): signals to retreat
20:11 ping P7 (team): is on the way
20:11 kill P3 killed P8 (assist P1)
20:12 ping P5 (team): signals P4 - (Sivir) to fall back
20:13 ping P7 (team): is on the way
20:14 ping P5 (team): signals P4 - (Sivir) to fall back
20:18 ping P3 (team): signals to retreat
20:48 share P1 (team): R - Ready (In range: Sivir, Yone)
20:52 ping P3 (team): is on the way
20:54 ping P3 (team): is on the way
20:54 ping P1 (team): is on the way
20:54 ping P3 (team): is on the way
20:54 ping P1 (team): is on the way
20:58 ping P8 (team): is on the way
20:59 ping P7 (team): signals to be cautious
21:01 ping P10 (team): signals to retreat
21:02 ping P10 (team): signals to retreat
21:04 ping P10 (team): signals enemy has vision here
21:08 kill P4 killed P7 (assist P1,P3,P5)
21:11 kill P4 killed P10 (assist P1,P3,P5; double kill)
21:12 kill P6 killed P5 (assist P8,P9,P10)
21:12 kill P4 killed P8 (assist P3,P5; triple kill)
21:13 kill P6 killed P1 (assist P7,P8,P9,P10; double kill)
21:13 building blue P2 destroyed red bot outer tower
21:14 kill P3 killed P9 (assist P1,P4,P5)
21:17 kill P4 killed P6 (assist P3,P5; quadra kill)
21:27 share P3 (team): Master Yi has a 627G bounty
21:27 P6 disconnected
21:27 P6 reconnected
21:27 share P3 (team): Yone has a 415G bounty
21:43 building blue P2 destroyed red bot inner tower
21:55 ping P7 (team): is on the way
21:59 ping P5 (team): is on the way
22:03 ping P7 (team): is asking for assistance
22:04 ping P8 (team): signals to retreat
22:07 kill P2 killed P8
22:11 kill P7 killed P2 (assist P8; shutdown of 5-kill streak)
22:17 share P1 (team): Cloud Drake - Spawning in 0:20
22:29 ping P1 (team): is on the way
22:29 ping P7 (team): is on the way
22:30 ping P7 (team): is on the way
22:31 ping P7 (team): is on the way
22:32 ping P7 (team): is on the way
22:33 ping P1 (team): is asking for assistance
22:33 ping P7 (team): is on the way
22:41 ping P5 (team): signals to be cautious
22:43 kill P3 killed P10
22:49 kill P1 killed P7 (assist P3,P5)
22:55 ping P10 (team): signals that enemies are missing
22:57 ping P10 (team): signals that enemies are missing
22:57 ping P3 (team): signals to retreat
22:57 ping P10 (team): is asking for assistance
23:07 kill P3 killed P8
23:07 objective blue P5 took Cloud dragon (assist P1,P4)
23:13 P3 disconnected
23:16 ping P7 (team): has targeted the Inhibitor Turret (Plating 5/5)
23:21 P3 reconnected
23:36 kill P6 killed P4 (shutdown of 5-kill streak)
23:36 kill P2 killed P6 (assist P4)
23:38 ping P7 (team): is on the way
23:44 ping P5 (team): is on the way
23:50 kill P2 killed P10
23:50 kill P7 killed P2 (assist P10)
24:14 ping P5 (team): signals to be cautious
24:21 kill P3 killed P9 (assist P5)
24:23 P3 has hit a new milestone on Takedowns: 215!
24:23 kill P3 killed P8 (assist P5; double kill)
24:28 ping P4 (team): is on the way
24:29 ping P4 (team): is on the way
24:57 ping P5 (team): signals everyone to fall back from the Inhibitor Turret
25:00 ping P5 (team): is on the way
25:11 ping P7 (team): is asking for assistance
25:14 share P1 (team): R - Ready (In range: Master Yi)
25:28 share P3 (team): Wait For R - 23s
25:43 ping P5 (team): is on the way
25:46 ping P10 (team): has targeted P3 - (Yone)
25:47 share P3 (team): Wait For R - 4s
25:52 kill P3 killed P8 (assist P1)
25:58 kill P1 killed P10 (assist P3)
26:06 chat P10 [All] #318: gg
26:08 ping P2 (team): is asking for assistance
26:17 chat P2 [All] #320: ff i gotta go to the doc
26:31 chat P2 [All] #321: foot injury
26:37 objective blue P2 took Baron (assist P4,P5)
26:47 chat P10 [All] #323: i got to go to work. meeting a tequila rep
26:56 kill P6 killed P2
27:09 ping P3 (team): wants to push forward
27:10 ping P3 (team): signals to retreat
27:10 ping P10 (team): has targeted P4 - (Sivir)
27:11 ping P3 (team): signals to retreat
27:21 kill P7 killed P4 (assist P8,P10)
27:31 kill P3 killed P8 (assist P1,P4,P5)
27:34 kill P3 killed P7 (assist P1,P5; double kill)
27:37 kill P3 killed P10 (assist P1,P5; triple kill)
27:37 kill P6 killed P5 (assist P7,P8)
27:39 ping P5 (team): is on the way
27:40 ping P5 (team): is on the way
27:41 ping P5 (team): signals that enemies are missing
27:42 ping P5 (team): signals that enemies are missing
27:47 chat P10 [All] #338: end pls
27:48 kill P3 killed P6 (assist P1,P5)
27:52 ping P6 (team): has targeted P1 - (Galio)
28:17 share P10 (team): Jinx - Alive
28:17 building blue P3 destroyed red mid base tower
28:19 objective blue P2 took Cloud dragon
28:34 ping P7 (team): has targeted P2 - (Master Yi)
28:35 ping P7 (team): has targeted P2 - (Master Yi)
28:39 ping P5 (team): is on the way
28:44 ping P7 (team): is on the way
28:51 kill P2 killed P10 (assist P1)
28:53 kill P2 killed P8 (assist P1,P5; double kill)
28:55 kill P2 killed P7 (assist P1,P5; triple kill)
29:05 building blue P4 destroyed red top base tower
29:08 kill P6 killed P2 (assist P7; shutdown of 3-kill streak)
29:09 ping P1 (team): is on the way
29:20 kill P6 killed P4
29:21 kill P3 killed P9 (assist P5)
29:26 building blue P3 destroyed red mid inhibitor
29:27 building blue P4 destroyed red top inhibitor
29:27 kill P1 killed P6 (assist P3,P4,P5)
29:30 chat P7 [All] #359: GG
29:41 building blue P5 destroyed red mid nexus tower
29:44 chat P1 [All] #361: why so many adc?
29:45 kill P3 killed P8 (assist P5)
29:48 building blue P1 destroyed red mid nexus tower
29:54 announcement: Objective Bounties are available soon
30:00 kill P7 killed P3 (assist P8,P10; shutdown of 14-kill streak)
30:04 share P3 (team): Leona used R - Solar Flare
30:04 share P3 (team): Leona used Ignite
30:05 share P3 (team): Miss Fortune used Ignite
30:05 share P3 (team): Miss Fortune used Flash
30:06 share P3 (team): Cho'Gath used R - Feast
30:12 chat P3 [All] #371: ggwp
30:19 chat P7 [All] #372: GG
30:20 chat P10 [All] #373: idk
30:21 chat P3 [All] #374: NIce
30:21 chat P5 [All] #375: gg

Task for game 5658999531: judge each of its 24 chat lines (#0, #1, #3, #4, #5, #6, #7, #9, #10, #50, #70, #71, #318, #320, #321, #323, #338, #359, #361, #371, #372, #373, #374, #375). Output one JSON line per chat line, with "game": 5658999531.


### Game 5659792621

Game: queue Solo. Roster:
P1 blue TOP Riven SILVER IV
P2 blue JUNGLE Viego BRONZE II
P3 blue MIDDLE Syndra GOLD IV
P4 blue BOTTOM Jinx BRONZE III
P5 blue UTILITY Leona BRONZE IV
P6 red TOP Renekton SILVER IV
P7 red JUNGLE Amumu BRONZE III
P8 red MIDDLE Irelia BRONZE I
P9 red BOTTOM Jhin IRON III
P10 red UTILITY Thresh SILVER II

Events:
00:10 chat P8 [All] #0: what rank's ur main jinx
00:16 chat P5 [All] #1: IRON 2
00:21 chat P8 [All] #2: lmao
00:24 chat P6 [All] #3: this is my main
00:25 chat P6 [All] #4: am i bad?
00:32 chat P4 [All] #5: why do you assume this isnt my main sir
00:34 chat P7 [All] #6: you guys wanna kiss
00:36 chat P8 [All] #7: 1800 dpm average
00:39 chat P4 [All] #8: iron 3
00:40 chat P8 [All] #9: only 4 games total
00:45 chat P6 [All] #10: Whats a DPM?
00:45 chat P4 [All] #11: is that good ahahahaha
00:46 chat P6 [All] #12: i know DP\
02:11 ping P5 (team): signals to retreat
02:17 ping P5 (team): is asking for assistance
02:19 ping P5 (team): signals to all in
02:33 ping P5 (team): is on the way
02:35 kill P1 killed P6 (first blood)
02:39 chat P6 [All] #18: tower op
03:15 ping P10 (team): signals enemy has vision here
03:25 kill P6 killed P1
03:36 ping P8 (team): signals to be cautious
03:37 ping P8 (team): signals to be cautious
03:43 ping P5 (team): is on the way
03:50 ping P8 (team): is on the way
03:54 ping P7 (team): signals that enemies are missing
03:55 ping P7 (team): signals that enemies are missing
03:57 share P8 (team): Syndra Teleport
03:58 ping P8 (team): is asking for assistance
04:00 ping P8 (team): is on the way
04:18 ping P5 (team): signals to retreat
04:44 ping P8 (team): signals to be cautious
04:49 kill P7 killed P4 (assist P9,P10)
04:56 kill P7 killed P5 (double kill)
05:10 kill P6 killed P1
05:12 kill P1 killed P6
05:49 share P8 (team): R - Ready
05:55 ping P8 (team): signals that enemies are missing
05:56 ping P8 (team): signals that enemies are missing
06:13 ping P8 (team): signals to be cautious
06:14 ping P8 (team): signals to be cautious
06:15 ping P8 (team): signals to be cautious
06:18 ping P10 (team): signals enemy has vision here
06:35 kill P7 killed P2 (assist P8)
06:36 kill P7 killed P3 (assist P8; double kill)
07:01 kill P9 killed P5 (assist P10)
07:18 ping P3 (team): signals that enemies are missing
07:23 ping P8 (team): signals everyone to back away from P3 - (Syndra)
07:24 ping P3 (team): signals that enemies are missing
07:26 share P1 (team): Ping is 129 ms
07:30 share P2 (team): Ping is 100 ms
07:44 ping P8 (team): signals that enemies are missing
07:45 ping P8 (team): signals that enemies are missing
07:48 ping P8 (team): signals to be cautious
07:49 ping P8 (team): signals to be cautious
07:55 ping P4 (team): has targeted P9 - (Jhin)
07:55 ping P3 (team): signals that enemies are missing
08:06 ping P10 (team): signals enemy has vision here
08:10 ping P7 (team): is asking for assistance
08:12 ping P8 (team): is on the way
08:13 ping P8 (team): is on the way
08:15 ping P5 (team): is on the way
08:16 ping P5 (team): is on the way
08:18 ping P3 (team): is asking for assistance
08:25 kill P2 killed P7 (assist P3,P4,P5; shutdown of 4-kill streak)
08:32 kill P4 killed P10 (assist P2,P5)
08:33 kill P1 killed P6
08:35 kill P2 killed P8 (assist P3,P4,P5)
08:37 kill P9 killed P2 (assist P7,P8,P10)
08:43 share P1 (team): Ping is 20 ms
08:43 kill P4 killed P9 (assist P2,P5)
09:00 chat P1 [All] #71: yo reg are you causing my lag spikes wtf
09:12 chat P8 [All] #72: idk how u have 3 solos vs renek
09:20 chat P1 [All] #73: hes terrible
09:24 chat P6 [All] #74: yeah i was slamming Q
09:33 chat P6 [All] #75: and im not good
09:33 ping P5 (team): signals that enemies are missing
09:34 ping P10 (team): signals enemy has vision here
09:36 chat P6 [All] #78: we are bronze
09:40 chat P5 [All] #79: we are not bronze
09:42 chat P5 [All] #80: we are iron
09:59 chat P6 [All] #81: well im bronze
10:03 chat P6 [All] #82: so ur low iron?
10:04 objective blue P2 took Voidgrubs
10:06 chat P5 [All] #84: unranked
10:11 objective blue P2 took Voidgrubs
10:16 ping P4 (team): is asking for assistance
10:16 objective blue P2 took Voidgrubs
10:21 ping P2 (team): is on the way
10:23 kill P1 killed P6
10:24 ping P5 (team): signals enemy has vision here
10:27 ping P8 (team): signals everyone to back away from P2 - (Viego)
10:34 ping P5 (team): is on the way
10:37 chat P6 [All] #93: whats that mean?
10:38 ping P7 (team): is asking for assistance
10:39 ping P5 (team): is on the way
10:40 ping P5 (team): is on the way
10:44 ping P8 (team): is on the way
10:47 ping P2 (team): is on the way
10:47 ping P8 (team): is on the way
10:48 ping P2 (team): is on the way
10:48 ping P5 (team): is on the way
10:48 ping P2 (team): is on the way
10:49 ping P5 (team): is on the way
10:53 ping P3 (team): is asking for vision
10:59 kill P7 killed P2 (assist P9,P10)
11:07 kill P4 killed P8 (assist P5)
11:11 kill P4 killed P7 (assist P3,P5; double kill)
11:13 ping P5 (team): is on the way
11:15 chat P8 [All] #109: 8 FUCKING SECONDS
11:15 share P5 (team): Viego - Respawning in 9s
11:18 chat P8 [All] #111: holy fucking cc
11:22 chat P5 [All] #112: cc
11:23 share P8 (team): Leona used R - Solar Flare
11:23 share P8 (team): Leona used Flash
11:24 share P8 (team): Jinx used Flash
11:30 chat P8 [All] #116: fuck you
11:30 chat P5 [All] #117: this is the state of league
11:51 ping P5 (team): is on the way
11:56 chat P8 [All] #119: that was beyond fucking stupid
11:56 kill P4 killed P10 (assist P5)
12:13 P2 has hit a new milestone on Takedowns: 90!
12:13 kill P9 killed P4 (shutdown of 5-kill streak)
12:13 kill P2 killed P9 (assist P4,P5)
12:19 ping P5 (team): is on the way
12:27 kill P1 killed P6
12:28 ping P5 (team): is on the way
12:29 ping P5 (team): is on the way
12:30 chat P6 [All] #128: gtfo
12:31 chat P6 [All] #129: lmfao
12:52 ping P5 (team): signals that enemies are missing
12:53 ping P5 (team): signals enemy has vision here
12:56 share P8 (team): Syndra used Flash
12:56 kill P2 killed P10
12:59 chat P8 [All] #134: nice flash
13:02 ping P8 (team): signals to be cautious
13:02 chat P1 [All] #136: could never be your fault right, games busted
13:04 share P10 (team): Viego used Unleashed Smite
13:04 share P10 (team): Viego used R - Heartbreaker
13:07 chat P6 [All] #139: i mean i dove
13:08 ping P7 (team): signals that enemies are missing
13:11 chat P6 [All] #141: thought ud die
13:12 ping P10 (team): signals enemy has vision here
13:13 chat P6 [All] #143: def my fault lol
13:20 ping P4 (team): signals that enemies are missing
13:21 ping P4 (team): signals that enemies are missing
13:22 ping P4 (team): signals that enemies are missing
13:27 ping P10 (team): signals enemy has vision here
13:37 ping P7 (team): is on the way
13:53 share P2 (team): Dragon - Alive
14:26 ping P10 (team): signals enemy has vision here
14:33 ping P2 (team): is on the way
14:39 ping P3 (team): is on the way
14:40 ping P8 (team): is on the way
14:40 ping P7 (team): is on the way
14:43 ping P4 (team): is asking for vision
14:46 ping P5 (team): is on the way
14:47 P2 has hit a new milestone on Epic Monsters Killed: 13!
14:47 ping P10 (team): signals enemy has vision here
14:47 objective blue P2 took Infernal dragon (assist P3,P4)
14:50 ping P2 (team): is on the way
14:53 ping P3 (team): signals to retreat
14:59 kill P2 killed P10 (assist P5)
15:00 ping P8 (team): is on the way
15:00 ping P3 (team): signals to retreat
15:01 share P10 (team): Thresh used Primal Smite
15:01 share P10 (team): Leona used R - Solar Flare
15:02 share P10 (team): Thresh used Primal Smite
15:03 ping P3 (team): signals that enemies are missing
15:06 ping P2 (team): is asking for assistance
15:10 kill P1 killed P6
15:13 chat P6 [All] #171: bro
15:13 kill P1 killed P8 (double kill)
15:14 chat P6 [All] #173: lol
15:15 kill P2 killed P9 (assist P4,P5)
15:16 chat P8 [All] #175: insane
15:17 chat P8 [All] #176: ggf
15:25 share P8 (team): Riven has a 427G bounty
15:34 building blue P4 destroyed red bot outer tower
16:00 ping P3 (team): signals to all in
16:01 ping P3 (team): is on the way
16:01 kill P7 killed P1 (shutdown of 6-kill streak)
16:07 ping P5 (team): signals that enemies are missing
16:12 ping P5 (team): is on the way
16:14 announcement: Objective Bounties are available soon
16:16 ping P5 (team): has targeted the Rift Herald (98%) with a %i:bigbounty% 940G bounty
16:16 ping P7 (team): is asking for assistance
16:16 ping P2 (team): is on the way
16:17 ping P7 (team): is asking for assistance
16:17 ping P2 (team): is on the way
16:17 ping P7 (team): is asking for assistance
16:18 ping P5 (team): is on the way
16:19 ping P10 (team): is on the way
16:19 ping P2 (team): is on the way
16:26 kill P5 killed P7 (assist P2,P4)
16:35 kill P4 killed P10 (assist P2,P5)
16:41 kill P2 killed P8 (assist P4,P5)
16:46 ping P5 (team): wants to push forward
16:47 ping P5 (team): wants to push forward
16:54 building blue P2 destroyed red mid outer tower
17:02 chat P6 [All] #200: these kids know what DP is
17:05 chat P6 [All] #201: in bronze
17:07 chat P6 [All] #202: lol
17:08 building blue P4 destroyed red mid inner tower
17:10 chat P6 [All] #204: fuck yall doin here
17:12 ping P5 (team): signals to retreat
17:12 chat P3 [All] #206: dick pick?
17:14 ping P5 (team): is on the way
17:15 ping P5 (team): is on the way
17:16 ping P5 (team): is on the way
17:17 ping P5 (team): is on the way
17:20 building blue P1 destroyed red top outer tower
17:25 ping P2 (team): is on the way
17:28 ping P2 (team): is on the way
17:28 chat P6 [All] #214: i dunno yall talking about peoples DP
17:29 ping P5 (team): is on the way
17:32 chat P6 [All] #216: the fuck si that
17:41 ping P5 (team): is on the way
17:42 kill P2 killed P7 (assist P1)
17:47 chat P6 [All] #219: why u so low rank?
17:53 ping P5 (team): is on the way
17:55 ping P5 (team): is on the way
18:02 chat P2 [All] #222: knowing a word doesn't equal being challenger renekton
18:11 objective blue P2 took Herald
18:16 kill P6 killed P5 (assist P8,P10)
18:20 kill P6 killed P1 (assist P8; double kill)
18:36 chat P6 [All] #226: knowing its implication
18:39 chat P6 [All] #227: means u should be higher
18:40 chat P6 [All] #228: lol
18:45 chat P6 [All] #229: what is dp
18:55 chat P6 [All] #230: damage per minute?
18:59 chat P6 [All] #231: the fuck is that
19:04 chat P6 [All] #232: isnt it dps?
19:06 kill P3 killed P9
19:09 chat P4 [All] #234: 0.0
19:09 ping P10 (team): is on the way
19:10 chat P3 [All] #236: ?????
19:13 chat P3 [All] #237: is this guy slow
19:18 ping P5 (team): signals that enemies are missing
19:19 ping P5 (team): signals that enemies are missing
19:21 ping P5 (team): signals enemy has vision here
19:22 chat P6 [All] #241: so wtf is dpm?
19:24 kill P7 killed P3 (assist P10)
19:33 chat P3 [All] #243: damage per minute
19:34 chat P3 [All] #244: thats it
19:35 chat P7 [All] #245: genuinly did not mean to ult
19:36 ping P2 (team): is asking for assistance
19:37 chat P6 [All] #247: lmfao what?
19:39 kill P1 killed P8 (assist P5)
19:40 chat P7 [All] #249: lmao
19:42 ping P2 (team): is asking for assistance
19:45 ping P5 (team): is on the way
19:45 system: [Party] P9 (Jhin): Irelia - Respawning in 30s
19:46 chat P6 [All] #253: its DPS
19:49 share P4 (team): Mountain Drake - Alive
19:50 chat P6 [All] #255: who the fuck measures by minute
19:52 ping P4 (team): is asking for assistance
19:52 ping P5 (team): is on the way
19:53 ping P4 (team): is asking for assistance
19:53 ping P5 (team): is on the way
19:53 ping P4 (team): is asking for assistance
19:55 ping P5 (team): is asking for assistance
19:56 ping P5 (team): signals that enemies are missing
20:01 chat P3 [All] #263: league is a minute game
20:01 ping P2 (team): is on the way
20:03 chat P3 [All] #265: second doesnt matter
20:03 kill P4 killed P7
20:07 kill P4 killed P10 (assist P2,P5; double kill)
20:07 ping P7 (team): signals to be cautious
20:08 ping P7 (team): signals to be cautious
20:09 ping P5 (team): signals that enemies are missing
20:13 ping P5 (team): is on the way
20:15 ping P3 (team): is on the way
20:17 chat P6 [All] #273: yo
20:17 chat P8 [All] #274: this is why you got solo'd by riven 5x as her hardest counter
20:19 chat P6 [All] #275: yall
20:19 chat P8 [All] #276: lmao
20:36 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.
20:39 kill P6 killed P1 (assist P8)
20:46 objective blue P3 took Mountain dragon (assist P4,P5)
20:56 chat P6 [All] #280: get distracted
20:57 share P8 (team): Jinx has a 287G bounty
20:58 chat P6 [All] #282: real ez
20:58 ping P8 (team): is on the way
20:59 ping P8 (team): is on the way
21:00 ping P5 (team): signals that enemies are missing
21:01 ping P4 (team): is asking for assistance
21:02 ping P5 (team): is on the way
21:06 ping P8 (team): is on the way
21:06 ping P5 (team): is on the way
21:08 ping P8 (team): signals that enemies are missing
21:13 chat P6 [All] #291: DPM this dick in ur mouth
21:14 ping P2 (team): is on the way
21:15 ping P7 (team): signals to be cautious
21:19 kill P4 killed P8 (assist P5)
21:23 ping P2 (team): is on the way
21:28 kill P6 killed P4 (assist P7,P8,P10; shutdown of 4-kill streak)
21:31 share P8 (team): Leona used Exhaust
21:31 kill P2 killed P7 (assist P4,P5)
21:32 building blue P3 destroyed red bot inner tower
21:36 share P4 (team): Wait For Amumu Flash - 191s
21:37 kill P2 killed P10 (assist P4,P5; double kill)
21:43 ping P5 (team): is asking for assistance
21:43 kill P2 killed P9 (assist P1; triple kill)
21:46 system: [Party] P9 (Jhin): Irelia - Respawning in 12s
21:47 kill P6 killed P5
21:47 system: [Party] P9 (Jhin): Irelia - Respawning in 12s
21:47 ping P7 (team): signals everyone to back away from P1 - (Riven)
21:48 ping P7 (team): signals P6 - (Renekton) to fall back
21:49 ping P7 (team): signals to be cautious
21:49 kill P2 killed P6 (assist P1,P5; quadra kill; shutdown of 5-kill streak)
21:53 ping P3 (team): is on the way
21:56 chat P8 [All] #312: not really gg
21:58 chat P8 [All] #313: but gg
21:58 chat P3 [All] #314: gg
21:58 system: [Party] P9 (Jhin): Irelia - Respawning in 0s
21:58 system: [Party] P9 (Jhin): Irelia - Alive
21:58 chat P5 [All] #317: gg
21:59 system: [Party] P9 (Jhin): Irelia - Alive
22:00 system: [Party] P9 (Jhin): Irelia - Alive
22:00 chat P7 [All] #320: gg
22:00 system: [Party] P9 (Jhin): Irelia - Alive
22:03 announcement: Objective Bounties are falling off soon. Claiming an Objective Bounty will end the bounty period.

Task for game 5659792621: judge each of its 84 chat lines (#0, #1, #2, #3, #4, #5, #6, #7, #8, #9, #10, #11, #12, #18, #71, #72, #73, #74, #75, #78, #79, #80, #81, #82, #84, #93, #109, #111, #112, #116, #117, #119, #128, #129, #134, #136, #139, #141, #143, #171, #173, #175, #176, #200, #201, #202, #204, #206, #214, #216, #219, #222, #226, #227, #228, #229, #230, #231, #232, #234, #236, #237, #241, #243, #244, #245, #247, #249, #253, #255, #263, #265, #273, #274, #275, #276, #280, #282, #291, #312, #313, #314, #317, #320). Output one JSON line per chat line, with "game": 5659792621.


### Game 5660234160

Game: queue Solo. Roster:
P1 blue TOP Garen GOLD IV
P2 blue JUNGLE Shyvana BRONZE II
P3 blue MIDDLE Orianna SILVER I
P4 blue BOTTOM Ashe SILVER II
P5 blue UTILITY Mel GOLD IV
P6 red TOP Mordekaiser GOLD IV
P7 red JUNGLE Graves SILVER II
P8 red MIDDLE Kayle GOLD IV
P9 red BOTTOM Caitlyn GOLD IV
P10 red UTILITY Tahm Kench SILVER I

Events:
00:36 ping P10 (team): signals enemy has vision here
01:26 ping P10 (team): signals enemy has vision here
01:49 share P3 (team): Kayle used Ghost
03:07 kill P9 killed P5 (assist P10; first blood)
03:16 ping P2 (team): is on the way
03:18 ping P7 (team): is on the way
03:20 ping P2 (team): signals to retreat
03:22 ping P6 (team): wants to push forward
03:22 kill P4 killed P9
03:29 ping P7 (team): signals to retreat
03:32 ping P7 (team): is on the way
03:35 ping P7 (team): is asking for assistance
03:36 ping P7 (team): is asking for assistance
03:54 ping P3 (team): signals to be cautious
03:59 ping P8 (team): signals that enemies are missing
04:08 kill P5 killed P10 (assist P2)
04:11 share P10 (team): Shyvana used Smite
04:13 kill P6 killed P1
04:16 ping P2 (team): signals to retreat
04:27 ping P7 (team): is on the way
04:28 share P10 (team): Shyvana Flash
04:29 share P10 (team): Shyvana Flash
04:37 ping P5 (team): signals to retreat
04:40 share P2 (team): Dragon - Spawning in 0:20
04:55 ping P7 (team): is on the way
05:06 kill P9 killed P5 (assist P10)
05:31 ping P7 (team): signals to retreat
05:32 ping P7 (team): signals to retreat
05:39 ping P7 (team): signals that enemies are missing
05:40 ping P7 (team): is on the way
05:44 share P10 (team): Shyvana - Alive
05:45 share P7 (team): Dragon - Alive
05:47 share P7 (team): Shyvana - Alive
05:50 ping P9 (team): is on the way
05:51 ping P9 (team): is on the way
05:55 ping P1 (team): signals that enemies are missing
05:56 share P9 (team): Q - Not enough Mana
05:56 ping P10 (team): is on the way
06:01 kill P7 killed P2
06:10 ping P1 (team): signals that enemies are missing
06:10 objective red P7 took Cloud dragon (assist P2,P9)
06:13 ping P9 (team): is on the way
06:14 ping P9 (team): is on the way
06:21 ping P8 (team): signals that enemies are missing
06:29 ping P10 (team): signals enemy has vision here
07:13 ping P10 (team): signals enemy has vision here
07:18 share P3 (team): Kayle used Flash
07:20 share P8 (team): Orianna used R - Command: Shockwave
08:01 ping P2 (team): signals to all in
08:02 ping P2 (team): is on the way
08:06 ping P4 (team): is on the way
08:27 ping P2 (team): is on the way
08:30 ping P10 (team): signals enemy has vision here
08:31 ping P1 (team): is asking for assistance
08:32 ping P2 (team): is on the way
08:32 ping P9 (team): is on the way
08:32 ping P2 (team): is on the way
08:34 share P9 (team): Q - Not enough Mana
08:42 kill P1 killed P6 (assist P2)
08:47 ping P8 (team): signals that enemies are missing
08:50 ping P1 (team): is on the way
08:51 ping P2 (team): is on the way
08:52 ping P4 (team): is on the way
08:54 ping P9 (team): signals that enemies are missing
08:55 ping P4 (team): is on the way
08:55 ping P9 (team): signals that enemies are missing
08:56 ping P9 (team): signals that enemies are missing
08:57 kill P8 killed P3
08:59 ping P1 (team): has targeted P7 - (Graves)
09:01 ping P7 (team): is asking for assistance
09:01 objective blue P2 took Voidgrubs (assist P1)
09:02 ping P7 (team): is asking for assistance
09:09 ping P1 (team): signals to be cautious
09:09 objective blue P2 took Voidgrubs (assist P1)
09:10 share P10 (team): Mel - Alive
09:11 share P10 (team): Mel - Alive
09:22 objective blue P2 took Voidgrubs (assist P1)
09:27 ping P4 (team): has targeted P7 - (Graves)
09:28 ping P4 (team): is on the way
09:32 ping P4 (team): is asking for assistance
09:33 ping P4 (team): is asking for assistance
09:35 ping P5 (team): is on the way
09:37 ping P5 (team): is on the way
09:39 ping P7 (team): is on the way
09:40 ping P9 (team): is asking for vision
09:40 ping P7 (team): is on the way
09:41 ping P10 (team): is on the way
09:44 ping P5 (team): is on the way
09:44 ping P1 (team): signals that enemies are missing
09:49 kill P5 killed P7 (assist P3,P4)
09:58 ping P10 (team): signals that enemies are missing
10:04 ping P4 (team): signals to retreat
10:05 ping P7 (team): signals enemy has vision here
10:15 ping P2 (team): is on the way
10:23 ping P2 (team): is on the way
10:24 ping P7 (team): signals to retreat
10:24 ping P2 (team): is on the way
10:24 ping P7 (team): signals to retreat
10:25 ping P7 (team): signals to retreat
10:30 ping P5 (team): is on the way
10:36 ping P5 (team): signals to retreat
10:38 ping P5 (team): is asking for assistance
10:40 ping P4 (team): signals that enemies are missing
10:43 ping P10 (team): is on the way
10:44 ping P8 (team): signals that enemies are missing
10:50 kill P1 killed P6 (assist P2)
10:53 kill P3 killed P7 (assist P4,P5)
10:56 share P7 (team): Orianna - Alive
10:58 ping P4 (team): is asking for assistance
10:59 ping P4 (team): is asking for assistance
11:00 ping P4 (team): is asking for assistance
11:03 ping P4 (team): has targeted P9 - (Caitlyn)
11:05 ping P4 (team): is on the way
11:06 ping P4 (team): is on the way
11:07 kill P8 killed P5 (assist P10)
11:21 ping P1 (team): signals to be cautious
11:22 share P2 (team): Mountain Drake - Alive
11:28 ping P7 (team): signals that enemies are missing
11:35 ping P2 (team): signals to retreat
11:38 ping P10 (team): signals enemy has vision here
11:42 ping P9 (team): is on the way
11:45 ping P2 (team): is asking for assistance
11:48 ping P4 (team): has targeted the Mountain Drake (33%)
11:52 objective blue P2 took Mountain dragon (assist P4)
11:53 ping P4 (team): signals to retreat
11:55 ping P5 (team): is on the way
12:02 kill P7 killed P3 (assist P8,P10)
12:07 P6 has hit a new milestone on You, In Particular: 16,320!
12:07 kill P6 killed P1
12:25 ping P7 (team): signals to retreat
12:34 share P10 (team): Wait For R - 27s
12:36 share P5 (team): Wait For W - 18s
12:37 ping P5 (team): is on the way
12:45 ping P8 (team): signals that enemies are missing
12:48 share P5 (team): Wait For E - 1s
12:57 share P10 (team): Ashe used Flash
12:58 share P10 (team): Ashe used Flash
12:58 ping P2 (team): signals to all in
12:58 ping P1 (team): signals that enemies are missing
12:58 ping P4 (team): has targeted P9 - (Caitlyn)
13:00 ping P5 (team): is on the way
13:16 kill P2 killed P9 (assist P4,P5)
13:48 kill P6 killed P1
13:52 ping P9 (team): is on the way
13:54 kill P4 killed P10 (assist P5)
13:56 ping P5 (team): signals to be cautious
13:58 ping P5 (team): is on the way
14:00 ping P6 (team): signals to retreat
14:07 ping P7 (team): is on the way
14:07 share P8 (team): Orianna R
14:12 ping P7 (team): is on the way
14:13 ping P7 (team): is on the way
14:22 ping P5 (team): is on the way
14:22 building red P6 destroyed blue top outer tower
14:29 share P10 (team): Mel - Alive
14:39 ping P2 (team): is on the way
14:42 ping P7 (team): is on the way
14:43 ping P7 (team): is on the way
14:44 share P6 (team): Wait For R - 31s
14:47 share P5 (team): Wait For R - 3s
14:47 ping P6 (team): is on the way
14:50 ping P3 (team): signals to be cautious
14:50 ping P3 (team): is asking for vision
14:51 ping P5 (team): has targeted P9 - (Caitlyn)
14:52 ping P3 (team): signals to be cautious
15:02 ping P5 (team): is falling back from the Outer Turret
15:04 ping P5 (team): is on the way
15:07 share P10 (team): Wait For R - 4s
15:16 share P10 (team): Mel R
15:16 share P10 (team): Ashe R
15:19 ping P5 (team): is on the way
15:19 ping P2 (team): signals that enemies are missing
15:21 ping P2 (team): signals that enemies are missing
15:29 ping P10 (team): has targeted the Outer Turret (Plating 1/5)
15:30 kill P2 killed P7 (assist P3)
15:32 building red P9 destroyed blue bot outer tower
15:34 ping P10 (team): signals to retreat
15:35 ping P6 (team): signals that enemies are missing
15:35 share P10 (team): Shyvana - Alive
15:36 share P6 (team): Garen - Alive
15:37 share P10 (team): Orianna - Alive
15:37 ping P6 (team): signals that enemies are missing
15:52 share P7 (team): Shyvana used Flash
15:55 building blue P3 destroyed red mid outer tower
15:56 ping P1 (team): signals that enemies are missing
15:56 kill P3 killed P8
16:06 ping P5 (team): is on the way
16:07 ping P4 (team): signals that enemies are missing
16:09 ping P5 (team): is asking for assistance
16:10 kill P6 killed P2
16:12 ping P2 (team): signals that enemies are missing
16:12 share P7 (team): Chemtech Drake - Spawning in 0:41
16:15 ping P5 (team): is on the way
16:17 kill P3 killed P6 (assist P1,P2; shutdown of 3-kill streak)
16:20 ping P2 (team): signals to retreat
16:21 ping P2 (team): signals to retreat
16:22 ping P2 (team): signals to retreat
16:22 ping P4 (team): is asking for assistance
16:26 ping P5 (team): is on the way
16:27 ping P5 (team): signals to be cautious
16:30 ping P8 (team): is on the way
16:33 ping P5 (team): is on the way
16:34 ping P7 (team): is on the way
16:35 ping P5 (team): is on the way
16:38 share P2 (team): Smite - Ready - 1400 True Damage
16:39 share P2 (team): Smite - Ready - 1400 True Damage
16:40 share P2 (team): Smite - Ready - 1400 True Damage
16:41 share P2 (team): Smite - Ready - 1400 True Damage
16:41 share P3 (team): Kayle - Alive
16:42 ping P3 (team): signals to be cautious
16:43 ping P3 (team): signals to be cautious
16:43 share P2 (team): Smite - Ready - 1400 True Damage
16:44 share P2 (team): Smite - Ready - 1400 True Damage
16:49 ping P2 (team): is on the way
16:54 building blue P1 destroyed red top outer tower
16:59 ping P1 (team): is on the way
17:05 kill P7 killed P5 (assist P8,P9,P10)
17:09 kill P3 killed P8 (assist P2)
17:10 ping P5 (team): signals to be cautious
17:11 kill P10 killed P2 (assist P7,P8,P9)
17:13 ping P1 (team): is on the way
17:13 ping P2 (team): signals that enemies are missing
17:13 ping P1 (team): is on the way
17:13 ping P2 (team): signals that enemies are missing
17:13 ping P7 (team): is on the way
17:14 ping P2 (team): signals enemy has vision here
17:14 ping P7 (team): is on the way
17:14 ping P2 (team): signals that enemies are missing
17:16 chat P3 [All] #228: ?
17:28 ping P4 (team): signals to retreat
17:30 objective red P7 took Chemtech dragon (assist P9,P10)
17:34 ping P1 (team): is on the way
17:39 ping P8 (team): is on the way
17:52 ping P4 (team): signals to be cautious
17:52 ping P2 (team): signals that enemies are missing
17:54 ping P2 (team): signals that enemies are missing
17:56 building red P9 destroyed blue mid outer tower
18:16 kill P1 killed P7
18:22 ping P2 (team): is on the way
18:24 ping P5 (team): signals to be cautious
18:25 ping P2 (team): is asking for assistance
18:27 ping P2 (team): is asking for assistance
18:29 ping P2 (team): is defending the Inner Turret (Plating 5/5)
18:32 ping P5 (team): is on the way
18:33 ping P5 (team): is asking for assistance
18:35 ping P5 (team): signals to be cautious
18:35 share P7 (team): Garen used Flash
18:35 share P7 (team): Garen used R - Demacian Justice
18:54 objective blue P2 took Herald (assist P5)
18:57 ping P1 (team): is on the way
19:03 kill P8 killed P5
19:05 kill P4 killed P10 (assist P2)
19:08 share P10 (team): Ashe used Flash
19:08 kill P8 killed P2 (assist P7,P9,P10; double kill)
19:09 share P10 (team): Ashe used R - Enchanted Crystal Arrow
19:09 share P10 (team): Shyvana used R - Dragon's Descent
19:09 share P10 (team): Shyvana used Primal Smite
19:17 kill P3 killed P7
19:35 ping P1 (team): is on the way
19:36 ping P2 (team): is defending the Inner Turret (Plating 4/5)
19:39 ping P4 (team): is on the way
19:39 ping P1 (team): is asking for vision
19:59 ping P3 (team): is on the way
20:01 ping P3 (team): is asking for assistance
20:05 ping P5 (team): signals to be cautious
20:06 ping P5 (team): signals to be cautious
20:10 ping P5 (team): is on the way
20:12 ping P3 (team): is on the way
20:14 ping P10 (team): signals to retreat
20:19 ping P1 (team): is on the way
20:28 ping P5 (team): signals to be cautious
20:31 kill P3 killed P9
20:46 building blue P2 destroyed red bot outer tower
20:53 ping P5 (team): signals to retreat
20:53 ping P3 (team): signals to all in
20:54 ping P5 (team): signals to be cautious
20:54 ping P3 (team): signals to all in
20:55 ping P3 (team): is on the way
21:00 ping P3 (team): is on the way
21:01 ping P3 (team): is on the way
21:06 ping P4 (team): is on the way
21:07 kill P3 killed P10 (assist P2,P5)
21:10 share P10 (team): Orianna used R - Command: Shockwave
21:10 share P10 (team): Shyvana used R - Dragon's Descent
21:13 share P5 (team): Heal - Ready
21:14 ping P5 (team): is asking for assistance
21:14 kill P6 killed P2 (assist P7,P10)
21:15 ping P2 (team): signals that enemies are missing
21:16 ping P2 (team): signals that enemies are missing
21:17 ping P2 (team): signals that enemies are missing
21:25 ping P6 (team): is on the way
21:28 ping P2 (team): has targeted the Inner Turret (Plating 5/5)
21:32 ping P5 (team): signals to be cautious
21:45 building red P8 destroyed blue mid inner tower
21:52 ping P1 (team): is asking for assistance
21:53 share P7 (team): Chemtech Drake - Spawning in 0:38
21:59 ping P1 (team): is on the way
22:07 ping P9 (team): wants to push forward
22:09 ping P9 (team): is on the way
22:18 ping P7 (team): signals that enemies are missing
22:19 ping P5 (team): has targeted P9 - (Caitlyn)
22:20 ping P1 (team): is asking for assistance
22:20 ping P5 (team): signals to be cautious
22:29 ping P5 (team): signals to all in
22:30 ping P1 (team): signals to all in
22:31 kill P9 killed P3 (assist P7,P8; shutdown of 6-kill streak)
22:40 objective blue P2 took Chemtech dragon (assist P1,P4,P10)
22:46 kill P1 killed P7
22:47 kill P6 killed P4 (assist P7; shutdown of 3-kill streak)
22:50 kill P6 killed P2 (assist P7,P9,P10; double kill)
22:54 ping P5 (team): signals to be cautious
22:55 ping P9 (team): is on the way
22:57 ping P6 (team): is on the way
22:58 ping P9 (team): is asking for assistance
23:00 ping P9 (team): is asking for assistance
23:00 ping P6 (team): is asking for assistance
23:00 ping P9 (team): is asking for assistance
23:08 share P6 (team): Shyvana - Respawning in 23s
23:10 ping P6 (team): is asking for assistance
23:30 ping P6 (team): signals to retreat
23:37 objective red P6 took Baron (assist P8,P9,P10)
23:40 ping P2 (team): signals that enemies are missing
23:48 ping P5 (team): signals P3 - (Orianna) to fall back
23:55 kill P5 killed P10 (assist P3)
23:56 share P10 (team): Orianna used R - Command: Shockwave
24:01 ping P5 (team): is on the way
24:03 ping P1 (team): is on the way
24:03 ping P5 (team): signals to be cautious
24:05 ping P1 (team): is on the way
24:06 kill P9 killed P4
24:15 ping P5 (team): signals to retreat
24:16 ping P5 (team): signals to retreat
24:17 share P5 (team): Mordekaiser - Alive
24:21 ping P1 (team): has targeted P6 - (Mordekaiser)
24:29 ping P1 (team): is on the way
24:33 ping P7 (team): is on the way
24:34 ping P6 (team): is on the way
24:35 ping P5 (team): signals to be cautious
24:47 ping P1 (team): is on the way
24:49 ping P2 (team): is on the way
24:55 ping P6 (team): is on the way
24:55 ping P8 (team): signals to be cautious
24:56 ping P8 (team): signals to be cautious
25:02 kill P1 killed P7 (assist P2)
25:02 kill P9 killed P5
25:08 kill P9 killed P2 (assist P7,P10; double kill)
25:29 kill P9 killed P1 (assist P6,P8,P10; shutdown of 3-kill streak)
25:38 ping P6 (team): signals to retreat
25:39 building red P9 destroyed blue mid base tower
25:46 share P10 (team): Wait For R - 45s
25:47 building red P8 destroyed blue mid inhibitor
26:05 ping P9 (team): is on the way
26:06 ping P9 (team): is on the way
26:09 share P7 (team): Chemtech Drake - Spawning in 1:32
26:20 ping P1 (team): is on the way
26:46 ping P5 (team): is asking for assistance
26:49 kill P8 killed P5
26:50 kill P4 killed P8 (assist P3,P5; shutdown of 3-kill streak)
26:52 ping P1 (team): signals to all in
26:54 ping P4 (team): signals to retreat
26:56 ping P4 (team): signals to retreat
26:58 kill P9 killed P1 (assist P6,P7,P10)
26:59 ping P1 (team): has targeted P9 - (Caitlyn)
27:00 ping P2 (team): signals that enemies are missing
27:00 ping P1 (team): has targeted P9 - (Caitlyn)
27:01 ping P2 (team): signals that enemies are missing
27:12 kill P9 killed P2 (assist P7,P10)
27:18 share P8 (team): Chemtech Drake - Spawning in 0:22
27:32 ping P9 (team): is on the way
27:33 ping P9 (team): is on the way
27:57 objective red P10 took Chemtech dragon (assist P6,P7)
28:03 share P1 (team): Graves - Alive
28:06 ping P5 (team): signals to retreat
28:09 ping P5 (team): signals to be cautious
28:23 share P3 (team): Wait For R - 11s
28:35 building blue P1 destroyed red top inner tower
28:56 kill P7 killed P2 (assist P6,P8,P9,P10)
28:57 kill P3 killed P10 (assist P2,P4,P5)
28:57 building blue P1 destroyed red top base tower
29:00 share P10 (team): Orianna used R - Command: Shockwave
29:00 share P10 (team): Ashe used R - Enchanted Crystal Arrow
29:01 share P10 (team): Shyvana used R - Dragon's Descent
29:05 kill P5 killed P7
29:07 ping P9 (team): is on the way
29:10 ping P10 (team): is asking for assistance
29:10 ping P9 (team): is on the way
29:11 ping P10 (team): is asking for assistance
29:11 ping P9 (team): is on the way
29:12 ping P4 (team): signals to retreat
29:13 ping P4 (team): signals to retreat
29:13 building blue P1 destroyed red top inhibitor
29:14 ping P4 (team): signals to be cautious
29:24 ping P4 (team): signals to retreat
29:25 ping P4 (team): signals to retreat
29:25 ping P2 (team): is asking for assistance
29:28 building blue P1 destroyed red mid nexus tower
29:38 ping P1 (team): is asking for assistance
29:39 ping P1 (team): is asking for assistance
29:42 ping P1 (team): is asking for assistance
30:17 ping P1 (team): is on the way
30:20 kill P8 killed P5 (assist P9)
30:23 ping P5 (team): signals to be cautious
30:30 ping P2 (team): signals to retreat
30:31 share P3 (team): Wait For R - 65s
30:32 ping P2 (team): signals to retreat
30:35 ping P8 (team): signals to be cautious
30:35 ping P9 (team): is on the way
30:35 share P10 (team): Orianna used R - Command: Shockwave
30:35 ping P9 (team): is on the way
30:37 ping P9 (team): is asking for assistance
30:46 ping P4 (team): is asking for assistance
30:56 objective red P7 took Baron (assist P6,P8,P9)
31:10 share P6 (team): Garen used Flash
31:11 ping P9 (team): is on the way
31:12 ping P9 (team): is on the way
31:13 ping P9 (team): signals to retreat
31:19 ping P5 (team): is on the way
31:21 kill P4 killed P10 (assist P2,P3)
31:21 kill P10 killed P4
31:22 ping P5 (team): is on the way
31:23 kill P3 killed P9 (assist P2; shutdown of 7-kill streak)
31:25 share P10 (team): Ashe used Flash
31:25 share P10 (team): Ashe used R - Enchanted Crystal Arrow
31:26 share P10 (team): Shyvana used R - Dragon's Descent
31:27 kill P6 killed P2 (assist P9)
31:28 ping P4 (team): has targeted the Inner Turret (Plating 2/5)
31:30 ping P4 (team): signals to retreat
31:32 ping P5 (team): signals to be cautious
31:35 ping P2 (team): has targeted the Inner Turret (Plating 2/5)
31:36 ping P2 (team): has targeted the Inner Turret (Plating 2/5)
31:41 building blue P1 destroyed red bot inner tower
31:42 ping P5 (team): signals to be cautious
31:56 ping P7 (team): signals enemy has vision here
31:56 ping P9 (team): is on the way
31:58 ping P9 (team): is on the way
32:05 ping P2 (team): signals that enemies are missing
32:08 share P7 (team): Chemtech Drake - Spawning in 0:50
32:23 ping P5 (team): is on the way
32:31 ping P5 (team): is asking for assistance
32:32 ping P5 (team): is asking for assistance
32:42 ping P10 (team): is on the way
32:45 ping P6 (team): is on the way
32:46 ping P6 (team): is on the way
32:47 ping P6 (team): is on the way
32:53 ping P6 (team): has targeted P1 - (Garen)
32:57 ping P5 (team): signals to retreat
33:00 ping P5 (team): is asking for vision
33:05 ping P5 (team): signals to be cautious
33:05 kill P9 killed P5 (assist P8,P10)
33:07 ping P5 (team): signals everyone to fall back from the Chemtech Drake
33:08 kill P3 killed P7 (assist P5)
33:13 objective blue P4 took Chemtech dragon (assist P2,P3,P9)
33:14 kill P10 killed P2 (assist P8,P9)
33:16 kill P9 killed P3 (assist P8; shutdown of 3-kill streak)
33:29 kill P6 killed P1
33:37 building red P9 destroyed blue mid inhibitor
33:46 building red P8 destroyed blue mid nexus tower
33:47 building red P8 destroyed blue mid nexus tower
33:50 kill P9 killed P4 (assist P8)
33:53 P9 disconnected (at game end)
33:54 chat P10 [All] #460: gg

Task for game 5660234160: judge each of its 2 chat lines (#228, #460). Output one JSON line per chat line, with "game": 5660234160.


### Game 5660315825

Game: queue Solo. Roster:
P1 blue TOP Malphite BRONZE I
P2 blue JUNGLE Nocturne SILVER II
P3 blue MIDDLE Yasuo SILVER IV
P4 blue BOTTOM Miss Fortune SILVER I
P5 blue UTILITY Lux BRONZE I
P6 red TOP Anivia GOLD IV
P7 red JUNGLE Bel'Veth SILVER II
P8 red MIDDLE Nasus SILVER III
P9 red BOTTOM Syndra SILVER IV
P10 red UTILITY Nami SILVER III

Events:
00:17 share P3 (team): Anivia - Alive
00:31 chat P1 [All] #1: hOWDY!
01:43 ping P3 (team): signals that enemies are missing
02:00 kill P6 killed P1 (first blood)
02:01 P6 has hit a new milestone on Takedowns: 625!
02:10 kill P9 killed P5 (assist P10)
02:12 kill P4 killed P9 (assist P5)
02:16 ping P2 (team): signals to retreat
02:19 kill P4 killed P10 (assist P2,P5; double kill)
02:29 share P10 (team): Miss Fortune used Barrier
02:34 ping P7 (team): signals to retreat
02:43 ping P7 (team): signals to retreat
02:46 ping P3 (team): is on the way
02:48 ping P3 (team): is on the way
02:48 ping P8 (team): signals that enemies are missing
02:49 ping P3 (team): is on the way
02:49 ping P8 (team): signals that enemies are missing
02:51 ping P7 (team): signals that enemies are missing
02:52 ping P8 (team): signals to retreat
02:56 kill P2 killed P7 (assist P3)
04:00 ping P1 (team): has targeted P6 - (Anivia)
04:02 ping P2 (team): signals to retreat
04:07 ping P2 (team): wants to push forward
04:09 ping P2 (team): wants to push forward
04:34 ping P1 (team): has targeted P6 - (Anivia)
04:36 ping P1 (team): signals that enemies are missing
04:41 ping P1 (team): has targeted P6 - (Anivia)
04:44 ping P2 (team): signals to retreat
04:45 share P2 (team): Bel'Veth - Alive
04:46 ping P3 (team): signals that enemies are missing
04:46 kill P5 killed P9 (assist P4)
04:49 ping P3 (team): signals that enemies are missing
04:57 kill P2 killed P6 (assist P1)
05:32 ping P10 (team): signals that enemies are missing
05:46 ping P4 (team): is on the way
05:47 ping P4 (team): is on the way
05:52 ping P2 (team): is on the way
05:53 ping P2 (team): is on the way
05:54 ping P2 (team): is on the way
06:07 share P2 (team): Miss Fortune - Alive
06:09 share P2 (team): Miss Fortune - Alive
06:10 share P2 (team): Miss Fortune - Alive
06:24 share P2 (team): Miss Fortune - Alive
06:25 share P2 (team): Miss Fortune - Alive
06:33 ping P2 (team): is asking for assistance
06:38 share P2 (team): Miss Fortune - Alive
06:38 kill P6 killed P1
06:39 share P2 (team): Miss Fortune - Alive
06:50 objective blue P2 took Mountain dragon (assist P5)
07:12 ping P3 (team): signals that enemies are missing
07:41 share P10 (team): Miss Fortune used R - Bullet Time
07:50 ping P8 (team): signals to retreat
08:02 ping P9 (team): has targeted P2 - (Nocturne)
08:03 ping P9 (team): has targeted P2 - (Nocturne)
08:13 ping P3 (team): signals that enemies are missing
08:16 objective red P7 took Voidgrubs
08:30 objective red P7 took Voidgrubs
08:31 kill P2 killed P9 (assist P4)
08:35 kill P10 killed P2 (assist P9; shutdown of 3-kill streak)
08:39 objective red P7 took Voidgrubs
08:40 ping P3 (team): signals to retreat
08:42 ping P4 (team): signals to retreat
08:54 kill P6 killed P1 (assist P7)
09:02 chat P1 [All] #63: gank the tank, idgaf
09:07 ping P3 (team): signals that enemies are missing
09:07 share P10 (team): Lux used R - Final Spark
09:18 ping P1 (team): is defending the Outer Turret (Plating 2/5)
09:23 ping P8 (team): signals that enemies are missing
09:48 kill P8 killed P3
09:49 share P3 (team): Nasus used Ghost
09:51 share P3 (team): Nasus used R - Fury of the Sands
10:01 ping P4 (team): signals enemy has vision here
10:09 kill P4 killed P9 (assist P5)
10:14 ping P3 (team): is defending the Outer Turret (Plating 5/5)
10:24 kill P6 killed P1
10:55 kill P9 killed P5 (assist P10)
10:59 share P5 (team): Syndra used R - Unleashed Power
11:00 share P5 (team): Syndra used R - Unleashed Power
11:01 share P5 (team): Nami R
11:13 building red P6 destroyed blue top outer tower
11:25 kill P2 killed P9 (assist P4)
11:41 ping P10 (team): signals that enemies are missing
11:42 share P10 (team): Nocturne - Alive
11:44 share P3 (team): Nasus - Alive
12:19 ping P3 (team): signals that enemies are missing
12:28 share P3 (team): Bel'Veth - Alive
12:31 kill P7 killed P1 (assist P6)
12:34 ping P8 (team): signals that enemies are missing
12:34 objective blue P2 took Cloud dragon
12:37 chat P1 [All] #89: keep ganking me
12:45 chat P1 [All] #90: sending resources to kill a tank\
12:45 chat P1 [All] #91: loser
12:46 ping P4 (team): has targeted the Outer Turret (Plating 3/5)
12:48 ping P4 (team): is on the way
12:49 ping P4 (team): is on the way
12:49 ping P4 (team): signals to all in
13:12 kill P3 killed P7
13:19 kill P2 killed P8 (assist P3)
13:22 ping P3 (team): wants to push forward
13:23 ping P3 (team): wants to push forward
13:29 ping P7 (team): signals to retreat
13:30 ping P7 (team): signals to retreat
13:30 kill P5 killed P6 (assist P1; shutdown of 3-kill streak)
13:32 ping P7 (team): signals to retreat
13:34 ping P7 (team): is on the way
13:35 chat P1 [All] #105: hahahahahahahahahahaha
13:35 ping P7 (team): is on the way
13:36 ping P7 (team): signals that enemies are missing
13:38 ping P7 (team): is on the way
13:39 ping P7 (team): is on the way
13:47 chat P1 [All] #110: getfkdfgyt
13:56 kill P9 killed P2 (assist P10)
14:00 ping P8 (team): has targeted P4 - (Miss Fortune)
14:02 ping P8 (team): has targeted P4 - (Miss Fortune)
14:03 kill P9 killed P4 (assist P10; double kill; shutdown of 3-kill streak)
14:05 building blue P3 destroyed red mid outer tower
14:07 ping P8 (team): signals enemy has vision here
14:18 ping P3 (team): signals that enemies are missing
14:23 ping P10 (team): signals that enemies are missing
14:24 share P10 (team): Lux - Alive
14:30 ping P1 (team): signals enemy has vision here
14:45 ping P3 (team): signals that enemies are missing
14:54 ping P3 (team): signals that enemies are missing
15:03 ping P5 (team): is on the way
15:04 ping P6 (team): is on the way
15:08 ping P9 (team): signals enemy has vision here
15:08 ping P9 (team): signals that enemies are missing
15:09 ping P9 (team): signals to retreat
15:11 ping P9 (team): signals to retreat
15:11 kill P6 killed P3 (assist P8)
15:13 share P3 (team): Nasus used R - Fury of the Sands
15:13 ping P8 (team): signals enemy has vision here
15:14 share P3 (team): Nasus Ghost
15:17 ping P5 (team): is asking for assistance
15:17 ping P2 (team): has targeted P6 - (Anivia)
15:21 kill P8 killed P5 (assist P6)
15:22 ping P3 (team): has targeted P8 - (Nasus)
15:24 kill P4 killed P8 (assist P1,P2,P5)
15:35 ping P2 (team): signals to retreat
15:36 objective red P7 took Herald
15:36 ping P2 (team): signals to retreat
15:37 ping P2 (team): signals to retreat
15:44 kill P9 killed P4 (assist P10)
15:45 kill P1 killed P9 (assist P2,P4; shutdown of 3-kill streak)
15:49 ping P3 (team): is on the way
15:49 ping P2 (team): signals to retreat
15:50 ping P3 (team): is on the way
15:50 ping P2 (team): signals to retreat
15:55 ping P3 (team): is on the way
15:59 ping P1 (team): signals enemy has vision here
16:04 ping P9 (team): signals to retreat
16:09 ping P3 (team): is on the way
16:27 ping P2 (team): is asking for assistance
16:29 ping P2 (team): is asking for assistance
16:32 building red P7 destroyed blue top inner tower
16:37 kill P4 killed P8 (assist P1,P5)
16:44 ping P5 (team): is on the way
16:47 ping P4 (team): is on the way
16:48 ping P3 (team): is on the way
16:59 kill P2 killed P7 (assist P4,P5)
17:03 ping P3 (team): is defending the Outer Turret (Plating 2/5)
17:31 ping P4 (team): is on the way
17:33 share P3 (team): R - Ready (Slightly out of range: Syndra, Nami)
17:34 ping P4 (team): is on the way
17:34 ping P8 (team): signals to retreat
17:36 ping P8 (team): signals to retreat
17:36 ping P7 (team): signals to retreat
17:36 ping P8 (team): signals to retreat
17:37 ping P8 (team): signals to retreat
17:40 ping P1 (team): is on the way
17:41 ping P1 (team): wants to push forward
17:48 kill P4 killed P9 (assist P1,P3)
18:00 ping P1 (team): signals enemy has vision here
18:03 ping P6 (team): is on the way
18:06 ping P2 (team): signals to retreat
18:11 objective red P7 took Ocean dragon (assist P2,P5,P6,P10)
18:15 ping P1 (team): wants to push forward
18:16 kill P7 killed P2 (assist P6)
18:19 ping P2 (team): signals that enemies are missing
18:19 kill P7 killed P1 (assist P6; double kill)
18:30 ping P2 (team): signals that enemies are missing
18:31 ping P2 (team): signals that enemies are missing
18:31 building blue P3 destroyed red bot outer tower
18:39 kill P10 killed P3 (assist P6,P9)
18:40 ping P2 (team): signals that enemies are missing
18:41 ping P2 (team): signals that enemies are missing
18:47 share P2 (team): Yasuo - Respawning in 34s
18:48 share P2 (team): Yasuo - Respawning in 33s
18:57 ping P6 (team): has targeted the Blue Sentinel (100%)
19:05 building red P7 destroyed blue mid outer tower
19:16 ping P2 (team): signals to retreat
19:18 ping P2 (team): signals to retreat
19:19 ping P1 (team): signals enemy has vision here
19:20 ping P8 (team): is on the way
19:23 building red P10 destroyed blue bot outer tower
19:44 kill P2 killed P6 (assist P1,P4,P5)
19:50 ping P3 (team): is on the way
19:55 ping P2 (team): signals to retreat
19:57 ping P2 (team): signals to retreat
19:57 ping P3 (team): signals to retreat
20:00 kill P4 killed P7 (assist P1,P5)
20:03 kill P5 killed P9 (assist P4)
20:06 ping P3 (team): wants to push forward
20:07 kill P10 killed P4 (assist P9; shutdown of 3-kill streak)
20:09 ping P3 (team): is on the way
20:23 ping P3 (team): signals to retreat
20:24 share P3 (team): Nasus R
20:31 ping P3 (team): is on the way
20:34 kill P8 killed P1 (assist P10)
20:36 ping P3 (team): is on the way
20:37 ping P1 (team): signals P2 - (Nocturne) to fall back
20:41 ping P2 (team): signals to retreat
20:41 ping P9 (team): signals to retreat
20:42 ping P3 (team): signals to retreat
20:42 ping P2 (team): signals to retreat
20:42 ping P3 (team): signals to retreat
20:47 ping P1 (team): signals to be cautious
21:07 share P8 (team): Unleashed Teleport - Ready
21:18 ping P3 (team): signals that enemies are missing
21:21 share P5 (team): R - 11s
21:27 ping P7 (team): signals to retreat
21:27 ping P2 (team): is on the way
21:28 ping P2 (team): signals enemy has vision here
21:30 ping P2 (team): signals enemy has vision here
21:32 kill P3 killed P6
21:38 share P6 (team): Yasuo used Flash
21:39 ping P8 (team): is defending the Inner Turret (Plating 2/5)
21:41 ping P8 (team): is defending the Inner Turret (Plating 2/5)
21:45 ping P4 (team): is on the way
21:55 ping P9 (team): signals to retreat
21:55 ping P3 (team): signals to retreat
22:03 building blue P2 destroyed red mid inner tower
22:04 ping P10 (team): is asking for assistance
22:09 kill P8 killed P4
22:12 ping P2 (team): signals to retreat
22:13 ping P2 (team): signals to retreat
22:13 ping P3 (team): is on the way
22:15 share P2 (team): R - Ready (In range: No Targets)
22:16 ping P2 (team): is on the way
22:16 ping P2 (team): wants to push forward
22:17 ping P2 (team): wants to push forward
22:19 ping P2 (team): wants to push forward
22:21 share P5 (team): R - 9s
22:25 ping P7 (team): signals to retreat
22:28 kill P1 killed P8 (assist P2)
22:41 ping P3 (team): is on the way
22:47 ping P4 (team): is defending the Inner Turret (Plating 5/5)
22:47 ping P3 (team): is on the way
22:49 ping P3 (team): has targeted the Outer Turret (Plating 5/5)
22:59 share P8 (team): Q - Ready (572 Stacks)
23:08 ping P9 (team): wants to push forward
23:10 ping P9 (team): signals to retreat
23:11 ping P9 (team): is on the way
23:14 kill P4 killed P6 (assist P2,P5)
23:19 ping P2 (team): signals enemy has vision here
23:19 share P3 (team): Anivia Unleashed Teleport
23:21 ping P2 (team): signals enemy has vision here
23:23 ping P1 (team): is on the way
23:25 ping P1 (team): is on the way
23:25 objective blue P2 took Ocean dragon (stolen) (assist P5,P7,P9,P10)
23:26 ping P3 (team): is on the way
23:28 kill P7 killed P2 (assist P6,P9,P10)
23:30 ping P3 (team): is on the way
23:32 ping P2 (team): signals to retreat
23:32 ping P3 (team): is on the way
23:33 ping P2 (team): signals to retreat
23:35 share P3 (team): Wait For Malphite R - 10s
23:35 share P3 (team): R - Ready (In range: No Targets)
23:40 ping P8 (team): signals to retreat
23:41 ping P8 (team): signals to retreat
23:41 ping P1 (team): wants to push forward
23:41 ping P8 (team): signals to retreat
23:42 ping P3 (team): is on the way
23:42 ping P2 (team): signals to retreat
23:42 ping P8 (team): signals to retreat
23:42 ping P3 (team): is on the way
23:44 ping P2 (team): signals to retreat
23:45 ping P2 (team): signals to retreat
23:45 ping P3 (team): is on the way
23:46 ping P2 (team): signals to retreat
23:53 ping P3 (team): signals that enemies are missing
23:54 ping P3 (team): is on the way
23:54 ping P1 (team): is on the way
23:56 kill P5 killed P7 (assist P4)
24:04 kill P3 killed P9 (assist P4,P5)
24:12 ping P3 (team): is defending the Inhibitor Turret (Plating 3/5)
24:14 ping P10 (team): signals that enemies are missing
24:15 ping P10 (team): signals that enemies are missing
24:15 share P2 (team): Nasus - Alive
24:16 share P2 (team): Nasus - Alive
24:17 ping P3 (team): is on the way
24:28 ping P3 (team): signals to retreat
24:36 ping P2 (team): signals to retreat
24:39 ping P3 (team): is on the way
24:39 ping P1 (team): is on the way
24:42 share P3 (team): R - Ready (In range: No Targets)
24:44 ping P4 (team): is on the way
24:47 ping P2 (team): signals to retreat
24:48 ping P6 (team): is asking for assistance
24:48 share P3 (team): R - Ready (In range: No Targets)
24:51 ping P3 (team): is on the way
24:54 share P3 (team): R - Ready (In range: No Targets)
24:57 kill P4 killed P8 (assist P1,P2,P3)
25:00 ping P3 (team): signals that enemies are missing
25:00 ping P4 (team): is asking for assistance
25:01 ping P4 (team): is asking for assistance
25:03 ping P3 (team): is on the way
25:03 ping P1 (team): has targeted the Baron Nashor (100%)
25:11 kill P2 killed P9
25:16 chat P1 [All] #309: HYYYYUGE
25:24 objective blue P4 took Baron (assist P1,P3,P5)
25:27 ping P3 (team): is on the way
25:37 ping P1 (team): wants to push forward
25:38 ping P1 (team): wants to push forward
25:38 ping P4 (team): is on the way
25:48 ping P8 (team): is on the way
25:57 building blue P3 destroyed red top outer tower
26:09 ping P3 (team): signals to retreat
26:11 ping P2 (team): is on the way
26:12 share P3 (team): Nasus - Alive
26:12 share P2 (team): R - 15s
26:12 ping P1 (team): wants to push forward
26:12 share P2 (team): R - 15s
26:14 share P2 (team): R - 14s
26:14 ping P1 (team): is on the way
26:14 ping P2 (team): is on the way
26:17 share P2 (team): R - 11s
26:17 share P2 (team): R - 10s
26:24 kill P8 killed P1 (assist P6,P10)
26:27 ping P1 (team): wants to push forward
26:28 ping P1 (team): wants to push forward
26:38 building blue P5 destroyed red mid base tower
26:49 building blue minions destroyed red top inner tower
26:52 kill P3 killed P9
26:55 share P8 (team): Syndra - Respawning in 39s
26:55 ping P4 (team): signals to retreat
26:59 ping P9 (team): has targeted P5 - (Lux)
26:59 share P3 (team): R - Ready (In range: No Targets)
27:00 ping P9 (team): has targeted P2 - (Nocturne)
27:08 kill P7 killed P3 (shutdown of 3-kill streak)
27:12 ping P8 (team): is on the way
27:17 kill P6 killed P2 (assist P7,P10)
27:22 ping P8 (team): is on the way
27:34 share P4 (team): Ocean Drake - Spawning in 0:52
27:50 ping P2 (team): signals to retreat
27:52 ping P2 (team): signals to retreat
27:53 share P2 (team): Ocean Drake - Spawning in 0:32
27:53 ping P1 (team): is asking for assistance
27:53 share P2 (team): Ocean Drake - Spawning in 0:32
27:55 ping P3 (team): is on the way
27:56 ping P4 (team): signals to retreat
28:00 share P3 (team): Yasuo - Respawning in 3s
28:01 share P3 (team): Wait For Nocturne R - 32s
28:04 share P10 (team): Ocean Drake - Spawning in 0:22
28:05 ping P3 (team): is on the way
28:07 share P3 (team): Malphite R - Ready
28:07 share P3 (team): R - Ready (In range: No Targets)
28:11 ping P10 (team): is on the way
28:13 ping P3 (team): is asking for assistance
28:13 ping P3 (team): is on the way
28:16 share P3 (team): Bel'Veth - Alive
28:16 ping P4 (team): is on the way
28:19 ping P1 (team): is on the way
28:20 ping P1 (team): is on the way
28:23 ping P3 (team): is on the way
28:27 share P8 (team): Ocean Drake - Spawning in
28:29 kill P9 killed P1 (assist P7,P10)
28:35 ping P8 (team): is on the way
28:39 ping P1 (team): signals P3 - (Yasuo) to fall back
28:40 kill P7 killed P3 (assist P9,P10)
28:42 kill P4 killed P10 (assist P1,P3,P5; shutdown of 3-kill streak)
28:44 kill P4 killed P7 (assist P2,P3,P5; double kill)
28:46 kill P4 killed P9 (assist P5; triple kill)
28:47 kill P8 killed P4 (assist P6,P7,P9,P10; shutdown of 5-kill streak)
28:48 ping P3 (team): has targeted P8 - (Nasus)
28:53 ping P7 (team): signals that enemies are missing
28:54 kill P8 killed P5 (double kill)
28:55 ping P7 (team): signals that enemies are missing
28:56 ping P1 (team): signals P2 - (Nocturne) to fall back
28:56 ping P9 (team): has targeted P2 - (Nocturne)
29:00 chat P5 [All] #380: so slowww
29:08 ping P8 (team): is on the way
29:36 ping P7 (team): signals enemy has vision here
29:41 building red minions destroyed blue mid inner tower
29:45 kill P6 killed P2 (assist P8)
29:47 ping P9 (team): is on the way
29:51 ping P8 (team): is asking for vision
29:51 ping P3 (team): wants to push forward
29:51 ping P8 (team): is asking for vision
29:52 ping P8 (team): is asking for vision
29:59 ping P3 (team): signals to retreat
29:59 ping P4 (team): has targeted the Inhibitor (100%)
29:59 ping P3 (team): is on the way
29:59 ping P4 (team): signals to all in
30:00 ping P4 (team): is on the way
30:01 objective red P7 took Ocean dragon (assist P6,P8,P9,P10)
30:05 ping P9 (team): is on the way
30:05 ping P8 (team): is defending the Inhibitor (100%)
30:05 ping P9 (team): is on the way
30:05 ping P8 (team): is defending the Inhibitor (100%)
30:08 ping P10 (team): is asking for assistance
30:09 ping P9 (team): is on the way
30:09 ping P2 (team): signals to retreat
30:09 ping P3 (team): signals that enemies are missing
30:12 ping P9 (team): is asking for assistance
30:22 ping P8 (team): signals to retreat
30:24 ping P8 (team): signals to retreat
30:29 ping P8 (team): is on the way
30:32 ping P2 (team): signals to retreat
30:47 kill P4 killed P7 (assist P3)
30:50 ping P1 (team): is asking for assistance
30:52 ping P3 (team): is on the way
30:52 kill P2 killed P6 (assist P5)
30:55 ping P9 (team): is on the way
30:57 kill P4 killed P8 (assist P1,P3; shutdown of 3-kill streak)
31:00 ping P8 (team): signals that enemies are missing
31:04 ping P3 (team): is on the way
31:13 ping P3 (team): is on the way
31:13 ping P1 (team): wants to push forward
31:17 share P2 (team): Baron Nashor - Spawning in 0:07
31:18 ping P3 (team): is on the way
31:19 share P3 (team): Bel'Veth - Respawning in 23s
31:22 kill P9 killed P4 (assist P10)
31:23 ping P3 (team): signals to all in
31:23 ping P2 (team): is on the way
31:23 ping P3 (team): is asking for assistance
31:23 ping P7 (team): signals to retreat
31:23 ping P2 (team): is on the way
31:23 ping P7 (team): signals to retreat
31:26 ping P3 (team): is on the way
31:28 ping P1 (team): is on the way
31:28 ping P8 (team): signals that enemies are missing
31:29 ping P8 (team): signals that enemies are missing
31:29 ping P1 (team): signals that enemies are missing
31:29 ping P8 (team): signals that enemies are missing
31:31 ping P1 (team): signals enemy has vision here
31:35 ping P3 (team): is asking for vision
31:40 share P1 (team): Bel'Veth - Respawning in 2s
31:40 share P1 (team): Nasus - Respawning in 14s
31:40 share P1 (team): Anivia - Respawning in 8s
31:51 objective blue P2 took Baron (assist P1,P3)
31:53 ping P3 (team): is on the way
31:53 ping P4 (team): is defending the Inhibitor Turret (Plating 4/5)
31:53 ping P2 (team): signals to retreat
31:54 ping P4 (team): is defending the Inhibitor (100%)
31:54 ping P4 (team): is defending the Inhibitor Turret (Plating 4/5)
31:54 ping P3 (team): is on the way
31:57 ping P3 (team): is asking for assistance
32:18 P6 has hit a new milestone on Flashbang: 670!
32:36 kill P5 killed P6
32:41 ping P9 (team): is on the way
32:43 chat P1 [All] #451: good.
32:44 kill P9 killed P4 (assist P8,P10)
32:49 ping P3 (team): signals to retreat
32:49 kill P5 killed P9 (assist P2)
32:51 ping P3 (team): signals to retreat
32:52 ping P3 (team): signals to retreat
32:54 ping P3 (team): signals to retreat
32:58 kill P7 killed P2 (assist P8,P9,P10)
33:07 kill P7 killed P1 (assist P8,P10; double kill)
33:10 share P2 (team): Yasuo - Alive
33:11 ping P1 (team): signals that enemies are missing
33:14 ping P3 (team): has targeted the Inner Turret (Plating 5/5)
33:26 ping P2 (team): signals that enemies are missing
33:26 ping P2 (team): is asking for vision
33:29 ping P2 (team): signals that enemies are missing
33:30 building blue P3 destroyed red bot inner tower
33:33 kill P7 killed P3
33:36 share P2 (team): Yasuo - Respawning in 59s
33:42 share P8 (team): Ocean Drake - Spawning in 1:19
34:04 share P2 (team): Yasuo - Respawning in 30s
34:06 share P2 (team): Yasuo - Respawning in 28s
34:19 kill P9 killed P5
34:21 ping P5 (team): is asking for assistance
34:21 kill P7 killed P2
34:37 building red P6 destroyed blue bot inner tower
34:40 share P8 (team): Q - Ready (872 Stacks)
34:41 share P8 (team): Q - Ready (872 Stacks)
34:46 ping P2 (team): signals to retreat
34:47 ping P2 (team): signals to retreat
34:48 ping P2 (team): signals to retreat
34:49 ping P2 (team): signals to retreat
34:52 share P5 (team): Lux - Respawning in 25s
34:52 system: [Party] P5 (Lux): Nocturne - Respawning in 28s
34:56 ping P7 (team): signals to retreat
35:09 kill P4 killed P6 (assist P3)
35:10 kill P9 killed P4 (assist P6,P10)
35:10 objective red P7 took Ocean dragon
35:11 kill P9 killed P3 (assist P6,P10; double kill)
35:26 kill P10 killed P2 (assist P7,P9)
35:30 kill P7 killed P1 (assist P9,P10)
35:32 share P3 (team): Bel'Veth - Alive
35:33 share P3 (team): Bel'Veth - Alive
35:34 chat P6 [All] #493: gank the tank
35:42 building red P7 destroyed blue bot base tower
35:47 kill P9 killed P5 (assist P7,P10)
35:48 P9 has hit a new milestone on Orb-ital Bombardment: 231!
35:51 building red P10 destroyed blue bot inhibitor
36:04 system: [Party] P5 (Lux): Miss Fortune - Respawning in 4s
36:06 system: [Party] P5 (Lux): Yasuo - Respawning in 6s
36:09 ping P6 (team): is on the way
36:20 ping P7 (team): signals to retreat
36:22 building red P8 destroyed blue top base tower
36:25 ping P9 (team): signals to retreat
36:30 kill P2 killed P8 (assist P3,P4)
36:49 ping P9 (team): is on the way
36:54 share P8 (team): Baron Nashor - Spawning in 0:57
36:57 ping P3 (team): signals to retreat
36:58 ping P2 (team): wants to push forward
37:01 kill P6 killed P3 (assist P7,P9)
37:02 ping P2 (team): signals to retreat
37:02 ping P2 (team): wants to push forward
37:03 kill P4 killed P6 (assist P5)
37:04 kill P4 killed P7 (assist P5; double kill; shutdown of 5-kill streak)
37:05 ping P3 (team): has targeted P7 - (Bel'Veth)
37:11 kill P9 killed P4 (assist P10)
37:11 kill P2 killed P9 (assist P4,P5; shutdown of 5-kill streak)
37:26 ping P3 (team): wants to push forward
37:28 ping P3 (team): wants to push forward
37:29 ping P3 (team): has targeted the Inhibitor (100%)
37:34 share P3 (team): Nami used Exhaust
37:34 kill P2 killed P10 (assist P5)
37:39 ping P4 (team): is defending the Nexus (100%)
37:40 ping P4 (team): is defending the Nexus (100%)
37:43 ping P5 (team): is on the way
37:55 ping P2 (team): signals to retreat
37:57 ping P3 (team): signals to retreat
37:57 ping P2 (team): signals to retreat
37:58 ping P4 (team): signals to retreat
37:59 ping P4 (team): signals to retreat
37:59 ping P2 (team): signals to retreat
38:04 kill P8 killed P1
38:06 system: [Party] P4 (Miss Fortune): Malphite - Respawning in 58s
38:08 system: [Party] P4 (Miss Fortune): Malphite - Respawning in 56s
38:10 share P3 (team): Baron Nashor - Alive
38:13 ping P7 (team): is on the way
38:14 ping P7 (team): is on the way
38:14 ping P9 (team): is on the way
38:14 ping P7 (team): is on the way
38:15 ping P7 (team): is on the way
38:15 ping P8 (team): is on the way
38:15 ping P7 (team): is on the way
38:30 ping P3 (team): is asking for vision
38:32 ping P3 (team): is on the way
38:37 kill P4 killed P6
38:40 ping P2 (team): is asking for assistance
38:42 kill P9 killed P4 (assist P6,P7)
38:47 kill P3 killed P9 (assist P4)
38:47 kill P7 killed P3 (assist P8,P9)
38:50 kill P7 killed P2 (assist P8; double kill; shutdown of 3-kill streak)
38:53 chat P6 [All] #550: gg
38:55 ping P7 (team): is on the way
39:10 objective red P7 took Baron (assist P10)
39:18 share P10 (team): Ocean Drake - Spawning in 0:52
39:25 ping P1 (team): wants to push forward
39:27 kill P7 killed P1 (assist P8,P10)
39:34 share P10 (team): Ocean Drake - Spawning in 0:36
39:38 building red P7 destroyed blue mid base tower
39:43 building red P7 destroyed blue mid inhibitor
39:48 share P3 (team): Malphite - Respawning in 40s
39:49 ping P7 (team): is on the way
40:10 ping P3 (team): signals enemy has vision here
40:11 ping P2 (team): signals to retreat
40:17 ping P3 (team): signals to retreat
40:17 ping P2 (team): signals enemy has vision here
40:17 objective red P7 took Ocean dragon (assist P10)
40:17 objective red team claimed dragon soul
40:18 kill P6 killed P5 (assist P8)
40:28 ping P2 (team): signals to retreat
40:50 building red P8 destroyed blue top inhibitor
40:54 P9 has hit a new personal best on Weakness Scattered: 45!
40:54 share P5 (team): Lux - Respawning in 27s
40:54 kill P1 killed P6 (assist P2)
40:54 kill P9 killed P4 (assist P7,P10)
40:56 building red P7 destroyed blue mid nexus tower
41:00 kill P8 killed P3 (assist P7,P9,P10)
41:00 kill P7 killed P2 (assist P6,P9,P10)
41:03 kill P9 killed P1 (assist P6,P7,P8,P10; double kill)
41:04 building red P7 destroyed blue mid nexus tower
41:10 chat P3 [All] #579: gg

Task for game 5660315825: judge each of its 13 chat lines (#1, #63, #89, #90, #91, #105, #110, #309, #380, #451, #493, #550, #579). Output one JSON line per chat line, with "game": 5660315825.


Now output the JSON Lines for all 144 chat lines above, game by game, and nothing else.
