"""Baseline transfer data: RNN-NLU and Joint BERT, trained on CONDA exactly as in conda-repro, also predicting on the
Jigsaw, GameTox and LoL test sets.

Neither baseline has a saved checkpoint, and RNN-NLU only predicts on its test file while it trains. So each baseline is
retrained once, with a test file that holds CONDA_valid followed by the three target test sets. The predictions are then
split back out by line range (manifest.json; score_baselines.py does this). Training data and settings are unchanged
from conda-repro (REPRO.md), so the CONDA lines also re-check the reproduction against Table 2.

Target lines are the bare message (Jigsaw: the reply without its thread; LoL: the text input, keeping CONDA's [SEPA]
marker as a token). They are tokenized the way CONDA's own tokens look: split on whitespace, strip ?!.,;"' from token
ends, keep emoticons and case; a message with no tokens left becomes _EMPTY_, as in prepare_conda.py. Lines are cut
to 79 tokens, because RNN-NLU silently drops lines that reach --max_sequence_length 80, which would shift every later
prediction. Target lines carry dummy labels (intent O, tags O / SEPA); score only against gold/<segment>.jsonl.

Writes <out>/rnn-nlu/{train,valid,test}/<split>.{seq.in,seq.out,label}, <out>/jointbert/conda/{train,dev,test}/
{seq.in,seq.out,label} plus intent_label.txt and slot_label.txt, <out>/manifest.json and <out>/gold/<segment>.jsonl.

Usage: python3 make_baseline_data.py <conda-repro dir> <transfer dir from make_transfer_sets.py> <out dir>
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_transfer_sets import message  # noqa: E402

MAX_TOKENS = 79
STRIP = "?!.,;\"'"
TARGETS = ("jigsaw", "gametox", "lol")


def tokenize(text):
    toks = []
    for w in text.split():
        if w == "[SEPA]":
            toks.append(w)
            continue
        w = w.strip(STRIP)
        if w:
            toks.append(w)
    return toks or ["_EMPTY_"]


def read_lines(path):
    return open(path, encoding="utf-8").read().splitlines()


def main(repro, transfer, out):
    prep = os.path.join(repro, "prepared")
    gold_dir = os.path.join(out, "gold")
    os.makedirs(gold_dir, exist_ok=True)
    conda_in = read_lines(f"{prep}/jointbert/conda/test/seq.in")
    conda_out = read_lines(f"{prep}/jointbert/conda/test/seq.out")
    conda_lab = read_lines(f"{prep}/jointbert/conda/test/label")
    assert conda_in == read_lines(f"{prep}/rnn-nlu/test/test.seq.in"), "rnn-nlu and jointbert test files differ"
    conda_gold = [json.loads(l) for l in open(f"{transfer}/conda-conda-q/gold.jsonl")]
    assert [g["intent"] for g in conda_gold] == conda_lab, "CONDA gold order differs from the prepared test file"
    seq_in, seq_out, label = list(conda_in), list(conda_out), list(conda_lab)
    segments = [{"name": "conda", "start": 0, "end": len(conda_in), "gold": "gold/conda.jsonl", "labels": "real"}]
    shutil.copyfile(f"{transfer}/conda-conda-q/gold.jsonl", f"{gold_dir}/conda.jsonl")
    truncated = {}
    for t in TARGETS:
        recs = [json.loads(l) for l in open(f"{transfer}/{t}-native-q/development.jsonl", encoding="utf-8")]
        start, truncated[t] = len(seq_in), 0
        for r in recs:
            toks = tokenize(message(t, r["state"]))
            if len(toks) > MAX_TOKENS:
                toks, truncated[t] = toks[:MAX_TOKENS], truncated[t] + 1
            seq_in.append(" ".join(toks))
            seq_out.append(" ".join("SEPA" if w == "[SEPA]" else "O" for w in toks))
            label.append("O")
        segments.append({"name": t, "start": start, "end": len(seq_in), "gold": f"gold/{t}.jsonl", "labels": "dummy"})
        shutil.copyfile(f"{transfer}/{t}-conda-q/gold.jsonl", f"{gold_dir}/{t}.jsonl")
    assert all(len(i.split()) == len(o.split()) <= MAX_TOKENS for i, o in zip(seq_in, seq_out))
    # RNN-NLU: train/valid unchanged, test = combined
    for split in ("train", "valid"):
        shutil.copytree(f"{prep}/rnn-nlu/{split}", f"{out}/rnn-nlu/{split}", dirs_exist_ok=True)
    jb = f"{out}/jointbert/conda"
    for split in ("train", "dev"):
        shutil.copytree(f"{prep}/jointbert/conda/{split}", f"{jb}/{split}", dirs_exist_ok=True)
    for name in ("intent_label.txt", "slot_label.txt"):
        shutil.copyfile(f"{prep}/jointbert/conda/{name}", f"{jb}/{name}")
    for d, prefix in ((f"{out}/rnn-nlu/test", "test."), (f"{jb}/test", "")):
        os.makedirs(d, exist_ok=True)
        for suffix, lines in (("seq.in", seq_in), ("seq.out", seq_out), ("label", label)):
            with open(f"{d}/{prefix}{suffix}", "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
    manifest = {"segments": segments, "lines": len(seq_in), "max_tokens": MAX_TOKENS, "truncated": truncated,
                "longest_line": max(len(l.split()) for l in seq_in),
                "tokenizer": f"whitespace split, strip {STRIP!r} from token ends, keep [SEPA] and case, empty -> _EMPTY_"}
    with open(f"{out}/manifest.json", "w") as f:
        json.dump(manifest, f, indent=1)
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
