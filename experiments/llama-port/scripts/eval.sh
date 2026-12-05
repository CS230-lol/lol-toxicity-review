#!/usr/bin/env bash
# Phase 4, dev partitions (logs/eval.sh as run on 2026-12-01, minus its upload step, with paths made portable). Per
# model: fit the temperature on transfer-r3 calibration (rows that overlap transfer-v4 dev excluded), then read
# decision-v7, transfer-v4 and hard-v1 dev at that temperature; then paired compares, port vs the Qwen3 baseline of the
# same size. Writes into $KEV_ROOT/runs/<model>/{v7-dev,t4-dev,hard-dev}, runs/compare and logs/eval-status.txt.
# Needs: $KEV_ROOT from scripts/setup_kev.sh, with runs/llama-3b-r1 and runs/llama-8b-r4 from scripts/train.sh, or
# downloaded (private, at the revisions in ../sources.json):
#   uv run hf download CS230-lol/Llama-Kev-8B-r4 --revision 524f8d3a42fb70bdb2ed6c789c792d9db914bc09 --local-dir runs/llama-8b-r4
#   uv run hf download CS230-lol/Llama-Kev-3B-r1 --revision c88e6f8c35c2341b97597c3665956f52fa2bde44 --local-dir runs/llama-3b-r1
# Those already hold a fitted temperature and dev reads; this script fits and reads again.
# The baselines are downloaded here, pinned to the revisions in ../baselines/revisions.json (refs qwen3 and main then).
set -uo pipefail
KEV_ROOT=${KEV_ROOT:-$HOME/kev-llama}
cd "$KEV_ROOT"; [ -f .env ] && { set -a; . ./.env; set +a; }; export KEV_DTYPE=fp32
UV=${UV:-uv}; S=logs/eval-status.txt; L=logs/eval
mkdir -p $L
log() { echo "$(date -u +%FT%TZ) $*" >> $S; }
bench() { $UV run python -m kev.benchmark --run $1 --suite $2 ${4:-} --out $3 >> $L/$(basename $1).log 2>&1 || log "FAILED bench $1 $2"; }

log "start baseline downloads"
$UV run hf download jaredpalmer/kev-4b --revision c4bfa11b0dc07691884f2d97f1c4c4c05c92e416 --local-dir runs/kev-4b-qwen3 > $L/download.log 2>&1 || log "FAILED download kev-4b@qwen3"
$UV run hf download jaredpalmer/kev-8b --revision c80773da7f383f93c4dbff0c0b008e0463f9145a --local-dir runs/kev-8b-qwen3 >> $L/download.log 2>&1 || log "FAILED download kev-8b"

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
  for s in v7-dev t4-dev hard-dev; do python3 -c "import json;c=json.load(open('$d/$s/report.json'))['clean'];print('$R $s n %d acc %.4f ece %.4f brier %.4f nll %.4f'%(c['n'],c['acc'],c['ece'],c['brier'],c['nll']))" >> $S 2>&1; done
  log "done $R"
done

# The original run logged FAILED for all six compares (each still printed its table and paired JSON); the files in
# ../compare were written afterwards as runs/compare/<pair>/<suite>.json, and their paired results match those logs.
for pair in "llama-3b-r1 kev-4b-qwen3" "llama-8b-r4 kev-8b-qwen3"; do set -- $pair
  mkdir -p runs/compare/$1-vs-$2
  for s in v7-dev t4-dev hard-dev; do
    $UV run python -m kev.compare --candidate runs/$1/$s --reference runs/$2/$s --out runs/compare/$1-vs-$2/$s.json > $L/compare-$1-$s.log 2>&1 || log "FAILED compare $1 $s"
  done
done
log "ALL DONE"
