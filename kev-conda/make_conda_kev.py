"""CONDA -> Kev records for fine-tuning Kev on CONDA and scoring it on CONDA_valid (message only, no conversation context).

Writes, under <out>:
  train.jsonl, calibration.jsonl, development.jsonl   training partitions for kev_modal.py::train
  test/development.jsonl   CONDA_valid (the repro's test set) as Kev records; named development.jsonl because
                           kev_modal.py::evaluate scores data/development.jsonl
  test/calibration.jsonl   = calibration.jsonl, so `evaluate --data <out>/test` fits T on CONDA's calibration split
  test/gold.label, test/gold.seq.out   CONDA_valid intent and token gold in conda_eval.py's format

Questions per utterance (train and test alike):
  record A: `intent` (4-way, the CONDA annotators' definitions) + `toxic` (yes/no = intent E or I, CONDA wording)
  record B..: one `tok_<i>` question per token, 8 per record (left out with --no-tokens)
Unlike kev-tuning/conda/conda_to_kev.py (the zero-shot test records), the test records here drop the 7 Jigsaw questions
that carried placeholder labels, and `toxic` is CONDA-worded with real labels, the same as in training. Intent and token
questions are identical to that file: their wording is imported from it, not copied.

Split = the baselines' split (conda-repro/scripts/prepare_conda.py): CONDA_train shuffled with Random(42), first 10% =
the baselines' dev, rest = train. The baselines' dev is halved (Random(230)) into calibration / development. Train only:
identical utterances (case and whitespace normalised) merge into one record; disagreeing labels become a soft target
(Kev's `target` field). Calibration, development and test keep every row. Record ids are <part>/<row>/<record slot>.

The train/calibration/development output is byte-identical to the earlier conda_train_to_kev.py (checked by
check_prep.py), so data made before this script still matches it.

Usage: python3 make_conda_kev.py <CONDA/data dir> <out dir> [--no-tokens] [--kev-tuning DIR]
  --kev-tuning: a checkout of CS230-lol/kev-tuning (default $KEV_TUNING, else experiments/jigsaw; built against 6793b58)
"""
import argparse
import collections
import json
import os
import random
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

TOXIC = {"type": "noul", "instructions": "Is the REPLY toxic: does it insult, humiliate, mock or provoke another player?",
         "criteria": {"true": "Explicit or implicit toxicity: toxic words aimed at others, or sarcasm and mocking meant to "
                              "insult or humiliate (e.g. 'noob', 'ez', 'u are poor dude')",
                      "false": "Not toxic: game talk, actions such as report or pause, greetings, curses or emotion not aimed at anyone"}}


def import_conda_to_kev(kev_tuning):
    """kev-tuning/conda/conda_to_kev.py holds the intent and token question wording the zero-shot eval used."""
    sys.path.insert(0, os.path.join(os.path.expanduser(kev_tuning), "conda"))
    sys.dont_write_bytecode = True  # don't leave __pycache__ in someone else's checkout
    import conda_to_kev  # noqa: E402  (it puts kev-tuning itself on sys.path for to_kev)
    return conda_to_kev


def make_records_for(c2k, tokens=True):
    code_intent = {v: k for k, v in c2k.INTENT_CODE.items()}
    code_slot = {v: k for k, v in c2k.SLOT_CODE.items()}

    def records_for(u, criteria, uid):
        state = "REPLY:\n" + c2k.clean(u["utterance"])  # to_kev.render's no-context form, as in the eval's noctx records
        first = {"intent": {**c2k.INTENT, "label": code_intent[u["intentClass"]]}, "toxic": {**TOXIC, "label": u["intentClass"] in "EI"}}
        out = [{"state": state, "questions": first, "_meta": {"id": f"{uid}/0"}}]
        if not tokens:
            return out
        seen, toks = collections.Counter(), []
        for i, (t, tag) in enumerate(zip(u["toks"], u["tags"])):
            seen[t.lower()] += 1
            if tag != "SEPA" and t != "_EMPTY_":
                q = c2k.slot_question(t, seen[t.lower()], criteria)
                q["label"] = code_slot[tag]
                toks.append((f"tok_{i}", q))
        for j in range(0, len(toks), c2k.TOKENS_PER_RECORD):
            out.append({"state": state, "questions": dict(toks[j:j + c2k.TOKENS_PER_RECORD]), "_meta": {"id": f"{uid}/{1 + j // c2k.TOKENS_PER_RECORD}"}})
        return out
    return records_for


def norm(s):
    return " ".join(s.lower().split())


def merge(group):
    """Records of identical utterances (same record slot) -> one record: majority label, soft target when they disagree."""
    if len(group) == 1:
        return group[0]
    qs = {}
    for qid, q in group[0]["questions"].items():
        counts = collections.Counter(str(g["questions"][qid]["label"]).lower() for g in group if qid in g["questions"])
        top = counts.most_common(1)[0][0]
        qs[qid] = {**q, "label": top == "true" if q["type"] == "noul" else top}
        if len(counts) > 1:
            qs[qid]["target"] = dict(counts)
    return {"state": group[0]["state"], "questions": qs, "_meta": {**group[0]["_meta"], "merged": len(group)}}


def write_jsonl(path, recs):
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in recs)


def describe(name, n_utt, recs):
    nq = sum(len(r["questions"]) for r in recs)
    soft = sum("target" in q for r in recs for q in r["questions"].values())
    tox = sum(r["questions"]["toxic"]["label"] is True for r in recs if "toxic" in r["questions"])
    a = sum("toxic" in r["questions"] for r in recs)
    print(f"{name}: {n_utt} utterances -> {len(recs)} records ({a} intent+toxic), {nq} questions ({soft} soft); toxic {tox}/{a}")


def main(src, out, tokens=True, kev_tuning=None):
    if kev_tuning is None:
        kev_tuning = os.path.join(ROOT, "experiments", "jigsaw")
    c2k = import_conda_to_kev(kev_tuning)
    records_for = make_records_for(c2k, tokens)
    train = c2k.load(os.path.join(src, "CONDA_train.csv"))
    test = c2k.load(os.path.join(src, "CONDA_valid.csv"))
    criteria = {k: v.format(**c2k.examples(train)) for k, v in c2k.SLOT_CRITERIA.items()}  # same wording as the zero-shot records
    order = list(range(len(train)))
    random.Random(42).shuffle(order)  # same permutation as prepare_conda.py (shuffle depends only on length and seed)
    n_dev = len(train) // 10
    dev, tr = order[:n_dev], order[n_dev:]
    random.Random(230).shuffle(dev)
    parts = {"train": tr, "calibration": dev[: n_dev // 2], "development": dev[n_dev // 2:]}
    os.makedirs(os.path.join(out, "test"), exist_ok=True)
    for name, idx in parts.items():
        recs = []
        if name == "train":
            groups = collections.defaultdict(list)  # (normalised text, record slot) -> records
            for i in idx:
                for r in records_for(train[i], criteria, f"train/{i}"):
                    groups[(norm(train[i]["utterance"]), r["_meta"]["id"].rsplit("/", 1)[1])].append(r)
            recs = [merge(g) for g in groups.values()]
            random.Random(0).shuffle(recs)
        else:
            for i in idx:
                recs += records_for(train[i], criteria, f"{name}/{i}")
        write_jsonl(os.path.join(out, f"{name}.jsonl"), recs)
        describe(name, len(idx), recs)
    shutil.copyfile(os.path.join(out, "calibration.jsonl"), os.path.join(out, "test", "calibration.jsonl"))
    recs = [r for ui, u in enumerate(test) for r in records_for(u, criteria, f"conda-test/{ui}")]
    write_jsonl(os.path.join(out, "test", "development.jsonl"), recs)
    describe("test (CONDA_valid)", len(test), recs)
    with open(os.path.join(out, "test", "gold.label"), "w") as fl, open(os.path.join(out, "test", "gold.seq.out"), "w") as fs:
        for u in test:
            fl.write(u["intentClass"] + "\n"); fs.write(" ".join(u["tags"]) + "\n")
    with open(os.path.join(out, "criteria.json"), "w") as f:
        json.dump({"token_criteria": criteria, "toxic": TOXIC, "intent": c2k.INTENT, "tokens": tokens}, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--no-tokens", action="store_true", help="intent + toxic records only (no per-token questions)")
    ap.add_argument("--kev-tuning", default=os.path.expanduser(os.environ.get("KEV_TUNING", os.path.join(ROOT, "experiments", "jigsaw"))))
    a = ap.parse_args()
    main(a.src, a.out, tokens=not a.no_tokens, kev_tuning=a.kev_tuning)
