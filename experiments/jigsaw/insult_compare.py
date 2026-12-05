"""Item 3, Jigsaw insult rewording: new run vs the existing Jigsaw-tuned model on the same 1,000 held-out records.

Per question and over all 7: accuracy (argmax, so temperature does not matter), old -> new, with a paired bootstrap
95% CI on the difference (1,000 resamples of records, seed 230; a record's 7 questions stay together). Also the
decision-v7 forgetting check from each run's result.json.

    python3 insult_compare.py runs/jigsaw-0.8b runs/jigsaw-0.8b-insult2      (needs <run>/development/rows.json)
"""
import json
import random
import sys
from pathlib import Path


def correct(run):
    """record id -> {question: 1/0}"""
    out = {}
    for r in json.loads((Path(run) / "development/rows.json").read_text()):
        if r["variant"] == "clean":
            p = r["p"]
            out.setdefault(r["id"], {})[r["question"]] = int(max(range(len(p)), key=p.__getitem__) == r["label"])
    return out


def main(old_run, new_run, b=1000, seed=230):
    old, new = correct(old_run), correct(new_run)
    ids = sorted(old)
    assert ids == sorted(new), "runs scored different records"
    questions = sorted(old[ids[0]])
    acc = lambda c, s, qs: sum(c[i][q] for i in s for q in qs) / (len(s) * len(qs))
    rng = random.Random(seed)
    samples = [[rng.choice(ids) for _ in ids] for _ in range(b)]
    print(f"| Question | {Path(old_run).name} | {Path(new_run).name} | Difference [95% CI] |\n|---|---|---|---|")
    for name, qs in [(q, [q]) for q in questions] + [("all 7 questions", questions)]:
        d = sorted(acc(new, s, qs) - acc(old, s, qs) for s in samples)
        a, c = acc(old, ids, qs), acc(new, ids, qs)
        print(f"| {name} | {a:.3f} | {c:.3f} | {c - a:+.3f} [{d[int(0.025 * b)]:+.3f}, {d[int(0.975 * b) - 1]:+.3f}] |")
    for run in (old_run, new_run):
        r = json.loads((Path(run) / "result.json").read_text()).get("regression")
        if r:
            print(f"\n{Path(run).name}: decision-v7 {r['baseline']['acc']:.3f} -> {r['finetuned']['acc']:.3f} "
                  f"({r['finetuned']['n']} questions)")


if __name__ == "__main__":
    main(*sys.argv[1:3])
