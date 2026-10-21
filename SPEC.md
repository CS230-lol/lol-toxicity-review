# Toxicity labeling pilot: SPEC

A small, offline pilot. Two cheap LLMs on Amazon Bedrock judge every typed all-chat line in 38 League of Legends games, the user
hand-labels the same lines in a local app, and the app compares the two with the hand labels. The goal is to decide whether
(and how) to label the full ~27k-game dataset with an LLM.

## 1. Data

| Item | Where |
|---|---|
| Sample list (38 games, 633 typed all-chat lines) | `data/sample_games.csv`, copied from `DS/qa/toxicity_pilot/` |
| Built games, events, frames | `data/built/` (output of the DS builder; has Riot names and puuids, **git-ignored**) |
| App/prompt-ready games | `data/pilot/` (written by `pipeline/prepare.py`; P1–P10 only, no names/tags/puuids) |

`DS` = `~/Documents/League of Legends/replay-dataset`, read-only. The only thing run there is its builder, with output into
this repo:

```
cd "$DS" && python3 -I tools/build_dataset.py <repo>/data/built <gameId ...>
```

`pipeline/prepare.py` reads `data/built/` plus `DS/dataset/release/histories.parquet` (read-only, joined on
`players.puuid` + `game_id`) and writes:

- `data/pilot/games.json`: one summary per game: queue, duration, winner, ended_by, kills blue–red, towers blue–red,
  dragons/barons, median rank tier, chat line count, `***` count, mutes total, AFK/leaver flags, disconnects, sample stratum
  (`why`), tracked players and whether each stopped (`ends_session`, `gap_after_min`), and the roster (P#, team, champion,
  position, rank tier/division, K/D/A, win, mutes received).
- `data/pilot/events/<game_id>.json`: the game's events in `seq` order, each with a pre-rendered compact `line` (§3.3) and
  its raw fields (with Riot names scrubbed from `text`).

**Privacy.** Riot `name`/`tag`/`puuid` never leave `data/built/`. Every event text is scrubbed: occurrences of any of the
game's 10 Riot names (and `name#tag`) become `P#`. Non-chat text (pings "has targeted <name> - (Champ)", system lines,
disconnects) is scrubbed by plain substring; chat text by whole-word, case-insensitive match (so a name like "previous"
doesn't eat normal words). Disconnect/reconnect lines are re-rendered from `target`, not from their text. The user agreed to
send chat text to Bedrock. The repo is a private team repo (CS230-lol/lol-toxicity-review) and still holds unmasked chat: keep it private.

## 2. Models (all billing through AWS Bedrock, us-west-2)

Credentials: `aws-vault exec CS230-TIJA --no-session -- <cmd>`.

| Key | Model | Inference profile | Reasoning |
|---|---|---|---|
| `haiku` | Claude Haiku 5.5 | `us.anthropic.claude-haiku-5-5` | adaptive thinking, `effort: low`, `display: "summarized"` (thinking text saved) |
| `luna` | GPT-6 Luna | `us.openai.gpt-6-luna` | reasoning effort `low` (and `medium` as a second run if cheap); reasoning summary if Bedrock returns one, else a `rationale` field |

Haiku 5.5 rejects `budget_tokens` (400): thinking depth is set by `effort`, so the "modest budget" is `effort: low` plus a
`max_tokens` cap. Exact Luna request format, caching behaviour and effort parameter are confirmed against the Bedrock docs and
recorded in `NOTES.md` before the client is written.

### 2.1 Prompt layout (built for prompt caching)

One request per chat line, in this order:

1. **Instructions + rubric** (system; byte-identical for every request of every game).
2. **Roster** for the game: `P1 blue TOP Riven SILVER IV`, …; plus queue. No names, no outcome, no end-of-game stats.
3. **Events so far**, one compact line each, from the game start up to and including the chat line being judged.
4. **Question**: which line to judge (by its `#seq` and text).

Lines 1–3 form a prefix that only grows; the question is last and is never carried into the next request. A game's lines are
sent in order, one after another, so request k+1 extends request k's cached prefix.

- Claude: system block with `cache_control` (rubric, shared across games), and the events split into content blocks at chat
  lines with a `cache_control` breakpoint on the last events block, so each request reads the previous request's cache entry
  (1 block back, inside the 20-block lookback) and writes only the new tail. Minimum cacheable prefix on Haiku 5.5 is 512
  tokens, which the rubric alone exceeds.
- Luna: OpenAI-style automatic prefix caching (per-game `prompt_cache_key` if supported); confirmed in `NOTES.md`.

### 2.2 Event lines

```
00:10 chat P8 [All]: what rank's ur main jinx
02:11 ping P5 (team): signals to retreat
02:47 kill P8 killed P3 (first blood)
03:36 kill P6 killed P2 (assist P7)
08:42 dragon red P7 HEXTECH (assist P10)
13:50 tower red P6 destroyed blue TOP OUTER
19:55 P9 disconnected
00:30 share P2 (team): Yone Exhaust
```

Times are `mm:ss` of `t`. Kills, objectives and buildings use timeline times (announcements lag minutes behind and are only
kept as annotations, not repeated). Pings and shares are marked `(team)`: only the pinger's team sees them. Milestones and
purchases are kept (cheap, rare). The rubric explains the format and visibility.

### 2.3 Question and output

"Is line #N toxic speech that could make a player want to stop playing?" Output is JSON:

| Field | Values |
|---|---|
| `toxic` | bool; must equal `severity >= 1` |
| `severity` | 0 none · 1 mild (snark, light blame, "gg ez") · 2 moderate (direct insults, flaming a teammate, sustained harassment) · 3 severe (slurs, hate, threats, self-harm encouragement, sexual harassment) |
| `target` | `P1`–`P10`, `blue`, `red`, `everyone`, `self` or `none` |
| `category` | `insult`, `slur`, `harassment`, `threat`, `flame_teammate`, `taunt`, `banter`, `other`, `none` |
| `conclusion` | one sentence |

Self-censored text (`***`, `f*ck`) is judged by intent. Haiku: `output_config.format` JSON schema (fallback: JSON in text).
Luna: `json_schema` structured output if Bedrock supports it, else JSON in text. Unparseable or refused answers are saved
with `error`, not retried silently, and are reported.

### 2.4 Cost, logging, caching

- Every call appends a row to `results/ledger.jsonl`: model, game, seq, input / cache-write / cache-read / output / reasoning
  tokens, cost (USD), latency, stop reason.
- Prices (per 1M tokens) live in `pipeline/prices.py`: Haiku 5.5 $0.10 input, $0.125 cache write, $0.01 cache read,
  $0.50 output (thinking billed as output); Luna as confirmed in `NOTES.md`.
- **Hard cap**: before each call the runner sums the ledger (all runs, all models); at ≥ $3.00 it stops. Expected total is
  well under $1.
- **Result cache**: `results/<run>/<game_id>/<seq>.json` holds the parsed verdict, raw text, thinking/summary and usage.
  Existing files are never re-billed. `<run>` is `bedrock-haiku-low`, `bedrock-luna-low`, `bedrock-luna-medium` (the local CLI runs, which did run, are `haiku-low`, `luna-low`, etc.; see README).
- Concurrency: games run in parallel (a few at a time), lines within a game strictly in order.

## 3. App (offline)

Vite + React + TypeScript + Tailwind, all local (system fonts, no CDN). `npm run dev` from the repo root. A Vite middleware
plugin serves `data/pilot/`, `results/` and reads/writes `labels.json` (repo root) at `/api/*`. No network access needed.

### 3.1 Sidebar (one row per game)

runtime `mm:ss` · winner + kills blue–red + towers · median tier · queue (Solo/Flex/Normal/Swift) · ended_by · chat lines ·
toxic count per model and per hand label (`H 3 · L 2 · ✋ 1/5 labeled`) · badges: `***` typed, `stopped` (a tracked player
ended their session after it), `muted` (mutes received), `AFK/leaver`. Sort (sample order, chat count, toxic count, tier,
disagreements) and filter (text search, has-chat, stopped, unlabeled).

### 3.2 Main view (selected game)

Roster strip (P#, team colour, champion, position, tier, KDA, mutes received). Event list in time order; type filter chips
(chat, kill, objective, building, ping, share, other); chat rows are large and high-contrast, other events small and dim.
Each chat row: verdict badges (H, L) showing severity colour + category, click to expand thinking/summary + conclusion;
inline hand-label controls: toxic y/n, severity 0–3, note. A **"Show model output"** checkbox hides all model badges and
reasoning for blind labeling.

Keyboard: `j`/`k` next/previous chat line, `0`–`3` set severity (≥1 implies toxic), `y`/`n` toxic, `e` note, `m` toggle model
output, `[`/`]` previous/next game.

### 3.3 Summary view

Per run vs hand labels, over labeled lines only: n, agreement on `toxic`, Cohen's κ, precision / recall / F1 on toxic,
4×4 severity confusion matrix, mean |severity error|; model vs model agreement; cost, tokens, cache hit rate, $/1k games
projection (cost per line × lines per game). A disagreement list (model ≠ hand, or models disagree) where each row jumps to
the line.

## 4. Files

```
SPEC.md  README.md  NOTES.md (Bedrock findings)  labels.json
data/sample_games.csv  data/built/ (ignored)  data/pilot/
pipeline/  prepare.py  prompt.py  clients.py  prices.py  run.py  report.py
results/<run>/<game>/<seq>.json  results/ledger.jsonl
app/ (Vite root)  package.json  vite.config.ts
```

## 5. Done

- Sample built; both models run on all 633 lines; results and ledger saved.
- App runs offline; labels save to `labels.json`; summary compares runs with hand labels.
- README with exact commands; report of cost per model, token totals, failures and Bedrock parameter gaps.
