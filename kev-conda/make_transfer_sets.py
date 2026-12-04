"""Transfer sets: CONDA, Jigsaw, GameTox and LoL test sets as Kev records that ask the same questions.

For each target writes <out>/<target>-<variant>/{development,calibration}.jsonl and gold.jsonl. development.jsonl is
the target's held-out TEST set; it's named development because kev_modal.py::evaluate scores data/development.jsonl.
calibration.jsonl is the target's own calibration split, so evaluate refits T on it (as the milestone did for released
Kev). Accuracy and F1 at the arg-max don't depend on T.

Variants:
  conda-q   state "REPLY:\\n<message>" (CONDA's training format; Jigsaw thread context dropped) and CONDA-worded questions:
              toxic   label = the target's own toxic gold
              intent  real label for CONDA and LoL (LoL's conda_class). On Jigsaw and GameTox there is no intent gold:
                      the label is a placeholder ("other"), and only its prediction is used, to derive toxic = E or I
                      the way the baselines do. Calibration files carry only questions with real labels, so the
                      temperature fit never sees a placeholder.
  native-q  the target's own records and question wording (Jigsaw keeps its threads), `toxic` only. Not built for CONDA,
            whose own wording is conda-q.

gold.jsonl (one row per test record, same order): {"id", "toxic", "intent" (E/I/A/O or null), "toxic_intent" (LoL:
conda_class is E or I, else null), "game" (LoL, else null)}. score_kev.py and score_baselines.py score against this file,
never against the labels inside the Kev records. summary.json has counts and the majority-class baselines.

Usage: python3 make_transfer_sets.py <kev-conda data dir, holding conda/ from make_conda_kev.py> <out dir>
       [--jigsaw DIR] [--gametox DIR] [--lol DIR] [--kev-tuning DIR]
"""
import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_conda_kev import TOXIC, import_conda_to_kev, ROOT  # noqa: E402

CODE = {"explicit": "E", "implicit": "I", "action": "A", "other": "O"}
NAME = {v: k for k, v in CODE.items()}


def read(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def message(target, state):
    if target == "jigsaw":
        return state.rsplit("REPLY:\n", 1)[-1]  # "REPLY:\n<c>" or "THREAD:\n> ...\n\nREPLY:\n<c>"
    if target == "conda":
        assert state.startswith("REPLY:\n"), state
        return state[len("REPLY:\n"):]
    return state  # GameTox and LoL text records hold the bare message


def gold_of(target, r):
    q = r["questions"]
    toxic = q["toxic"]["label"]
    assert isinstance(toxic, bool), (target, r)
    if target == "lol":
        c = q["conda_class"]["label"]
        return {"toxic": toxic, "intent": c, "toxic_intent": c in "EI", "game": r["_meta"]["game"]}
    if target == "conda":
        return {"toxic": toxic, "intent": CODE[q["intent"]["label"]], "toxic_intent": None, "game": None}
    return {"toxic": toxic, "intent": None, "toxic_intent": None, "game": None}


def conda_q(target, r, c2k, rid, test):
    g = gold_of(target, r)
    qs = {"toxic": {**TOXIC, "label": g["toxic"]}}
    if g["intent"] is not None:
        qs["intent"] = {**c2k.INTENT, "label": NAME[g["intent"]]}
    elif test:
        qs["intent"] = {**c2k.INTENT, "label": "other"}  # placeholder: no intent gold; only the prediction is used
    # clean(): " [SEPA] " -> " / ", as in CONDA training states (LoL messages use CONDA's [SEPA] merge marker too).
    # CONDA records are already clean; cleaning twice is not idempotent ("a [SEPA] [SEPA] b").
    text = message(target, r["state"])
    return {"state": "REPLY:\n" + (text if target == "conda" else c2k.clean(text)), "questions": qs, "_meta": {"id": rid}}


def native_q(r, rid):
    return {"state": r["state"], "questions": {"toxic": r["questions"]["toxic"]}, "_meta": {"id": rid}}


def majority(train, test, key):
    """Always answer the training split's most common value -> accuracy, macro-F1 and positive-class F1 on test."""
    top = collections.Counter(train).most_common(1)[0][0]
    acc = sum(t == top for t in test) / len(test)
    res = {"answer": top, "accuracy": round(acc, 4)}
    if key == "toxic":
        f1_major = 2 * acc / (1 + acc)  # F1 of the class always predicted; the other class scores 0
        res.update({"macro_f1": round(f1_major / 2, 4), "toxic_f1": round(f1_major if top is True else 0.0, 4)})
    return res


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def main(a):
    c2k = import_conda_to_kev(a.kev_tuning)
    c = os.path.join(a.data, "conda")
    sources = {  # target: (train, calibration, test)
        "conda": (f"{c}/train.jsonl", f"{c}/calibration.jsonl", f"{c}/test/development.jsonl"),
        "jigsaw": (f"{a.jigsaw}/train.jsonl", f"{a.jigsaw}/calibration.jsonl", f"{a.jigsaw}/development.jsonl"),
        "gametox": (f"{a.gametox}/train.jsonl", f"{a.gametox}/calibration.jsonl", f"{a.gametox}/test.jsonl"),
        "lol": (f"{a.lol}/train.jsonl", f"{a.lol}/calibration.jsonl", f"{a.lol}/test.jsonl"),
    }
    summary = {}
    for target, (tr_p, cal_p, te_p) in sources.items():
        keep = (lambda r: "toxic" in r["questions"]) if target == "conda" else (lambda r: True)  # CONDA: intent+toxic records only
        train, cal, test = ([r for r in read(p) if keep(r)] for p in (tr_p, cal_p, te_p))
        golds = [{"id": f"{target}/{n}", **gold_of(target, r)} for n, r in enumerate(test)]
        variants = {"conda-q": ([conda_q(target, r, c2k, f"{target}/{n}", True) for n, r in enumerate(test)],
                                [conda_q(target, r, c2k, f"{target}-cal/{n}", False) for n, r in enumerate(cal)])}
        if target != "conda":
            variants["native-q"] = ([native_q(r, f"{target}/{n}") for n, r in enumerate(test)],
                                    [native_q(r, f"{target}-cal/{n}") for n, r in enumerate(cal)])
        for v, (dev, calib) in variants.items():
            d = os.path.join(a.out, f"{target}-{v}")
            os.makedirs(d, exist_ok=True)
            write_jsonl(os.path.join(d, "development.jsonl"), dev)
            write_jsonl(os.path.join(d, "calibration.jsonl"), calib)
            write_jsonl(os.path.join(d, "gold.jsonl"), golds)
        tr_tox = [r["questions"]["toxic"]["label"] for r in train]
        te_tox = [g["toxic"] for g in golds]
        s = {"test": len(test), "calibration": len(cal), "train": len(train),
             "test_toxic_share": round(sum(te_tox) / len(te_tox), 4), "train_toxic_share": round(sum(map(bool, tr_tox)) / len(tr_tox), 4),
             "majority_toxic": majority(tr_tox, te_tox, "toxic"), "variants": sorted(variants)}
        if target in ("lol", "conda"):
            tr_int = [r["questions"]["conda_class"]["label"] if target == "lol" else CODE[r["questions"]["intent"]["label"]] for r in train]
            s["majority_intent"] = majority(tr_int, [g["intent"] for g in golds], "intent")
        if target == "lol":
            ti = [g["toxic_intent"] for g in golds]
            s["toxic_vs_toxic_intent_disagree"] = sum(g["toxic"] != g["toxic_intent"] for g in golds)
            s["majority_toxic_intent"] = majority(tr_tox, ti, "toxic")
            s["test_games"] = len({g["game"] for g in golds})
        summary[target] = s
        print(target, json.dumps(s))
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("data"); ap.add_argument("out")
    ap.add_argument("--jigsaw", default=os.path.expanduser(os.environ.get("JIGSAW_KEV", os.path.join(ROOT, "data", "jigsaw", "kev"))))
    ap.add_argument("--gametox", default=os.path.expanduser(os.environ.get("GAMETOX_DATA", os.path.join(ROOT, "experiments", "gametox", "kev_data"))))
    ap.add_argument("--lol", default=os.path.expanduser(os.environ.get("LOL_KEV", os.path.join(ROOT, "data", "lol", "lol-text"))))
    ap.add_argument("--kev-tuning", default=os.path.expanduser(os.environ.get("KEV_TUNING", os.path.join(ROOT, "experiments", "jigsaw"))))
    main(ap.parse_args())
