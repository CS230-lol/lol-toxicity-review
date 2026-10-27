# CONDA-style labels for the LoL chat (branch `lol-labels`)

LLMs label LoL chat with CONDA's intent classes (E explicit toxicity, I implicit toxicity, A action, O other), so a model
trained on CONDA (Dota 2) can be tested on LoL with the same label definitions. Before labeling LoL, the same rubric is run
on CONDA matches that have gold labels, to measure how well each LLM reproduces CONDA's own labels.

Each unit gets two labels:
- `label` -> `intentClass`: CONDA's definitions *and* CONDA's conventions (a bare "?" is O, "ez" is I, "noob" is E,
  "report X" is A). This is the label for cross-game experiments. It is taken from runs that see **chat only**
  (`--context chat`), because CONDA's annotators and the CONDA-trained model only have the text.
- `context_label` -> `contextClass`: the model's own reading of the line in its game context (a "?" right after a death
  can be I). It is taken from runs that also see the **game events** (kills, objectives, structures, nearby pings).

Both are decided the same way: Luna low and Sonnet low vote; where they disagree, Sol low decides. On the 35 pilot
games, seeing the events changed about 6% of the main labels, and the two voters agreed slightly more often on chat
only (88.7% vs 87.2%). The two label sets also allow the text-only vs game-aware comparison planned on 10/13.

Slot (token) labels are not asked of the LLM: CONDA's slot labels are a pure lexicon lookup (`slots-check` reproduces
97.7% of CONDA's utterances exactly, the rest are tokenization quirks), so LoL slots come from `prompts/conda/lexicon_lol.csv`.

## Files

| Path | What |
|---|---|
| `prompts/conda/rubric.md`, `input_lol.md`, `input_dota.md` | the rubric (system prompt) |
| `prompts/conda/lexicon_lol.csv` | slot lexicon for LoL (built by `pipeline.conda_lexicon`) |
| `pipeline/conda_data.py` | builds `data/conda/<set>/games.json` (+ `gold.jsonl` for CONDA) |
| `pipeline/conda_run.py` | runs a model through the `claude` / `codex` CLI, caches per game in `labels/conda/<set>/<run>/` |
| `pipeline/conda_score.py` | scores vs gold, compares runs, finds disputes, exports `final.csv` in CONDA's columns |
| `labels/conda/ledger.jsonl` | one row per call: tokens, API-equivalent USD, latency |

Sets: `conda-cal` (40 CONDA validation matches, ~800 gold units), `lol-pilot` (the 35 pilot games, used to tune the
rubric, never used as test data), `lol-test` (random LoL games with chat, fixed order, seed 230, at most 500 games),
`lol-train` (more random games from position 500 of the same order: never overlaps `lol-test` or the pilot).
The CONDA and LoL data are read from `../data/CONDA` and `../data/lol-replay-events` (override with `CONDA_DIR`, `LOL_DIR`).

## Commands

```bash
uv sync                                                    # once
uv run python -m pipeline.conda_lexicon                    # once: prompts/conda/lexicon_lol.csv
uv run python -m pipeline.conda_score slots-check          # optional: slot tagger vs CONDA gold
uv run python -m pipeline.conda_data conda-cal             # build the sets
uv run python -m pipeline.conda_data lol-pilot
uv run python -m pipeline.conda_data lol-test --n 100      # later --n 300 keeps the first 100
```

Label (add `--dry-run` first to see the prompt and its size; `--limit 2` to try two games; rerun the same command to
fill gaps after a failure or a usage limit):

```bash
uv run python -m pipeline.conda_run conda-cal haiku-low
uv run python -m pipeline.conda_run lol-pilot luna-low
uv run python -m pipeline.conda_run lol-pilot haiku-low --context chat     # same model, chat only (no game events)
```

Runs: `haiku-low`, `haiku-medium`, `sonnet-low`, `sonnet-medium`, `opus-low` (claude CLI); `luna-low`, `luna-medium`,
`sol-low`, `astra-low` (codex CLI).

Score:

```bash
uv run python -m pipeline.conda_score score conda-cal                 # each run vs CONDA gold, with cost
uv run python -m pipeline.conda_score score lol-pilot                 # run-vs-run agreement on LoL
```

The whole LoL labeling (both voters, both views, adjudication, export) is one script. It keeps the Mac awake
(`caffeinate`), fills gaps, waits an hour and retries if a usage limit cuts it off, and logs to `labels/conda/`:

```bash
bash scripts/overnight.sh                     # lol-test, 300 games
TRAIN_N=1000 bash scripts/overnight.sh        # also lol-train, 1000 games (chat only)
```

What it runs for one set, by hand:

```bash
uv run python -m pipeline.conda_run lol-test luna-low --context chat
uv run python -m pipeline.conda_run lol-test sonnet-low --context chat
uv run python -m pipeline.conda_score disputes lol-test luna-low+chat sonnet-low+chat --field label
uv run python -m pipeline.conda_run lol-test sol-low --context chat --units labels/conda/lol-test/disputes_luna-low+chat_sonnet-low+chat.json
uv run python -m pipeline.conda_run lol-test luna-low
uv run python -m pipeline.conda_run lol-test sonnet-low
uv run python -m pipeline.conda_score disputes lol-test luna-low sonnet-low --field context_label
uv run python -m pipeline.conda_run lol-test sol-low --units labels/conda/lol-test/disputes_luna-low_sonnet-low.json
uv run python -m pipeline.conda_score export lol-test luna-low+chat sonnet-low+chat --adj sol-low+chat-adj \
  --ctx luna-low sonnet-low --ctx-adj sol-low-adj
```

`final.csv` has CONDA's columns (`Id, matchId, conversationId, utterance, chatTime, playerSlot, playerId, intentClass,
slotClasses, slotTokens`) plus `contextClass`, `source` / `contextSource` (agree / adjudicated / unresolved) and each
voter's label.

Model choice (calibration on 797 CONDA gold units, 10/26): Luna low 0.844 accuracy / 0.76 macro-F1, Sol low 0.841 / 0.76,
Sonnet low 0.838 / 0.75, Opus low 0.827 / 0.74, Sonnet medium 0.824 / 0.74, Haiku low 0.790 / 0.71 (a keyword rule gets
0.827 / 0.63). Luna + Sonnet voting with Sol adjudicating: 0.848 / 0.765. In 63 units (8%) all six configurations agree
with each other but not with CONDA's label; most of those look like inconsistencies in CONDA itself.
Opus and Astra are meant as Goal 4 comparison models, so they are not used to make the LoL labels.
