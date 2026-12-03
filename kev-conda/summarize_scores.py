"""Tabulate the Kev eval scores that score_kev.py wrote, and compare each CONDA fine-tune with released Kev of its size.

  python3 summarize_scores.py [--scores DIR] [--data DIR] [--n 1000]

Reads <scores>/<model>__<set>.json and .preds.jsonl. The CONDA column is a model's conda-full scores when it has an
eval-conda, else its conda-conda-q scores: both ask the same toxic and intent questions of the 8,974 CONDA test
utterances, and their preds ids (conda/<n>) are conda-conda-q/gold.jsonl's. Comparisons are paired bootstraps from
metrics.py over the same gold rows (LoL resampled by game, as compare.py does). Prints Markdown.

If the default scores folder is missing but results/evals exists beside this script (the metric files copied into git),
it reads those. With metric files alone every table prints except the comparisons, which need the per-item .preds.jsonl
files and the gold files; those are skipped with a note.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import metrics  # noqa: E402

DEFAULT_SCORES = "~/code/cs230/data/kev-conda/scores"
COPIES = os.path.join(HERE, "results", "evals")  # the metric files copied into git, where they exist

MODELS = [("jaredpalmer/kev-4b", "Kev-4B released"), ("kev4b-conda-v1", "Kev-4B (CONDA)"),
          ("jaredpalmer/kev-0.8b", "Kev-0.8B released"), ("kev08b-conda-v1", "Kev-0.8B (CONDA)")]
PAIRS = [("kev4b-conda-v1", "jaredpalmer/kev-4b"), ("kev08b-conda-v1", "jaredpalmer/kev-0.8b")]
TARGETS = ["conda", "jigsaw", "gametox", "lol"]


def stem(scores, model, set_name):
    return os.path.join(scores, f"{model.replace('/', '__')}__{set_name}")


def load_score(scores, model, set_name):
    p = stem(scores, model, set_name) + ".json"
    return json.load(open(p)) if os.path.exists(p) else None


def load_preds(scores, model, set_name):
    p = stem(scores, model, set_name) + ".preds.jsonl"
    return {r["id"]: r for r in map(json.loads, open(p))} if os.path.exists(p) else None


def set_for(scores, model, target, variant):
    """The score set name that fills (model, target, variant), or None."""
    if target == "conda":
        if variant != "conda-q": return None
        for s in ("conda-full", "conda-conda-q"):
            if load_score(scores, model, s): return s
        return None
    s = f"{target}-{variant}"
    return s if load_score(scores, model, s) else None


def has_models(scores):
    """Whether the folder holds any score file for the four models (a missing folder holds none)."""
    return any(set_for(scores, m, t, v) for m, _ in MODELS for t in TARGETS for v in ("conda-q", "native-q"))


def cell(m):
    if not m: return ""
    flag = f" ({m['missing']} missing)" if m.get("missing") else ""
    return f"{m['accuracy']:.3f} / {m['toxic_f1']:.3f}{flag}"


def toxic_table(scores):
    names = {"conda": "CONDA", "jigsaw": "Jigsaw", "gametox": "GameTox", "lol": "LoL"}
    lines = ["| Model, field | " + " | ".join(names[t] for t in TARGETS) + " |",
             "|---|" + "---|" * len(TARGETS)]
    for variant in ("conda-q", "native-q"):
        for model, label in MODELS:
            for field, how in (("toxic_question", "toxic asked"), ("toxic_from_intent", "via E/I")):
                cells, any_cell = [], False
                for t in TARGETS:
                    s = set_for(scores, model, t, variant)
                    m = (load_score(scores, model, s) or {}).get(field) if s else None
                    cells.append(cell(m)); any_cell |= bool(m)
                if any_cell:
                    lines.append(f"| {label}, {variant}, {how} | " + " | ".join(cells) + " |")
    return "\n".join(lines) if len(lines) > 2 else ""


def pr_table(scores):
    """Precision and recall of the toxic answer, per model and set: where a toxic F1 change comes from."""
    names = {"conda": "CONDA", "jigsaw": "Jigsaw", "gametox": "GameTox", "lol": "LoL"}
    lines = ["| Model, field | " + " | ".join(names[t] for t in TARGETS) + " |", "|---|" + "---|" * len(TARGETS)]
    for variant in ("conda-q", "native-q"):
        for model, label in MODELS:
            for field, how in (("toxic_question", "toxic asked"), ("toxic_from_intent", "via E/I")):
                cells = []
                for t in TARGETS:
                    s = set_for(scores, model, t, variant)
                    m = (load_score(scores, model, s) or {}).get(field) if s else None
                    cells.append(f"P {m['precision']:.3f} / R {m['recall']:.3f}" if m else "")
                if any(cells):
                    lines.append(f"| {label}, {variant}, {how} | " + " | ".join(cells) + " |")
    return "\n".join(lines) if len(lines) > 2 else ""


def lol_second_gold(scores):
    out = []
    for model, label in MODELS:
        for variant in ("conda-q", "native-q"):
            r = load_score(scores, model, f"lol-{variant}")
            if not r: continue
            for field in ("toxic_question_vs_toxic_intent", "toxic_from_intent_vs_toxic_intent"):
                if field in r:
                    out.append(f"| {label}, {variant}, {field.split('_vs_')[0].replace('_', ' ')} | {cell(r[field])} |")
    return "\n".join(["| Model, field (LoL, gold = conda_class E or I) | acc / toxic F1 |", "|---|---|"] + out) if out else ""


def table2(scores):
    out = []
    for model, label in MODELS:
        r = load_score(scores, model, "conda-full")
        if r and "table2" in r:
            t = r["table2"]
            out.append(f"| {label} | " + " | ".join(f"{t[k]:.3f}" for k in ("UCA", "U-F1(E)", "U-F1(I)", "U-F1(A)", "U-F1(O)", "T-F1", "JSA")) + " |")
    head = "| Model | UCA | U-F1(E) | U-F1(I) | U-F1(A) | U-F1(O) | T-F1 | JSA |\n|---|---|---|---|---|---|---|---|"
    return head + "\n" + "\n".join(out) if out else ""


def intent_check(scores):
    out = []
    for model, label in MODELS:
        for s in ("conda-full", "conda-conda-q"):
            r = load_score(scores, model, s)
            if r and "intent" in r:
                out.append(f"| {label} | {s} | {r['intent']['accuracy']:.3f} | {r['intent'].get('macro_f1', float('nan')):.3f} | {r['intent']['missing']} |")
    return "| Model | set | intent accuracy (= UCA) | intent macro F1 | missing |\n|---|---|---|---|---|\n" + "\n".join(out) if out else ""


def compare(scores, data, n):
    out = ["| Set | fine-tune vs released | field | gold | accuracy diff [95% CI] | toxic F1 diff [95% CI] | units |", "|---|---|---|---|---|---|---|"]
    skipped = []  # pairs whose per-item preds or gold aren't here, e.g. with --scores results/evals
    for ft, base in PAIRS:
        for t in TARGETS:
            for variant in ("conda-q", "native-q"):
                sa, sb = set_for(scores, ft, t, variant), set_for(scores, base, t, variant)
                if not (sa and sb): continue
                where = sa if sa == sb else f"{t} ({sa} vs {sb})"
                gold_path = os.path.join(data, "transfer", "conda-conda-q" if t == "conda" else f"{t}-{variant}", "gold.jsonl")
                pa, pb = load_preds(scores, ft, sa), load_preds(scores, base, sb)
                if not (pa and pb and os.path.exists(gold_path)):
                    skipped.append(f"{ft} {where}"); continue
                gold = [json.loads(l) for l in open(gold_path)]
                lost = [g["id"] for g in gold if g["id"] not in pa or g["id"] not in pb]
                if lost:
                    out.append(f"| {where} | {ft} vs {base} | | | {len(lost)} gold ids lack preds, e.g. {lost[:2]} | | |"); continue
                clusters = [g["game"] for g in gold] if gold[0].get("game") else None
                golds = ["toxic"] + (["toxic_intent"] if gold[0].get("toxic_intent") is not None else [])
                for field in ("toxic", "toxic_from_intent"):
                    # skip a field one side was never asked (toxic_from_intent on native-q); a single rejected record
                    # (None) stays in and counts as wrong, as in metrics.py and compare.py
                    if all(pa[g["id"]].get(field) is None for g in gold) or all(pb[g["id"]].get(field) is None for g in gold):
                        continue
                    for gf in golds:
                        y = [g[gf] for g in gold]
                        xa, xb = [pa[g["id"]][field] for g in gold], [pb[g["id"]][field] for g in gold]
                        rs = [metrics.paired_bootstrap(y, xa, xb, clusters, metric=m, n=n) for m in ("accuracy", "toxic_f1")]
                        fmt = lambda r: f"{r['diff']:+.3f} [{r['ci95'][0]:+.3f}, {r['ci95'][1]:+.3f}]" + (" *" if r["ci95"][0] > 0 or r["ci95"][1] < 0 else "")
                        out.append(f"| {where} | {ft} vs {base} | {field} | {gf} | {fmt(rs[0])} | {fmt(rs[1])} | {rs[0]['n_units']} {rs[0]['unit']}s |")
    body = "\n".join(out) if len(out) > 2 else ""
    if skipped:
        which = f" ({', '.join(skipped)})" if body else ""  # name them only when some comparisons did print
        note = (f"Skipped the comparisons for {len(skipped)} fine-tune/set pairs: they need each model's .preds.jsonl beside "
                f"its scores and the gold.jsonl files under --data, which stay outside git{which}.")
        body = f"{body}\n\n{note}" if body else note
    return body


def main(a):
    scores, data = os.path.expanduser(a.scores), os.path.expanduser(a.data)
    if a.scores == DEFAULT_SCORES and not has_models(scores) and has_models(COPIES):  # also when the folder is missing
        scores = COPIES
        print(f"(no scores for the four Kev models in {DEFAULT_SCORES}; using the copies in {COPIES})", file=sys.stderr)
    if not has_models(scores):
        sys.exit(f"no scores for the four Kev models (<model>__<set>.json) in {scores}; pass --scores <folder>")
    sections = [("Toxic accuracy / toxic F1 (gold: the target's own toxic label)", toxic_table(scores)),
                ("Precision / recall of the toxic answer (same gold)", pr_table(scores)),
                ("LoL against its second gold", lol_second_gold(scores)),
                ("CONDA test, Table 2 metrics (conda-full)", table2(scores)),
                ("CONDA intent accuracy (the eval-path check: released Kev-4B should give about 0.811)", intent_check(scores)),
                (f"Fine-tune minus released, paired bootstrap (n={a.n}; * = 95% CI excludes 0)", compare(scores, data, a.n))]
    print("\n\n".join(f"### {title}\n\n{body}" for title, body in sections if body))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scores", default=DEFAULT_SCORES)
    ap.add_argument("--data", default="~/code/cs230/data/kev-conda")
    ap.add_argument("--n", type=int, default=1000)
    main(ap.parse_args())
