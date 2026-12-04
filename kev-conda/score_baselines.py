"""Score a retrained baseline's predictions on the combined test file from make_baseline_data.py.

  python3 score_baselines.py <baseline data dir> <pred label file> --model NAME [--pred-seq FILE] [--out DIR]

pred label file: one intent per line for all lines of the combined test file. RNN-NLU writes it to
<train_dir>/test_results/Test.pred.label; Joint BERT (patched) to <model_dir>/test.pred.label. With --pred-seq
(Test.pred.seq.out / test.pred.seq.out) the CONDA segment also gets T-F1 and JSA via conda-repro's conda_eval.py.

Every segment gets toxic = predicted intent E or I (the mapping the CONDA paper uses), scored against the segment's own
toxic gold; LoL also against toxic_intent, and 4-way intent against its conda_class. The CONDA segment re-checks the
retrained model against Table 2 (RNN-NLU UCA 0.902, Joint BERT 0.924; single seed, so expect small differences).

Writes <out>/<model>__<segment>.json and .preds.jsonl ({id, intent, toxic_from_intent}) per segment, for compare.py.
"""
import argparse
import importlib.util
import json
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metrics  # noqa: E402


def main(a):
    man = json.load(open(os.path.join(a.data, "manifest.json")))
    pl = open(a.pred).read().split("\n")
    pl = pl[:-1] if pl and pl[-1] == "" else pl
    assert len(pl) == man["lines"], f"{len(pl)} predictions for {man['lines']} lines: a dropped line shifts everything after it"
    ps = None
    if a.pred_seq:
        ps = [l.split() for l in open(a.pred_seq).read().split("\n")[:man["lines"]]]
    os.makedirs(a.out, exist_ok=True)
    print(f"== {a.model}")
    for seg in man["segments"]:
        gold = [json.loads(l) for l in open(os.path.join(a.data, seg["gold"]))]
        pred = pl[seg["start"]:seg["end"]]
        assert len(gold) == len(pred), seg
        preds = [{"id": g["id"], "intent": p, "toxic_from_intent": p in ("E", "I")} for g, p in zip(gold, pred)]
        res = {"model": a.model, "segment": seg["name"],
               "toxic_from_intent": metrics.binary([g["toxic"] for g in gold], [p["toxic_from_intent"] for p in preds])}
        if gold[0].get("toxic_intent") is not None:
            res["toxic_from_intent_vs_toxic_intent"] = metrics.binary([g["toxic_intent"] for g in gold], [p["toxic_from_intent"] for p in preds])
        if gold[0].get("intent") is not None:
            res["intent"] = metrics.intent([g["intent"] for g in gold], pred)
        if seg["name"] == "conda" and ps is not None:
            spec = importlib.util.spec_from_file_location("conda_eval", os.path.expanduser(a.conda_eval))
            ce = importlib.util.module_from_spec(spec); spec.loader.exec_module(ce)
            gs = [l.split() for l in open(os.path.join(a.data, "jointbert/conda/test/seq.out")).read().split("\n")[:seg["end"]]]
            res["table2"] = ce.evaluate([g["intent"] for g in gold], gs, pred, ps[:seg["end"]])
        stem = os.path.join(a.out, f"{a.model}__{seg['name']}")
        json.dump(res, open(stem + ".json", "w"), indent=1)
        with open(stem + ".preds.jsonl", "w") as f:
            f.writelines(json.dumps(p) + "\n" for p in preds)
        line = f"  {seg['name']:<8} toxic-from-intent {metrics.fmt(res['toxic_from_intent'])}"
        if "intent" in res:
            line += f" | intent acc {res['intent']['accuracy']:.3f}"
        if "table2" in res:
            line += f" | UCA {res['table2']['UCA']:.3f} T-F1 {res['table2']['T-F1']:.3f} JSA {res['table2']['JSA']:.3f}"
        print(line)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("data"); ap.add_argument("pred")
    ap.add_argument("--model", required=True)
    ap.add_argument("--pred-seq")
    ap.add_argument("--conda-eval", default=os.path.expanduser(os.environ.get("CONDA_EVAL", os.path.join(_ROOT, "experiments", "conda-repro", "scripts", "conda_eval.py"))))
    ap.add_argument("--out", default="scores")
    main(ap.parse_args())
