# Llama port: outputs and how to evaluate them

## What each run produces

`kev.train --out runs/<name>` writes one checkpoint directory:

| File | What it is |
| --- | --- |
| `adapter_model.safetensors`, `adapter_config.json` | LoRA adapter (r16, attention + MLP) plus the 4 trained delimiter rows (`--special_embeddings 1`) |
| `head.pt` | Pointer head weights + metadata (`base`, `base_revision`, `special_embeddings`, `weights_dtype`) + `temperature` (added by calibration) |
| tokenizer files | The Llama tokenizer, so loading needs no extra arguments |
| `training_config.json` | Every argument, suite sha256, base revision |
| `training_metrics.json` | Wall time, steps, tokens, step seconds, peak memory, gradient norms per epoch |
| `r*.log` (nohup) | Loss per step |

`kev.benchmark --run <ckpt> --suite <suite> --out <dir>` writes:

| File | What it is |
| --- | --- |
| `rows.json` | One row per question: logits, probabilities, label, source |
| `report.json` | Accuracy, ECE, Brier, NLL, selective coverage / AURC, permutation flip rate, `environment` (kernel set) |

## Runs and their models

| Run | Base | Compare against |
| --- | --- | --- |
| R1 (R3 optional, lr 1e-4) | Llama-3.2-3B | `jaredpalmer/kev-4b@qwen3` |
| R4 | Llama-3.1-8B | `jaredpalmer/kev-8b` (main = Qwen3-8B) |

Pick between R1 and R3 on **decision-v7 development only**.

## Evaluation steps (per model, ports and Qwen baselines alike)

1. **Calibrate on held-out datasets.** transfer-v4 has no calibration rows. Use transfer-r3's calibration partition, minus anything also in transfer-v4 dev:
   ```bash
   R=runs/llama-8b-r4
   uv run python -m kev.benchmark --run $R --suite evals/round3/transfer-r3 --split calibration --out $R/r3-cal
   uv run python -m kev.benchmark --run $R --suite evals/v4/transfer-v4 --out $R/t4-dev
   uv run python scripts/calibrate_checkpoint.py --run $R --rows $R/r3-cal/rows.json --exclude_rows $R/t4-dev/rows.json
   ```
   Do the same for the Qwen baselines: their shipped temperatures were fitted in-distribution.
2. **Score the development partitions** with `KEV_DTYPE=fp32` (the exact path):

   | Suite | Measures |
   | --- | --- |
   | `evals/v7/decision-v7` | In-distribution accuracy |
   | `evals/v4/transfer-v4` | Out-of-domain accuracy and ECE |
   | `evals/hard-v1` | Rules, dates, arithmetic, abstention |
3. **Paired comparison** against the baseline (record-clustered bootstrap):
   ```bash
   uv run python -m kev.compare --candidate runs/llama-8b-r4/t4-dev --reference runs/kev-8b-qwen3/t4-dev --out runs/cmp-8b-t4
   ```
4. **Test partitions last, once** (`--allow-test`), after the run is chosen. Never pick runs on test.

## Reading the numbers

| Metric | Meaning | Pass bar |
| --- | --- | --- |
| Accuracy | Argmax = label | 8B: paired delta's 95% CI lower bound within a few points of Kev-8B or better |
| ECE | Mean gap between confidence and accuracy (lower is better) | No worse than the recalibrated Qwen baseline |
| Brier / NLL | Probability quality (lower is better) | Same direction as ECE |
| AURC, coverage@error | Whether confidence ranks right answers above wrong ones | Informational |
| Permutation flip rate | How often reordering options changes the answer | Close to the baseline |

Reference: Kev-8B (Qwen3) on transfer-v4 dev: accuracy 0.796, raw ECE 0.128, Brier 0.337. Re-score it in our checkout rather than quoting this.

## Sanity checks on the way (Phase 2 gates)

- Packed vs row probabilities agree within 1e-4 (fp32, CPU and CUDA).
- 1B overfit on a tiny set reaches ~100% train accuracy.
- A saved checkpoint loaded by `kev.benchmark` reproduces the probabilities from training time.
- Loss falls steadily in the log; gradient norms in `training_metrics.json` are not mostly clipped.

If any of these fails, stop before a paid run: the numbers after it are not trustworthy.
