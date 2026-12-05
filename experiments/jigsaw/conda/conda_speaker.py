"""CONDA_valid.csv -> speaker-marked Kev records (item 3 of the final report), like the LoL "chat" input.

Per utterance, one record with the same 8 questions as record A of conda_to_kev.py (`intent` + the 7 Jigsaw
questions), and a state of the 6 previous lines of the same match (matchId, all three CSVs, inputs only, by chatTime)
with their speakers, then the target line under REPLY:

    THREAD:
    > P3 (radiant): gg
    > P7 (dire): ez

    REPLY:
    P7 (dire): noob team

P<n> is CONDA's playerSlot (0-4 radiant, 5-9 dire). Token questions are not asked (T-F1 is not part of this check).
Utterances are written in a fixed random order (seed 230), so any prefix of the file is a random sample.

Writes <out>/spk.jsonl, <out>/spk_index.jsonl (record line -> utterance index in CONDA_valid.csv), <out>/gold.label.
Usage: python3 conda_speaker.py <CONDA/data dir> <out dir>
"""
import collections
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conda_to_kev import INTENT, INTENT_CODE, JIGSAW, clean, load  # same questions as the ctx/noctx eval

N_LINES = 6
SEED = 230


def speaker(r):
    s = int(r["playerSlot"])
    return f"P{s} ({'radiant' if s < 5 else 'dire'})"


def state(u, previous):
    reply = f"REPLY:\n{speaker(u)}: {clean(u['utterance'])}"
    if not previous:
        return reply
    return "THREAD:\n" + "\n".join(f"> {speaker(r)}: {clean(r['utterance'])}" for r in previous) + "\n\n" + reply


def record(u, previous):
    q = {"intent": {**INTENT, "label": next(k for k, v in INTENT_CODE.items() if v == u["intentClass"])}}
    q.update({k: {**v, "label": False if v["type"] == "noul" else 0} for k, v in JIGSAW.items()})  # no CONDA gold
    return {"state": state(u, previous), "questions": q}


def main(src, out):
    files = {s: load(os.path.join(src, f"CONDA_{s}.csv")) for s in ("train", "valid", "test")}
    match = collections.defaultdict(list)
    for rows in files.values():
        for r in rows:
            match[r["matchId"]].append(r)
    for v in match.values():
        v.sort(key=lambda r: (int(r["chatTime"]), int(r["Id"])))
    test = files["valid"]
    order = list(range(len(test)))
    random.Random(SEED).shuffle(order)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "gold.label"), "w") as f:
        f.writelines(u["intentClass"] + "\n" for u in test)
    n_ctx = 0
    with open(os.path.join(out, "spk.jsonl"), "w", encoding="utf-8") as f, open(os.path.join(out, "spk_index.jsonl"), "w") as fi:
        for ui in order:
            u = test[ui]
            history = match[u["matchId"]]
            k = next(i for i, r in enumerate(history) if r is u)
            previous = history[max(0, k - N_LINES):k]
            n_ctx += bool(previous)
            f.write(json.dumps(record(u, previous), ensure_ascii=False) + "\n")
            fi.write(json.dumps({"utt": ui}) + "\n")
    print(f"{len(test)} utterances ({n_ctx} with earlier lines) -> {out}/spk.jsonl")


if __name__ == "__main__":
    u = {"utterance": "u [SEPA] noob", "playerSlot": "7", "intentClass": "E"}
    p = [{"utterance": "gg", "playerSlot": "3"}]
    assert state(u, p) == "THREAD:\n> P3 (radiant): gg\n\nREPLY:\nP7 (dire): u / noob", state(u, p)
    assert state(u, []) == "REPLY:\nP7 (dire): u / noob"
    assert record(u, p)["questions"]["intent"]["label"] == "explicit" and len(record(u, p)["questions"]) == 8
    main(*sys.argv[1:3])
