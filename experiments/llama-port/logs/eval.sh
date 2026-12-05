#!/bin/bash
# Phase 4 on dev partitions: per model fit T on transfer-r3 calibration (minus transfer-v4 dev overlap), then read
# decision-v7 / transfer-v4 / hard-v1 dev at that T; paired compares port vs Qwen3 baseline; upload everything to HF.
set -uo pipefail
cd ~/kev; set -a; . ./.env; set +a; export HF_HOME=~/hf KEV_DTYPE=fp32
UV=~/.local/bin/uv; S=logs/eval-status.txt; L=logs/eval
mkdir -p $L
log() { echo "$(date -u +%FT%TZ) $*" >> $S; }
bench() { $UV run python -m kev.benchmark --run $1 --suite $2 ${4:-} --out $3 >> $L/$(basename $1).log 2>&1 || log "FAILED bench $1 $2"; }

log "start baseline downloads"
$UV run hf download jaredpalmer/kev-4b --revision qwen3 --local-dir runs/kev-4b-qwen3 > $L/download.log 2>&1 || log "FAILED download kev-4b@qwen3"
$UV run hf download jaredpalmer/kev-8b --local-dir runs/kev-8b-qwen3 >> $L/download.log 2>&1 || log "FAILED download kev-8b"
$UV run python -c "from kev.checkpoint import read_meta as r; [print(m, 'base', r(f'runs/{m}').base, 'shipped T', r(f'runs/{m}').temperature) for m in ('kev-4b-qwen3','kev-8b-qwen3')]" >> $S 2>&1

for R in llama-3b-r1 llama-8b-r4 kev-4b-qwen3 kev-8b-qwen3; do
  d=runs/$R; log "start $R"
  KEV_TEMPERATURE=1.0 bench $d evals/round3/transfer-r3 $d/r3-cal-raw "--split calibration"
  KEV_TEMPERATURE=1.0 bench $d evals/v4/transfer-v4 $d/t4-dev-raw
  if ! $UV run python scripts/calibrate_checkpoint.py --run $d --rows $d/r3-cal-raw/rows.json --exclude_rows $d/t4-dev-raw/rows.json > $L/$R-calibrate.log 2>&1; then
    log "$R calibration refused strict; retrying --allow-in-distribution (see $L/$R-calibrate.log)"
    $UV run python scripts/calibrate_checkpoint.py --run $d --rows $d/r3-cal-raw/rows.json --exclude_rows $d/t4-dev-raw/rows.json --allow-in-distribution >> $L/$R-calibrate.log 2>&1 || log "FAILED calibrate $R"
  fi
  grep "wrote temperature" $L/$R-calibrate.log | sed "s/^/$R /" >> $S
  rm -rf $d/v7-dev; bench $d evals/v7/decision-v7 $d/v7-dev
  bench $d evals/v4/transfer-v4 $d/t4-dev
  bench $d evals/hard-v1 $d/hard-dev
  for s in v7-dev t4-dev hard-dev; do python3 -c "import json;c=json.load(open('$d/$s/report.json'))['clean'];print('$R $s acc %.4f ece %.4f brier %.4f nll %.4f'%(c['acc'],c['ece'],c['brier'],c['nll']))" >> $S 2>&1; done
  log "done $R"
done

for pair in "llama-3b-r1 kev-4b-qwen3" "llama-8b-r4 kev-8b-qwen3"; do set -- $pair
  for s in v7-dev t4-dev hard-dev; do
    $UV run python -m kev.compare --candidate runs/$1/$s --reference runs/$2/$s --out runs/compare/$1-vs-$2/$s > $L/compare-$1-$s.log 2>&1 || log "FAILED compare $1 $s"
  done
done
log "compares done"

$UV run python - >> $S 2>&1 <<PY
import os
from huggingface_hub import HfApi
api = HfApi(token=os.environ["HF_TOKEN"])
for run, repo in [("llama-3b-r1", "Llama-Kev-3B-r1"), ("llama-8b-r4", "Llama-Kev-8B-r4")]:
    api.upload_folder(repo_id=f"ct-chen/{repo}", folder_path=f"runs/{run}", commit_message="calibrated temperature + dev reads")
ev = "ct-chen/llama-kev-port-evals"
api.create_repo(ev, repo_type="dataset", private=True, exist_ok=True); assert api.dataset_info(ev).private
for run in ("kev-4b-qwen3", "kev-8b-qwen3"):
    api.upload_folder(repo_id=ev, repo_type="dataset", folder_path=f"runs/{run}", path_in_repo=f"baselines/{run}", ignore_patterns=["*.safetensors"])
api.upload_folder(repo_id=ev, repo_type="dataset", folder_path="runs/compare", path_in_repo="compare")
api.upload_folder(repo_id=ev, repo_type="dataset", folder_path="logs", path_in_repo="logs", ignore_patterns=[".env"])
print("uploaded")
PY
log "ALL DONE"
