#!/usr/bin/env bash
# Full experiment for one data variant and one Kev size on a CUDA box, after finetune/ec2_setup.sh.
# Run from this directory (experiments/iris), or from anywhere: paths are relative to the script.
#
#   bash finetune/ec2_run.sh text 0.8b          # utterance only, Kev-0.8B (start here)
#   bash finetune/ec2_run.sh chat 0.8b          # teams + earlier chat
#   EXTRA="--batch 2 --accum 4 --checkpointing 1" bash finetune/ec2_run.sh text 4b   # 4B on a 24 GB A10G
#
# Steps: validate -> fine-tune (calibrate on lol-train calibration, score lol-train development vs baseline) ->
# score fine-tuned and baseline on lol-test (chat-only gold and game-aware gold) -> paired bootstrap. Log in runs/kev/.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
VARIANT=${1:-text}; SIZE=${2:-0.8b}
PY=${PY:-${KEV_ROOT:-$HOME/kev}/.venv/bin/python}
[ -x "$PY" ] || PY=python3
DATA=data/kev/lol-$VARIANT
INIT=jaredpalmer/kev-$SIZE
TAG=lol-$VARIANT-${SIZE/./}
RUN=${RUN:-$TAG-v1}
mkdir -p runs/kev/logs
LOG=runs/kev/logs/$RUN-$(date +%Y%m%d-%H%M).log
exec > >(tee -a "$LOG") 2>&1
k() { echo "=== $(date '+%H:%M') kev_ec2 $*"; "$PY" finetune/kev_ec2.py "$@" || echo "!!! failed: $*"; }

echo "### $(date) $VARIANT $SIZE run=$RUN"
nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv
k validate --data "$DATA" --init-from "$INIT"
# shellcheck disable=SC2086
k train --data "$DATA" --name "$RUN" --init-from "$INIT" ${EXTRA:-}
for gold in test test-ctx; do
  k evaluate --dev "$DATA/$gold.jsonl" --cal "$DATA/calibration.jsonl" --run "runs/kev/$RUN/checkpoint" --name "$RUN-$gold"
  [ -d "runs/kev/$TAG-base-$gold" ] || k evaluate --dev "$DATA/$gold.jsonl" --cal "$DATA/calibration.jsonl" --run "$INIT" --name "$TAG-base-$gold"
  k compare --a "$RUN-$gold" --b "$TAG-base-$gold"
done
echo "### $(date) done. Log: $LOG"
