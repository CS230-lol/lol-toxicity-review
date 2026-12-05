# LoL toxicity labeling pilot

Two cheap Bedrock LLMs (Claude Haiku 5.5, GPT-6 Luna) judge every typed all-chat line in 38 sample games. You hand-label
the same lines in a local app, and it compares the models with your labels. Design: [SPEC.md](SPEC.md); Bedrock details
and gaps: [NOTES.md](NOTES.md).

**Private team repo** ([CS230-lol/lol-toxicity-review](https://github.com/CS230-lol/lol-toxicity-review)): keep it private and
share it only with the team. Players appear only as P1–P10 (no Riot names, tags or puuids), but it holds unmasked chat text,
and the Riot match IDs let anyone with Riot API access look up who played. `data/built/` (which does have names) and
`labels.json` are not in git.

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
cd ~/code/lol-toxicity-review && uv run python -m pipeline.run bedrock-haiku-low --dry-run
```

Real runs, under aws-vault. Results are cached in `results/<run>/<game>/<seq>.json`, so a rerun only bills missing lines.
Every call is logged to `results/ledger.jsonl`, and the runner stops at $3.00 total across all runs:

```bash
cd ~/code/lol-toxicity-review && aws-vault exec CS230-TIJA --no-session -- uv run python -m pipeline.run bedrock-haiku-low
```

```bash
cd ~/code/lol-toxicity-review && aws-vault exec CS230-TIJA --no-session -- uv run python -m pipeline.run bedrock-luna-low
```

```bash
cd ~/code/lol-toxicity-review && aws-vault exec CS230-TIJA --no-session -- uv run python -m pipeline.run bedrock-luna-medium
```

Add `--games 2` to try a couple of games first, or `--only <game_id>` for one. Cost and token totals per run:

```bash
cd ~/code/lol-toxicity-review && uv run python -m pipeline.report
```

## 2b. Runs through the local `claude` and `codex` CLIs (what the current results use)

While Bedrock access is blocked, the same rubric runs through the signed-in CLIs. They bill to those subscriptions, not
AWS. Each game is one call: the rubric replaces the CLI's system prompt (`claude --system-prompt`, codex
`model_instructions_file`), the game goes on stdin, and a JSON schema forces one verdict per chat line. Replies are cached
per game in `imports/<run>/<game>.json`, so reruns skip finished games. Usage goes to `results/cli_ledger.jsonl`.

```bash
cd ~/code/lol-toxicity-review && uv run python -m pipeline.cli haiku-low
```

```bash
cd ~/code/lol-toxicity-review && uv run python -m pipeline.cli luna-low
```

Runs are named `<model>-<effort>`: `haiku-low` and `sonnet-low` (claude CLI); `luna-low`, `luna-medium` and `sol-low` (codex CLI; Sol is the GPT-6 model at Sonnet's price, Luna at Haiku's). Use
`--only <game_id>` to run a single game.

## 2c. Pasting into ChatGPT (optional)

Bedrock access to Haiku 5.5 / GPT-6 Luna is blocked on this account (see NOTES.md), so the models run through the local
CLIs instead (section 2b). The same rubric runs as whole-game batch prompts: each prompt holds the rubric,
then for each game the roster, every event, and the list of chat-line ids to judge. The model is told to judge each line
only from what happened up to that line, but unlike the per-line API prompts it can see the rest of the game.

Write the prompts (`prompts/games/<id>.md`, plus `prompts/chatgpt/part-01.md` … `part-07.md`, ~30k tokens each):

```bash
cd ~/code/lol-toxicity-review && uv run python -m pipeline.batch export
```

**ChatGPT:** paste one part per message (a new chat per part works best), and save each reply as
`imports/chatgpt/part-NN.jsonl`. Copy a part to the clipboard with:

```bash
pbcopy < ~/code/lol-toxicity-review/prompts/chatgpt/part-01.md
```

Then import every reply in one go. It reports skipped lines and which chat lines still have no answer:

```bash
cd ~/code/lol-toxicity-review && uv run python -m pipeline.batch import chatgpt imports/chatgpt --source "ChatGPT (model as shown in the UI)"
```

To see which lines a run still lacks:

```bash
cd ~/code/lol-toxicity-review && uv run python -m pipeline.batch check chatgpt
```

## 3. Label and compare (offline)

```bash
cd ~/code/lol-toxicity-review && eval "$(fnm env)" && npm run dev
```

Open http://127.0.0.1:5178. Labels save to `labels.json` on every keypress.

Deep links: `http://127.0.0.1:5178/<game_id>` opens a game (e.g. `/5658612493`), and `/<game_id>/<seq>` also focuses a chat
line. The address bar follows your selection, and back/forward moves between games.

**"Stopped"** (purple badge): a tracked player in this game ended their session after it. Their next game, in any queue,
started more than 45 minutes after this one ended. If this was their latest game, it means they had been idle for over
45 minutes when their history was fetched. "Kept playing" means a next game within 45 minutes; "unknown" means the latest
game was fetched less than 45 minutes after it ended. The badge shows the gap to the next game (e.g. "1 d 3 h"). This comes
from `histories.parquet` (`ends_session`, `gap_after_min`), and only the ~1.2k tracked players have it.

- **Review**: pick a game on the left. Chat lines are the large rows; kills, objectives and buildings are the small grey
  lines between them (toggle event types with the chips; pings and shares are off by default). Each line shows a verdict
  badge per run (H / S = haiku-low / sonnet-low, L / Lm = luna-low / luna-medium, So = sol-low, Hb / Lb = Bedrock API runs, G = pasted ChatGPT; toggle runs in the header): click one to see the conclusion and the model's thinking
  or reasoning summary. Untick **show model output** (or press `m`) to label blind.
- Keys: `j`/`k` next/previous line · `0`–`3` severity (1+ means toxic) and advance · `y`/`n` toxic/not toxic and advance ·
  `x` clear · `e` note · `r` expand reasoning · `m` model output · `d` dark mode (also a checkbox, top right) · `[`/`]` previous/next game.
- **Summary**: per run vs your labels: agreement, Cohen's κ, precision/recall/F1 on toxic, severity confusion matrix;
  model vs model; cost and tokens per run with a $/1k-games projection; a disagreement list where each row jumps to its line.

## Kev

The Llama fine-tune was trained with a copy of [wowctchen/kev](https://github.com/wowctchen/kev/tree/llama-port), branch `llama-port`, commit `15ba532`, by Chao-Ting Chen. That tree is a port of [Jared Palmer’s Kev](https://github.com/jaredpalmer/kev) (Apache-2.0) onto Llama 3. The code is in [third_party/kev](third_party/kev), with its license. The eval corpora and run outputs from that repo are not included. The Qwen fine-tunes used Palmer’s Kev, not this port.
