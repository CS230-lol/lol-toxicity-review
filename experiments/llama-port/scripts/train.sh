#!/usr/bin/env bash
# The port's training chain (logs/chain.sh as run on 2026-11-30, with paths made portable): Phase 2 gates (Qwen and
# Llama-3.2-1B smoke runs, a 1B overfit check, 50-step 3B and 8B probes), then R1 (3B, lr 5e-5), R3 (3B, lr 1e-4) and
# R4 (8B), each scored on decision-v7 dev. Stops at the first failure. One L40S (g6e.2xlarge): about 4 h.
# Needs: $KEV_ROOT from scripts/setup_kev.sh, an HF token with access to the gated meta-llama bases (HF_TOKEN, or
# $KEV_ROOT/.env), uv. Outputs go to $KEV_ROOT/runs and $KEV_ROOT/logs, as in the original.
set -euo pipefail
KEV_ROOT=${KEV_ROOT:-$HOME/kev-llama}
cd "$KEV_ROOT"; [ -f .env ] && { set -a; . ./.env; set +a; }; export KEV_DTYPE=fp32
UV=${UV:-uv}; L=logs; S=$L/status.txt; mkdir -p $L
B1=meta-llama/Llama-3.2-1B R1V=4e20de362430cd3b72f300e6b0f18e50e7166e08
B3=meta-llama/Llama-3.2-3B R3V=13afe5124825b4f3751f836b40dafda64c1ed062
B8=meta-llama/Llama-3.1-8B R8V=d04e592bb4f6aa9cfee91e2e20afa771667e1d4b
step() { echo "$(date -u +%FT%TZ) start $1" >> $S; }
done_() { echo "$(date -u +%FT%TZ) done  $1" >> $S; }
trap 'echo "$(date -u +%FT%TZ) FAILED (line $LINENO)" >> $S' ERR
COMMON="--dtype bf16 --checkpointing 1 --p_none_pair 0.25 --special_embeddings 1 --device cuda"

step smoke-qwen;  $UV run python -m kev.train --n_per_source 40 --accum 4 --device cuda --out runs/smoke-ec2 > $L/smoke.log 2>&1; done_ smoke-qwen
step smoke-llama; $UV run python -m kev.train --base $B1 --base_revision $R1V --n_per_source 40 --accum 4 --special_embeddings 1 --device cuda --out runs/llama-smoke > $L/llama-smoke.log 2>&1
$UV run python -m kev.benchmark --run runs/llama-smoke --suite evals/smoke-v1 --out runs/llama-smoke/dev >> $L/llama-smoke.log 2>&1; done_ smoke-llama
step overfit; $UV run python -m kev.train --suite evals/smoke-v1 --base $B1 --base_revision $R1V --epochs 30 --lr 2e-4 --special_embeddings 1 --device cuda --out runs/llama-overfit > $L/overfit.log 2>&1
$UV run python -m kev.benchmark --run runs/llama-overfit --suite evals/smoke-v1 --split train --out runs/llama-overfit/train >> $L/overfit.log 2>&1
python3 -c "import json,sys; a=json.load(open('runs/llama-overfit/train/report.json'))['clean']['acc']; print('overfit train acc', a); sys.exit(a < 0.9)" >> $S; done_ overfit

step probe-3b; $UV run python -m kev.train --suite evals/v7/decision-v7 --base $B3 --base_revision $R3V --epochs 2 --lr 5e-5 --batch 4 --accum 2 $COMMON --max_steps 50 --out runs/probe-3b > $L/probe-3b.log 2>&1; done_ probe-3b
step probe-8b-fp32
if $UV run python -m kev.train --suite evals/v7/decision-v7 --base $B8 --base_revision $R8V --epochs 2 --lr 5e-5 --batch 2 --accum 4 $COMMON --max_steps 50 --out runs/probe-8b > $L/probe-8b.log 2>&1; then W8=fp32
else W8=bf16; rm -rf runs/probe-8b; $UV run python -m kev.train --suite evals/v7/decision-v7 --base $B8 --base_revision $R8V --epochs 2 --lr 5e-5 --batch 2 --accum 4 $COMMON --weights_dtype bf16 --max_steps 50 --out runs/probe-8b > $L/probe-8b-bf16.log 2>&1; fi
echo "8B weights: $W8" >> $S; done_ probe-8b

train() { local name=$1 base=$2 rev=$3; shift 3
  step $name; $UV run python -m kev.train --suite evals/v7/decision-v7 --base $base --base_revision $rev --epochs 2 $COMMON "$@" --out runs/$name > $L/$name.log 2>&1
  $UV run python -m kev.benchmark --run runs/$name --suite evals/v7/decision-v7 --out runs/$name/v7-dev >> $L/$name.log 2>&1
  python3 -c "import json; print('$name v7 dev acc', json.load(open('runs/$name/v7-dev/report.json'))['clean']['acc'])" >> $S; done_ $name; }
train llama-3b-r1 $B3 $R3V --lr 5e-5 --batch 4 --accum 2
train llama-3b-r3 $B3 $R3V --lr 1e-4 --batch 4 --accum 2
train llama-8b-r4 $B8 $R8V --lr 5e-5 --batch 2 --accum 4 --weights_dtype $W8
echo "$(date -u +%FT%TZ) ALL DONE" >> $S
