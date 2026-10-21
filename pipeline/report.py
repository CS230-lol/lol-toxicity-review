"""Per-run totals from results/ledger.jsonl and results/<run>/: calls, tokens, cost, errors, verdict mix, agreement.

usage: uv run python -m pipeline.report
"""
import collections, glob, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
LINES_PER_GAME = 120292 / 10390     # release average of typed all-chat lines per game


def main():
    rows = [json.loads(l) for name in ("ledger.jsonl", "cli_ledger.jsonl") if (RES / name).exists()
            for l in open(RES / name) if l.strip()]
    by = collections.defaultdict(list)
    for r in rows: by[r["run"]].append(r)
    print("calls = API calls (Bedrock: one per line; CLI: one per game). cost $ = billed; equiv $ = API-equivalent "
          "(Claude CLI's own estimate, or Luna's Bedrock rate for codex).")
    print(f"{'run':15} {'calls':>5} {'lines':>5} {'err':>4} {'input':>9} {'c.write':>9} {'c.read':>10} {'output':>8} {'reason':>8} {'hit%':>5} {'cost $':>8} {'equiv $':>8} {'eq $/1k games':>13} {'s/call':>6}")
    for run, rs in sorted(by.items()):
        s = collections.Counter()
        for r in rs:
            for k, v in (r.get("usage") or {}).items(): s[k] += v or 0
        cost = sum(r["cost_usd"] for r in rs); tot_in = s["input"] + s["cache_write"] + s["cache_read"]
        equiv = sum(r.get("api_equiv_usd", r["cost_usd"]) or 0 for r in rs); lines = sum(r.get("lines", 1) for r in rs)
        print(f"{run:15} {len(rs):5} {lines:5} {sum(1 for r in rs if r.get('error')):4} {s['input']:9} {s['cache_write']:9} {s['cache_read']:10} "
              f"{s['output']:8} {s['reasoning'] or '-':>8} {100 * s['cache_read'] / max(tot_in, 1):5.1f} {cost:8.4f} {equiv:8.4f} "
              f"{equiv / lines * LINES_PER_GAME * 1000:13.2f} {sum(r.get('latency_s') or 0 for r in rs) / len(rs):6.1f}")
    print(f"billed total ${sum(r['cost_usd'] for r in rows):.4f}\n")

    verdicts = {}
    for run_dir in sorted(p for p in RES.iterdir() if p.is_dir()) if RES.exists() else []:
        v, errs = {}, collections.Counter()
        for f in glob.glob(str(run_dir / "*" / "*.json")):
            r = json.load(open(f)); k = (r["game_id"], r["seq"])
            if r.get("verdict"): v[k] = r["verdict"]
            else: errs[(r.get("error") or "?").split(":")[0]] += 1
        verdicts[run_dir.name] = v
        sev = collections.Counter(x["severity"] for x in v.values()); cat = collections.Counter(x["category"] for x in v.values())
        bad = sum(1 for x in v.values() if x["toxic"] != (x["severity"] >= 1))
        print(f"{run_dir.name}: {len(v)} verdicts, toxic {sum(x['toxic'] for x in v.values())}, severity {dict(sorted(sev.items()))}, "
              f"toxic/severity mismatch {bad}, errors {dict(errs)}\n  categories {dict(cat.most_common())}")
    runs = list(verdicts)
    for i in range(len(runs)):
        for j in range(i + 1, len(runs)):
            a, b = verdicts[runs[i]], verdicts[runs[j]]; ks = a.keys() & b.keys()
            if ks:
                agree = sum(a[k]["toxic"] == b[k]["toxic"] for k in ks); sev = sum(a[k]["severity"] == b[k]["severity"] for k in ks)
                print(f"{runs[i]} vs {runs[j]}: n={len(ks)} toxic agree {agree / len(ks):.1%}, severity exact {sev / len(ks):.1%}")


if __name__ == "__main__":
    main()
