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

## Games in this message (2 games, 43 chat lines)

### Game 5660260235

Game: queue Solo. Roster:
P1 blue TOP Heimerdinger GRANDMASTER
P2 blue JUNGLE Olaf MASTER
P3 blue MIDDLE Nasus MASTER
P4 blue BOTTOM Zyra GRANDMASTER
P5 blue UTILITY Rakan MASTER
P6 red TOP Gangplank GRANDMASTER
P7 red JUNGLE Qiyana GRANDMASTER
P8 red MIDDLE Akali GRANDMASTER
P9 red BOTTOM Swain GRANDMASTER
P10 red UTILITY Rell MASTER

Events:
00:07 ping P1 (team): is asking for assistance
00:08 P6 reconnected
00:08 share P8 (team): Nasus - Alive
00:14 ping P10 (team): is on the way
00:18 share P9 (team): Zyra - Alive
00:34 ping P8 (team): is on the way
00:37 ping P2 (team): is asking for vision
00:39 ping P2 (team): signals enemy has vision here
01:43 ping P7 (team): is on the way
01:44 ping P6 (team): signals to be cautious
01:46 kill P9 killed P5 (assist P10; first blood)
01:49 share P9 (team): Rakan used Heal
01:49 share P9 (team): Rakan used Flash
01:50 share P10 (team): Rakan used Flash
01:50 share P5 (team): Rell used Hexflash
01:50 share P5 (team): Swain used Flash
01:50 ping P9 (team): is on the way
01:59 ping P9 (team): signals that enemies are missing
01:59 kill P4 killed P10
02:05 share P10 (team): Zyra used Flash
02:06 share P3 (team): Akali used Ignite
02:10 share P3 (team): Akali used Flash
02:26 ping P10 (team): is on the way
02:26 ping P10 (team): is asking for assistance
02:30 ping P4 (team): wants to push forward
02:30 ping P3 (team): signals that enemies are missing
02:31 ping P3 (team): has targeted P8 - (Akali)
02:34 ping P10 (team): is on the way
02:36 ping P10 (team): is asking for assistance
02:37 ping P10 (team): signals to be cautious
02:41 kill P9 killed P4
02:45 ping P2 (team): is on the way
02:46 share P5 (team): Swain used Ghost
02:47 ping P7 (team): signals that enemies are missing
02:49 share P4 (team): Teleport - Ready
02:49 ping P7 (team): is on the way
02:54 ping P5 (team): signals to be cautious
02:54 ping P8 (team): signals that enemies are missing
02:55 ping P2 (team): signals to be cautious
02:55 ping P8 (team): is on the way
02:56 ping P4 (team): is on the way
02:57 ping P2 (team): is on the way
02:57 ping P4 (team): wants to push forward
03:07 share P9 (team): Zyra Flash
03:07 share P9 (team): Zyra Teleport
03:10 ping P10 (team): is on the way
03:14 ping P10 (team): is on the way
03:14 ping P5 (team): signals that enemies are missing
03:19 ping P10 (team): signals enemy has vision here
03:22 ping P7 (team): is on the way
03:22 ping P9 (team): is on the way
03:23 P5 has hit a new milestone on Spread the Love: 23,425!
03:24 ping P10 (team): has targeted P4 - (Zyra)
03:24 ping P6 (team): signals that enemies are missing
03:25 ping P6 (team): signals that enemies are missing
03:26 ping P6 (team): is asking for assistance
03:26 ping P2 (team): is on the way
03:27 ping P1 (team): is on the way
03:33 ping P7 (team): has targeted P4 - (Zyra)
03:36 kill P7 killed P4 (assist P9)
03:39 ping P8 (team): signals that enemies are missing
03:47 kill P1 killed P6 (assist P2)
03:50 ping P3 (team): signals that enemies are missing
03:50 share P6 (team): Heimerdinger used Ignite
03:50 ping P3 (team): signals that enemies are missing
03:51 share P6 (team): Heimerdinger used Flash
03:59 ping P10 (team): signals to retreat
04:00 share P10 (team): Rakan - Alive
04:07 ping P10 (team): is on the way
04:08 ping P10 (team): is on the way
04:10 kill P7 killed P2
04:12 ping P10 (team): is on the way
04:21 ping P4 (team): signals that enemies are missing
04:21 ping P8 (team): is on the way
04:23 ping P4 (team): signals that enemies are missing
04:23 ping P5 (team): signals everyone to back away from P10 - (Rell)
04:26 ping P4 (team): has targeted P9 - (Swain)
04:27 share P10 (team): Nasus used Flash
04:27 ping P8 (team): signals to retreat
04:37 ping P4 (team): signals to retreat
04:45 share P10 (team): Olaf - Alive
04:52 ping P1 (team): signals to all in
04:54 ping P1 (team): has targeted P6 - (Gangplank)
04:55 share P1 (team): Gangplank Flash
04:57 share P1 (team): Gangplank Ignite
05:12 ping P7 (team): is on the way
05:13 ping P5 (team): signals to be cautious
05:14 ping P8 (team): signals that enemies are missing
05:16 ping P4 (team): signals that enemies are missing
05:18 share P10 (team): Olaf - Alive
05:19 ping P7 (team): is on the way
05:21 ping P1 (team): is asking for assistance
05:22 ping P1 (team): is asking for assistance
05:25 kill P3 killed P8
05:33 kill P7 killed P3 (assist P8)
05:34 ping P1 (team): is asking for assistance
05:34 P7 has hit a new milestone on Takedowns: 1,525!
05:37 ping P10 (team): wants to push forward
05:38 ping P10 (team): wants to push forward
05:42 share P3 (team): Qiyana - Alive
05:43 share P3 (team): Olaf - Alive
05:44 share P3 (team): Swain - Alive
05:44 share P7 (team): Olaf Flash
05:46 ping P4 (team): signals that enemies are missing
05:46 share P3 (team): Rakan - Alive
05:47 share P4 (team): Rell - Alive
05:47 share P3 (team): Rell - Alive
05:47 share P4 (team): Rell - Alive
05:47 ping P4 (team): signals that enemies are missing
05:48 ping P7 (team): is on the way
05:48 ping P6 (team): has targeted P1 - (Heimerdinger)
05:49 ping P1 (team): is asking for assistance
05:58 share P3 (team): Rell - Alive
05:59 share P3 (team): Rakan - Alive
05:59 share P3 (team): Olaf - Alive
06:00 share P3 (team): Olaf - Alive
06:01 share P3 (team): Qiyana - Alive
06:01 ping P1 (team): is asking for assistance
06:03 system: P5 (Rakan) has exchanged Heal to Teleport
06:07 kill P6 killed P1
06:08 ping P7 (team): is on the way
06:10 ping P7 (team): is asking for assistance
06:10 ping P1 (team): signals that enemies are missing
06:11 ping P7 (team): signals that enemies are missing
06:11 share P10 (team): Zyra Teleport
06:12 ping P5 (team): signals P2 - (Olaf) to fall back
06:14 ping P5 (team): is on the way
06:16 system: P5 (Rakan) has exchanged Teleport to Heal
06:18 ping P6 (team): signals that enemies are missing
06:19 ping P7 (team): is on the way
06:19 kill P2 killed P6 (assist P1,P5)
06:21 ping P10 (team): is on the way
06:28 kill P7 killed P2 (assist P6)
06:30 ping P2 (team): signals enemy has vision here
06:30 kill P4 killed P9
06:31 kill P10 killed P4 (assist P9)
06:54 ping P8 (team): signals that enemies are missing
06:55 ping P4 (team): signals that enemies are missing
06:55 share P8 (team): Rakan used Heal
06:58 ping P10 (team): signals to retreat
07:04 ping P10 (team): is asking for assistance
07:04 ping P10 (team): is on the way
07:05 ping P8 (team): is on the way
07:15 ping P1 (team): is asking for assistance
07:16 ping P7 (team): is on the way
07:17 share P1 (team): Gangplank Flash
07:18 share P6 (team): Wait For R - 70s
07:31 ping P10 (team): is on the way
07:33 ping P10 (team): signals to retreat
07:34 ping P5 (team): signals enemy has vision here
07:34 ping P7 (team): is on the way
07:39 ping P10 (team): signals to retreat
07:39 ping P5 (team): signals to be cautious
07:39 ping P10 (team): signals to retreat
07:40 ping P6 (team): signals to be cautious
07:41 kill P7 killed P1 (assist P6)
07:44 share P5 (team): Qiyana used Flash
07:48 ping P1 (team): signals that enemies are missing
07:49 ping P7 (team): signals that enemies are missing
07:50 ping P10 (team): is on the way
07:51 share P10 (team): Wait For Swain R - 17s
07:56 share P1 (team): Qiyana has a 466G bounty
07:57 ping P9 (team): signals that enemies are missing
08:04 ping P5 (team): signals enemy has vision here
08:17 ping P9 (team): is on the way
08:20 ping P8 (team): is on the way
08:21 ping P8 (team): is on the way
08:23 share P9 (team): Wait For E - 6s
08:23 ping P5 (team): signals that enemies are missing
08:24 ping P7 (team): signals to all in
08:25 ping P10 (team): signals to be cautious
08:27 ping P10 (team): signals to be cautious
08:39 ping P9 (team): is on the way
08:41 kill P8 killed P3
08:43 share P1 (team): Qiyana - Alive
08:44 share P1 (team): Olaf - Alive
08:47 ping P5 (team): is on the way
08:47 ping P10 (team): signals to be cautious
08:52 ping P1 (team): signals that enemies are missing
08:52 objective red P7 took Voidgrubs
08:56 share P10 (team): Rakan used Flash
09:02 objective red P7 took Voidgrubs
09:04 ping P3 (team): signals that enemies are missing
09:05 ping P3 (team): signals that enemies are missing
09:05 ping P7 (team): is on the way
09:05 ping P3 (team): signals that enemies are missing
09:08 ping P10 (team): signals that enemies are missing
09:10 share P8 (team): Nasus Teleport
09:10 objective red P7 took Voidgrubs
09:15 share P1 (team): Olaf - Alive
09:18 ping P10 (team): is on the way
09:19 share P3 (team): Olaf - Alive
09:19 ping P8 (team): is on the way
09:19 share P3 (team): Olaf - Alive
09:21 share P3 (team): Olaf - Alive
09:27 ping P6 (team): signals that enemies are missing
09:31 ping P1 (team): is asking for assistance
09:35 ping P7 (team): is on the way
09:36 ping P6 (team): is asking for assistance
09:37 ping P1 (team): is asking for assistance
09:42 ping P7 (team): is on the way
09:46 ping P5 (team): signals to be cautious
09:46 ping P6 (team): signals that enemies are missing
09:47 kill P7 killed P3 (assist P8)
09:50 ping P8 (team): signals that enemies are missing
09:52 share P7 (team): Nasus used Flash
09:52 kill P6 killed P2
09:53 kill P6 killed P1 (double kill)
09:56 share P1 (team): Olaf - Respawning in 16s
09:57 ping P6 (team): signals that enemies are missing
09:58 chat P1 [All] #210: rep jg
09:58 chat P1 [All] #211: ty
10:00 chat P1 [All] #212: dogshit
10:04 chat P6 [All] #213: xd?
10:10 share P1 (team): Olaf - Respawning in 1s
10:12 share P1 (team): Olaf - Respawning in 0s
10:15 chat P6 [All] #216: u got cooked twice
10:21 ping P8 (team): signals that enemies are missing
10:28 ping P3 (team): signals that enemies are missing
10:29 ping P10 (team): is on the way
10:31 ping P10 (team): is on the way
10:34 objective red P7 took Infernal dragon (assist P10)
10:42 ping P7 (team): is on the way
10:42 share P9 (team): Zyra used Flash
10:42 share P6 (team): Wait For R - 57s
10:43 ping P6 (team): signals to be cautious
10:45 ping P6 (team): signals that enemies are missing
10:49 share P1 (team): Olaf - Alive
10:50 share P10 (team): Wait For Qiyana R - 32s
10:54 share P10 (team): Wait For Qiyana R - 29s
10:57 share P10 (team): Zyra Flash
11:07 share P8 (team): Nasus used R - Fury of the Sands
11:11 ping P9 (team): signals that enemies are missing
11:17 ping P8 (team): signals that enemies are missing
11:19 share P9 (team): Rakan used R - The Quickness
11:20 ping P8 (team): wants to push forward
11:25 ping P9 (team): signals enemy has vision here
11:31 ping P9 (team): signals that enemies are missing
11:31 kill P3 killed P8
11:32 ping P4 (team): signals to retreat
11:32 ping P9 (team): signals enemy has vision here
11:32 ping P8 (team): signals that enemies are missing
11:33 system: P5 (Rakan) has exchanged Flash to Ignite
11:35 ping P10 (team): is asking for assistance
11:35 kill P7 killed P3 (assist P8)
11:36 ping P2 (team): is on the way
11:38 share P3 (team): Qiyana has a 584G bounty
11:38 share P3 (team): Olaf - Alive
11:39 share P3 (team): Olaf - Alive
11:39 ping P7 (team): is on the way
11:39 share P3 (team): Qiyana - Alive
11:40 share P3 (team): Qiyana - Alive
11:41 system: P5 (Rakan) has exchanged Ignite to Flash
11:46 kill P9 killed P5 (assist P10)
11:49 ping P3 (team): signals that enemies are missing
11:50 ping P3 (team): signals that enemies are missing
11:51 ping P7 (team): is on the way
11:52 kill P9 killed P2 (assist P10; double kill)
11:54 share P10 (team): Swain - Alive
11:55 ping P3 (team): signals that enemies are missing
11:55 chat P1 [All] #260: rep
11:55 ping P3 (team): signals that enemies are missing
11:56 ping P3 (team): signals that enemies are missing
11:58 chat P3 [All] #263: yes
11:59 ping P10 (team): signals that enemies are missing
11:59 chat P3 [All] #265: reporty him
11:59 chat P3 [All] #266: pls
12:03 share P5 (team): Swain used Ghost
12:09 ping P10 (team): is on the way
12:11 kill P7 killed P1 (assist P6)
12:14 share P5 (team): Qiyana - Alive
12:19 kill P9 killed P4 (assist P10)
12:23 kill P4 killed P10
12:34 kill P8 killed P3
12:49 ping P1 (team): is on the way
12:50 ping P1 (team): is asking for assistance
12:52 ping P1 (team): is asking for assistance
13:00 ping P1 (team): signals that enemies are missing
13:01 ping P10 (team): is on the way
13:03 chat P1 [All] #279: blind
13:04 kill minions/turret killed P6
13:05 ping P8 (team): is on the way
13:09 ping P10 (team): is asking for assistance
13:09 ping P10 (team): is on the way
13:21 ping P1 (team): wants to push forward
13:22 kill P7 killed P2 (assist P10)
13:29 ping P10 (team): is on the way
13:31 ping P10 (team): is on the way
13:37 kill P7 killed P5 (assist P9,P10)
13:38 kill P4 killed P10 (assist P5)
13:42 kill P9 killed P4 (assist P10)
13:43 ping P7 (team): is on the way
13:43 share P6 (team): Wait For R - 23s
13:48 share P5 (team): Qiyana used Flash
13:49 share P5 (team): Rell used Hexflash
13:50 share P10 (team): Nasus Flash
13:52 ping P6 (team): signals that enemies are missing
13:52 building blue P1 destroyed red top outer tower
13:57 ping P10 (team): signals that enemies are missing
13:57 kill P8 killed P3
14:01 kill P7 killed P1
14:02 ping P6 (team): signals that enemies are missing
14:08 share P10 (team): Mountain Drake - Spawning in 1:27
14:17 ping P10 (team): signals that enemies are missing
14:17 share P10 (team): Olaf - Alive
14:17 chat P3 [All] #305: fast as hell with t1 boots
14:40 chat P8 [All] #306: not even just e give so much distance
14:40 building red P6 destroyed blue top outer tower
14:45 ping P5 (team): signals to be cautious
14:48 ping P8 (team): is on the way
14:49 share P8 (team): Nasus - Alive
14:50 share P10 (team): Mountain Drake - Spawning in 0:44
14:50 ping P8 (team): is on the way
14:52 ping P5 (team): signals to retreat
15:00 ping P6 (team): signals that enemies are missing
15:00 share P7 (team): Nasus Unleashed Teleport
15:01 announcement: Objective Bounties are available soon
15:02 share P7 (team): Nasus used Flash
15:07 ping P10 (team): signals to retreat
15:07 ping P10 (team): signals enemy has vision here
15:11 ping P7 (team): is on the way
15:11 chat P4 [All] #321: Gg
15:12 chat P3 [All] #322: gg
15:12 chat P1 [All] #323: GG!
15:16 P4 disconnected (at game end)
15:17 P9 disconnected (at game end)
15:17 P2 disconnected (at game end)
15:17 P5 disconnected (at game end)
15:17 chat P8 [All] #328: gg
15:18 P3 disconnected (at game end)
15:18 P6 disconnected (at game end)
15:19 P1 disconnected (at game end)

Task for game 5660260235: judge each of its 16 chat lines (#210, #211, #212, #213, #216, #260, #263, #265, #266, #279, #305, #306, #321, #322, #323, #328). Output one JSON line per chat line, with "game": 5660260235.


### Game 5660438990

Game: queue Swift. Roster:
P1 blue TOP Garen unranked
P2 blue JUNGLE Graves EMERALD IV
P3 blue MIDDLE Sion PLATINUM IV
P4 blue BOTTOM Kog'Maw EMERALD III
P5 blue UTILITY Morgana EMERALD II
P6 red TOP Draven unranked
P7 red JUNGLE Nasus GOLD II
P8 red MIDDLE Katarina SILVER I
P9 red BOTTOM Ziggs unranked
P10 red UTILITY Pyke PLATINUM I

Events:
00:08 P6 purchased Guardian's Hammer
00:54 ping P10 (team): signals enemy has vision here
00:54 ping P4 (team): signals that enemies are missing
01:11 kill P6 killed P1 (first blood)
01:27 chat P1 [All] #4: ruderr
01:33 chat P1 [All] #5: ill get u
01:43 kill P4 killed P10 (assist P5)
01:53 ping P1 (team): signals that enemies are missing
02:03 ping P4 (team): signals that enemies are missing
02:10 share P8 (team): Sion Flash
02:11 share P8 (team): Sion Flash
02:15 ping P6 (team): signals to retreat
02:20 ping P6 (team): signals to retreat
02:26 ping P1 (team): signals enemy has vision here
02:29 ping P8 (team): signals that enemies are missing
02:47 ping P8 (team): is asking for assistance
02:54 chat P6 [All] #16: report pyke
03:13 kill P8 killed P3 (assist P10)
03:14 kill P9 killed P5
03:15 ping P3 (team): has targeted P10 - (Pyke)
03:15 ping P2 (team): is on the way
03:15 ping P3 (team): has targeted P10 - (Pyke)
03:27 kill P2 killed P10
03:32 kill P8 killed P2 (assist P10)
03:34 share P6 (team): Pyke - Respawning in 6s
03:34 chat P10 [All] #25: <3
03:36 ping P10 (team): signals to be cautious
03:38 chat P6 [All] #27: ?
03:38 kill P4 killed P9
03:40 chat P10 [All] #29: LOL
03:43 share P3 (team): Morgana - Alive
03:44 share P3 (team): Morgana - Alive
03:51 share P3 (team): Pyke - Alive
03:52 share P3 (team): Pyke - Alive
03:54 chat P6 [All] #34: ?
03:55 ping P1 (team): signals enemy has vision here
03:57 ping P2 (team): is on the way
03:57 share P4 (team): Ziggs Teleport
03:57 ping P1 (team): has targeted P7 - (Nasus)
04:00 ping P2 (team): is asking for assistance
04:01 ping P5 (team): signals that enemies are missing
04:02 ping P5 (team): signals that enemies are missing
04:13 ping P1 (team): signals that enemies are missing
04:13 ping P2 (team): is on the way
04:14 ping P1 (team): signals that enemies are missing
04:39 ping P1 (team): is on the way
04:42 kill P8 killed P2
04:43 kill P4 killed P10 (assist P5)
04:46 kill P5 killed P9
05:05 share P4 (team): Draven R
05:15 ping P8 (team): signals that enemies are missing
05:16 ping P4 (team): signals to retreat
05:18 ping P3 (team): is on the way
05:18 ping P6 (team): signals to retreat
05:18 ping P3 (team): is on the way
05:18 ping P4 (team): signals enemy has vision here
05:19 ping P6 (team): signals to retreat
05:19 ping P3 (team): is on the way
05:20 ping P6 (team): signals to retreat
05:20 ping P3 (team): is on the way
05:20 ping P6 (team): signals to retreat
05:20 ping P3 (team): is on the way
05:21 ping P3 (team): is on the way
05:21 chat P6 [All] #63: OKAY
05:23 ping P7 (team): is on the way
05:27 ping P4 (team): signals to retreat
05:39 kill P9 killed P3 (assist P7)
06:14 ping P2 (team): is on the way
06:31 ping P3 (team): has targeted P10 - (Pyke)
06:32 ping P6 (team): signals enemy has vision here
06:33 ping P3 (team): has targeted P10 - (Pyke)
06:33 ping P6 (team): signals enemy has vision here
06:33 ping P3 (team): has targeted P10 - (Pyke)
06:35 ping P9 (team): signals that enemies are missing
06:38 system: Draven has 150 stacks of Adoration!
06:46 objective blue P2 took Infernal dragon (assist P5)
06:51 ping P9 (team): signals that enemies are missing
06:54 kill P8 killed P2 (assist P10)
07:03 ping P3 (team): has targeted P10 - (Pyke)
07:04 share P6 (team): Garen used Flash
07:07 ping P3 (team): has targeted P10 - (Pyke)
07:09 kill P3 killed P10
07:11 kill P3 killed P8 (double kill; shutdown of 4-kill streak)
07:14 chat P2 [All] #83: lmao
07:20 kill P4 killed P9
07:34 ping P1 (team): has targeted P6 - (Draven)
07:34 ping P2 (team): is on the way
07:48 kill P8 killed P3 (assist P10)
07:52 kill P6 killed P1
07:54 kill P1 killed P6 (assist P2)
07:57 chat P6 [All] #90: trash
07:59 chat P6 [All] #91: ty for the stacks.
08:11 kill P4 killed P9 (assist P5)
08:19 building blue P4 destroyed red bot outer tower
08:20 share P1 (team): Kog'Maw has a 400G bounty
08:21 share P1 (team): Kog'Maw has a 400G bounty
08:33 ping P7 (team): is on the way
08:40 ping P8 (team): signals that enemies are missing
08:40 ping P7 (team): is on the way
08:54 kill P9 killed P5 (assist P7,P10)
08:54 kill P4 killed P7 (assist P5)
08:56 ping P7 (team): has targeted P4 - (Kog'Maw)
08:56 kill P9 killed P4 (assist P7; double kill; shutdown of 6-kill streak)
09:11 share P4 (team): Nasus used Flash
09:12 share P4 (team): Nasus used R - Fury of the Sands
09:13 share P4 (team): Ziggs used R - Mega Inferno Bomb
09:18 ping P1 (team): signals enemy has vision here
09:19 ping P1 (team): signals enemy has vision here
09:22 building red P6 destroyed blue top outer tower
09:32 kill P2 killed P9
09:37 ping P8 (team): signals that enemies are missing
09:40 ping P4 (team): is on the way
09:44 kill P6 killed P1
09:51 ping P4 (team): is on the way
09:57 kill P10 killed P2
09:58 kill P6 killed P5
09:59 kill P5 killed P6 (assist P4)
10:00 chat P10 [All] #117: <3
10:00 ping P6 (team): signals to be cautious
10:01 chat P6 [All] #119: >?
10:07 chat P6 [All] #120: nice int
10:42 building red P8 destroyed blue mid outer tower
10:49 kill P10 killed P3 (assist P8)
10:59 kill P6 killed P4
11:03 ping P8 (team): is on the way
11:05 share P4 (team): Draven used Ignite
11:07 P2 has hit a new milestone on Reloading Rapidly: 4,600!
11:10 chat P4 [All] #127: wow that was some lucky crits
11:11 kill P6 killed P5 (assist P7)
11:13 P8 has hit a new milestone on Sinister Slashes: 17,195!
11:15 kill P2 killed P8
11:20 share P8 (team): Wait For R - 10s
11:27 ping P10 (team): signals to be cautious
11:30 ping P7 (team): is on the way
11:33 chat P4 [All] #134: 3 crits on 25% is isane
11:39 chat P6 [All] #135: even without crits you lose buddy!
11:41 chat P6 [All] #136: lethality Diff!
11:44 share P4 (team): Mountain Drake - Spawning in 0:02
11:45 ping P7 (team): is on the way
11:46 kill P9 killed P2
11:50 ping P8 (team): signals that enemies are missing
11:50 ping P7 (team): signals that enemies are missing
11:59 ping P3 (team): is asking for assistance
12:01 ping P10 (team): is on the way
12:03 ping P10 (team): is on the way
12:04 kill P8 killed P4
12:06 kill P6 killed P5 (assist P8)
12:06 kill P3 killed P8 (assist P4,P5)
12:14 ping P2 (team): is on the way
12:17 objective red P7 took Mountain dragon (assist P9,P10)
12:28 kill P10 killed P3 (assist P6,P7,P9)
12:35 ping P8 (team): signals that enemies are missing
12:41 building blue P1 destroyed red top outer tower
12:57 building red P9 destroyed blue bot outer tower
12:59 kill P6 killed P2
13:04 kill P1 killed P6 (assist P2; shutdown of 4-kill streak)
13:15 chat P6 [All] #156: wow your first actual kill on me and thats when im not fightiong you
13:16 chat P6 [All] #157: LOL
13:16 ping P10 (team): signals that enemies are missing
13:25 building blue P4 destroyed red mid outer tower
13:35 kill P9 killed P4 (assist P7,P10)
13:39 kill P4 killed P10 (assist P5; shutdown of 3-kill streak)
13:43 kill P8 killed P5 (assist P7,P9,P10)
13:45 share P4 (team): Pyke used Flash
13:45 share P4 (team): Pyke used Ignite
13:46 share P4 (team): Pyke used R - Death From Below
13:46 share P4 (team): Ziggs used R - Mega Inferno Bomb
13:48 kill P8 killed P2 (assist P9; double kill)
13:59 building red P9 destroyed blue mid inner tower
14:00 ping P1 (team): signals that enemies are missing
14:01 ping P1 (team): signals that enemies are missing
14:21 ping P2 (team): is on the way
14:25 ping P2 (team): is on the way
14:33 ping P6 (team): signals to all in
14:39 ping P6 (team): signals to all in
14:40 kill P8 killed P5
14:43 kill P4 killed P8 (assist P2,P5; shutdown of 3-kill streak)
14:47 kill P6 killed P3
14:49 kill P7 killed P2 (assist P8)
14:56 ping P10 (team): signals that enemies are missing
14:57 ping P10 (team): signals that enemies are missing
14:57 ping P10 (team): signals to all in
14:58 share P8 (team): Kog'Maw Barrier
14:58 ping P10 (team): signals to all in
15:00 building red minions destroyed blue top inner tower
15:04 ping P7 (team): is on the way
15:09 chat P4 [All] #186: gg 2v5
15:11 chat P6 [All] #187: ERZ
15:11 chat P7 [All] #188: g
15:11 chat P10 [All] #189: GG
15:11 P2 disconnected (at game end)
15:12 chat P6 [All] #191: EZ
15:12 chat P8 [All] #192: gg
15:12 chat P6 [All] #193: EZ

Task for game 5660438990: judge each of its 27 chat lines (#4, #5, #16, #25, #27, #29, #34, #63, #83, #90, #91, #117, #119, #120, #127, #134, #135, #136, #156, #157, #186, #187, #188, #189, #191, #192, #193). Output one JSON line per chat line, with "game": 5660438990.


Now output the JSON Lines for all 43 chat lines above, game by game, and nothing else.
