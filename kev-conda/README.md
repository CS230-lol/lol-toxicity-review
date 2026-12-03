# Kev on CONDA, then transfer to Jigsaw, GameTox and LoL

The milestone's remaining work items 1 and 2: fine-tune Kev on CONDA, then test it and the CONDA-trained baselines
(RNN-NLU, Joint BERT) on the other datasets through the question all four share, `toxic`.

**Status (2026-12-02, 18:45 PST):** both fine-tunes and all 28 Kev evals are done, and the scores were checked
independently (see [Results](#results)). The RNN-NLU and Joint BERT retrains haven't been run. Before launch, the data
was built and checked, a pre-launch review (recipe, data, team plans, launcher, run time, evals) found no blockers, and
the launcher was patched as it recommended (see [Launcher changes](#launcher-changes-2026-12-01-and-12-02)). `validate` passed for
both sizes: 0 records over the limit, and the longest packed record is 1,760 of 2,048 tokens.

- `kev4b-conda-v1` (2026-12-01, Modal app `ap-PrdgIYweQycrogNy7iDZ4Q`, 08:14 to 11:58 PST) trained at 2.57 s per optimizer step. The
  checkpoint was saved at 11:38, then calibration (T = 1.366) and development were scored: accuracy 0.964 over 7,108
  development questions (intent 0.926, toxic 0.947). At 11:57 the local client died on a DNS error and Modal cancelled
  the job (see the `--spawn` change), before the baseline comparison on development and the forgetting check.
  A separate analysis scored rows.json the way `score_kev.py --conda` maps answers, using conda_eval.py (its script
  isn't in this folder yet). On development (1,346 utterances) that gives UCA 0.926, T-F1 0.970, JSA 0.869 and toxic F1 0.864.
  Released Kev-4B's calibration scores did finish (`baseline/calibration/`), so calibration stands in for the missing
  comparison. Released Kev-4B scores UCA 0.813, T-F1 0.602 and JSA 0.348 there, and the fine-tune adds +0.111, +0.369
  and +0.526, plus +0.069 toxic accuracy (paired bootstrap over utterances; every 95% CI is above 0). The forgetting
  check was run on its own at 18:32 that day with `./launch.sh regression kev4b-conda-v1` and shows no drop. On the 417
  decision-v7 records (443 clean questions), the fine-tune and released Kev-4B both score 0.862: they answer 18
  questions differently, and the fine-tune fixed 8 and broke 8. NLL is 0.621 against 0.561, and Brier 0.235 against 0.225.
  Reports: [`results/kev4b-conda-v1/`](results/kev4b-conda-v1/) (`result.json`, `config.json`).
- `kev08b-conda-v1` (2026-12-01, app `ap-aYyZoMiAatzCIYki5ycGeL`, 12:08 to 13:16 PST, started with `--spawn`) finished in full in
  66 min on the H100 (about 0.67 s per step). Development accuracy is 0.952 over 7,108 questions (intent 0.918, toxic
  0.941), against 0.704 for released Kev-0.8B on the same records (paired bootstrap +0.248, 95% CI 0.235 to 0.263;
  T = 1.32). Forgetting check on 417 decision-v7 records: 0.808 against the baseline's 0.813, a 0.45-point drop and well
  inside Kev's 2-point rule, though calibration there got worse (ECE 0.140 vs 0.118). Reports: [`results/kev08b-conda-v1/`](results/kev08b-conda-v1/).
- Evals (2026-12-02, 12:58 to 14:51 PST): 28 spawned evals, 0 failed. They are the full CONDA test (eval-conda) for
  both fine-tunes, conda-conda-q for both released models, and Jigsaw, GameTox and LoL in both versions (conda-q and native-q) for all four
  models. The 4B ran on L40S, the 0.8B on L4. About $10 in all, estimated from app lifetimes. Scores:
  [`results/evals/`](results/evals/): one `<model>__<set>.json` of `score_kev.py` metrics per eval, and `summary.md`,
  the full output of `summarize_scores.py` with the paired bootstraps. The per-item `.preds.jsonl` files those
  bootstraps need stay outside git, in `~/code/cs230/data/kev-conda/scores`. Manifest:
  `~/code/cs230/transfer/logs/evals.tsv`. Reports: `~/code/cs230/transfer/runs/eval-*`.

## What's here

| File | Does |
|---|---|
| `make_conda_kev.py` | CONDA as Kev records: training partitions, and the CONDA_valid test with the CONDA-worded `toxic` question |
| `make_transfer_sets.py` | Test and calibration sets for CONDA, Jigsaw, GameTox and LoL that ask the same questions; `gold.jsonl`; majority baselines |
| `make_baseline_data.py` | RNN-NLU and Joint BERT data whose test file is CONDA_valid followed by the three target test sets |
| `score_kev.py` | Scores a Kev run's `rows.json` against our gold, not Kev's own report. `--conda` gives the Table 2 metrics |
| `score_baselines.py` | Splits a retrained baseline's predictions back into datasets and scores each one |
| `compare.py` | Paired bootstrap between any two models on one dataset (LoL resamples whole games) |
| `metrics.py` | Shared metrics |
| `check_prep.py` | Offline checks of everything above; rerun after regenerating anything |
| `summarize_scores.py` | The four models' Kev scores (released and CONDA-tuned, 4B and 0.8B) as Markdown tables, and each fine-tune against released Kev of its size (paired bootstraps) |
| `launch.sh` | The Modal steps. Each one runs only when you name it |
| `kev_modal.patch` | What was changed in `~/code/cs230/transfer/kev_modal.py` on 2026-12-01 and 2026-12-02 (the original is `kev_modal.py.orig` there). To update a launcher that has an older version of the patch, start again from the original, which drops any other edits: `cp kev_modal.py.orig kev_modal.py && patch kev_modal.py < <this folder>/kev_modal.patch`. eval-conda and eval-transfer need its `evaluate --spawn`, and collect needs its `download_run`, which writes result.json last |
| `results/` | Each training run's `result.json` and `config.json`, copied from the Modal volume `kev-finetune-runs` (rows.json, logs and weights stay there). `evals/` holds `score_kev.py`'s metrics for each of the 28 evals and `summarize_scores.py`'s full output (`summary.md`) |

Generated data lives outside git, in `~/code/cs230/data/kev-conda/`:

```
conda/        train, calibration, development (byte-identical to the Nov 10 data) + test/ (CONDA_valid) + criteria.json
conda-notok/  the same without the per-token questions
transfer/     <target>-conda-q/ and <target>-native-q/: development.jsonl (= the TEST set), calibration.jsonl, gold.jsonl
              summary.json: sizes, toxic shares, majority-class baselines
baselines/    rnn-nlu/, jointbert/ (train and dev unchanged, test combined), manifest.json, gold/
scores/       <model>__<set>.json (metrics) and .preds.jsonl (per-item answers), from score_kev.py
```

Regenerate, then check:

```bash
cd ~/code/lol-toxicity-review/.claude/worktrees/cs230-milestone-review-da9f74/kev-conda && D=~/code/cs230/data/kev-conda && python3 -I make_conda_kev.py ~/code/cs230/conda-repro/repo/CONDA/data $D/conda && python3 -I make_conda_kev.py ~/code/cs230/conda-repro/repo/CONDA/data $D/conda-notok --no-tokens && python3 -I make_transfer_sets.py $D $D/transfer && python3 -I make_baseline_data.py ~/code/cs230/conda-repro $D/transfer $D/baselines && python3 -I check_prep.py
```

## Decisions built in

- **Same split as the baselines.** Train is 90% of CONDA_train (seed 42); the baselines' 10% dev is halved into
  calibration and development; CONDA_valid is the test set. No baseline dev row is in Kev's training data. But CONDA
  repeats many messages: about a third of dev and test utterances match a train message once case and spacing are
  ignored (calibration 33%, development 36%, CONDA_valid 36%; 34% of CONDA_valid matches exactly), and the baselines
  share that. Messages that match this way are merged in training only
  (24,229 utterances become 16,607 records, with 129 soft labels), so Kev sees "gg" once where the baselines see 1,240 rows.
- **Same recipe as the Jigsaw, LoL and GameTox fine-tunes.** One epoch, lr 2e-5, effective batch 8 (2 × 4 for 4B), 2,000
  decision-v7 replay records (the same seed-0 records every run used), T fitted on calibration, 300-group forgetting check
  (the same 417 records as Jigsaw and LoL). Kev code `fc4a17e`. Released checkpoints `kev-4b@6cfce5c` and
  `kev-0.8b@bf75a6a`; `train` refuses to start if the Hub has moved. Same settings, not the same amount of training: one
  CONDA epoch is 4,629 optimizer steps (Jigsaw-4B 569, LoL 794–2,042, GameTox 3,763), replay is 5.4% of records (Jigsaw
  44%, LoL 25–32%, GameTox 7%), and about half the gradient goes to token questions. Judge forgetting by Kev's rule of
  thumb: a drop of more than about 2 points on that check is too much.
- **Questions:** `intent` (CONDA's 4-way) and `toxic` (yes = intent E or I, CONDA wording) on every utterance, plus one
  question per token (68% of the training questions). The tokens are needed for a Table 2 row with T-F1 and JSA. The
  `notok` variant drops them, cutting training to roughly a third.
- **Transfer inputs are the message only,** written `REPLY:\n<message>` with CONDA's wording (`conda-q`). In conda-q, nothing
  trained on CONDA (the baselines included) sees context, so Jigsaw threads are dropped. LoL's `[SEPA]` markers become ` / `,
  as in CONDA training. `native-q` keeps each dataset's own records and wording, as a second number.
- **Gold.** Each target's own `toxic` label. LoL is also scored against toxic = conda_class E or I (127 of 2,729 test
  utterances differ) and on 4-way intent against conda_class. Jigsaw and GameTox have no intent gold: Kev's intent answer
  there is only used to derive toxic = E or I, the same mapping the baselines use. Calibration files never carry
  placeholder labels.
- **Temperature** is refit on each target's calibration split. Arg-max accuracy and F1 don't depend on it.
- **Baselines** have no saved checkpoints, and RNN-NLU only predicts while training. So each is retrained once, unchanged,
  with the combined test file: CONDA_valid plus 1,000 Jigsaw, 5,375 GameTox and 2,729 LoL lines with dummy labels. The
  CONDA lines re-check the reproduction (RNN-NLU UCA 0.902, Joint BERT 0.924). Target text is tokenized like CONDA's
  tokens and cut to 79 tokens (196 Jigsaw replies), because RNN-NLU silently drops lines of 80 or more tokens.

## Launcher changes (2026-12-01 and 12-02)

The pre-launch review and the runs led to these changes in `~/code/cs230/transfer/kev_modal.py`. The diff is `kev_modal.patch` here,
and the original is `kev_modal.py.orig` next to the launcher. KEV_REF is unchanged (`fc4a17e`).

- **Image pinned to Kev's own H100 setup**, which its recorded runs and the GameTox fine-tune used: torch 2.8.0,
  transformers 5.17.0, peft 0.21.0, flash-linear-attention 0.5.2, triton 3.8.0 and causal-conv1d 1.7.0's CUDA kernel.
  Before, triton was `>=3.7.1`. triton 3.9 breaks fla 0.5.2, and transformers then quietly falls back to its slow
  PyTorch DeltaNet; both Jigsaw runs trained that way. At this run's size, that could have blown the time cap.
- **`evaluate` takes `--timeout`.** launch.sh passes `EVAL_TIMEOUT`, 3 h by default. The CONDA test can take longer
  than the old fixed 1 h.
- **`validate` also reports packed token lengths** (`packed_tokens`, including `near_limit` = within 128 tokens of
  2,048). Training adds up to one option per choice question after Kev's length check, and an augmented record over
  2,048 tokens would abort the epoch.

- **`train` takes `--spawn`** (added at 12:05, after the 4B run). The client uploads the data, spawns `run_train` and
  exits, and the detached app keeps the run alive. Without it the client waits on `.remote()` for hours. If it dies with
  an error while waiting (here a DNS failure on this machine at 11:57), it tells Modal the entrypoint failed, and Modal
  cancels the run, `--detach` or not. That cost `kev4b-conda-v1` its baseline comparison and forgetting check.
  `--detach` alone only covers a client that is killed or loses its connection cleanly (modal 1.6.3, `runner.py`).
- **New `regression` step** (`run_regression` and a `regression` entrypoint; `./launch.sh regression NAME`), added to
  finish `kev4b-conda-v1`. It runs run_train's forgetting check on its own, for a run whose job stopped before reaching
  it. It uses the same seed-0 sample of 300 groups (417 records), scores raw logits and counts the clean rows. It adds
  only `result["regression"]` (with a `run_separately` note) and `regression/`, and it refuses to run if either already
  exists. After a failed attempt, remove `regression/` from the volume before relaunching.

- **`evaluate` takes `--spawn`** (2026-12-02), for the same reason as `train`: the client uploads the set, spawns
  `run_evaluate` and exits, so a client error can't cancel an eval. `--remote` now honours `--timeout` too.
- **`download_run` (used by `pull`) writes each file under a `.part` name and renames it when complete, and downloads
  `result.json` files last.** The volume lists newest first, so the old order wrote `result.json` before `rows.json`, and
  a pull cut off midway looked finished.

In launch.sh: `TRAIN_TIMEOUT` is 6 h (was 5 h), and `train` passes `--spawn`. Evals are spawned too (2026-12-02):
`eval-conda` and `eval-transfer` only launch, appending each eval to `$KM_DIR/logs/evals.tsv` (one manifest for every
TAG), and `./launch.sh collect` pulls and scores the evals that have finished and lists the rest. `EVAL_TIMEOUT` (3 h)
caps `eval-conda`; `TRANSFER_TIMEOUT` (1 h) caps each transfer set. A launch refuses a name already in the manifest, and
refuses released Kev if its Hub revision has moved off the one the fine-tunes started from. If a launch was killed
after spawning but before recording the eval, rerunning the same command records it instead of launching it again.
These changes came out of two rounds of review.

## Run it, in order

Run from `kev-conda/`. Each step prints where its outputs go.

1. **Preflight** (free, already passed on 2026-11-30):
   ```bash
   ./launch.sh preflight
   ```
2. **Validate:** Kev's tokenizer check of the CONDA partitions, on Modal CPU, costs cents:
   ```bash
   ./launch.sh validate 4b
   ```
3. **Train:** the 4B took 3.6 h on an H100 (3.3 h of it training), about $16–17, with a 6 h cap. The run is spawned and
   detached, so the local log ends once it starts and holds only the app id. Follow the run with
   `uvx --from modal==1.6.3 modal volume get kev-finetune-runs <name>/train.log - | grep 'ep0 step' | tail -1`.
   When `uvx --from modal==1.6.3 modal app list` shows the app stopped, pull the reports with `./launch.sh pull <name>`.
   ```bash
   ./launch.sh train 4b
   ```
   Read the `ep0 step N/4629 ... s/rec` lines at step 500 or later (about 30 minutes in). The figure is a running average
   that includes about 3 minutes of start-up and kernel compilation, so it starts high and falls: on `kev4b-conda-v1` it
   read 0.30 at step 200, 0.25 at step 500 and settled near 0.22 (2.57 s per optimizer step). At 0.35 or more by step 500
   the epoch may not finish inside the cap, and a LoRA run saves nothing until the end. In that case stop it with
   `uvx --from modal==1.6.3 modal app stop <ap-id>` (the id is in the log) and relaunch with `TAG=v2`. A failed or
   stopped run also uses up its name, so any relaunch needs a new TAG.
   Optional: `./launch.sh train 08b` (about 1.1 h end to end, about $5; `kev08b-conda-v1` ran at about 0.67 s per step,
   and its s/rec read 0.090 at step 440 and settled near 0.06, so 0.2 or more by step 500 means the slow kernels), or `./launch.sh train 4b notok` (about 1.5 h, about $6,
   transfer only).
   Decide any rerun (lr 1e-5 if forgetting is over about 2 points, a second epoch, notok, 0.8B) from `result.json`'s
   development block and regression check only, before step 4 opens the test set. Then run steps 4 and 5 once per final
   model, and report every test evaluation you ran.
4. **CONDA test:** Table 2 metrics plus toxic, for the new run:
   ```bash
   ./launch.sh eval-conda kev4b-conda-v1
   ```
   Optional: `./launch.sh eval-conda jaredpalmer/kev-4b` re-checks the milestone's no-context 4B row (UCA 0.811, T-F1
   0.614, JSA 0.353), because its intent and token records are identical. It costs as much as the fine-tune's
   eval-conda. The cheaper check is released Kev's intent accuracy on `conda-conda-q` (step 5), which should reproduce
   UCA 0.811.
5. **Transfer:** the jigsaw, gametox and lol conda-q sets (the default), for the new run and released Kev. Released Kev
   also gets `conda-conda-q`, for the CONDA column. `conda-conda-q` repeats eval-conda's toxic and intent questions, so
   for a model with an eval-conda, use its `conda-full` scores instead: their preds ids match `conda-conda-q/gold.jsonl`.
   Add `jigsaw-native-q gametox-native-q lol-native-q` for the second number.
   ```bash
   ./launch.sh eval-transfer kev4b-conda-v1
   ```
   ```bash
   ./launch.sh eval-transfer jaredpalmer/kev-4b conda-conda-q jigsaw-conda-q gametox-conda-q lol-conda-q
   ```
   Every eval is spawned and keeps running on Modal after the command returns. Rerun `./launch.sh collect` (free) until it
   reports 0 pending: it pulls each finished eval into `$KM_DIR/runs/<eval>/`, writes the scores to
   `~/code/cs230/data/kev-conda/scores/`, and names any eval that failed. A failed eval's name is used up, so relaunch it
   under a new TAG (`TAG=v2 ./launch.sh eval-transfer RUN SET`); collect reads every TAG and keeps the latest per model
   and set.
   Optional, for the rest of Table 1's empty cells: the in-domain models on the other datasets. The Jigsaw models are
   public. GameTox and LoL are private, so first create a Modal secret holding your HF token and
   `export KEV_HF_SECRET=huggingface-secret`:
   ```bash
   ./launch.sh eval-transfer CS230-lol/kev-4b-jigsaw-toxicity
   ```
6. **Baselines:** retrain once each with the combined test file, then score.
   - **RNN-NLU** runs on CPU, in the same TF 1.15 image REPRO.md uses:
     ```bash
     docker run --rm -v ~/code/cs230/conda-repro:/w -v ~/code/cs230/data/kev-conda/baselines:/d -w /w/repo/rnn-nlu python:3.7-slim-bookworm sh -c 'pip install -q tensorflow==1.15.5 protobuf==3.20.3 && python run_multi-task_rnn.py --data_dir /d/rnn-nlu --train_dir /d/rnn-nlu-model --task joint --max_sequence_length 80 --max_training_steps 1200 --steps_per_checkpoint 1200'
     ```
     ```bash
     python3 -I score_baselines.py ~/code/cs230/data/kev-conda/baselines ~/code/cs230/data/kev-conda/baselines/rnn-nlu-model/test_results/Test.pred.label --pred-seq ~/code/cs230/data/kev-conda/baselines/rnn-nlu-model/test_results/Test.pred.seq.out --model rnn-nlu --out ~/code/cs230/data/kev-conda/scores
     ```
   - **Joint BERT** needs a GPU; on this Mac it falls back to CPU, which is slow. Chao-Ting's devcontainer is the easy
     route. Settings are unchanged from REPRO.md, only `--data_dir` and `--model_dir` differ:
     ```bash
     cd ~/code/cs230/conda-repro/repo/JointBERT && .venv/bin/python main.py --task conda --data_dir ~/code/cs230/data/kev-conda/baselines/jointbert --model_type bert --model_dir ~/code/cs230/data/kev-conda/baselines/jointbert-model --do_train --do_eval --num_train_epochs 2 --max_seq_len 128 --logging_steps 758 --save_steps 758
     ```
     ```bash
     python3 -I score_baselines.py ~/code/cs230/data/kev-conda/baselines ~/code/cs230/data/kev-conda/baselines/jointbert-model/test.pred.label --pred-seq ~/code/cs230/data/kev-conda/baselines/jointbert-model/test.pred.seq.out --model jointbert --out ~/code/cs230/data/kev-conda/scores
     ```
7. **Compare** any two models on one dataset with a paired bootstrap. For example, CONDA-tuned Kev asked `toxic` directly
   vs Joint BERT's E/I mapping on LoL:
   ```bash
   S=~/code/cs230/data/kev-conda/scores && python3 -I compare.py $S/kev4b-conda-v1__lol-conda-q.preds.jsonl $S/jointbert__lol.preds.jsonl ~/code/cs230/data/kev-conda/transfer/lol-conda-q/gold.jsonl --field-a toxic --field-b toxic_from_intent
   ```

## Results

Evals of 2026-12-02, scored by `score_kev.py` from each eval's rows.json with the most probable answer, against each
target's own toxic gold. Cells are toxic accuracy / toxic F1:
- **conda-q** asks the CONDA-worded toxic and intent questions;
- **via E/I** is toxic read off the intent answer (E or I), which is how the baselines get toxic;
- **native-q** uses each dataset's own records: its own toxic question, no intent question, and its own input format.
  Jigsaw keeps the thread context for 500 of its 1,000 test items (the other 500 match conda-q). GameTox and LoL get
  the bare message without CONDA's `REPLY:` framing, and 665 of LoL's 2,729 messages keep their `[SEPA]` markers.

The CONDA column is the full CONDA test, 8,974 utterances. The fine-tunes take it from eval-conda and released Kev from
conda-conda-q. Both ask the same two questions of the same messages; only the order differs, and that doesn't change
the answers.

| Model (trained on), question | CONDA | Jigsaw | GameTox | LoL |
|---|---|---|---|---|
| Always the majority answer (accuracy) | 0.803 | 0.500 | 0.809 | 0.665 |
| RNN-NLU (CONDA), via E/I | | | | |
| Joint BERT (CONDA), via E/I | | | | |
| Kev-4B released, conda-q | 0.879 / 0.692 | 0.725 / 0.751 | 0.876 / 0.639 | 0.752 / 0.504 |
| Kev-4B released, via E/I | 0.880 / 0.700 | 0.712 / 0.728 | 0.869 / 0.639 | 0.764 / 0.538 |
| Kev-4B (CONDA), conda-q | 0.947 / 0.855 | 0.738 / 0.664 | 0.892 / 0.639 | 0.717 / 0.315 |
| Kev-4B (CONDA), via E/I | 0.947 / 0.855 | 0.743 / 0.680 | 0.893 / 0.644 | 0.718 / 0.315 |
| Kev-4B released, native-q | | 0.740 / 0.730 | 0.859 / 0.660 | 0.728 / 0.434 |
| Kev-4B (CONDA), native-q | | 0.766 / 0.725 | 0.898 / 0.689 | 0.709 / 0.286 |
| Kev-0.8B released, conda-q | 0.859 / 0.480 | 0.579 / 0.313 | 0.860 / 0.447 | 0.684 / 0.148 |
| Kev-0.8B released, via E/I | 0.882 / 0.641 | 0.609 / 0.401 | 0.859 / 0.481 | 0.697 / 0.280 |
| Kev-0.8B (CONDA), conda-q | 0.940 / 0.835 | 0.739 / 0.683 | 0.884 / 0.594 | 0.711 / 0.284 |
| Kev-0.8B (CONDA), via E/I | 0.940 / 0.836 | 0.755 / 0.709 | 0.881 / 0.584 | 0.709 / 0.278 |
| Kev-0.8B released, native-q | | 0.631 / 0.634 | 0.834 / 0.506 | 0.684 / 0.317 |
| Kev-0.8B (CONDA), native-q | | 0.689 / 0.678 | 0.878 / 0.569 | 0.701 / 0.324 |

On LoL, report both golds. Against toxic = conda_class E or I, where the majority answer scores 0.709, the conda-q cells
are:
- Kev-4B released 0.781 / 0.520, and Kev-4B (CONDA) 0.757 / 0.342;
- Kev-0.8B released 0.727 / 0.166, and Kev-0.8B (CONDA) 0.750 / 0.309.

`python3 -I summarize_scores.py --scores results/evals` prints every cell against both golds, plus precision and recall.
The comparisons below also need the per-item files that stay outside git; the full output with them is
[`results/evals/summary.md`](results/evals/summary.md).

**CONDA test, Table 2 metrics:**

| Model | UCA | U-F1(E) | U-F1(I) | U-F1(A) | U-F1(O) | T-F1 | JSA |
|---|---|---|---|---|---|---|---|
| Kev-4B (CONDA) | 0.922 | 0.879 | 0.754 | 0.757 | 0.954 | 0.974 | 0.877 |
| Kev-0.8B (CONDA) | 0.915 | 0.856 | 0.737 | 0.752 | 0.950 | 0.952 | 0.838 |

- **Released Kev's UCA** on the same test is 0.810 (4B) and 0.797 (0.8B).
- **JSA depends on how the never-asked `[SEPA]` tokens are filled.** They are labelled SEPA, the milestone's rule.
  Filling them with O instead would give JSA 0.668 and 0.648; T-F1 doesn't change.

**Fine-tune minus released Kev of its size.** Toxic asked, each target's own gold. Paired bootstrap, 1,000 resamples,
with LoL resampled by game; * means the 95% CI excludes 0.

| Set | Kev-4B, accuracy | Kev-4B, toxic F1 | Kev-0.8B, accuracy | Kev-0.8B, toxic F1 |
|---|---|---|---|---|
| CONDA | +0.067 [+0.061, +0.073] * | +0.163 [+0.146, +0.179] * | +0.081 [+0.075, +0.088] * | +0.355 [+0.332, +0.380] * |
| Jigsaw conda-q | +0.013 [-0.025, +0.051] | -0.087 [-0.129, -0.044] * | +0.160 [+0.133, +0.188] * | +0.370 [+0.320, +0.421] * |
| Jigsaw native-q | +0.026 [-0.002, +0.056] | -0.005 [-0.038, +0.031] | +0.058 [+0.030, +0.084] * | +0.043 [+0.013, +0.072] * |
| GameTox conda-q | +0.015 [+0.007, +0.024] * | -0.000 [-0.028, +0.028] | +0.024 [+0.019, +0.030] * | +0.147 [+0.122, +0.173] * |
| GameTox native-q | +0.039 [+0.031, +0.048] * | +0.030 [+0.008, +0.052] * | +0.044 [+0.036, +0.052] * | +0.063 [+0.035, +0.094] * |
| LoL conda-q | -0.035 [-0.053, -0.018] * | -0.189 [-0.236, -0.143] * | +0.026 [+0.017, +0.036] * | +0.136 [+0.101, +0.176] * |
| LoL native-q | -0.019 [-0.033, -0.004] * | -0.148 [-0.190, -0.106] * | +0.017 [+0.006, +0.027] * | +0.006 [-0.024, +0.038] |

**What the numbers say:**

- **In-domain, both fine-tunes gain a lot, and not through train/test overlap.**
  - Kev-4B (CONDA) adds +0.067 toxic accuracy, +0.163 toxic F1 and +0.112 UCA.
  - On the 5,781 test messages with no match in train, it adds +0.093, +0.176 and +0.149.
  - The absolute in-domain scores are a little flattered. On those messages the fine-tune's toxic F1 is 0.839 and its
    UCA 0.900, against 0.855 and 0.922 overall.
  - Kev-0.8B (CONDA) adds +0.081, +0.355 and +0.118 overall, and +0.088, +0.311 and +0.151 on the same 5,781
    messages.
- **CONDA tuning moves both sizes to a similar, CONDA-like operating point** at the most probable answer.
  - **Shares answered toxic**, conda-q sets (4B / 0.8B): CONDA 17% / 17%, Jigsaw 28% / 32%, GameTox 11% / 10%, LoL
    8% / 7%. That is well below the Jigsaw (50%) and LoL (33.5%) base rates.
  - **For the 4B**, that means fewer toxic answers than released Kev-4B. Precision is higher on every set, and recall is
    lower on all six transfer sets. In-domain, recall rises from 0.689 to 0.802.
  - **For the 0.8B, on the conda-q sets**, it means 1.5 to 2.9 times as many toxic answers as released Kev-0.8B, and
    higher recall.
- **Kev-4B's transfer at the most probable answer.**
  - **Jigsaw and GameTox:** the effect is small.
    - On the conda-q sets its direction depends on the metric: toxic F1 falls on Jigsaw (-0.087), while accuracy rises
      on GameTox (+0.015).
    - On native-q, Jigsaw is flat on both metrics, and GameTox rises on both (+0.039 accuracy, +0.030 toxic F1).
    - On Jigsaw conda-q, the near-zero change in accuracy hides a swap of error types: a net 156 more misses and 169
      fewer false alarms.
  - **LoL:** it is worse.
    - Toxic F1 is significantly lower in all six comparisons (two golds; conda-q asked, conda-q via E/I, native-q):
      -0.135 to -0.223.
    - Accuracy is significantly lower in five of them.
    - The loss is all recall. Recall falls from 0.376 to 0.194 while precision rises from 0.764 to 0.835, and the
      fine-tune answers toxic for 7.8% of LoL messages against a 33.5% base rate.
- **Ranking is better everywhere, so Kev-4B's LoL loss is a threshold mismatch, not lost signal.**
  - **AUC:** AUC of p(toxic) rises for both sizes on all seven sets. Kev-4B on LoL goes from 0.750 to 0.835 (conda-q,
    95% CI of the difference +0.067 to +0.104, by game) and from 0.709 to 0.801 (native-q, +0.072 to +0.113).
  - **Threshold fitted on the target's calibration split:** with the toxic threshold chosen for F1 there, Kev-4B
    (CONDA) beats released Kev-4B on toxic F1 on all six transfer sets. On LoL it goes from 0.627 to 0.659 (conda-q,
    +0.007 to +0.059) and from 0.588 to 0.638 (native-q, +0.029 to +0.071).
  - That threshold uses target labels, so it is no longer zero-shot transfer.
- **The 0.8B fine-tune helps almost everywhere.**
  - Accuracy is significantly up in all 14 comparisons (+0.012 to +0.160), and toxic F1 in 10. The four flat ones are
    LoL via E/I and LoL native-q, each against both golds.
  - **On the conda-q sets, the gain is mostly recall.** Released Kev-0.8B answers toxic for only 4–11% of those sets'
    messages. Net change in misses / false alarms: CONDA -774 / +47, Jigsaw -185 / +25, GameTox -152 / +23, LoL
    -82 / +10.
  - **On the native-q sets, the gain comes from fewer false alarms:** a net 51 fewer on Jigsaw, 261 on GameTox and 51
    on LoL. There released Kev-0.8B answers toxic far more often: for 51% of Jigsaw, 15% of GameTox and 13% of LoL,
    against 11%, 6% and 4% on conda-q.
- **The eval path reproduces earlier runs item by item.**
  - **CONDA intent:** released Kev's answers agree with the milestone's prediction files on 8,972 of 8,974 utterances,
    for both sizes. For the 4B, UCA is 0.810 against the milestone's 0.811.
  - **Calibration:** each fine-tune's eval-conda answers all 7,231 calibration questions the way its training job did.
  - **GameTox:** released Kev-4B on GameTox native-q scores accuracy 0.859, macro-F1 0.785 and toxic F1 0.660. That is
    the milestone's base row, and it matches the baseline test scores in CS230-lol/gametox-kev-tuning
    (`runs/gametox-kev4b-v1/analysis/metrics.json`).
  - **Not checked externally:** the conda-q versions of Jigsaw, GameTox and LoL have no outside reference. Their row
    labels match the gold files everywhere.

**How these were checked** (2026-12-02):
- **Rescoring:** all 28 evals were rescored from scratch with independent code. Every printed number is within 0.0005,
  and every per-item prediction matches.
- **Pairing:** every comparison uses the same items, question wording and gold. Temperature never enters the answers.
  Calibration logits match the training jobs', so no checkpoint was swapped.
- **Interpretation:** a skeptical review of the conclusions above, whose AUC, threshold, flag-rate, error-count and
  unmatched-message numbers were then recomputed separately.

The check scripts aren't in git. These figures come from separate local code: the shares answered toxic, the error
counts, the unmatched-message numbers, AUC, the threshold results, JSA with `[SEPA]` filled as O, the agreement with
the milestone's prediction files and the match on the 7,231 calibration questions. `summarize_scores.py` regenerates
every Kev table above and the counts of comparisons. The majority-answer rows come from make_transfer_sets.py's
`summary.json`, outside git. Its full output, comparisons included, is [`results/evals/summary.md`](results/evals/summary.md).

## Cost and time (Modal prices from kev_modal.py)

| Step | GPU | Time | Expected cost |
|---|---|---|---|
| validate | CPU | minutes | cents |
| train 4b (37,031 records with replay, 4,629 steps) | H100 | measured: 3.6 h, 3.3 h of it training (cap 6 h) | about $16–17 (cap $26–29) |
| train 08b | H100 | measured: 66 min (about 0.67 s per step) | about $5 |
| train 4b notok | H100 | about 1.5 h | about $6 |
| eval-conda (47,700 questions, plus 7,231 calibration) | 4B on L40S ($2.30/h with CPU and memory), 0.8B on L4 (about $1.15/h) | 4B 41–62 min, 0.8B 17–28 min (cap 3 h) | 4B $1.55–2.39, 0.8B $0.33–0.54 |
| eval-transfer, per set | as for eval-conda | 4B 3–25 min, 0.8B 2–14 min (cap 1 h) | 4B $0.09–0.95, 0.8B $0.04–0.27 |
| RNN-NLU retrain | local CPU (Docker) | minutes | free |
| Joint BERT retrain | any CUDA GPU | 20–40 min | small |

Training time depends on the number of records, not questions: the 4B costs a roughly fixed time per micro-batch of two
records. Costs include CPU and memory (run_train asks for 4 CPU and 32 GiB): about $4.40/h in all at kev_modal.py's
H100 price of $3.95/h, or about $4.75/h if the H100 now lists at $4.29/h, as one reviewer read Modal's pricing page.
The workspace is on Modal's free plan: a $30 monthly credit, and at most 10 GPUs at once (further calls queue without
holding a GPU). The training runs and the forgetting checks used about $21.7 of the credit.

The 28 evals of 2026-12-02 cost about $10, estimated from app lifetimes:
- the 4B on L40S, at about 140 ms per record;
- the 0.8B on L4, at about 74 ms per record and about half the L40S price (`EVAL_GPU=L4 ./launch.sh eval-conda ...`).

That puts December at about $31–32 at most by this estimate, so the $30 credit is used up or nearly so. Check Usage
and Billing on the Modal dashboard for the real figure, and set a payment method or a spending limit before launching
more: a run stopped at the limit loses whatever it hasn't saved.

## Caveats

- **Over-length records.** Kev's scoring stops at the first record over its token limits, so the eval fails with no
  rows.json. The record isn't counted as missing (`missing` only counts rows absent from rows.json). Every planned set
  fits. Check any new eval set with `validate` first.
- **Temperature.** The in-run T and eval-conda's T are fitted mostly on token questions (63% of calibration questions).
  Arg-max metrics don't depend on T. For calibrated toxic numbers, refit T on the toxic rows (rows.json keeps the logits).
  The two sides of the CONDA comparison have different T as well. The fine-tunes' T is fitted on all 7,231 calibration
  questions, and released Kev's on its 2,692 toxic and intent questions.
- **Different definitions of toxic.** 23% of GameTox test positives (class 2, "other offensive") are profanity not aimed
  at anyone, which CONDA's definition calls not toxic. That caps CONDA-trained models near 77% recall on GameTox.
  Jigsaw's "rude or disrespectful" is broader too. Report native-q next to conda-q.
- **LoL gold.** CONDA.md (llm-labels branch) names conda_class E or I as the label for cross-game experiments, while
  this plan leads with LoL's chat-meaning `toxic`. Agree on the headline with the team (`compare.py --gold-field
  toxic_intent` gives the other one). Both golds come from the same LLM labelling and agree on 95.3% of utterances (127
  of 2,729 differ), so a result that holds on both isn't confirmed twice.
- **CONDA leakage.** CONDA's splits are random by utterance, so train and valid share matches. In-domain CONDA numbers
  flatter every CONDA-trained model, Kev included. Transfer numbers are unaffected. For Kev-4B (CONDA) the effect is
  small. On the 5,781 test messages with no match in train, toxic F1 is 0.839 and UCA 0.900, against 0.855 and 0.922
  overall, and the gain over released Kev-4B is larger there.
- **One training seed.** The bootstrap CIs cover test sampling only. Each fine-tune was trained once, so training noise
  isn't in them, and small differences may not survive another seed. Borderline intervals, such as Kev-4B's Jigsaw
  conda-q toxic F1 via E/I (-0.048 [-0.091, -0.006]), would likely not survive a correction across the 56 intervals
  `summarize_scores.py` prints. RNN-NLU isn't seeded at all.
- **Kev's own report.** Don't quote Kev's own `report.json`/`result.json` on the Jigsaw and GameTox conda-q sets: their
  intent labels are placeholders. Use `score_kev.py`.
- **An eval keeps nothing until it ends.** `run_evaluate` writes `result.json` and its rows only when the whole set is
  scored, so an eval stopped by the time cap, or by Modal's spending limit, loses everything. Launch in waves that fit the
  spending limit. The eval estimates above came from the Nov 10 L40S matrix and this image's H100 timings. The
  2026-12-02 evals ran within about those ranges: the 4B on L40S at about 140 ms per record, the 0.8B on L4 at about 74 ms.
