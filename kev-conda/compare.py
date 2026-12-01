"""Paired bootstrap between two models' predictions on the same transfer set.

  python3 compare.py <a.preds.jsonl> <b.preds.jsonl> <gold.jsonl> [--field-a toxic] [--field-b toxic_from_intent]
                     [--gold-field toxic|toxic_intent] [--n 1000]

preds files come from score_kev.py / score_baselines.py; gold.jsonl from make_transfer_sets.py (or the baseline data's
gold/ copy, which is the same file). Fields: Kev has `toxic` (asked directly) and `toxic_from_intent`; the baselines
only have `toxic_from_intent`. Resamples LoL by game (gold has `game`), everything else by item. Reports the
difference a - b in accuracy and toxic F1, with 95% CIs.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metrics  # noqa: E402


def load(path):
    return {r["id"]: r for r in map(json.loads, open(path))}


def main(a):
    gold = [json.loads(l) for l in open(a.gold)]
    pa, pb = load(a.a), load(a.b)
    missing = [g["id"] for g in gold if g["id"] not in pa or g["id"] not in pb]
    assert not missing, f"{len(missing)} gold ids lack predictions, e.g. {missing[:3]}"
    y = [g[a.gold_field] for g in gold]
    xa = [pa[g["id"]][a.field_a] for g in gold]
    xb = [pb[g["id"]][a.field_b] for g in gold]
    clusters = [g["game"] for g in gold] if gold[0].get("game") else None
    print(f"a = {os.path.basename(a.a)} [{a.field_a}]   b = {os.path.basename(a.b)} [{a.field_b}]   gold = {a.gold_field}")
    print(f"  a: {metrics.fmt(metrics.binary(y, xa))}")
    print(f"  b: {metrics.fmt(metrics.binary(y, xb))}")
    for m in ("accuracy", "toxic_f1"):
        r = metrics.paired_bootstrap(y, xa, xb, clusters, metric=m, n=a.n)
        star = " *" if r["ci95"][0] > 0 or r["ci95"][1] < 0 else ""
        print(f"  a - b {m:<9} {r['diff']:+.3f} [{r['ci95'][0]:+.3f}, {r['ci95'][1]:+.3f}]{star}  ({r['n_units']} {r['unit']}s)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("gold")
    ap.add_argument("--field-a", default="toxic"); ap.add_argument("--field-b", default="toxic")
    ap.add_argument("--gold-field", default="toxic")
    ap.add_argument("--n", type=int, default=1000)
    main(ap.parse_args())
