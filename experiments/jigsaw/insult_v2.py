"""Item 3, Jigsaw insult question: copy a Kev data dir with only the `insult` wording changed.

Labels, records, splits and the other 6 questions stay byte-for-byte the same.
Usage: python3 insult_v2.py <data dir> <out dir>      (train / calibration / development.jsonl)
"""
import json
import os
import sys

OLD = {"instructions": "Does the REPLY contain an insult, or inflammatory or negative language toward a person or group?",
       "criteria": ["Not present", "Borderline or mild", "Clearly present"]}
NEW = {"instructions": "Does the REPLY insult a person or group, including the person it replies to: name-calling, "
                       "mocking or demeaning them? Strong criticism of what someone did or said is not an insult unless "
                       "it attacks the person.",
       "criteria": ["Not an insult", "Some readers would call it an insult", "Most readers would call it an insult"]}


def main(src, out):
    os.makedirs(out, exist_ok=True)
    for name in ("train", "calibration", "development"):
        n = 0
        with open(os.path.join(src, f"{name}.jsonl"), encoding="utf-8") as f, \
                open(os.path.join(out, f"{name}.jsonl"), "w", encoding="utf-8") as g:
            for line in f:
                r = json.loads(line)
                q = r["questions"]["insult"]
                assert {k: q[k] for k in OLD} == OLD, q
                q.update(NEW)
                g.write(json.dumps(r, ensure_ascii=False) + "\n")
                n += 1
        print(f"{name}: {n} records")


if __name__ == "__main__":
    main(*sys.argv[1:3])
