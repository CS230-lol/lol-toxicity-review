"""data/built (+ DS histories.parquet) -> data/pilot/{games.json, events/<id>.json}. No Riot names, tags or puuids leave here.

usage: uv run python -m pipeline.prepare
"""
import csv, json, os, re, statistics
from pathlib import Path
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
BUILT, OUT = ROOT / "data" / "built", ROOT / "data" / "pilot"
DS = Path(os.environ.get("DS", Path.home() / "Documents" / "League of Legends" / "replay-dataset"))
TIERS = ["IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND", "MASTER", "GRANDMASTER", "CHALLENGER"]
QUEUES = {400: "Normal", 420: "Solo", 440: "Flex", 480: "Swift"}
DRAGONS = {"AIR_DRAGON": "Cloud", "EARTH_DRAGON": "Mountain", "FIRE_DRAGON": "Infernal", "WATER_DRAGON": "Ocean",
           "HEXTECH_DRAGON": "Hextech", "CHEMTECH_DRAGON": "Chemtech", "ELDER_DRAGON": "Elder"}
MONSTERS = {"BARON_NASHOR": "Baron", "RIFTHERALD": "Herald", "HORDE": "Voidgrubs", "ATAKHAN": "Atakhan"}
MULTI = {2: "double kill", 3: "triple kill", 4: "quadra kill", 5: "penta kill"}


def mmss(t):
    t = int(t); return f"{t // 60:02d}:{t % 60:02d}"


def tier_of(score):
    """rank_score -> tier name (Iron IV 0 LP = 0, +100 per division, Master+ = 2800 + LP)."""
    return "MASTER+" if score >= 2800 else TIERS[int(score) // 400]


class Scrubber:
    """Replace a game's Riot names (and name#tag) with P#, whole-word and any case, in every text. A name that is also a
    champion in the game (a player called "Mel") is replaced only where it names a player: "NAME - (Champ)", "NAME (Champ)"."""
    def __init__(self, players):
        champs = {p["champion"].lower() for p in players}
        pairs = []
        for p in players:
            pid = f"P{p['participant_id']}"
            if p.get("name") and p.get("tag"): pairs.append((f"{p['name']}#{p['tag']}", pid))
            if p.get("name"): pairs.append((p["name"], pid))
        pairs.sort(key=lambda x: -len(x[0]))
        self.rx = []
        for n, pid in pairs:
            tail = r"(?= -? ?\()" if n.lower() in champs else r"(?!\w)"
            self.rx.append((re.compile(r"(?<!\w)" + re.escape(n) + tail, re.I), pid))
        self.hits = 0

    def __call__(self, text):
        if not text: return text
        out = text
        for rx, pid in self.rx: out = rx.sub(pid, out)
        if out != text: self.hits += 1
        return out


def render(e, P):
    """One compact line per event; None to drop. P maps participant id -> 'P#'."""
    ty, d, a, tg = e["type"], e.get("data") or {}, e.get("actor"), e.get("target")
    ts, who = mmss(e["t"]), P.get(a, "?")
    if ty == "chat":
        return f"{ts} chat {who} [All]: {e['text']}"
    if ty == "ping":
        return f"{ts} ping {who} (team): {e['text']}"
    if ty == "share":
        return f"{ts} share {who} (team): {e['text']}"
    if ty == "kill":
        killer = P.get(a, "minions/turret") if a else "minions/turret"
        extra = []
        if d.get("assists"): extra.append("assist " + ",".join(P[x] for x in d["assists"] if x in P))
        if d.get("first_blood"): extra.append("first blood")
        if d.get("multikill", 1) >= 2: extra.append(MULTI.get(d["multikill"], "multikill"))
        if d.get("victim_streak", 0) >= 3: extra.append(f"shutdown of {d['victim_streak']}-kill streak")
        return f"{ts} kill {killer} killed {P.get(tg, '?')}" + (f" ({'; '.join(extra)})" if extra else "")
    if ty == "monster":
        m = d.get("monster")
        name = (DRAGONS.get(d.get("subtype"), "") + " dragon").strip() if m == "DRAGON" else MONSTERS.get(m, m)
        extra = (" (stolen)" if d.get("stolen") else "") + (" (assist " + ",".join(P[x] for x in d["assists"] if x in P) + ")" if d.get("assists") else "")
        return f"{ts} objective {e['team']} {who} took {name}{extra}"
    if ty == "building":
        b = "inhibitor" if d.get("building") == "INHIBITOR" else f"{(d.get('tower') or '').lower()} tower"
        return f"{ts} building {e['team']} {who if a else 'minions'} destroyed {d.get('lost_by')} {(d.get('lane') or '').lower()} {b}"
    if ty == "dragon_soul":
        return f"{ts} objective {e['team']} team claimed dragon soul"
    if ty in ("disconnect", "reconnect"):
        return f"{ts} {P.get(tg, '?')} {ty}ed" + (" (at game end)" if d.get("at_game_end") else "")
    if ty == "purchase":
        return f"{ts} {who} {e['text']}"
    if ty == "milestone":
        return f"{ts} {who} {e['text']}"
    if ty in ("announcement", "system"):
        return f"{ts} {ty}: {e['text']}"
    return f"{ts} {ty}: {e.get('text') or ''}"


def main():
    sample = list(csv.DictReader(open(ROOT / "data" / "sample_games.csv")))
    hist = pq.read_table(DS / "dataset" / "release" / "histories.parquet",
                         columns=["puuid", "game_id", "ends_session", "gap_after_min"]).to_pylist()
    hist = {(h["puuid"], h["game_id"]): h for h in hist}
    (OUT / "events").mkdir(parents=True, exist_ok=True)
    games, scrub_report = [], {}
    for order, row in enumerate(sample):
        gid = int(row["game_id"])
        g = json.load(open(BUILT / "games" / f"{gid}.json"))
        evs = [json.loads(l) for l in open(BUILT / "events" / f"{gid}.jsonl")]
        evs.sort(key=lambda e: e["seq"])
        players = g["players"]
        P = {p["participant_id"]: f"P{p['participant_id']}" for p in players}
        scrub = Scrubber(players)

        roster, tracked = [], []
        for p in players:
            r = p.get("rank") or {}
            roster.append({
                "pid": p["participant_id"], "team": p["team"], "champion": p["champion"], "position": p.get("position"),
                "tier": r.get("tier") if r.get("ranked") else None, "division": r.get("division") if r.get("ranked") else None,
                "win": p["win"], "k": p["stats"]["kills"], "d": p["stats"]["deaths"], "a": p["stats"]["assists"],
                "muted_by": p["behavior"]["players_that_muted_me"], "muted_all": p["behavior"]["muted_all"],
                "afk": p["behavior"]["was_afk"], "leaver": p["behavior"]["was_leaver"],
                "disconnected_s": p["behavior"]["disconnected_s"],
            })
            if p["participant_id"] in (g.get("tracked_participants") or []):
                h = hist.get((p["puuid"], gid)) or {}
                tracked.append({"pid": p["participant_id"], "ends_session": h.get("ends_session"),
                                "gap_after_min": h.get("gap_after_min")})

        out_ev, kills, towers, drakes, barons, chat_n, stars = [], {"blue": 0, "red": 0}, {"blue": 0, "red": 0}, {"blue": 0, "red": 0}, {"blue": 0, "red": 0}, 0, 0
        for e in evs:
            e = dict(e)
            if e["type"] in ("disconnect", "reconnect"): e["text"] = None   # names; re-rendered from target
            else: e["text"] = scrub(e.get("text"))
            if e["type"] == "kill" and e.get("target") in P:
                victim_team = next(p["team"] for p in players if p["participant_id"] == e["target"])
                kills["red" if victim_team == "blue" else "blue"] += 1
            if e["type"] == "building" and (e.get("data") or {}).get("building") == "TOWER": towers[e["team"]] += 1
            if e["type"] == "monster" and e["data"].get("monster") == "DRAGON": drakes[e["team"]] += 1
            if e["type"] == "monster" and e["data"].get("monster") == "BARON_NASHOR": barons[e["team"]] += 1
            if e["type"] == "chat":
                chat_n += 1; stars += "*" * 2 in (e["text"] or "")
            e["line"] = render(e, P)
            out_ev.append({k: e.get(k) for k in ("seq", "t", "t_source", "type", "actor", "target", "team", "channel", "text", "line")})
        json.dump(out_ev, open(OUT / "events" / f"{gid}.json", "w"), ensure_ascii=False)
        scrub_report[gid] = scrub.hits

        scores = sorted(p["rank"]["score"] for p in players if (p.get("rank") or {}).get("ranked"))
        med = tier_of(statistics.median_low(scores)) if scores else None
        games.append({
            "game_id": gid, "order": order, "why": row["why"], "queue_id": g["queue_id"], "queue": QUEUES.get(g["queue_id"], str(g["queue_id"])),
            "duration_s": g["duration_s"], "winner": g["winning_team"], "ended_by": g["ended_by"], "med_tier": med or row["med_tier"] or None,
            "kills": kills, "towers": towers, "dragons": drakes, "barons": barons, "chat_lines": chat_n, "stars": stars,
            "mutes": sum(r["muted_by"] for r in roster), "afk": sum(r["afk"] or r["leaver"] for r in roster),
            "disconnects": sum(1 for e in evs if e["type"] == "disconnect" and not (e.get("data") or {}).get("at_game_end")),
            "tracked": tracked, "tracked_stopped": any(t["ends_session"] for t in tracked), "sample_tracked": row["tracked"],
            "roster": roster,
        })
    json.dump(games, open(OUT / "games.json", "w"), ensure_ascii=False, indent=1)
    print(f"{len(games)} games, {sum(g['chat_lines'] for g in games)} chat lines, "
          f"{sum(scrub_report.values())} event texts had names scrubbed, "
          f"stopped-after games: {sum(g['tracked_stopped'] for g in games)}")


if __name__ == "__main__":
    main()
