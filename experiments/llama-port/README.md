# Kev on Llama: the port and its fine-tunes

Kev ([jaredpalmer/kev](https://github.com/jaredpalmer/kev)) ships on Qwen3 bases. The port moves it to Llama
(Llama-3.2-3B and Llama-3.1-8B) with one commit to Kev, then trains Kev's own recipe (decision-v7, LoRA r16) on each
base and compares the result with the released Qwen3 Kev of similar size. Llama-Kev-8B-r4 is the base of the Jigsaw
Llama fine-tune in [experiments/jigsaw](../jigsaw/README.md#2b-llama-kev-8b-r4-train--conda-in-one-script).

Imported from the sources in `sources.json`. Paths below are relative to this directory.

| What | Where |
| --- | --- |
| The port: one commit, `kev/model.py`, `kev/train.py`, `tests/test_model.py` (+52/−8) | `kev-llama-port.patch`; as a branch: [CS230-lol/kev@llama-port](https://github.com/CS230-lol/kev/tree/llama-port) `15ba532` (a fork of [wowctchen/kev@llama-port](https://github.com/wowctchen/kev/tree/llama-port)), on top of upstream `051142b`. The tree at that commit, without its eval corpora and run outputs, is in [third_party/kev](../../third_party/kev). |
| Plan, how the outputs were made, results write-up | `docs/kev-porting.md`, `docs/outputs-and-evaluation.md`, `docs/results.md` (from [CS230-lol/kev-porting](https://github.com/CS230-lol/kev-porting) `8e8b606`) |
| Training config, step log, metrics, dev reports per model | `runs/{llama-3b-r1,llama-3b-r3,llama-8b-r4}/` |
| Same reports for the Qwen3 baselines, after temperature fitting | `baselines/{kev-4b-qwen3,kev-8b-qwen3}/`, `baselines/revisions.json` |
| Paired port − baseline comparisons | `compare/<pair>/<suite>.json` |
| Phase 2 gates (smoke runs, 1B overfit check, 50-step probes) | `phase2/` |
| The scripts and logs of the original run (EC2, 2026-12-01) | `logs/` (`chain.sh` trains, `eval.sh` evaluates) |
| Re-runnable versions of those scripts | `scripts/` (see [Reproduce](#reproduce)) |
| Adapters and heads (private) | [CS230-lol/Llama-Kev-3B-r1](https://huggingface.co/CS230-lol/Llama-Kev-3B-r1), [CS230-lol/Llama-Kev-3B-r3](https://huggingface.co/CS230-lol/Llama-Kev-3B-r3), [CS230-lol/Llama-Kev-8B-r4](https://huggingface.co/CS230-lol/Llama-Kev-8B-r4) |
| Everything above plus per-question rows (private) | [datasets/CS230-lol/llama-kev-port-evals](https://huggingface.co/datasets/CS230-lol/llama-kev-port-evals) |

Left out here: weights (`*.safetensors`, `head.pt`), tokenizer vocabularies (`tokenizer.json` and the like; the small `tokenizer_config.json` files are kept), and per-question `rows.json` /
`predictions.jsonl`. They are in the Hugging Face repos above, at the revisions in `sources.json`.

## What the port changes

Kev marks the state, questions, options and the decision point with delimiter tokens that only Qwen's tokenizer has.
The commit picks the delimiter set from the tokenizer: Qwen's unchanged; for Llama 3, `<|begin_of_text|>` as `<state>`
(token 0, where BOS goes) and `<|reserved_special_token_11|>` to `_14|>` for the rest. Those reserved rows are about
zero in the base embeddings, so the model seeds each from a different word (" question", " option", " end",
" answer"), and `--special_embeddings 1` trains them with the LoRA. `kev.train` also length-filters a frozen suite on
the fly when the suite does not pin the base's tokenizer. The tests cover the Llama delimiters. The plan and checks:
`docs/kev-porting.md`.

## Results (dev partitions)

Temperature fitted per model on transfer-r3 calibration, then accuracy / ECE on each suite (`clean` in each
`*/report.json`):

| Suite (n questions) | Llama-3B (r1) | Kev-4B (Qwen3) | Llama-8B (r4) | Kev-8B (Qwen3) |
| --- | --- | --- | --- | --- |
| decision-v7 dev, in distribution (1,264) | 0.834 / 0.052 | 0.854 / 0.031 | 0.853 / 0.059 | **0.863 / 0.022** |
| transfer-v4 dev, out of domain (656) | 0.627 / 0.056 | 0.790 / **0.032** | 0.713 / 0.045 | **0.796** / 0.048 |
| hard-v1 dev, skills (1,083) | 0.333 / 0.167 | 0.483 / **0.056** | 0.416 / 0.138 | **0.519** / 0.060 |

Bold is the best of the four. The port trains end to end, but each Llama model is behind the Qwen3 Kev of similar
size. Paired over tasks (macro, `compare/*.json` `paired.acc`), the 8B is 2.5 points behind on decision-v7 and about
9 points behind on transfer-v4 and hard-v1 (in the table above, micro: 1.0, 8.2 and 10.3). Every paired interval, for
both sizes, excludes zero in Qwen's favour (`docs/results.md` has the bootstrap table). R3 (3B, lr 1e-4) was scored on decision-v7 dev only (0.827), so the 3B
row uses R1.

`docs/results.md` gives the hard-v1 dev size as 1,183. The reports have n = 1,083 for all four models; the table above
uses the reports. The doc is kept as imported.

## Reproduce

One L40S (46 GB), CUDA, [uv](https://docs.astral.sh/uv/), and a Hugging Face token whose account has accepted the
Meta Llama licence for `meta-llama/Llama-3.2-1B`, `Llama-3.2-3B` and `Llama-3.1-8B` (gated). Put it in `HF_TOKEN` or
`$KEV_ROOT/.env`. `KEV_ROOT` defaults to `~/kev-llama`.

```bash
bash scripts/setup_kev.sh   # clone CS230-lol/kev at 15ba532 (or KEV_FROM_PATCH=1: upstream 051142b + the patch), uv sync
bash scripts/train.sh       # Phase 2 gates, then R1, R3, R4, each read on decision-v7 dev; ~4 h; see $KEV_ROOT/logs/status.txt
bash scripts/eval.sh        # temperature fitting, three dev suites, paired compares; ~45 min; $KEV_ROOT/logs/eval-status.txt
```

`train.sh` and `eval.sh` are `logs/chain.sh` and `logs/eval.sh` with the paths made portable; `eval.sh` drops the
upload to Hugging Face. To evaluate without training, download the published adapters into `$KEV_ROOT/runs/` first
(the command is in the header of `scripts/eval.sh`).

## Licence

Kev's code is Apache-2.0. The adapters are derived from Llama 3.1 / 3.2, so the Llama Community Licence applies to any
release of them (it requires "Built with Llama" attribution). The Hugging Face repos are private.
