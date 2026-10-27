"""Score, compare and export CONDA-style labels.

  uv run python -m pipeline.conda_score score <set> [--runs a b ...]
      conda-cal: each run vs CONDA's gold labels (accuracy, Cohen's kappa, macro-F1, per-class F1, toxic E+I F1,
                 confusion matrix) plus tokens and API-equivalent cost from the ledger.
      LoL sets:  label distribution per run, run-vs-run agreement and kappa, and how often label != context_label.
  uv run python -m pipeline.conda_score disputes <set> <runA> <runB> [--field label|context_label|both]
      writes labels/conda/<set>/disputes_<A>_<B>.json ({game_id: [unit ids]}) where the two runs differ on that field;
      pass it to `pipeline.conda_run <set> <adjudicator> --units <file>`.
  uv run python -m pipeline.conda_score export <set> <runA> <runB> [--adj <name>] [--ctx <runA> <runB> --ctx-adj <name>]
      labels/conda/<set>/final.csv in CONDA's columns (+ extras): agreed label, else the adjudicator's, else runA's
      flagged "unresolved". intentClass comes from runA/runB, contextClass from --ctx runs (default the same runs).
      Slot labels come from the LoL lexicon (prompts/conda/lexicon_lol.csv), as in CONDA.
  uv run python -m pipeline.conda_score slots-check
      checks the slot tagger against CONDA's own slot labels with CONDA's lexicon (should be 100%).
"""
import argparse, collections, csv, json, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, LABELS, PROMPTS = ROOT / "data" / "conda", ROOT / "labels" / "conda", ROOT / "prompts" / "conda"
CONDA_DIR = Path(os.environ.get("CONDA_DIR", ROOT.parent / "data" / "CONDA"))
CLASSES = ["E", "I", "A", "O"]
SLOT_ORDER = ["T", "C", "D", "S", "P"]       # CONDA's lexicons are disjoint; this order reproduces its slot labels


# ---------------------------------------------------------------- loading

def runs_of(s):
    d = LABELS / s
    return sorted(p.name for p in d.iterdir() if p.is_dir()) if d.exists() else []


def load_run(s, run):
    out = {}
    for f in (LABELS / s / run).glob("*.json"):
        for v in json.load(open(f))["labels"]:
            out[(int(v["game"]), int(v["id"]))] = v
    return out


def ledger(s):
    rows = collections.defaultdict(lambda: collections.Counter())
    if not (LABELS / "ledger.jsonl").exists(): return rows
    for line in open(LABELS / "ledger.jsonl"):
        r = json.loads(line)
        if r["set"] != s: continue
        c = rows[r["run"]]
        c["calls"] += 1; c["units"] += r["returned"]; c["latency_s"] += r["latency_s"] or 0
        for k, v in r["usage"].items(): c["tok_" + k] += v or 0
        c["usd"] += r["api_equiv_usd"] or 0
    return rows


# ---------------------------------------------------------------- metrics

def kappa(pairs):
    n = len(pairs)
    if not n: return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def prf(pairs, cls):
    tp = sum(g == cls and p == cls for g, p in pairs)
    fp = sum(g != cls and p == cls for g, p in pairs)
    fn = sum(g == cls and p != cls for g, p in pairs)
    pr = tp / (tp + fp) if tp + fp else 0.0
    rc = tp / (tp + fn) if tp + fn else 0.0
    return pr, rc, (2 * pr * rc / (pr + rc) if pr + rc else 0.0), tp + fn


def report_vs_gold(s, runs):
    gold = {(g["game"], g["id"]): g["label"] for g in map(json.loads, open(DATA / s / "gold.jsonl"))}
    gd = collections.Counter(gold.values())
    print(f"gold: {len(gold)} units  " + "  ".join(f"{c} {gd[c]}" for c in CLASSES))
    led = ledger(s)
    print(f"\n{'run':<22}{'n':>5}{'acc':>7}{'kappa':>7}{'macroF1':>9}{'F1 E':>7}{'F1 I':>7}{'F1 A':>7}{'F1 O':>7}"
          f"{'toxicF1':>9}{'tok in':>10}{'tok out':>9}{'~USD':>8}")
    for run in runs:
        lab = load_run(s, run)
        pairs = [(gold[k], v["label"]) for k, v in lab.items() if k in gold]
        if not pairs: continue
        f1 = {c: prf(pairs, c)[2] for c in CLASSES}
        tox = [("T" if g in "EI" else "N", "T" if p in "EI" else "N") for g, p in pairs]
        L = led.get(run, collections.Counter())
        tin = L["tok_input"] + L["tok_cache_read"] + L["tok_cache_write"]
        print(f"{run:<22}{len(pairs):>5}{sum(g == p for g, p in pairs) / len(pairs):>7.3f}{kappa(pairs):>7.3f}"
              f"{sum(f1.values()) / 4:>9.3f}" + "".join(f"{f1[c]:>7.3f}" for c in CLASSES)
              + f"{prf(tox, 'T')[2]:>9.3f}{tin:>10,}{L['tok_output']:>9,}{L['usd']:>8.2f}")
    for run in runs:
        lab = load_run(s, run)
        pairs = [(gold[k], v["label"]) for k, v in lab.items() if k in gold]
        if not pairs: continue
        cm = collections.Counter(pairs)
        print(f"\n{run}: confusion (rows = CONDA gold, cols = model)\n      " + "".join(f"{c:>6}" for c in CLASSES))
        for g in CLASSES: print(f"  {g:<4}" + "".join(f"{cm[(g, p)]:>6}" for p in CLASSES))


def report_lol(s, runs):
    labs = {r: load_run(s, r) for r in runs}
    units = sum(len(g["units"]) for g in json.load(open(DATA / s / "games.json")))
    led = ledger(s)
    print(f"{s}: {units} units\n\n{'run':<22}{'n':>6}" + "".join(f"{c:>7}" for c in CLASSES)
          + f"{'ctx!=lab':>10}{'tok in':>10}{'tok out':>9}{'~USD':>8}")
    for r, lab in labs.items():
        c = collections.Counter(v["label"] for v in lab.values())
        diff = sum(v["label"] != v["context_label"] for v in lab.values())
        L = led.get(r, collections.Counter())
        tin = L["tok_input"] + L["tok_cache_read"] + L["tok_cache_write"]
        print(f"{r:<22}{len(lab):>6}" + "".join(f"{c[x] / max(len(lab), 1):>7.1%}" for x in CLASSES)
              + f"{diff / max(len(lab), 1):>10.1%}{tin:>10,}{L['tok_output']:>9,}{L['usd']:>8.2f}")
    print(f"\n{'pair':<44}{'n':>6}{'agree':>8}{'kappa':>8}{'ctx agree':>11}")
    rs = list(labs)
    for i, a in enumerate(rs):
        for b in rs[i + 1:]:
            ks = labs[a].keys() & labs[b].keys()
            if not ks: continue
            p = [(labs[a][k]["label"], labs[b][k]["label"]) for k in ks]
            pc = [(labs[a][k]["context_label"], labs[b][k]["context_label"]) for k in ks]
            print(f"{a + ' vs ' + b:<44}{len(ks):>6}{sum(x == y for x, y in p) / len(p):>8.1%}{kappa(p):>8.3f}"
                  f"{sum(x == y for x, y in pc) / len(pc):>11.1%}")


# ---------------------------------------------------------------- disputes / export

def disputes(s, a, b, field="both"):
    A, B = load_run(s, a), load_run(s, b)
    fields = ["label", "context_label"] if field == "both" else [field]
    out = collections.defaultdict(list)
    for k in sorted(A.keys() & B.keys()):
        if any(A[k][x] != B[k][x] for x in fields):
            out[k[0]].append(k[1])
    f = LABELS / s / f"disputes_{a}_{b}.json"
    json.dump(out, open(f, "w"), indent=0)
    n = sum(map(len, out.values())); both = len(A.keys() & B.keys())
    print(f"{n} of {both} units disputed ({n / max(both, 1):.1%}) in {len(out)} games -> {f.relative_to(ROOT)}")


def load_lexicon(path):
    rows = list(csv.reader(open(path, encoding="utf-8")))
    head = rows[0]
    lex = {c: set() for c in head[1:]}
    for r in rows[1:]:
        for c, w in zip(head[1:], r[1:]):
            if w.strip(): lex[c].add(w.strip().lower())
    return lex


TOKEN_RX = re.compile(r"\[SEPA\]|:[A-Za-z]+|[:;][)(/\\|]|[A-Za-z0-9]+")


def tokenize(text):
    """CONDA-style tokens: punctuation dropped, "n't" -> "not", emoticons like ":D" kept, [SEPA] kept."""
    return TOKEN_RX.findall(re.sub(r"n't\b", " not", text))


def tag_slots(text, lex):
    toks = tokenize(text)
    cls = []
    for t in toks:
        if t == "[SEPA]": cls.append("SEPA"); continue
        cls.append(next((c for c in SLOT_ORDER if t.lower() in lex.get(c, ())), "O"))
    return " ".join(cls) + " ", "".join(f"{t} ({c}), " for t, c in zip(toks, cls))


def pick(va, vb, vj, field):
    """Final value of one field: the two voters' value if they agree, else the adjudicator's, else voter A's."""
    if va[field] == vb[field]: return va[field], "agree"
    if vj: return vj[field], "adjudicated"
    return va[field], "unresolved"


def export(s, a, b, adj, ctx=None, ctx_adj=None):
    """intentClass from runs a/b (+adj); contextClass from the context_label of runs ctx (+ctx_adj), default a/b (+adj).
    The usual setup: intentClass from chat-only runs (as CONDA's annotators and Kev see the data), contextClass from
    runs that also saw the game events."""
    games = json.load(open(DATA / s / "games.json"))
    A, B = load_run(s, a), load_run(s, b)
    J = load_run(s, adj) if adj else {}
    if ctx: CA, CB, CJ = load_run(s, ctx[0]), load_run(s, ctx[1]), (load_run(s, ctx_adj) if ctx_adj else {})
    else: CA, CB, CJ = A, B, J
    lex = load_lexicon(PROMPTS / "lexicon_lol.csv")
    f = LABELS / s / "final.csv"
    n, nc = collections.Counter(), collections.Counter()
    with open(f, "w", newline="", encoding="utf-8") as fo:
        w = csv.writer(fo)
        w.writerow(["Id", "matchId", "conversationId", "utterance", "chatTime", "playerSlot", "playerId", "intentClass",
                    "slotClasses", "slotTokens", "contextClass", "source", "contextSource", "labelA", "labelB",
                    "labelAdj"])
        for g in games:
            conv, last_t = 0, None
            for u in g["units"]:
                if last_t is not None and u["t"] - last_t > 60: conv += 1
                last_t = u["t"]
                k = (g["game_id"], u["id"])
                va, vb, vj = A.get(k), B.get(k), J.get(k)
                ca, cb, cj = CA.get(k), CB.get(k), CJ.get(k)
                if not (va and vb and ca and cb):
                    n["missing"] += 1; continue
                lab, src = pick(va, vb, vj, "label")
                cx, csrc = pick(ca, cb, cj, "context_label")
                n[src] += 1; nc[csrc] += 1
                sc, st = tag_slots(u["text"], lex)
                w.writerow([f"{g['game_id']}-{u['id']}", g["game_id"], f"{g['game_id']}-{conv}", u["text"], round(u["t"]),
                            u["actor"] - 1, f"P{u['actor']}", lab, sc, st, cx, src, csrc, va["label"], vb["label"],
                            vj["label"] if vj else ""])
    print(f"{f.relative_to(ROOT)}: intentClass " + ", ".join(f"{k} {v}" for k, v in n.items())
          + " | contextClass " + ", ".join(f"{k} {v}" for k, v in nc.items()))


def status(s, runs):
    """Labeled/total units for each (voter) run; exit code 1 if any is incomplete."""
    total = sum(len(g["units"]) for g in json.load(open(DATA / s / "games.json")))
    incomplete = False
    for r in runs:
        have = len(load_run(s, r))
        print(f"{s}/{r}: {have}/{total}")
        incomplete |= have < total
    raise SystemExit(1 if incomplete else 0)


def slots_check():
    lex = load_lexicon(CONDA_DIR / "lexicon_refined_1209.csv")
    ok = tot = 0
    for split in ("train", "valid"):
        for r in csv.DictReader(open(CONDA_DIR / f"CONDA_{split}.csv", encoding="utf-8")):
            sc, _ = tag_slots(r["utterance"], lex)
            tot += 1; ok += sc.split() == (r["slotClasses"] or "").split()
    print(f"slot tagger vs CONDA gold: {ok}/{tot} utterances identical ({ok / tot:.2%})")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("score"); p.add_argument("set"); p.add_argument("--runs", nargs="*")
    p = sub.add_parser("disputes"); p.add_argument("set"); p.add_argument("a"); p.add_argument("b")
    p.add_argument("--field", choices=["label", "context_label", "both"], default="both")
    p = sub.add_parser("export"); p.add_argument("set"); p.add_argument("a"); p.add_argument("b"); p.add_argument("--adj")
    p.add_argument("--ctx", nargs=2, metavar=("RUN_A", "RUN_B"), help="runs whose context_label gives contextClass")
    p.add_argument("--ctx-adj")
    p = sub.add_parser("status"); p.add_argument("set"); p.add_argument("runs", nargs="+")
    sub.add_parser("slots-check")
    a = ap.parse_args()
    if getattr(a, "set", None) and not (DATA / a.set / "games.json").exists():
        raise SystemExit(f"{a.set} isn't built yet: run `uv run python -m pipeline.conda_data {a.set}` first")
    if a.cmd == "score":
        runs = a.runs or runs_of(a.set)
        (report_vs_gold if (DATA / a.set / "gold.jsonl").exists() else report_lol)(a.set, runs)
    elif a.cmd == "disputes": disputes(a.set, a.a, a.b, a.field)
    elif a.cmd == "export": export(a.set, a.a, a.b, a.adj, a.ctx, a.ctx_adj)
    elif a.cmd == "status": status(a.set, a.runs)
    else: slots_check()


if __name__ == "__main__":
    main()
