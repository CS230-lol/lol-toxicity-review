"""Label a unit set with E/I/A/O through the signed-in `claude` or `codex` CLI (billed to those subscriptions).

  uv run python -m pipeline.conda_run <set> <run> [--context compact|chat] [--limit N | --only <id> ...] [--dry-run]

<set>: conda-cal, lol-pilot or lol-test (built by pipeline.conda_data). <run>: one of RUNS below, named <model>-<effort>.
Several games go into one call (up to --pack-units units / --pack-games games) to spread the CLI's fixed ~8-15k tokens of
overhead. Each game's labels are cached in labels/conda/<set>/<name>/<game>.json, so a rerun only sends games that are
missing or incomplete. <name> is the run, plus "+chat" for --context chat. Every call is logged to
labels/conda/ledger.jsonl (tokens, API-equivalent USD, latency): Goal 4 uses these numbers.

--units FILE  restrict to the unit ids in a JSON file {game_id: [ids]} (e.g. disputes from pipeline.conda_score), and
              store under --name (default <run>[+chat]-adj).
--dry-run     print the first call's prompt size and the start of its prompt, call nothing.
"""
import argparse, json, subprocess, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, LABELS, PROMPTS = ROOT / "data" / "conda", ROOT / "labels" / "conda", ROOT / "prompts" / "conda"
LEDGER = LABELS / "ledger.jsonl"
RUNS = {
    # full model ids, not the CLI's "haiku"/"sonnet" aliases: an alias follows the installed CLI version
    "haiku-low": ("claude", "claude-haiku-5-5", "low"), "haiku-medium": ("claude", "claude-haiku-5-5", "medium"),
    "sonnet-low": ("claude", "claude-sonnet-5-5", "low"), "sonnet-medium": ("claude", "claude-sonnet-5-5", "medium"),
    "opus-low": ("claude", "claude-opus-5-5", "low"),
    "luna-low": ("codex", "gpt-6-luna", "low"), "luna-medium": ("codex", "gpt-6-luna", "medium"),
    "sol-low": ("codex", "gpt-6-sol", "low"), "astra-low": ("codex", "gpt-6-astra", "low"),
}
# API-equivalent USD per 1M tokens for codex calls (Bedrock us. rate cards, see NOTES.md); for the cost column only.
CODEX_EQUIV = {
    "gpt-6-luna": {"input": 0.11, "cache_read": 0.011, "output": 0.55},
    "gpt-6-sol": {"input": 2.2, "cache_read": 0.22, "output": 11.0},
    "gpt-6-astra": {"input": 11.0, "cache_read": 1.1, "output": 55.0},
}
CLASSES = ["E", "I", "A", "O"]
ITEM = {
    "type": "object",
    "properties": {"game": {"type": "integer"}, "id": {"type": "integer"}, "reasoning": {"type": "string"},
                   "label": {"type": "string", "enum": CLASSES}, "context_label": {"type": "string", "enum": CLASSES}},
    "required": ["game", "id", "reasoning", "label", "context_label"], "additionalProperties": False,
}
SCHEMA = {"type": "object", "properties": {"labels": {"type": "array", "items": ITEM}},
          "required": ["labels"], "additionalProperties": False}


def rubric(game):
    inp = (PROMPTS / ("input_dota.md" if game == "dota" else "input_lol.md")).read_text().strip()
    return (PROMPTS / "rubric.md").read_text().replace("{INPUT}", inp)


def game_block(g, ids, context):
    lines = g["lines"] if context == "compact" else [l for l in g["lines"] if l["chat"]]
    header = g["header"] if context == "compact" else g["header"].replace("Events:", "Chat (other events hidden):")
    want = [u for u in g["units"] if u["id"] in ids]
    task = "\n".join(f"#{u['id']} P{u['actor']}: {u['text']}" for u in want)
    return (f"### Game {g['game_id']}\n\n{header}" + "\n".join(l["line"] for l in lines)
            + f"\n\nUnits to label in game {g['game_id']} ({len(want)}):\n{task}\n")


def user_prompt(pack, context):
    n = sum(len(ids) for _, ids in pack)
    return ("\n\n".join(game_block(g, ids, context) for g, ids in pack)
            + f'\n\nReturn the {{"labels": [...]}} JSON object now: exactly {n} items, one per unit listed above, '
              f"game by game, with each item's \"game\" set to its game id.\n")


def run_claude(model, effort, system, prompt, cwd):
    cmd = ["claude", "-p", "--model", model, "--effort", effort, "--tools", "", "--no-session-persistence",
           "--setting-sources", "", "--strict-mcp-config", "--output-format", "json",
           "--system-prompt", system, "--json-schema", json.dumps(SCHEMA)]
    p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, timeout=1800)
    try:
        d = json.loads(p.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"claude exit {p.returncode}: {(p.stderr or p.stdout)[-400:]}")
    if d.get("is_error"): raise RuntimeError(f"claude error: {str(d.get('result'))[:400]}")
    out = d.get("structured_output") or json.loads(d["result"])
    u = d.get("usage") or {}
    usage = {"input": u.get("input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0),
             "cache_read": u.get("cache_read_input_tokens", 0), "output": u.get("output_tokens", 0)}
    return out, usage, d.get("total_cost_usd"), ",".join((d.get("modelUsage") or {}).keys()) or model


def run_codex(model, effort, system, prompt, cwd):
    with tempfile.TemporaryDirectory() as td:
        rub, sch, last = Path(td) / "rubric.md", Path(td) / "schema.json", Path(td) / "last.json"
        rub.write_text(system); sch.write_text(json.dumps(SCHEMA))
        cmd = ["codex", "exec", "--ignore-user-config", "-m", model, "-c", f"model_reasoning_effort={effort}",
               "-c", f'model_instructions_file="{rub}"', "--skip-git-repo-check", "--ephemeral", "-s", "read-only",
               "-C", cwd, "--json", "--output-schema", str(sch), "-o", str(last), "-"]
        p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=1800)
        u = {}
        for line in p.stdout.splitlines():
            try: e = json.loads(line)
            except json.JSONDecodeError: continue
            if e.get("type") == "turn.completed": u = e.get("usage") or {}
            if e.get("type") in ("turn.failed", "error"): raise RuntimeError(f"codex: {json.dumps(e)[:400]}")
        if not last.exists(): raise RuntimeError(f"codex wrote no answer (exit {p.returncode}): {p.stderr[-400:]}")
        out = json.loads(last.read_text())
    cached = u.get("cached_input_tokens", 0)
    usage = {"input": u.get("input_tokens", 0) - cached, "cache_write": u.get("cache_write_input_tokens", 0),
             "cache_read": cached, "output": u.get("output_tokens", 0)}
    rate = CODEX_EQUIV.get(model, {})
    equiv = sum(usage[k] * rate[k] for k in rate) / 1e6 if rate else None
    return out, usage, equiv, model


def packs(todo, pack_units, pack_games):
    out, cur, n = [], [], 0
    for g, ids in todo:
        if cur and (n + len(ids) > pack_units or len(cur) >= pack_games):
            out.append(cur); cur, n = [], 0
        cur.append((g, ids)); n += len(ids)
    if cur: out.append(cur)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set"); ap.add_argument("run", choices=RUNS)
    ap.add_argument("--context", choices=["compact", "chat"], default="compact")
    ap.add_argument("--limit", type=int, help="only the first N games of the set")
    ap.add_argument("--only", type=int, nargs="*")
    ap.add_argument("--units", help="JSON {game_id: [unit ids]} to restrict to (adjudication)")
    ap.add_argument("--name", help="folder name for the labels (default: run, +chat, or <run>-adj with --units)")
    ap.add_argument("--pack-units", type=int, default=80); ap.add_argument("--pack-games", type=int, default=10)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    tool, model, effort = RUNS[a.run]
    if not (DATA / a.set / "games.json").exists():
        raise SystemExit(f"{a.set} isn't built yet: run `uv run python -m pipeline.conda_data {a.set}` first")
    games = json.load(open(DATA / a.set / "games.json"))
    if a.only: games = [g for g in games if g["game_id"] in a.only]
    if a.limit: games = games[:a.limit]
    restrict = {int(k): set(v) for k, v in json.load(open(a.units)).items()} if a.units else None
    name = a.name or (a.run + ("+chat" if a.context == "chat" else "") + ("-adj" if a.units else ""))
    out_dir = LABELS / a.set / name

    todo = []
    for g in games:
        ids = {u["id"] for u in g["units"]}
        if restrict is not None: ids &= restrict.get(g["game_id"], set())
        f = out_dir / f"{g['game_id']}.json"
        if f.exists(): ids -= {v["id"] for v in json.load(open(f))["labels"]}
        if ids: todo.append((g, ids))
    if not todo:
        print(f"{a.set}/{name}: nothing to do"); return
    system = rubric(games[0]["game"])
    ps = packs(todo, a.pack_units, a.pack_games)
    print(f"{a.set}/{name}: {sum(len(i) for _, i in todo)} units in {len(todo)} games -> {len(ps)} calls "
          f"({tool} {model} effort={effort}, context={a.context})")
    if a.dry_run:
        up = user_prompt(ps[0], a.context)
        total = sum(len(user_prompt(p, a.context)) for p in ps)
        print(f"system prompt ~{len(system) // 4:,} tokens; first call ~{len(up) // 4:,} tokens; "
              f"all calls ~{(total + len(system) * len(ps)) // 4:,} tokens of prompt (plus the CLI's own overhead)\n")
        print(up[:3000] + ("\n…" if len(up) > 3000 else ""))
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    empty = tempfile.mkdtemp(prefix="conda-cli-")       # neutral cwd: no repo files, no CLAUDE.md / AGENTS.md
    fn = run_claude if tool == "claude" else run_codex

    def job(pack):
        t0 = time.time()
        gids = [g["game_id"] for g, _ in pack]
        want = {(g["game_id"], i) for g, ids in pack for i in ids}
        try:
            out, usage, cost, model_id = fn(model, effort, system, user_prompt(pack, a.context), empty)
        except Exception as ex:
            with lock: print(f"  games {gids}: FAILED {type(ex).__name__}: {str(ex)[:400]}", flush=True)
            return
        got = {}
        for v in out.get("labels", []):
            try: k = (int(v["game"]), int(v["id"]))
            except (KeyError, TypeError, ValueError): continue
            if k in want: got[k] = v
        at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with lock:
            for g, ids in pack:
                f = out_dir / f"{g['game_id']}.json"
                rec = json.load(open(f)) if f.exists() else {"set": a.set, "run": name, "model": model_id, "tool": tool,
                                                             "effort": effort, "context": a.context,
                                                             "game_id": g["game_id"], "labels": []}
                rec["labels"] += [got[(g["game_id"], i)] for i in sorted(ids) if (g["game_id"], i) in got]
                rec["labels"].sort(key=lambda v: v["id"])
                rec["at"] = at
                json.dump(rec, open(f, "w"), ensure_ascii=False, indent=1)
            LEDGER.parent.mkdir(parents=True, exist_ok=True)
            with open(LEDGER, "a") as fl:
                fl.write(json.dumps({"at": at, "set": a.set, "run": name, "tool": tool, "model": model_id,
                                     "effort": effort, "context": a.context, "games": gids, "units": len(want),
                                     "returned": len(got), "usage": usage, "api_equiv_usd": cost,
                                     "latency_s": round(time.time() - t0, 1)}) + "\n")
            print(f"  {len(gids)} games: {len(got)}/{len(want)} units, {round(time.time() - t0)}s, "
                  f"in {usage['input'] + usage['cache_read'] + usage['cache_write']:,} out {usage['output']:,} tokens"
                  + (f", ~${cost:.3f}" if cost is not None else ""), flush=True)

    with ThreadPoolExecutor(a.workers) as ex: list(ex.map(job, ps))
    have = sum(len(json.load(open(f))["labels"]) for f in out_dir.glob("*.json"))
    total = sum(len(u) for u in [{x["id"] for x in g["units"]} for g in games]) if restrict is None else \
        sum(len({x["id"] for x in g["units"]} & restrict.get(g["game_id"], set())) for g in games)
    print(f"{a.set}/{name}: {have}/{total} units labeled" + ("" if have >= total else " (rerun the same command to fill the gaps)"))


if __name__ == "__main__":
    main()
