# Llama port: results (dev partitions)

2026-12-01 · branch `llama-port` (wowctchen/kev) · one g6e.2xlarge (L40S 46 GB), us-east-2

## Verdict

The port works mechanically, but the Llama models are clearly weaker than the Qwen3 Kev models of similar size.
The 8B is within 2.5 points in distribution. It is 8–10 points behind on the out-of-domain suites, and the bootstrap intervals exclude zero on every suite.

| Success criterion | Result |
| --- | --- |
| Trains end to end on the published recipe, no Qwen-only paths | **Pass**: R1, R3 and R4 completed; 0 records rejected or truncated |
| Packed vs per-row scores agree (bf16 tolerance) | **Pass**: within 1e-4 in fp32 on CPU and CUDA (Llama-3.2-1B) |
| 8B within a few points of Kev-8B on held-out suites | **Fail**: −2.5 pts in distribution, −9.0 / −9.4 pts out of domain |
| ECE no worse than the Qwen baseline after temperature fitting | **Mixed**: better on transfer-v4 (0.045 vs 0.048), worse on decision-v7 (0.059 vs 0.022) and hard-v1 (0.138 vs 0.060) |

## Training

| Run | Base | Recipe | Wall time | Peak GPU memory | decision-v7 dev acc |
| --- | --- | --- | --- | --- | --- |
| R1 | Llama-3.2-3B | lr 5e-5, batch 4 × accum 2 | 0.92 h | 17.5 GB | **0.834** |
| R3 | Llama-3.2-3B | lr 1e-4 | 0.92 h | 17.5 GB | 0.827 |
| R4 | Llama-3.1-8B | lr 5e-5, batch 2 × accum 4, fp32 weights (exact Qwen3-8B recipe) | 1.67 h | 33.9 GB | **0.853** |

- All runs: 2 epochs over decision-v7 train (12,576 records, 30,428 with augmentation), LoRA r16, `--special_embeddings 1`, bf16 autocast.
- R1 was picked over R3 on dev accuracy (+0.7 pts, not significance-tested). R3 was not evaluated further.
- Training loss fell steadily: 2.1 → ~0.35.
- Nearly every step hit gradient clipping (norm > 1.0). The repo's own Qwen runs do the same (e.g. `r25-27b-*`: 100% of steps), so this is not specific to Llama.

## Evaluation

Steps, run by `logs/eval.sh`:

1. Each model got one temperature, fitted on transfer-r3 calibration with transfer-v4 dev rows excluded. The Qwen baselines were refitted the same way.
2. Each model then read three dev suites at that temperature, in fp32.
3. Baselines:
   - 3B port vs `jaredpalmer/kev-4b@qwen3`
   - 8B port vs `jaredpalmer/kev-8b` (Qwen3-8B)

Calibrated temperatures: Llama-3B 2.30, Llama-8B 2.70, Kev-4B 2.05, Kev-8B 2.24.
The baselines shipped with T = 1.0.

### Raw scores (micro, all clean questions)

| Suite (n questions) | Llama-3B | Kev-4B (Qwen3) | Llama-8B | Kev-8B (Qwen3) |
| --- | --- | --- | --- | --- |
| decision-v7 dev, in distribution (1,264): acc / ECE | 0.834 / 0.052 | 0.854 / 0.031 | 0.853 / 0.059 | **0.863 / 0.022** |
| transfer-v4 dev, out of domain (656): acc / ECE | 0.627 / 0.056 | 0.790 / 0.032 | 0.713 / 0.045 | **0.796** / 0.048 |
| hard-v1 dev, skills (1,183): acc / ECE | 0.333 / 0.167 | 0.483 / 0.056 | 0.416 / 0.138 | **0.519 / 0.060** |

### Paired differences, port − baseline (macro over tasks, record-clustered bootstrap, 95% CI)

| Suite | 3B acc Δ | 3B NLL Δ | 8B acc Δ | 8B NLL Δ |
| --- | --- | --- | --- | --- |
| decision-v7 | −6.8 [−12.2, −2.1] | +0.15 [+0.09, +0.20] | **−2.5 [−5.3, −0.1]** | +0.09 [+0.06, +0.12] |
| transfer-v4 | −19.5 [−25.4, −14.6] | +0.21 [+0.14, +0.27] | −9.0 [−12.9, −5.2] | +0.09 [+0.04, +0.13] |
| hard-v1 | −12.9 [−16.4, −9.7] | +0.22 [+0.17, +0.26] | −9.4 [−12.7, −6.1] | +0.24 [+0.19, +0.28] |

Accuracy deltas are in points. Every interval excludes 0, in Qwen's favour.

### Where the gap is (8B, largest accuracy deficits by task)

- **transfer-v4**:
  - held-out rule compositions: `or_not` −31, `and_or` −16 pts;
  - MMLU −19 pts;
  - QNLI −10 pts.
- **hard-v1**:
  - long policy documents −24 pts;
  - probability −12 pts;
  - multi-hop −11 pts;
  - temporal/numeric −9 pts.
- **decision-v7**: the compositional rule tasks (`nested_or` −25 pts). Each has only 16 questions, so these numbers are noisy.

The ports keep up on classification and paraphrase (PAWS +3, SciQ, Yelp). They lose on rule logic, multi-step reasoning and knowledge.
This fits a base-model gap: Qwen3 is a 2025 base trained with heavy reasoning data, while Llama 3.1/3.2 are 2024 bases. Kev's head and LoRA do not close that gap.

## Caveats

- **Training data differs for Kev-8B.** It trained on decision-v6, which is v7 plus ARC, OpenBookQA and CommonsenseQA. That likely explains part of its MMLU lead.
- Kev-4B trained on decision-v4, the same sources as v7.
- **The 3B comparison is uneven.** Llama-3.2-3B has 3.2B parameters against Qwen3-4B's 4.0B.
- **One seed per run.** The R1-vs-R3 difference is within noise.
- **Dev partitions only.** No test partition was read; they stay locked for a final confirmation.
- **ECE has no confidence intervals here.** Only acc, NLL and Brier are paired-bootstrapped.

## Artifacts

All Hub repos below are private.

| What | Where |
| --- | --- |
| Checkpoints, logs, reports (instance) | `cs230:~/kev/runs/{llama-3b-r1,llama-3b-r3,llama-8b-r4,kev-4b-qwen3,kev-8b-qwen3,compare}`, `~/kev/logs/` |
| Calibrated checkpoints | `CS230-lol/Llama-Kev-3B-r1`, `CS230-lol/Llama-Kev-8B-r4`; uncalibrated `CS230-lol/Llama-Kev-3B-r3` |
| Baseline reads (+ `baselines/revisions.json`), comparisons, logs, Phase 2 outputs (`phase2/`), these docs (`docs/`) | dataset `CS230-lol/llama-kev-port-evals` |
| Code | `llama-port` @ `15ba532`, github.com/wowctchen/kev |

## Options

1. **Stop here.** Record the result: the port works and gets 85% in distribution, but Llama 3.x does not match Qwen3 out of domain.
2. **Close the data confound first:** retrain R4 on decision-v6. That costs about 2 h, or ~$5.
3. **Try a stronger Llama-licence base.** This is outside the plan's scope.

Further learning-rate tuning is unlikely to help: going from 5e-5 to 1e-4 on the 3B did not improve it.
