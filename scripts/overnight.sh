#!/usr/bin/env bash
# Overnight CONDA-style labeling of the LoL test set (phase 3) and, optionally, a training set (phase 4).
#
#   bash scripts/overnight.sh                # lol-test, 300 games
#   TRAIN_N=1000 bash scripts/overnight.sh   # also lol-train, 1000 games (chat only, no context labels)
#   TEST_N=100 bash scripts/overnight.sh     # a smaller test set
#
# Labels:   intentClass   <- luna-low+chat & sonnet-low+chat vote, sol-low+chat-adj on disagreements (chat only, as CONDA)
#           contextClass  <- luna-low & sonnet-low vote, sol-low-adj on disagreements (chat + game events)
# Safe to stop and rerun at any time: finished games are skipped. If a usage limit cuts a run off, the script waits an
# hour and retries (up to RETRIES times). Keeps the Mac awake with caffeinate; keep the lid open and the charger in.
set -u
cd "$(dirname "$0")/.."
if [ -z "${CAFFEINATED:-}" ] && command -v caffeinate >/dev/null 2>&1; then
  CAFFEINATED=1 exec caffeinate -i "$0" "$@"
fi
TEST_N=${TEST_N:-300}
TRAIN_N=${TRAIN_N:-0}
RETRIES=${RETRIES:-4}
mkdir -p labels/conda
LOG="labels/conda/overnight-$(date +%Y%m%d-%H%M).log"
exec > >(tee -a "$LOG") 2>&1

py() { uv run python -m "$@"; }
run() { echo "=== $(date '+%H:%M') conda_run $*"; py pipeline.conda_run "$@" || echo "!!! failed: $*"; }

label_set() {   # $1 = set; $2 = "ctx" to also make context labels
  local s=$1
  run "$s" luna-low --context chat
  run "$s" sonnet-low --context chat
  # with a separate events pass (ctx), the chat runs only decide intentClass; without one they decide both labels
  py pipeline.conda_score disputes "$s" luna-low+chat sonnet-low+chat --field "$([ "${2:-}" = ctx ] && echo label || echo both)"
  run "$s" sol-low --context chat --units "labels/conda/$s/disputes_luna-low+chat_sonnet-low+chat.json"
  if [ "${2:-}" = ctx ]; then
    run "$s" luna-low
    run "$s" sonnet-low
    py pipeline.conda_score disputes "$s" luna-low sonnet-low --field context_label
    run "$s" sol-low --units "labels/conda/$s/disputes_luna-low_sonnet-low.json"
  fi
}

voters() { if [ "$2" = ctx ]; then echo "luna-low+chat sonnet-low+chat luna-low sonnet-low"; else echo "luna-low+chat sonnet-low+chat"; fi; }

do_set() {      # $1 = set, $2 = ctx|noctx
  local s=$1 mode=$2 i
  for i in $(seq 1 "$RETRIES"); do
    label_set "$s" "$mode"
    if py pipeline.conda_score status "$s" $(voters "$s" "$mode"); then return 0; fi
    echo "--- $(date '+%H:%M') $s has gaps, filling them now"
    label_set "$s" "$mode"                       # a model sometimes skips a unit; a rerun fills it at once
    if py pipeline.conda_score status "$s" $(voters "$s" "$mode"); then return 0; fi
    if [ "$i" -lt "$RETRIES" ]; then echo "--- $(date '+%H:%M') $s still incomplete (usage limit?), retrying in 1 h"; sleep 3600; fi
  done
  echo "!!! $s is still incomplete after $RETRIES tries; rerun this script later"
}

echo "### $(date) start: TEST_N=$TEST_N TRAIN_N=$TRAIN_N"
py pipeline.conda_data lol-test --n "$TEST_N"
do_set lol-test ctx
py pipeline.conda_score export lol-test luna-low+chat sonnet-low+chat --adj sol-low+chat-adj \
  --ctx luna-low sonnet-low --ctx-adj sol-low-adj
py pipeline.conda_score score lol-test

if [ "$TRAIN_N" -gt 0 ]; then
  py pipeline.conda_data lol-train --n "$TRAIN_N"
  do_set lol-train noctx
  py pipeline.conda_score export lol-train luna-low+chat sonnet-low+chat --adj sol-low+chat-adj
  py pipeline.conda_score score lol-train
fi
echo "### $(date) done. Log: $LOG"
