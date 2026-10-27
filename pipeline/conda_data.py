"""Build the unit sets for CONDA-style labeling (E/I/A/O). Writes data/conda/<set>/games.json (+ gold.jsonl for CONDA).

  uv run python -m pipeline.conda_data conda-cal [--n 40]   # CONDA matches with gold labels, for calibrating the labelers
  uv run python -m pipeline.conda_data lol-pilot             # the 38 pilot games (data/sample_games.csv)
  uv run python -m pipeline.conda_data lol-test [--n 300]    # random LoL games with chat, pilot games excluded
  uv run python -m pipeline.conda_data lol-train [--n 1000]  # more random games for training, never in lol-test

A unit is one utterance: consecutive chat lines by the same player, at most 60 s apart, joined with " [SEPA] " (CONDA merges
a player's consecutive messages the same way). Unit id = seq of its first line (LoL) or the CONDA row Id.

The LoL samples are fixed: all eligible game ids are shuffled once with a fixed seed (data/conda/splits/lol-test-order.txt).
lol-test takes the first --n (at most 500), lol-train takes --n from position 500 on, so a larger --n later keeps the
earlier games and the two sets never share a game. Pilot games are in neither (they are used to tune the rubric).
Data folders: CONDA_DIR (default ../data/CONDA) and LOL_DIR (default ../data/lol-replay-events), next to this repo.
"""
import argparse, csv, json, os, random
from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq

from .prepare import QUEUES, Scrubber, render

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "conda"
CONDA_DIR = Path(os.environ.get("CONDA_DIR", ROOT.parent / "data" / "CONDA"))
LOL_DIR = Path(os.environ.get("LOL_DIR", ROOT.parent / "data" / "lol-replay-events"))
SEED = 230
MERGE_GAP_S = 60
# events kept as context in "compact" prompts; pings only shortly before a chat line
CONTEXT_TYPES = {"kill", "monster", "building", "dragon_soul", "disconnect", "reconnect"}
PING_WINDOW_S = 20


def mmss(t):
    s = "-" if t < 0 else ""
    t = abs(int(t))
    return f"{s}{t // 60:02d}:{t % 60:02d}"


def write(name, games, gold=None):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    json.dump(games, open(d / "games.json", "w"), ensure_ascii=False, indent=0)
    if gold is not None:
        with open(d / "gold.jsonl", "w") as f:
            for g in gold: f.write(json.dumps(g, ensure_ascii=False) + "\n")
    n = sum(len(g["units"]) for g in games)
    print(f"{name}: {len(games)} games, {n} units -> {d.relative_to(ROOT)}")


# ---------------------------------------------------------------- CONDA

def build_conda(n):
    rows = []
    for split in ("train", "valid", "test"):
        for r in csv.DictReader(open(CONDA_DIR / f"CONDA_{split}.csv", encoding="utf-8")):
            r["split"] = split
            rows.append(r)
    valid_matches = sorted({int(r["matchId"]) for r in rows if r["split"] == "valid"})
    pick = sorted(random.Random(SEED).sample(valid_matches, n))
    games, gold = [], []
    for mid in pick:
        ms = [r for r in rows if int(r["matchId"]) == mid]
        ms.sort(key=lambda r: (int(r["chatTime"]), int(r["Id"])))
        lines, units = [], []
        for r in ms:
            slot = int(r["playerSlot"])
            pid, team = slot + 1, "radiant" if slot < 5 else "dire"
            labeled = r["split"] != "test" and r["intentClass"]
            tag = f" #{r['Id']}" if labeled else ""
            lines.append({"t": int(r["chatTime"]), "chat": True, "uid": int(r["Id"]) if labeled else None,
                          "line": f"{mmss(int(r['chatTime']))} chat P{pid} [{team}]{tag}: {r['utterance']}"})
            if labeled:
                units.append({"id": int(r["Id"]), "actor": pid, "t": int(r["chatTime"]), "text": r["utterance"],
                              "conversation": int(r["conversationId"])})
                gold.append({"game": mid, "id": int(r["Id"]), "label": r["intentClass"], "split": r["split"],
                             "slotClasses": r["slotClasses"], "slotTokens": r["slotTokens"]})
        games.append({"game_id": mid, "game": "dota", "header": f"Match {mid} (Dota 2). Chat:\n", "lines": lines,
                      "units": units})
    write("conda-cal", games, gold)


# ---------------------------------------------------------------- LoL

def lol_tables(ids):
    ids = sorted(set(ids))
    filt = pc.field("game_id").isin(ids)
    ev = pq.read_table(LOL_DIR / "events.parquet", filters=filt).to_pylist()
    pl = pq.read_table(LOL_DIR / "players.parquet", filters=filt,
                       columns=["game_id", "participant_id", "team", "champion", "position", "name", "tag",
                                "rank_ranked", "rank_tier", "rank_division"]).to_pylist()
    gm = pq.read_table(LOL_DIR / "games.parquet", filters=filt,
                       columns=["game_id", "queue_id", "duration_s", "winning_team", "ended_by"]).to_pylist()
    by = lambda rows: {g: [r for r in rows if r["game_id"] == g] for g in ids}
    return by(ev), by(pl), {g["game_id"]: g for g in gm}


def build_lol_game(gid, evs, players, meta):
    evs = sorted(evs, key=lambda e: e["seq"])
    players = sorted(players, key=lambda p: p["participant_id"])
    P = {p["participant_id"]: f"P{p['participant_id']}" for p in players}
    scrub = Scrubber(players)
    roster = []
    for p in players:
        rank = f"{p['rank_tier']} {p['rank_division'] or ''}".strip() if p["rank_ranked"] and p["rank_tier"] else "unranked"
        roster.append(f"P{p['participant_id']} {p['team']} {p['position'] or '?'} {p['champion']} {rank}")
    header = (f"Game {gid}: League of Legends, queue {QUEUES.get(meta['queue_id'], meta['queue_id'])}. Roster:\n"
              + "\n".join(roster) + "\n\nEvents:\n")

    # units: consecutive chat lines by the same player within MERGE_GAP_S
    chats = [e for e in evs if e["type"] == "chat"]
    units, uid_of, last = [], {}, None
    for e in chats:
        text = scrub(e["text"]) or ""
        if last and last["actor"] == e["actor"] and e["t"] - last["t_last"] <= MERGE_GAP_S:
            last["lines"].append(e["seq"]); last["parts"].append(text); last["t_last"] = e["t"]
        else:
            last = {"id": e["seq"], "actor": e["actor"], "t": e["t"], "t_last": e["t"], "lines": [e["seq"]],
                    "parts": [text]}
            units.append(last)
        uid_of[e["seq"]] = last["id"]
    chat_times = [e["t"] for e in chats]

    lines = []
    for e in evs:
        e = dict(e)
        e["data"] = json.loads(e["data"]) if isinstance(e.get("data"), str) else (e.get("data") or {})
        if e["type"] in ("disconnect", "reconnect"):
            e["text"] = None
        else:
            e["text"] = scrub(e.get("text"))
        if e["type"] == "chat":
            head, _, text = render(e, P).partition(" [All]: ")
            lines.append({"t": e["t"], "chat": True, "uid": uid_of[e["seq"]],
                          "line": f"{head} [All] #{uid_of[e['seq']]}: {text}"})
        elif e["type"] in CONTEXT_TYPES:
            lines.append({"t": e["t"], "chat": False, "line": render(e, P)})
        elif e["type"] == "ping" and any(0 <= ct - e["t"] <= PING_WINDOW_S for ct in chat_times):
            lines.append({"t": e["t"], "chat": False, "line": render(e, P)})
    for u in units:
        u["text"] = " [SEPA] ".join(u.pop("parts")); u.pop("t_last")
    return {"game_id": gid, "game": "lol", "header": header, "lines": lines, "units": units,
            "queue_id": meta["queue_id"], "duration_s": meta["duration_s"], "winner": meta["winning_team"],
            "ended_by": meta["ended_by"], "roster": [{k: p[k] for k in ("participant_id", "team", "champion", "position")}
                                                       for p in players]}


def build_lol(name, ids):
    ev, pl, gm = lol_tables(ids)
    games = [build_lol_game(g, ev[g], pl[g], gm[g]) for g in sorted(set(ids)) if ev[g]]
    games = [g for g in games if g["units"]]
    write(name, games)


def pilot_ids():
    return [int(r["game_id"]) for r in csv.DictReader(open(ROOT / "data" / "sample_games.csv"))]


TEST_CAP = 500      # lol-test uses order[:n] with n <= 500; lol-train uses order[500:], so they never overlap


def lol_order():
    split = OUT / "splits" / "lol-test-order.txt"
    if split.exists():
        order = [int(x) for x in split.read_text().split()]
    else:
        ev = pq.read_table(LOL_DIR / "events.parquet", columns=["game_id", "type"],
                           filters=pc.field("type") == "chat")
        with_chat = sorted(set(ev.column("game_id").to_pylist()))
        pilot = set(pilot_ids())
        order = [g for g in with_chat if g not in pilot]
        random.Random(SEED).shuffle(order)
        split.parent.mkdir(parents=True, exist_ok=True)
        split.write_text("\n".join(map(str, order)) + "\n")
        print(f"fixed the LoL game order: {len(order)} eligible games -> {split.relative_to(ROOT)}")
    return order


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set", choices=["conda-cal", "lol-pilot", "lol-test", "lol-train"])
    ap.add_argument("--n", type=int)
    a = ap.parse_args()
    if a.set == "conda-cal": build_conda(a.n or 40)
    elif a.set == "lol-pilot": build_lol("lol-pilot", pilot_ids())
    elif a.set == "lol-test":
        n = a.n or 300
        if n > TEST_CAP: raise SystemExit(f"lol-test is capped at {TEST_CAP} games so it never overlaps lol-train")
        build_lol("lol-test", lol_order()[:n])
    else:
        build_lol("lol-train", lol_order()[TEST_CAP:TEST_CAP + (a.n or 1000)])


if __name__ == "__main__":
    main()
