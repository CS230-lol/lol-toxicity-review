"""Offline checks for the prepared data and the scorers (seconds, no GPU, no network). Rerun after regenerating anything.

  python3 check_prep.py [--data kev-conda/data] [--old DIR]

1. The CONDA training partitions are byte-identical to the earlier conda_train_to_kev.py output (--old), if present.
2. Every Kev record is well formed: label valid for its question type and options, unique ids, state length.
3. Transfer sets: gold ids match the test records in order; calibration files carry no placeholder labels.
4. Baseline data: aligned line counts, one tag per token, at most 79 tokens, contiguous manifest segments.
5. Scorers on synthetic predictions: perfect answers score 1.0; "always the majority answer" reproduces summary.json.
"""
import argparse
import filecmp
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import metrics  # noqa: E402

FAIL = []


def check(ok, msg):
    print(("  ok   " if ok else "  FAIL ") + msg)
    if not ok:
        FAIL.append(msg)


def read(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def label_ok(q):
    t, lab, crit = q["type"], q["label"], q.get("criteria")
    if t == "noul":
        return isinstance(lab, bool)
    if t == "choice":
        return isinstance(crit, dict) and lab in crit
    if t == "score":
        return isinstance(lab, int) and 0 <= lab < len(crit)
    return False


def check_records(path, max_chars=1400):
    recs = read(path)
    ids = [r.get("_meta", {}).get("id") for r in recs]
    bad = sum(not label_ok(q) for r in recs for q in r["questions"].values())
    long_ = sum(len(r["state"]) > max_chars for r in recs)
    empty = sum(not r["state"].strip() for r in recs)
    dup = len(ids) - len(set(ids)) if all(ids) else 0
    check(bad == 0 and dup == 0 and empty == 0,
          f"{os.path.relpath(path, DATA)}: {len(recs)} records, bad labels {bad}, duplicate ids {dup}, empty states {empty}, states > {max_chars} chars {long_}")
    return recs


def rows_for(records, answer):
    """Synthetic kev.benchmark rows: one-hot probability on answer(record, qid, question)."""
    rows = []
    for r in records:
        for qid, q in r["questions"].items():
            keys = ["true", "false"] if q["type"] == "noul" else (list(q["criteria"]) if q["type"] == "choice" else [str(i) for i in range(len(q["criteria"]))])
            a = str(answer(r, qid, q)).lower() if q["type"] == "noul" else str(answer(r, qid, q))
            rows.append({"id": r["_meta"]["id"], "question": qid, "variant": "clean", "keys": keys, "p": [float(k == a) for k in keys]})
    return rows


def run(*args):
    out = subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True)
    if out.returncode:
        print(out.stdout, out.stderr)
    return out.returncode == 0


def main(a):
    global DATA
    DATA = os.path.expanduser(a.data)
    old = os.path.expanduser(a.old)
    print("1. CONDA training partitions vs the earlier converter's output")
    if os.path.isdir(old):
        for p in ("train", "calibration", "development"):
            check(filecmp.cmp(f"{DATA}/conda/{p}.jsonl", f"{old}/{p}.jsonl", shallow=False), f"conda/{p}.jsonl identical to {old}/{p}.jsonl")
    else:
        print(f"  skip: {old} not found")

    print("2. Kev record schema")
    for sub in ("conda", "conda-notok"):
        for p in ("train", "calibration", "development", "test/development", "test/calibration"):
            path = f"{DATA}/{sub}/{p}.jsonl"
            if os.path.exists(path):
                check_records(path)
    tdir = f"{DATA}/transfer"
    sets = sorted(d for d in os.listdir(tdir) if os.path.isdir(f"{tdir}/{d}"))
    summary = json.load(open(f"{tdir}/summary.json"))
    print("3. Transfer sets")
    for s in sets:
        dev = check_records(f"{tdir}/{s}/development.jsonl")
        cal = check_records(f"{tdir}/{s}/calibration.jsonl")
        gold = read(f"{tdir}/{s}/gold.jsonl")
        check([g["id"] for g in gold] == [r["_meta"]["id"] for r in dev], f"{s}: gold ids match test records in order ({len(gold)})")
        target = s.split("-")[0]
        if target in ("jigsaw", "gametox"):
            check(all("intent" not in r["questions"] for r in cal), f"{s}: calibration has no placeholder intent questions")
        if s.endswith("conda-q") and target != "conda":
            check(sum("[SEPA]" in r["state"] for r in dev) == 0, f"{s}: no raw [SEPA] markers in states")

    print("4. Baseline data")
    b = f"{DATA}/baselines"
    man = json.load(open(f"{b}/manifest.json"))
    for d, prefix in ((f"{b}/rnn-nlu/test", "test."), (f"{b}/jointbert/conda/test", "")):
        lines = {s: open(f"{d}/{prefix}{s}", encoding="utf-8").read().split("\n")[:-1] for s in ("seq.in", "seq.out", "label")}
        n = {k: len(v) for k, v in lines.items()}
        check(len(set(n.values())) == 1 and n["label"] == man["lines"], f"{os.path.relpath(d, b)}: {n}")
        check(all(len(i.split()) == len(o.split()) <= man["max_tokens"] for i, o in zip(lines["seq.in"], lines["seq.out"])),
              f"{os.path.relpath(d, b)}: one tag per token, all lines <= {man['max_tokens']} tokens")
    segs = man["segments"]
    check(segs[0]["start"] == 0 and all(x["end"] == y["start"] for x, y in zip(segs, segs[1:])) and segs[-1]["end"] == man["lines"],
          "manifest segments are contiguous and cover every line")
    for s in segs:
        check(len(read(f"{b}/{s['gold']}")) == s["end"] - s["start"], f"gold/{s['name']}.jsonl has {s['end'] - s['start']} rows")

    print("5. Scorers on synthetic predictions")
    check(run(f"{HERE}/metrics.py"), "metrics.py self-test")
    with tempfile.TemporaryDirectory() as tmp:
        for s in sets:
            dev = read(f"{tdir}/{s}/development.jsonl")
            gold = {g["id"]: g for g in read(f"{tdir}/{s}/gold.jsonl")}
            perfect = rows_for(dev, lambda r, qid, q: q["label"])
            json.dump(perfect, open(f"{tmp}/p.json", "w"))
            ok = run(f"{HERE}/score_kev.py", f"{tmp}/p.json", f"{tdir}/{s}", "--model", "perfect", "--out", tmp)
            res = json.load(open(f"{tmp}/perfect__{s}.json"))
            check(ok and res["toxic_question"]["accuracy"] == 1.0 and res["toxic_question"]["missing"] == 0, f"{s}: perfect rows score toxic accuracy 1.0")
            maj = summary[s.split("-")[0]]["majority_toxic"]["answer"]
            json.dump(rows_for(dev, lambda r, qid, q: maj if qid == "toxic" else q["label"]), open(f"{tmp}/m.json", "w"))
            run(f"{HERE}/score_kev.py", f"{tmp}/m.json", f"{tdir}/{s}", "--model", "majority", "--out", tmp)
            got = json.load(open(f"{tmp}/majority__{s}.json"))["toxic_question"]["accuracy"]
            want = summary[s.split("-")[0]]["majority_toxic"]["accuracy"]
            check(abs(got - want) < 1e-3, f"{s}: always-{maj} rows reproduce the majority baseline ({got:.4f} vs {want:.4f})")
        # full CONDA test: perfect answers -> Table 2 metrics all 1.0
        dev = read(f"{DATA}/conda/test/development.jsonl")
        json.dump(rows_for(dev, lambda r, qid, q: q["label"]), open(f"{tmp}/c.json", "w"))
        ok = run(f"{HERE}/score_kev.py", f"{tmp}/c.json", f"{DATA}/conda/test", "--conda", "--model", "perfect", "--out", tmp)
        t2 = json.load(open(f"{tmp}/perfect__conda-full.json"))["table2"] if ok else {}
        check(ok and t2.get("UCA") == 1.0 and t2.get("T-F1") == 1.0 and t2.get("JSA") == 1.0, f"conda-full: perfect rows give UCA/T-F1/JSA 1.0 ({ {k: t2.get(k) for k in ('UCA', 'T-F1', 'JSA')} })")
        # one rejected record must count as wrong, not vanish
        json.dump([r for r in rows_for(dev, lambda r, qid, q: q["label"]) if r["id"] != "conda-test/0/0"], open(f"{tmp}/c1.json", "w"))
        run(f"{HERE}/score_kev.py", f"{tmp}/c1.json", f"{DATA}/conda/test", "--conda", "--model", "drop1", "--out", tmp)
        r1 = json.load(open(f"{tmp}/drop1__conda-full.json"))
        check(r1["toxic_question"]["missing"] == 1 and r1["table2"]["UCA"] < 1.0, "conda-full: a missing record counts as wrong")
        # baselines: gold intents on CONDA, O on targets -> UCA 1.0 and the majority baseline where it is 'not toxic'
        pred = [g["intent"] for g in read(f"{b}/gold/conda.jsonl")] + ["O"] * (man["lines"] - segs[0]["end"])
        open(f"{tmp}/pred.label", "w").write("\n".join(pred) + "\n")
        ok = run(f"{HERE}/score_baselines.py", b, f"{tmp}/pred.label", "--model", "fake", "--pred-seq", f"{b}/jointbert/conda/test/seq.out", "--out", tmp)
        rc = json.load(open(f"{tmp}/fake__conda.json")) if ok else {}
        check(ok and rc["table2"]["UCA"] == 1.0 and rc["table2"]["T-F1"] == 1.0, "baselines: gold intents and tags on CONDA give UCA 1.0, T-F1 1.0")
        rg = json.load(open(f"{tmp}/fake__gametox.json"))["toxic_from_intent"]["accuracy"]
        check(abs(rg - summary["gametox"]["majority_toxic"]["accuracy"]) < 1e-3, f"baselines: all-O on GameTox = majority baseline ({rg:.4f})")
        ok = run(f"{HERE}/compare.py", f"{tmp}/perfect__lol-conda-q.preds.jsonl", f"{tmp}/fake__lol.preds.jsonl", f"{tdir}/lol-conda-q/gold.jsonl",
                 "--field-a", "toxic", "--field-b", "toxic_from_intent", "--n", "200")
        check(ok, "compare.py runs (Kev field vs baseline field, LoL resampled by game)")
    print(f"\n{'ALL CHECKS PASSED' if not FAIL else f'{len(FAIL)} FAILED'}")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", default=os.path.join(HERE, "data"))
    ap.add_argument("--old", default=os.environ.get("CONDA_TRAIN_OLD", ""), help="earlier converter output; skipped if missing")
    main(ap.parse_args())
