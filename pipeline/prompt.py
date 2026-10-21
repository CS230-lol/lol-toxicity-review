"""Prompt pieces, laid out for prefix caching: RUBRIC (same for every request) -> roster (per game) -> event chunks (grow
line by line) -> question (last, never carried forward)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PILOT = ROOT / "data" / "pilot"

RUBRIC = """\
You label typed chat from League of Legends games (Summoner's Rift, 5v5) for a research study on in-game toxicity. The study
asks whether what players say to each other makes someone want to stop playing.

## Input

You get the game's roster, then the game's events in time order up to and including the chat line to judge, then the
question.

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

Judge only the line with the given #id, using the events before it as context: who said it (team, role, how their game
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

Return only a JSON object:
{"toxic": bool, "severity": 0|1|2|3, "target": "P1".."P10"|"blue"|"red"|"everyone"|"self"|"none",
 "category": "insult"|"slur"|"harassment"|"threat"|"flame_teammate"|"taunt"|"banter"|"other"|"none",
 "conclusion": "one sentence"}
"""

TARGETS = [f"P{i}" for i in range(1, 11)] + ["blue", "red", "everyone", "self", "none"]
CATEGORIES = ["insult", "slur", "harassment", "threat", "flame_teammate", "taunt", "banter", "other", "none"]
SCHEMA = {
    "type": "object",
    "properties": {
        "toxic": {"type": "boolean"},
        "severity": {"type": "integer", "enum": [0, 1, 2, 3]},
        "target": {"type": "string", "enum": TARGETS},
        "category": {"type": "string", "enum": CATEGORIES},
        "conclusion": {"type": "string"},
    },
    "required": ["toxic", "severity", "target", "category", "conclusion"],
    "additionalProperties": False,
}


def load_games():
    return json.load(open(PILOT / "games.json"))


def load_events(gid):
    return json.load(open(PILOT / "events" / f"{gid}.json"))


def roster_text(game):
    lines = [f"Game: queue {game['queue']}. Roster:"]
    for r in game["roster"]:
        rank = f"{r['tier']} {r['division'] or ''}".strip() if r["tier"] else "unranked"
        lines.append(f"P{r['pid']} {r['team']} {r['position'] or '?'} {r['champion']} {rank}")
    return "\n".join(lines) + "\n\nEvents:\n"


def event_line(e):
    """Chat lines carry their #id so the question can point at one."""
    if e["type"] == "chat":
        head, _, text = e["line"].partition(" [All]: ")
        return f"{head} [All] #{e['seq']}: {text}"
    return e["line"]


def game_requests(game):
    """Yield (chat_event, roster, chunks, question) per chat line, in order. chunks[i] holds the events after chat line
    i-1 up to and including chat line i, so request k's chunk list is request k-1's plus one."""
    evs = load_events(game["game_id"])
    roster = roster_text(game)
    chunks, buf = [], []
    team = {r["pid"]: r["team"] for r in game["roster"]}
    champ = {r["pid"]: r["champion"] for r in game["roster"]}
    for e in evs:
        buf.append(event_line(e))
        if e["type"] != "chat":
            continue
        chunks.append("\n".join(buf) + "\n"); buf = []
        sp = e["actor"]
        q = (f"Judge chat line #{e['seq']}, said by P{sp} ({team.get(sp, '?')} {champ.get(sp, '?')}):\n"
             f"{event_line(e)}\n\nIs this line toxic speech that could make a player want to stop playing? "
             f"Answer with the JSON object only.")
        yield e, roster, list(chunks), q
