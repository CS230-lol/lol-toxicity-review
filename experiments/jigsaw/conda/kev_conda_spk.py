"""Speaker-marked context on CONDA (item 3): score Kev on data/spk.jsonl in chunks, then compare with ctx / noctx.

    python kev_conda_spk.py run --model jaredpalmer/kev-4b --until 1765000000   # stop before this epoch second
    python kev_conda_spk.py compare                                            # -> results/spk_compare.{md,json}

`run` scores chunks of CHUNK records (a random-order prefix of the utterances, see conda_speaker.py) into
results/<model>/spk/chunk_NNN/ and starts a chunk only if it should finish before --until, so a run cut short is a
random sample. Rerunning resumes. Same raw predictor and question ids as kev_conda_eval.py.

`compare` scores spk on the utterances it reached and the existing ctx (whole conversation) and noctx predictions
(results/<model>/{ctx,noctx}/pred.label) on the same utterances: UCA (4-way intent accuracy) and toxic F1
(intent E or I vs A or O), with paired bootstrap 95% CIs (1,000 resamples of utterances, seed 230).
"""
import argparse
import json
import random
import shutil
import time
from pathlib import Path

DATA, RESULTS = Path("data"), Path("results")
CHUNK = 500
MODELS = ["jaredpalmer/kev-0.8b", "CS230-lol/kev-0.8b-jigsaw-toxicity", "jaredpalmer/kev-4b", "CS230-lol/kev-4b-jigsaw-toxicity"]
INTENT_CODE = {"explicit": "E", "implicit": "I", "action": "A", "other": "O"}


def trim(records, tok):
    """Drop the oldest THREAD line until a record fits Kev's limits (same rule as kev_conda_eval.trim)."""
    from kev.data import materialize
    from kev.model import fits
    from kev_conda_eval import drop_oldest
    n = 0
    for r in records:
        while not fits(materialize(r), tok) and r["state"].startswith("THREAD:\n"):
            r["state"] = drop_oldest(r["state"]); n += 1
    return n


def write_pred(out, rows, utts):
    """Kev rows of one chunk -> <out>/pred.tsv: utterance index, intent, p(toxic=true) from the Jigsaw toxic question.
    Row ids are custom/<n> with n counted over the whole loaded file, so the chunk's lowest id is its first record."""
    ans = {}
    for r in rows:
        if r["variant"] == "clean":
            p = r["p"]
            ans.setdefault(int(r["id"].split("/")[1]), {})[r["question"]] = (r["keys"][max(range(len(p)), key=p.__getitem__)], dict(zip(r["keys"], p)))
    first = min(ans)
    assert max(ans) - first < len(utts), (first, max(ans), len(utts))
    with open(out / "pred.tsv", "w") as f:
        for i, u in enumerate(utts):
            a = ans.get(first + i, {})
            intent = INTENT_CODE.get(a.get("intent", ("<none>",))[0], "<none>")
            tox = a.get("toxic")
            f.write(f"{u}\t{intent}\t{tox[1]['true']:.4f}\n" if tox else f"{u}\t{intent}\t\n")


def repair():
    """Rebuild every pred.tsv from its saved Kev rows (kev/rows.json), where those are present."""
    index = [json.loads(l)["utt"] for l in open(DATA / "spk_index.jsonl")]
    for rows_path in sorted(RESULTS.glob("*/spk/chunk_*/kev/rows.json")):
        out = rows_path.parent.parent
        start = int(out.name.split("_")[1]) * CHUNK
        write_pred(out, json.loads(rows_path.read_text()), index[start:start + CHUNK])


def run(model, until):
    import gc
    import torch
    import kev_conda_eval  # noqa: F401  (patches kev_modal's Modal volumes)
    import kev_modal as km
    from kev.benchmark import evaluate_records
    from kev.checkpoint import Checkpoint
    from kev.data import load_records
    from kev.model import load_tokenizer
    base = RESULTS / model.replace("/", "__") / "spk"
    records = load_records(DATA / "spk.jsonl")
    index = [json.loads(l)["utt"] for l in open(DATA / "spk_index.jsonl")]
    assert len(records) == len(index)
    meta = Checkpoint(model).meta
    km.stage(f"{model}: dropped {trim(records, load_tokenizer(meta.base, revision=meta.base_revision))} oldest lines to fit")
    predictor, last = None, None
    try:
        for c, start in enumerate(range(0, len(records), CHUNK)):
            out = base / f"chunk_{c:03d}"
            if (out / "pred.tsv").exists():
                continue
            if last and time.time() + 1.15 * last > until:
                km.stage(f"{model}: stopping before chunk {c} ({start} of {len(records)} utterances done), deadline"); break
            if predictor is None:
                predictor = km.raw_predictor(model)
            t0 = time.time()
            shutil.rmtree(out, ignore_errors=True)
            _, rows = evaluate_records(records[start:start + CHUNK], predictor, out / "kev")
            write_pred(out, rows, index[start:start + CHUNK])
            last = time.time() - t0
            km.stage(f"{model}: chunk {c} done in {last:.0f}s ({min(start + CHUNK, len(records))}/{len(records)})")
    finally:
        del predictor; gc.collect(); torch.cuda.empty_cache()


def f1(gold, pred):
    tp = sum(g and p for g, p in zip(gold, pred)); fp = sum(p and not g for g, p in zip(gold, pred))
    fn = sum(g and not p for g, p in zip(gold, pred))
    return 2 * tp / (2 * tp + fp + fn) if tp else 0.0


def scores(gold, pred, idx):
    g = [gold[i] for i in idx]; p = [pred[i] for i in idx]
    return {"UCA": sum(a == b for a, b in zip(g, p)) / len(idx),
            "toxic F1": f1([x in "EI" for x in g], [x in ("E", "I") for x in p])}


def compare(b=1000, seed=230):
    repair()
    gold = [l.strip() for l in open(DATA / "gold.label")]
    out, lines = {}, ["| Model | n | Context | UCA | Toxic F1 |", "|---|---|---|---|---|"]
    diffs = ["| Model | Comparison | n | ΔUCA [95% CI] | ΔToxic F1 [95% CI] |", "|---|---|---|---|---|"]
    for model in MODELS:
        d = RESULTS / model.replace("/", "__")
        spk = {}
        for p in sorted((d / "spk").glob("chunk_*/pred.tsv")):
            for line in open(p):
                u, intent, _ = line.rstrip("\n").split("\t")
                spk[int(u)] = intent
        if not spk:
            continue
        preds = {"spk": [spk.get(i, "<none>") for i in range(len(gold))]}
        for mode in ("noctx", "ctx"):
            preds[mode] = [l.strip() for l in open(d / mode / "pred.label")]
        idx = sorted(spk)
        full = {m: scores(gold, preds[m], range(len(gold))) for m in ("noctx", "ctx")}
        sub = {m: scores(gold, preds[m], idx) for m in preds}
        rng = random.Random(seed)
        boots = {m: [] for m in ("noctx", "ctx")}
        for _ in range(b):
            s = [rng.choice(idx) for _ in idx]
            ss = scores(gold, preds["spk"], s)
            for m in boots:
                o = scores(gold, preds[m], s)
                boots[m].append({k: ss[k] - o[k] for k in ss})
        out[model] = {"n": len(idx), "subset": sub, "full_set": full, "diff": {}}
        name = model.split("/")[1]
        for m, label in (("noctx", "utterance only"), ("ctx", "whole conversation"), ("spk", "6 lines + speakers")):
            lines.append(f"| {name} | {len(idx)} | {label} | {sub[m]['UCA']:.3f} | {sub[m]['toxic F1']:.3f} |")
        for m, label in (("noctx", "spk vs utterance only"), ("ctx", "spk vs whole conversation")):
            ci = {}
            for k in ("UCA", "toxic F1"):
                v = sorted(x[k] for x in boots[m])
                ci[k] = (sub["spk"][k] - sub[m][k], v[int(0.025 * b)], v[int(0.975 * b) - 1])
            out[model]["diff"][m] = ci
            diffs.append(f"| {name} | {label} | {len(idx)} | " + " | ".join(f"{a:+.3f} [{lo:+.3f}, {hi:+.3f}]" for a, lo, hi in ci.values()) + " |")
    (RESULTS / "spk_compare.json").write_text(json.dumps(out, indent=1))
    text = "\n".join(lines) + "\n\n" + "\n".join(diffs) + "\n"
    (RESULTS / "spk_compare.md").write_text(text)
    print(text)


if __name__ == "__main__":
    assert f1([True, False, True], [True, True, False]) == 0.5
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("--model", required=True); r.add_argument("--until", type=float, default=float("inf"))
    sub.add_parser("compare")
    a = ap.parse_args()
    run(a.model, a.until) if a.cmd == "run" else compare()
