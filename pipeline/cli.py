"""Label every chat line by running whole-game prompts through the locally signed-in `claude` and `codex` CLIs (billed to
those subscriptions, not AWS). One call per game: the rubric replaces the CLI's own system prompt / base instructions, the
game (roster + all events + the chat ids to judge) goes on stdin, and a JSON schema forces {"verdicts": [...]}.

usage: uv run python -m pipeline.cli haiku-low [--games 2 | --only <id> ...] [--workers 4]
Runs (named <model>-<effort>): haiku-low, sonnet-low (claude -p); luna-low, luna-medium (codex exec, gpt-6-luna);
terra-low (codex exec, gpt-5.6-terra: gpt-6-terra is not available to Codex on a ChatGPT account).
Each game's reply is cached in imports/<run>/<game>.json (rerun skips it), its verdicts are imported into results/<run>/,
and usage goes to results/cli_ledger.jsonl (separate from the Bedrock ledger and its $3 cap).
"""
import argparse, json, os, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from .batch import BATCH_RUBRIC, game_prompt, import_
from .prompt import CATEGORIES, TARGETS, load_games

ROOT = Path(__file__).resolve().parent.parent
IMPORTS, RES = ROOT / "imports", ROOT / "results"
LEDGER = RES / "cli_ledger.jsonl"
RUNS = {
    "haiku-low": ("claude", "haiku", "low"),
    "sonnet-low": ("claude", "sonnet", "low"),
    "luna-low": ("codex", "gpt-6-luna", "low"),
    "luna-medium": ("codex", "gpt-6-luna", "medium"),
    "terra-low": ("codex", "gpt-5.6-terra", "low"),
}
# API-equivalent USD per 1M tokens for codex runs, for the cost column only (nothing is billed per call): each model's
# Bedrock us. rate card. Claude runs use the claude CLI's own total_cost_usd.
CODEX_EQUIV = {
    "gpt-6-luna": {"input": 0.11, "cache_read": 0.011, "output": 0.55},
    "gpt-5.6-terra": {"input": 2.2, "cache_read": 0.22, "output": 13.2},
}

RUBRIC = BATCH_RUBRIC.split("## Output")[0] + """## Output

Return one JSON object {"verdicts": [...]} with exactly one item per chat line listed in the task, in game order. Each item:
{"game": <game id>, "id": <chat line #id>, "reasoning": "1-3 short sentences: who it's aimed at and why it is or isn't toxic",
 "toxic": bool, "severity": 0-3, "target": "P1".."P10"|"blue"|"red"|"everyone"|"self"|"none",
 "category": "insult"|"slur"|"harassment"|"threat"|"flame_teammate"|"taunt"|"banter"|"other"|"none",
 "conclusion": "one sentence"}
toxic must be true exactly when severity is 1 or more. Output only the JSON object.
"""
ITEM = {
    "type": "object",
    "properties": {
        "game": {"type": "integer"}, "id": {"type": "integer"}, "reasoning": {"type": "string"},
        "toxic": {"type": "boolean"}, "severity": {"type": "integer", "enum": [0, 1, 2, 3]},
        "target": {"type": "string", "enum": TARGETS}, "category": {"type": "string", "enum": CATEGORIES},
        "conclusion": {"type": "string"},
    },
    "required": ["game", "id", "reasoning", "toxic", "severity", "target", "category", "conclusion"],
    "additionalProperties": False,
}
SCHEMA = {"type": "object", "properties": {"verdicts": {"type": "array", "items": ITEM}},
          "required": ["verdicts"], "additionalProperties": False}


def user_prompt(g):
    return game_prompt(g) + '\nReturn the {"verdicts": [...]} JSON object now.\n'


def run_claude(model, effort, prompt, cwd):
    cmd = ["claude", "-p", "--model", model, "--effort", effort, "--tools", "", "--no-session-persistence",
           "--setting-sources", "", "--strict-mcp-config", "--output-format", "json",
           "--system-prompt", RUBRIC, "--json-schema", json.dumps(SCHEMA)]
    p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, timeout=900)
    d = json.loads(p.stdout)
    if d.get("is_error"): raise RuntimeError(f"claude error: {str(d.get('result'))[:300]}")
    out = d.get("structured_output") or json.loads(d["result"])
    u = d.get("usage") or {}
    usage = {"input": u.get("input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0),
             "cache_read": u.get("cache_read_input_tokens", 0), "output": u.get("output_tokens", 0),
             "reasoning": (u.get("output_tokens_details") or {}).get("thinking_tokens")}
    return out, usage, d.get("total_cost_usd"), ",".join((d.get("modelUsage") or {}).keys()) or model


def run_codex(model, effort, prompt, cwd):
    with tempfile.TemporaryDirectory() as td:
        rub, sch, last = Path(td) / "rubric.md", Path(td) / "schema.json", Path(td) / "last.json"
        rub.write_text(RUBRIC); sch.write_text(json.dumps(SCHEMA))
        cmd = ["codex", "exec", "--ignore-user-config", "-m", model, "-c", f"model_reasoning_effort={effort}",
               "-c", f'model_instructions_file="{rub}"', "--skip-git-repo-check", "--ephemeral", "-s", "read-only",
               "-C", cwd, "--json", "--output-schema", str(sch), "-o", str(last), "-"]
        p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=900)
        u = {}
        for line in p.stdout.splitlines():
            try: e = json.loads(line)
            except json.JSONDecodeError: continue
            if e.get("type") == "turn.completed": u = e.get("usage") or {}
            if e.get("type") in ("turn.failed", "error"): raise RuntimeError(f"codex: {json.dumps(e)[:300]}")
        if not last.exists(): raise RuntimeError(f"codex wrote no answer (exit {p.returncode}): {p.stderr[-300:]}")
        out = json.loads(last.read_text())
    cached = u.get("cached_input_tokens", 0)
    usage = {"input": u.get("input_tokens", 0) - cached, "cache_write": u.get("cache_write_input_tokens", 0),
             "cache_read": cached, "output": u.get("output_tokens", 0), "reasoning": u.get("reasoning_output_tokens")}
    rate = CODEX_EQUIV[model]
    equiv = sum(usage[k] * rate[k] for k in rate) / 1e6
    return out, usage, equiv, model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run", choices=RUNS)
    ap.add_argument("--games", type=int); ap.add_argument("--only", type=int, nargs="*")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    tool, model, effort = RUNS[a.run]
    games = [g for g in load_games() if g["chat_lines"]]
    if a.only: games = [g for g in games if g["game_id"] in a.only]
    if a.games: games = games[:a.games]
    d = IMPORTS / a.run; d.mkdir(parents=True, exist_ok=True); RES.mkdir(exist_ok=True)
    lock = threading.Lock()
    empty = tempfile.mkdtemp(prefix="tox-cli-")     # neutral cwd: no repo files, no CLAUDE.md / AGENTS.md
    fn = run_claude if tool == "claude" else run_codex

    def job(g):
        gid = g["game_id"]; f = d / f"{gid}.json"
        if f.exists(): return
        t0 = time.time()
        try:
            out, usage, cost, model_id = fn(model, effort, user_prompt(g), empty)
        except Exception as ex:
            with lock: print(f"{a.run} {gid}: FAILED {type(ex).__name__}: {str(ex)[:300]}", flush=True)
            return
        vs = out.get("verdicts", [])
        rec = {"run": a.run, "tool": tool, "model": model_id, "effort": effort, "game_id": gid, "lines": g["chat_lines"],
               "returned": len(vs), "usage": usage, "api_equiv_usd": cost, "latency_s": round(time.time() - t0, 1),
               "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "verdicts": vs}
        json.dump(rec, open(f, "w"), ensure_ascii=False, indent=1)
        with lock:
            with open(LEDGER, "a") as fl:
                fl.write(json.dumps({k: rec[k] for k in ("at", "run", "tool", "model", "effort", "game_id", "lines", "returned",
                                                         "usage", "api_equiv_usd", "latency_s")} | {"cost_usd": 0.0}) + "\n")
            print(f"{a.run} {gid}: {len(vs)}/{g['chat_lines']} verdicts, {rec['latency_s']}s, "
                  f"in {usage['input'] + usage['cache_read'] + usage['cache_write']} out {usage['output']}", flush=True)

    with ThreadPoolExecutor(a.workers) as ex: list(ex.map(job, games))
    # verdicts from every cached game reply -> results/<run>/
    jl = d / "_verdicts.jsonl"
    with open(jl, "w") as fo:
        for f in sorted(d.glob("*.json")):
            for v in json.load(open(f)).get("verdicts", []): fo.write(json.dumps(v, ensure_ascii=False) + "\n")
    import_(a.run, str(jl), f"{tool} CLI, model={model}, effort={effort}")


if __name__ == "__main__":
    main()
