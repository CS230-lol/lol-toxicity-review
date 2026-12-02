# Kev on CONDA, then transfer to Jigsaw, GameTox and LoL

Prep for the milestone's remaining work items 1 and 2. Fine-tune Kev on CONDA, then test it and the CONDA-trained
baselines (RNN-NLU, Joint BERT) on the other datasets through the question all four share, `toxic`.

**Status (2026-12-01, 18:45 PST):** data built and checked. A pre-launch review (recipe, data, team plans, launcher, run
time, evals) found no blockers, and the launcher was patched as it recommended (see
[Launcher changes](#launcher-changes-2026-12-01)). `validate` passed for both sizes: 0 records over the limit, and the
longest packed record is 1,760 of 2,048 tokens.

- `kev4b-conda-v1` (Modal app `ap-PrdgIYweQycrogNy7iDZ4Q`, 08:14 to 11:58 PST) trained at 2.57 s per optimizer step. The
  checkpoint was saved at 11:38, then calibration (T = 1.366) and development were scored: accuracy 0.964 over 7,108
  development questions (intent 0.926, toxic 0.947). At 11:57 the local client died on a DNS error and Modal cancelled
  the job (see the `--spawn` change), before the baseline comparison on development and the forgetting check.
  A separate analysis scored rows.json the way `score_kev.py --conda` maps answers, using conda_eval.py (its script
  isn't in this folder yet). On development (1,346 utterances) that gives UCA 0.926, T-F1 0.970, JSA 0.869 and toxic F1 0.864.
  Released Kev-4B's calibration scores did finish (`baseline/calibration/`), so calibration stands in for the missing
  comparison. Released Kev-4B scores UCA 0.813, T-F1 0.602 and JSA 0.348 there, and the fine-tune adds +0.111, +0.369
  and +0.526, plus +0.069 toxic accuracy (paired bootstrap over utterances; every 95% CI is above 0). The forgetting
  check was run on its own at 18:32 with `./launch.sh regression kev4b-conda-v1` and shows no drop. On the 417
  decision-v7 records (443 clean questions), the fine-tune and released Kev-4B both score 0.862: they answer 18
  questions differently, and the fine-tune fixed 8 and broke 8. NLL is 0.621 against 0.561, and Brier 0.235 against 0.225.
  Reports: [`results/kev4b-conda-v1/`](results/kev4b-conda-v1/) (`result.json`, `config.json`).
- `kev08b-conda-v1` (app `ap-aYyZoMiAatzCIYki5ycGeL`, 12:08 to 13:16 PST, started with `--spawn`) finished in full in
  66 min on the H100 (about 0.67 s per step). Development accuracy is 0.952 over 7,108 questions (intent 0.918, toxic
  0.941), against 0.704 for released Kev-0.8B on the same records (paired bootstrap +0.248, 95% CI 0.235 to 0.263;
  T = 1.32). Forgetting check on 417 decision-v7 records: 0.808 against the baseline's 0.813, a 0.45-point drop and well
  inside Kev's 2-point rule, though calibration there got worse (ECE 0.140 vs 0.118). Reports: [`results/kev08b-conda-v1/`](results/kev08b-conda-v1/).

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
| `launch.sh` | The Modal steps. Each one runs only when you name it |
| `kev_modal.patch` | What was changed in `~/code/cs230/transfer/kev_modal.py` on 2026-12-01 (the original is `kev_modal.py.orig` there) |
| `results/` | Each run's `result.json` and `config.json`, copied from the Modal volume `kev-finetune-runs` (rows.json, logs and weights stay there) |

Generated data lives outside git, in `~/code/cs230/data/kev-conda/`:

```
conda/        train, calibration, development (byte-identical to the Nov 10 data) + test/ (CONDA_valid) + criteria.json
conda-notok/  the same without the per-token questions
transfer/     <target>-conda-q/ and <target>-native-q/: development.jsonl (= the TEST set), calibration.jsonl, gold.jsonl
              summary.json: sizes, toxic shares, majority-class baselines
baselines/    rnn-nlu/, jointbert/ (train and dev unchanged, test combined), manifest.json, gold/
```

Regenerate, then check:

```bash
cd ~/code/lol-toxicity-review/.claude/worktrees/cs230-milestone-review-da9f74/kev-conda && D=~/code/cs230/data/kev-conda && python3 -I make_conda_kev.py ~/code/cs230/conda-repro/repo/CONDA/data $D/conda && python3 -I make_conda_kev.py ~/code/cs230/conda-repro/repo/CONDA/data $D/conda-notok --no-tokens && python3 -I make_transfer_sets.py $D $D/transfer && python3 -I make_baseline_data.py ~/code/cs230/conda-repro $D/transfer $D/baselines && python3 -I check_prep.py
```

## Decisions built in

- **Same split as the baselines.** Train is 90% of CONDA_train (seed 42); the baselines' 10% dev is halved into
  calibration and development; CONDA_valid is the test set. No baseline dev row is in Kev's training data. But CONDA
  repeats many messages: about a third of dev and test utterances have an exact text match in train (calibration 33%,
  development 36%, CONDA_valid 36%), and the baselines share that. Identical messages are merged in training only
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
- **Transfer inputs are the message only,** written `REPLY:\n<message>` with CONDA's wording (`conda-q`). Nothing trained
  on CONDA, the baselines included, ever sees context, so Jigsaw threads are dropped. LoL's `[SEPA]` markers become ` / `,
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

## Launcher changes (2026-12-01)

The pre-launch review led to these changes in `~/code/cs230/transfer/kev_modal.py`. The diff is `kev_modal.patch` here,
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

In launch.sh: `TRAIN_TIMEOUT` is 6 h (was 5 h), `EVAL_TIMEOUT` is new, `train` passes `--spawn`, and evals run with
`--detach` but still wait on `.remote()` (see Caveats).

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
4. **CONDA test:** Table 2 metrics plus toxic, for the new run and for released Kev asked the same questions:
   ```bash
   ./launch.sh eval-conda kev4b-conda-v1
   ```
   ```bash
   ./launch.sh eval-conda jaredpalmer/kev-4b
   ```
   Released Kev-4B should reproduce the milestone's no-context 4B row (UCA 0.811, T-F1 0.614, JSA 0.353), because its
   intent and token records are identical. That checks the eval path.
5. **Transfer:** the four conda-q sets, for the new run and released Kev. Add `jigsaw-native-q gametox-native-q
   lol-native-q` for the second number.
   ```bash
   ./launch.sh eval-transfer kev4b-conda-v1
   ```
   ```bash
   ./launch.sh eval-transfer jaredpalmer/kev-4b
   ```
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

## The table this fills (toxic accuracy, toxic F1)

| Model (trained on) | CONDA | Jigsaw | GameTox | LoL |
|---|---|---|---|---|
| Always the majority answer | 0.803 | 0.500 | 0.809 | 0.665 |
| RNN-NLU (CONDA), via E/I | | | | |
| Joint BERT (CONDA), via E/I | | | | |
| Kev-4B released, conda-q | | | | |
| Kev-4B (CONDA), conda-q | | | | |
| Kev-4B (CONDA), via E/I | | | | |

On LoL, report both golds. The majority row on LoL is 0.709 against toxic = conda_class E or I.

## Cost and time (Modal prices from kev_modal.py)

| Step | GPU | Time | Expected cost |
|---|---|---|---|
| validate | CPU | minutes | cents |
| train 4b (37,031 records with replay, 4,629 steps) | H100 | measured: 3.6 h, 3.3 h of it training (cap 6 h) | about $16–17 (cap $26–29) |
| train 08b | H100 | measured: 66 min (about 0.67 s per step) | about $5 |
| train 4b notok | H100 | about 1.5 h | about $6 |
| eval-conda (47,700 questions) | L40S $1.95/h | about 45–90 min (cap 3 h) | about $2–3 |
| eval-transfer, per set | L40S | 5–15 min | under $0.5 |
| RNN-NLU retrain | local CPU (Docker) | minutes | free |
| Joint BERT retrain | any CUDA GPU | 20–40 min | small |

Training time depends on the number of records, not questions: the 4B costs a roughly fixed time per micro-batch of two
records. Costs include CPU and memory (run_train asks for 4 CPU and 32 GiB): about $4.40/h in all at kev_modal.py's
H100 price of $3.95/h, or about $4.75/h if the H100 now lists at $4.29/h, as one reviewer read Modal's pricing page.
The workspace is on Modal's free plan. The 4B and 0.8B runs used about $21–23 of the $30 monthly credit, so the evals
will probably go past it. Before step 4, check Usage and Billing on the Modal dashboard and add a payment method or a
spend limit that covers them: a run stopped at the limit loses whatever it hasn't saved.

## Caveats

- **Over-length records.** Kev's scoring stops at the first record over its token limits, so the eval fails with no
  rows.json. The record isn't counted as missing (`missing` only counts rows absent from rows.json). Every planned set
  fits. Check any new eval set with `validate` first.
- **Temperature.** The in-run T and eval-conda's T are fitted mostly on token questions (63% of calibration questions).
  Arg-max metrics don't depend on T. For calibrated toxic numbers, refit T on the toxic rows (rows.json keeps the logits).
- **Different definitions of toxic.** 23% of GameTox test positives (class 2, "other offensive") are profanity not aimed
  at anyone, which CONDA's definition calls not toxic. That caps CONDA-trained models near 77% recall on GameTox.
  Jigsaw's "rude or disrespectful" is broader too. Report native-q next to conda-q.
- **LoL gold.** CONDA.md (llm-labels branch) names conda_class E or I as the label for cross-game experiments, while
  this plan leads with LoL's chat-meaning `toxic`. Agree on the headline with the team (`compare.py --gold-field
  toxic_intent` gives the other one).
- **CONDA leakage.** CONDA's splits are random by utterance, so train and valid share matches. In-domain CONDA numbers
  flatter every CONDA-trained model, Kev included. Transfer numbers are unaffected.
- **No uncertainty yet.** One seed everywhere, and RNN-NLU isn't seeded at all. Use `compare.py` for CIs.
- **Kev's own report.** Don't quote Kev's own `report.json`/`result.json` on the Jigsaw and GameTox conda-q sets: their
  intent labels are placeholders. Use `score_kev.py`.
- **Evals still depend on the local client.** `evaluate` waits on `.remote()`, so a network error on this machine
  cancels an eval the same way it cancelled the 4B's scoring. An eval is short, so little is lost: relaunch it with a
  new TAG. Giving `evaluate` a `--spawn` option, and scoring after `pull`, would remove the risk.
