#!/usr/bin/env bash
# One GameTox x Kev experiment on the GPU machine: fine-tune, then score the fine-tuned model and the untouched
# baseline on every split with raw logits. Run from anywhere; survives a dropped SSH session when started with setsid.
#
#   setsid nohup bash kev_scripts/run_experiment.sh gametox-kev4b-v1 > runs/gametox-kev4b-v1.log 2>&1 < /dev/null &
#
# KEV_ROOT is the Kev checkout (default ~/kev). DATA_DIR defaults to kev_data/ next to this script's parent.
# RUN_DIR defaults to runs/ there. PY defaults to $KEV_ROOT/.venv/bin/python, else python3.
set -euo pipefail
NAME=${1:?usage: run_experiment.sh <name>}
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/.." && pwd)
RUN=${RUN_DIR:-$ROOT/runs}/$NAME
DATA=${DATA_DIR:-$ROOT/kev_data}
KEV_ROOT=${KEV_ROOT:-$HOME/kev}
PY=${PY:-$KEV_ROOT/.venv/bin/python}
[ -x "$PY" ] || PY=python3
cd "$KEV_ROOT"

stage() { echo "=== $(date '+%H:%M:%S') $*"; }

stage "train"
$PY "$HERE/launch_train.py" --data_dir "$DATA" --out "$RUN" --epochs 1 --lr 2e-5 --batch 2 --accum 4 \
    --replay 2000 --eval_every_steps 250 --instance g6e.xlarge

stage "score fine-tuned model (calibration, development, test, train)"
$PY "$HERE/score_splits.py" --run "$RUN/checkpoint" --data_dir "$DATA" --out "$RUN/scores/finetuned" \
    --splits calibration,development,test,train --write_temperature

stage "score baseline jaredpalmer/kev-4b (calibration, development, test)"
$PY "$HERE/score_splits.py" --run jaredpalmer/kev-4b --data_dir "$DATA" --out "$RUN/scores/baseline" \
    --splits calibration,development,test

stage "done"
touch "$RUN/DONE"