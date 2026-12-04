#!/usr/bin/env bash
# 0.8b then 4b; 4b runs only if 0.8b succeeded
set -eo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
KEV_ROOT=${KEV_ROOT:-$HOME/kev}
VENV=${VENV:-$KEV_ROOT/.venv}
# shellcheck disable=SC1091
source "$VENV/bin/activate"
export KEV_ROOT
cd "$HERE"
mkdir -p logs
python kev_ec2.py train --data data --name jigsaw-0.8b --init-from jaredpalmer/kev-0.8b 2>&1 | tee logs/jigsaw-0.8b.log
python kev_ec2.py train --data data --name jigsaw-4b --init-from jaredpalmer/kev-4b 2>&1 | tee logs/jigsaw-4b.log
echo ALL_DONE | tee logs/status