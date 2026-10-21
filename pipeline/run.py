"""Run one model configuration over every chat line of the sample, caching each answer on disk.

usage (under aws-vault):  uv run python -m pipeline.run bedrock-haiku-low [--games 2] [--workers 6]
       dry run (no calls): uv run python -m pipeline.run bedrock-haiku-low --dry-run
Runs: bedrock-haiku-low, bedrock-luna-low, bedrock-luna-medium. Lines within a game go in order (each extends the previous cached prefix);
games run in parallel. Stops before any call once results/ledger.jsonl totals >= CAP_USD across all runs.
"""
import argparse, json, sys, threading, time, traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from .prices import CAP_USD, cost
from .prompt import RUBRIC, game_requests, load_games

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
LEDGER = RES / "ledger.jsonl"
RUNS = {"bedrock-haiku-low": ("haiku", "low"), "bedrock-luna-low": ("luna", "low"), "bedrock-luna-medium": ("luna", "medium")}


class Ledger:
    def __init__(self):
        self.lock = threading.Lock()
        self.total = sum(json.loads(l)["cost_usd"] for l in open(LEDGER)) if LEDGER.exists() else 0.0
        self.stopped = False

    def check(self):
        with self.lock:
            if self.total >= CAP_USD: self.stopped = True
            return not self.stopped

    def add(self, row):
        with self.lock:
            self.total += row["cost_usd"]
            with open(LEDGER, "a") as f: f.write(json.dumps(row) + "\n")


def make_client(model, effort):
    from . import clients
    return clients.Haiku(effort) if model == "haiku" else clients.Luna(effort)


def run_game(run, model, effort, game, ledger, client, log):
    gid = game["game_id"]; d = RES / run / str(gid); d.mkdir(parents=True, exist_ok=True)
    n_new = 0
    for e, roster, chunks, q in game_requests(game):
        f = d / f"{e['seq']}.json"
        if f.exists(): continue
        if not ledger.check():
            log(f"CAP reached (${ledger.total:.4f}); stopping {gid}"); return n_new
        try:
            out = client.call(roster, chunks, q, cache_key=f"tox-{gid}") if model == "luna" else client.call(roster, chunks, q)
        except Exception as ex:
            out = {"error": f"exception: {type(ex).__name__}: {str(ex)[:400]}", "usage": {}}
            log(f"{run} {gid}#{e['seq']} {out['error']}")
            if "403" in str(ex) or "PermissionDenied" in type(ex).__name__ or "AccessDenied" in str(ex):
                ledger.stopped = True; return n_new    # don't hammer a model we can't use
            continue                                   # not cached: retried next run
        c = cost(model, out["usage"])
        out.update(run=run, model=model, effort=effort, game_id=gid, seq=e["seq"], actor=e["actor"], text=e["text"],
                   cost_usd=c, at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        json.dump(out, open(f, "w"), ensure_ascii=False, indent=1)
        ledger.add({k: out.get(k) for k in ("at", "run", "model", "effort", "game_id", "seq", "latency_s", "stop", "error", "cost_usd")}
                   | {"usage": out["usage"]})
        n_new += 1
        if out.get("error"): log(f"{run} {gid}#{e['seq']} {out['error']}")
    return n_new


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run", choices=RUNS)
    ap.add_argument("--games", type=int, help="only the first N games (sample order) that have chat")
    ap.add_argument("--only", type=int, nargs="*", help="only these game ids")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    model, effort = RUNS[a.run]
    games = [g for g in load_games() if g["chat_lines"]]
    if a.only: games = [g for g in games if g["game_id"] in a.only]
    if a.games: games = games[:a.games]

    if a.dry_run:
        chars = calls = 0; ex = None
        for g in games:
            for e, roster, chunks, q in game_requests(g):
                calls += 1; chars += len(RUBRIC) + len(roster) + sum(map(len, chunks)) + len(q); ex = ex or (roster, chunks, q)
        print(f"{calls} calls, ~{chars / 4 / 1e6:.2f}M input tokens before caching (chars/4)")
        print("---- rubric", len(RUBRIC), "chars ----\n" + ex[0] + "".join(ex[1]) + "\n---- question ----\n" + ex[2])
        return

    RES.mkdir(exist_ok=True)
    ledger = Ledger(); client = make_client(model, effort)
    lock = threading.Lock()
    def log(msg):
        with lock: print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)
    log(f"{a.run}: {len(games)} games, ledger so far ${ledger.total:.4f} (cap ${CAP_USD:.2f})")
    t0 = time.time(); start_total = ledger.total
    def job(g):
        try:
            n = run_game(a.run, model, effort, g, ledger, client, log)
            if n: log(f"{a.run} {g['game_id']}: {n} new, run total ${ledger.total - start_total:.4f}")
        except Exception:
            log(traceback.format_exc())
    with ThreadPoolExecutor(a.workers) as ex: list(ex.map(job, games))
    log(f"done in {time.time() - t0:.0f}s; this run ${ledger.total - start_total:.4f}; ledger ${ledger.total:.4f}"
        + (" (STOPPED)" if ledger.stopped else ""))
    sys.exit(1 if ledger.stopped else 0)


if __name__ == "__main__":
    main()
