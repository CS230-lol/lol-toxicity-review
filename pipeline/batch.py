"""Whole-game batch prompts for models without an API here (ChatGPT by paste, Claude Code subagents), and the importer for
their answers. One prompt per game: rubric, roster, every event, then "judge every chat line". The model sees the whole game,
so the prompt tells it to judge each line only from what happened up to that line.

  uv run python -m pipeline.batch export            # prompts/games/<id>.md and prompts/chatgpt/part-NN.md
  uv run python -m pipeline.batch import <run> <file-or-dir> [--source "..."]   # JSONL answers -> results/<run>/
  uv run python -m pipeline.batch check <run>       # which chat lines have no answer yet
"""
import argparse, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

from .prompt import RUBRIC, SCHEMA, event_line, load_events, load_games, roster_text

ROOT = Path(__file__).resolve().parent.parent
PROMPTS, RES = ROOT / "prompts", ROOT / "results"
BUNDLE_CHARS = 120_000          # ~30k tokens per ChatGPT paste

_head, _rest = RUBRIC.split("## Input", 1)
_input, _rest = _rest.split("## Question", 1)
_question, _ = _rest.split("## Output", 1)
BATCH_RUBRIC = (
    _head + "## Input" + _input.replace("up to and including the chat line to judge, then the\nquestion.",
                                         "for a whole game, then the task.")
    + "## Question" + _question.replace(
        "Judge only the line with the given #id, using the events before it as context:",
        "Judge every chat line (each has an #id) on its own, using only the events at or before it as context. Don't "
        "use anything that happens later in the game. Context means:")
    + """## Output

Return one JSON object per chat line, one per line (JSON Lines), in game order, and nothing else: no prose, no code fence.
Every chat line gets exactly one object. Fields, in this order:
{"game": <game id>, "id": <chat line #id>, "reasoning": "1-3 short sentences: who it's aimed at and why it is or isn't toxic",
 "toxic": bool, "severity": 0|1|2|3, "target": "P1".."P10"|"blue"|"red"|"everyone"|"self"|"none",
 "category": "insult"|"slur"|"harassment"|"threat"|"flame_teammate"|"taunt"|"banter"|"other"|"none",
 "conclusion": "one sentence"}
""")


def game_prompt(g):
    evs = load_events(g["game_id"])
    ids = [e["seq"] for e in evs if e["type"] == "chat"]
    body = "\n".join(event_line(e) for e in evs)
    return (f"### Game {g['game_id']}\n\n{roster_text(g)}{body}\n\n"
            f"Task for game {g['game_id']}: judge each of its {len(ids)} chat lines "
            f"(#{', #'.join(map(str, ids))}). Output one JSON line per chat line, with \"game\": {g['game_id']}.\n")


def export():
    games = [g for g in load_games() if g["chat_lines"]]
    (PROMPTS / "games").mkdir(parents=True, exist_ok=True); (PROMPTS / "chatgpt").mkdir(parents=True, exist_ok=True)
    (PROMPTS / "rubric.md").write_text(BATCH_RUBRIC)
    parts, cur, size = [], [], 0
    for g in games:
        gp = game_prompt(g)
        (PROMPTS / "games" / f"{g['game_id']}.md").write_text(gp)
        if cur and size + len(gp) > BUNDLE_CHARS:
            parts.append(cur); cur, size = [], 0
        cur.append((g, gp)); size += len(gp)
    if cur: parts.append(cur)
    manifest = []
    for i, part in enumerate(parts, 1):
        n = sum(g["chat_lines"] for g, _ in part)
        text = (BATCH_RUBRIC + f"\n## Games in this message ({len(part)} games, {n} chat lines)\n\n"
                + "\n\n".join(gp for _, gp in part)
                + f"\n\nNow output the JSON Lines for all {n} chat lines above, game by game, and nothing else.\n")
        f = PROMPTS / "chatgpt" / f"part-{i:02d}.md"; f.write_text(text)
        manifest.append({"part": f.name, "games": [g["game_id"] for g, _ in part], "lines": n, "chars": len(text)})
    json.dump(manifest, open(PROMPTS / "manifest.json", "w"), indent=1)
    for m in manifest: print(f"{m['part']}: {len(m['games'])} games, {m['lines']} lines, ~{m['chars'] // 4:,} tokens")


def parse_lines(text):
    """JSON objects from pasted model output: tolerates code fences, blank lines, prose, and a JSON array."""
    text = re.sub(r"```(?:json|jsonl)?", "", text)
    s = text.strip()
    if s.startswith("["):
        try: return json.loads(s)
        except json.JSONDecodeError: pass
    # scan with raw_decode so braces inside strings (chat like ":}") don't break objects
    out, dec, i = [], json.JSONDecoder(), 0
    while (i := text.find("{", i)) != -1:
        try:
            o, end = dec.raw_decode(text, i)
            if isinstance(o, dict): out.append(o)
            i = end
        except json.JSONDecodeError:
            i += 1
    return out


def import_(run, src, source):
    files = sorted(Path(src).glob("*")) if Path(src).is_dir() else [Path(src)]
    chat = {(g["game_id"], e["seq"]): e for g in load_games() for e in load_events(g["game_id"]) if e["type"] == "chat"}
    n = bad = 0; seen = set()
    for f in files:
        for o in parse_lines(f.read_text()):
            try:
                k = (int(o["game"]), int(o["id"]))
                v = {x: o[x] for x in SCHEMA["required"]}
                v["severity"] = int(v["severity"]); v["toxic"] = bool(v["toxic"])
                assert k in chat, f"unknown line {k}"
            except Exception as ex:
                bad += 1; print(f"  skip {f.name}: {ex}: {json.dumps(o)[:120]}", file=sys.stderr); continue
            if k in seen: print(f"  duplicate {k} in {f.name}; keeping the last", file=sys.stderr)
            seen.add(k)
            e = chat[k]; d = RES / run / str(k[0]); d.mkdir(parents=True, exist_ok=True)
            json.dump({"run": run, "model": source, "game_id": k[0], "seq": k[1], "actor": e["actor"], "text": e["text"],
                       "verdict": v, "reasoning": o.get("reasoning", ""), "raw": json.dumps(o, ensure_ascii=False),
                       "usage": {"input": 0, "cache_write": 0, "cache_read": 0, "output": 0, "reasoning": None},
                       "cost_usd": 0.0, "latency_s": None, "batch": True, "source_file": f.name,
                       "at": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                      open(d / f"{k[1]}.json", "w"), ensure_ascii=False, indent=1)
            n += 1
    print(f"{run}: imported {n} verdicts ({len(seen)} distinct lines), skipped {bad}")
    check(run)


def check(run):
    have = {(int(p.parent.name), int(p.stem)) for p in (RES / run).glob("*/*.json")}
    missing = [(g["game_id"], e["seq"]) for g in load_games() for e in load_events(g["game_id"])
               if e["type"] == "chat" and (g["game_id"], e["seq"]) not in have]
    print(f"{run}: {len(have)} answered, {len(missing)} missing"
          + (": " + ", ".join(f"{a}:{b}" for a, b in missing[:30]) + (" …" if len(missing) > 30 else "") if missing else ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("export")
    i = sub.add_parser("import"); i.add_argument("run"); i.add_argument("src"); i.add_argument("--source", default="")
    c = sub.add_parser("check"); c.add_argument("run")
    a = ap.parse_args()
    if a.cmd == "export": export()
    elif a.cmd == "import": import_(a.run, a.src, a.source or a.run)
    else: check(a.run)
