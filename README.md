# LoL toxicity labeling pilot

Two cheap Bedrock LLMs (Claude Haiku 5.5, GPT-6 Luna) judge every typed all-chat line in 38 sample games. You hand-label
the same lines in a local app, and it compares the models with your labels. Design: [SPEC.md](SPEC.md); Bedrock details
and gaps: [NOTES.md](NOTES.md).

The repo holds unmasked chat text (players are P1–P10; no Riot names, tags or puuids). It's local-only: don't push it
anywhere public.

## Setup (once)

Needs `uv`, `fnm` (Node 24) and `aws-vault` with the `CS230-TIJA` profile.

```bash
cd ~/code/lol-toxicity-review && uv sync && eval "$(fnm env)" && fnm use && npm install
```

## 1. Build the sample (already done; only to rebuild)

`DS` is read-only. This runs only its builder, with output into `data/built/` (git-ignored; it has Riot names):

```bash
cd ~/code/lol-toxicity-review && DS=~/Documents/"League of Legends"/replay-dataset && IDS=($(tail -n +2 data/sample_games.csv | cut -d, -f1)) && (cd "$DS" && python3 -I tools/build_dataset.py ~/code/lol-toxicity-review/data/built ${IDS[@]})
```

Then write the name-free, app- and prompt-ready files to `data/pilot/` (reads `DS/dataset/release/histories.parquet`):

```bash
cd ~/code/lol-toxicity-review && uv run python -m pipeline.prepare
```

## 2. Run the models

A dry run prints the call count, a rough token count and one full prompt, and costs nothing:

```bash
cd ~/code/lol-toxicity-review && uv run python -m pipeline.run haiku-low --dry-run
```

Real runs, under aws-vault. Results are cached in `results/<run>/<game>/<seq>.json`, so a rerun only bills missing lines.
Every call is logged to `results/ledger.jsonl`, and the runner stops at $3.00 total across all runs:

```bash
cd ~/code/lol-toxicity-review && aws-vault exec CS230-TIJA --no-session -- uv run python -m pipeline.run haiku-low
```

```bash
cd ~/code/lol-toxicity-review && aws-vault exec CS230-TIJA --no-session -- uv run python -m pipeline.run luna-low
```

```bash
cd ~/code/lol-toxicity-review && aws-vault exec CS230-TIJA --no-session -- uv run python -m pipeline.run luna-medium
```

Add `--games 2` to try a couple of games first, or `--only <game_id>` for one. Cost and token totals per run:

```bash
cd ~/code/lol-toxicity-review && uv run python -m pipeline.report
```

## 3. Label and compare (offline)

```bash
cd ~/code/lol-toxicity-review && eval "$(fnm env)" && npm run dev
```

Open http://127.0.0.1:5178. Labels save to `labels.json` on every keypress.

- **Review**: pick a game on the left. Chat lines are the large rows; kills, objectives and buildings are the small grey
  lines between them (toggle event types with the chips; pings and shares are off by default). Each line shows a verdict
  badge per run (H = haiku-low, L = luna-low, Lm = luna-medium): click one to see the conclusion and the model's thinking
  or reasoning summary. Untick **show model output** (or press `m`) to label blind.
- Keys: `j`/`k` next/previous line · `0`–`3` severity (1+ means toxic) and advance · `y`/`n` toxic/not toxic and advance ·
  `x` clear · `e` note · `r` expand reasoning · `[`/`]` previous/next game.
- **Summary**: per run vs your labels: agreement, Cohen's κ, precision/recall/F1 on toxic, severity confusion matrix;
  model vs model; cost and tokens per run with a $/1k-games projection; a disagreement list where each row jumps to its line.
