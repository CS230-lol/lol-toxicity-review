"""Shared metrics for the transfer scorers: binary toxic metrics, intent metrics, paired bootstrap. Standard library only.

A missing prediction (None: Kev rejected the record, or a baseline line is absent) always counts as wrong.
"""
import random

INTENTS = ("E", "I", "A", "O")


def binary(gold, pred):
    """gold: bools; pred: bools or None -> accuracy, macro-F1, toxic F1, precision, recall, n, missing."""
    pairs = [(g, (not g) if p is None else p) for g, p in zip(gold, pred)]  # None -> the wrong answer
    tp = sum(g and p for g, p in pairs)
    fp = sum((not g) and p for g, p in pairs)
    fn = sum(g and not p for g, p in pairs)
    tn = len(pairs) - tp - fp - fn
    f1_pos = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0
    f1_neg = 2 * tn / (2 * tn + fn + fp) if tn + fn + fp else 0.0
    return {"n": len(pairs), "missing": sum(p is None for p in pred), "accuracy": (tp + tn) / len(pairs),
            "macro_f1": (f1_pos + f1_neg) / 2, "toxic_f1": f1_pos,
            "precision": tp / (tp + fp) if tp + fp else 0.0, "recall": tp / (tp + fn) if tp + fn else 0.0}


def intent(gold, pred):
    """4-way intent (E/I/A/O codes; None = wrong) -> accuracy, macro-F1 over the 4 classes, per-class F1."""
    res = {"n": len(gold), "missing": sum(p is None for p in pred), "accuracy": sum(g == p for g, p in zip(gold, pred)) / len(gold)}
    f1s = {}
    for c in INTENTS:
        tp = sum(g == c and p == c for g, p in zip(gold, pred))
        fp = sum(g != c and p == c for g, p in zip(gold, pred))
        fn = sum(g == c and p != c for g, p in zip(gold, pred))
        f1s[c] = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0
    res["macro_f1"] = sum(f1s.values()) / len(INTENTS)
    res["f1"] = f1s
    return res


def paired_bootstrap(gold, a, b, clusters=None, metric="accuracy", n=1000, seed=0):
    """Difference metric(a) - metric(b) on the same items, with a 95% percentile CI. Resamples clusters (e.g. LoL games)
    when given, else items. a and b are binary predictions (bools or None)."""
    idx = list(range(len(gold)))
    groups = {}
    for i in idx:
        groups.setdefault(clusters[i] if clusters else i, []).append(i)
    keys = list(groups)
    rng = random.Random(seed)

    def m(sample, pred):
        return binary([gold[i] for i in sample], [pred[i] for i in sample])[metric]
    point = m(idx, a) - m(idx, b)
    diffs = []
    for _ in range(n):
        sample = [i for k in (rng.choice(keys) for _ in keys) for i in groups[k]]
        diffs.append(m(sample, a) - m(sample, b))
    diffs.sort()
    return {"metric": metric, "diff": point, "ci95": [diffs[int(0.025 * n)], diffs[int(0.975 * n) - 1]],
            "unit": "cluster" if clusters else "item", "n_units": len(keys), "resamples": n}


def fmt(d, keys=("accuracy", "macro_f1", "toxic_f1")):
    return "  ".join(f"{k} {d[k]:.3f}" for k in keys if k in d)


if __name__ == "__main__":  # self-test
    g = [True, False, True, False]
    assert binary(g, g)["accuracy"] == 1 and binary(g, [not x for x in g])["accuracy"] == 0
    assert binary(g, [None] * 4)["accuracy"] == 0 and binary(g, [None] * 4)["missing"] == 4
    r = binary([True, True, False, False], [True, False, False, False])
    assert abs(r["toxic_f1"] - 2 / 3) < 1e-9 and abs(r["accuracy"] - 0.75) < 1e-9
    assert intent(["E", "O"], ["E", "O"])["accuracy"] == 1
    pb = paired_bootstrap(g * 10, g * 10, [not x for x in g] * 10, clusters=[i // 4 for i in range(40)], n=200)
    assert pb["diff"] == 1 and pb["ci95"] == [1, 1] and pb["unit"] == "cluster"
    print("metrics self-test ok")
