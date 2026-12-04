"""Score a Kev run's rows.json on a transfer set or on the full CONDA test set, against our own gold files.

  python3 score_kev.py <rows.json> <transfer set dir> --model NAME [--out DIR]
      Any <target>-<variant> dir from make_transfer_sets.py. Reports the toxic question (vs the target's toxic gold),
      toxic derived from the intent question (E or I, how the baselines get toxic), and 4-way intent where gold exists
      and the intent question was asked.
      On LoL, the toxic numbers are also given against toxic_intent (conda_class is E or I).
  python3 score_kev.py <rows.json> <data>/conda/test --conda --model NAME [--out DIR]
      The full CONDA test from make_conda_kev.py: UCA, U-F1, T-F1, JSA via conda-repro's conda_eval.py, plus toxic.

rows.json is what kev.benchmark writes for each scored partition: after `kev_modal.py::evaluate --name X`, it's in
runs/X/development/rows.json (pulled from the Modal volume). Only "clean" rows are used; the answer is the most probable
option. Kev's own report.json is NOT used: on Jigsaw and GameTox the intent labels in the records are placeholders.

Writes <out>/<model>__<set>.json (metrics) and <out>/<model>__<set>.preds.jsonl ({id, toxic, toxic_from_intent,
intent}) for compare.py. Missing rows (rejected records) count as wrong and are reported.
"""
import argparse
import importlib.util
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metrics  # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CODE = {"explicit": "E", "implicit": "I", "action": "A", "other": "O"}
SLOT = {"toxic": "T", "character": "C", "dota": "D", "slang": "S", "pronoun": "P", "other": "O"}


def answers(rows_path):
    """(record id, question) -> most probable option key, from the clean rows."""
    out = {}
    for r in json.load(open(rows_path)):
        if r.get("variant", "clean") == "clean":
            p = r["p"]
            out[(r["id"], r["question"])] = r["keys"][max(range(len(p)), key=p.__getitem__)]
    return out


def as_bool(key):
    return None if key is None else str(key).lower() == "true"


def summarize(gold, preds):
    res = {"toxic_question": metrics.binary([g["toxic"] for g in gold], [p["toxic"] for p in preds])}
    if any(p["toxic_from_intent"] is not None for p in preds):
        res["toxic_from_intent"] = metrics.binary([g["toxic"] for g in gold], [p["toxic_from_intent"] for p in preds])
    if gold and gold[0].get("toxic_intent") is not None:  # LoL: the CONDA-style toxic gold as well
        ti = [g["toxic_intent"] for g in gold]
        res["toxic_question_vs_toxic_intent"] = metrics.binary(ti, [p["toxic"] for p in preds])
        if "toxic_from_intent" in res:
            res["toxic_from_intent_vs_toxic_intent"] = metrics.binary(ti, [p["toxic_from_intent"] for p in preds])
    if gold and gold[0].get("intent") is not None and any(p["intent"] is not None for p in preds):  # native-q asks no intent
        res["intent"] = metrics.intent([g["intent"] for g in gold], [p["intent"] for p in preds])
    return res


def transfer(ans, set_dir):
    gold = [json.loads(l) for l in open(os.path.join(set_dir, "gold.jsonl"))]
    preds = []
    for g in gold:
        it = ans.get((g["id"], "intent"))
        code = CODE.get(it) if it is not None else None
        preds.append({"id": g["id"], "toxic": as_bool(ans.get((g["id"], "toxic"))), "intent": code,
                      "toxic_from_intent": None if code is None else code in "EI"})
    return summarize(gold, preds), preds


def conda_full(ans, test_dir, conda_eval_path):
    spec = importlib.util.spec_from_file_location("conda_eval", conda_eval_path)
    ce = importlib.util.module_from_spec(spec); spec.loader.exec_module(ce)
    gl = open(os.path.join(test_dir, "gold.label")).read().split("\n")[:-1]
    gs = [l.split() for l in open(os.path.join(test_dir, "gold.seq.out"))]
    asked = {}  # utterance -> {question: answer}; ids are conda-test/<utterance>/<record slot>
    for rec in map(json.loads, open(os.path.join(test_dir, "development.jsonl"), encoding="utf-8")):
        ui = int(rec["_meta"]["id"].split("/")[1])
        for q in rec["questions"]:
            asked.setdefault(ui, {})[q] = ans.get((rec["_meta"]["id"], q))
    pl, ps, preds, gold = [], [], [], []
    for ui, (g_int, g_seq) in enumerate(zip(gl, gs)):
        a = asked.get(ui, {})
        code = CODE.get(a.get("intent")) if a.get("intent") is not None else None
        pl.append(code or "<none>")
        ps.append([g if f"tok_{j}" not in a else SLOT.get(a[f"tok_{j}"], "<none>") for j, g in enumerate(g_seq)])
        preds.append({"id": f"conda/{ui}", "toxic": as_bool(a.get("toxic")), "intent": code,
                      "toxic_from_intent": None if code is None else code in "EI"})
        gold.append({"id": f"conda/{ui}", "toxic": g_int in "EI", "intent": g_int, "toxic_intent": None})
    res = summarize(gold, preds)
    res["table2"] = ce.evaluate(gl, gs, pl, ps)  # UCA, U-F1(E/I/A/O), T-F1, per-slot F1, JSA
    return res, preds


def main(a):
    ans = answers(a.rows)
    name = os.path.basename(os.path.normpath(a.set_dir))
    if a.conda:
        res, preds = conda_full(ans, a.set_dir, os.path.expanduser(a.conda_eval)); name = "conda-full"
    else:
        res, preds = transfer(ans, a.set_dir)
    res = {"model": a.model, "set": name, "rows": a.rows, **res}
    os.makedirs(a.out, exist_ok=True)
    stem = os.path.join(a.out, f"{a.model.replace('/', '__')}__{name}")
    json.dump(res, open(stem + ".json", "w"), indent=1)
    with open(stem + ".preds.jsonl", "w") as f:
        f.writelines(json.dumps(p) + "\n" for p in preds)
    print(f"== {a.model} on {name}")
    for k, v in res.items():
        if isinstance(v, dict) and "accuracy" in v:
            print(f"  {k:<36} {metrics.fmt(v)}  (n {v['n']}, missing {v['missing']})")
    if "table2" in res:
        t = res["table2"]
        print("  table2  " + "  ".join(f"{k} {t[k]:.3f}" for k in ("UCA", "U-F1(E)", "U-F1(I)", "U-F1(A)", "U-F1(O)", "T-F1", "JSA") if k in t))
    print(f"  -> {stem}.json")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("rows"); ap.add_argument("set_dir")
    ap.add_argument("--model", required=True)
    ap.add_argument("--conda", action="store_true", help="set_dir is the full CONDA test dir (with token questions)")
    ap.add_argument("--conda-eval", default=os.path.expanduser(os.environ.get("CONDA_EVAL", os.path.join(_ROOT, "experiments", "conda-repro", "scripts", "conda_eval.py"))))
    ap.add_argument("--out", default="scores")
    main(ap.parse_args())
