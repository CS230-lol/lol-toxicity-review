#!/usr/bin/env bash
# A Kev checkout with the Llama port at $KEV_ROOT (default ~/kev-llama), dependencies installed with uv.
#   bash scripts/setup_kev.sh                     # CS230-lol/kev at 15ba532, the commit every Llama run used
#   KEV_FROM_PATCH=1 bash scripts/setup_kev.sh    # jaredpalmer/kev at 051142b + kev-llama-port.patch (same code,
#                                                 # different commit id: experiments/jigsaw/ec2/run_llama.sh wants 15ba532)
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
KEV_ROOT=${KEV_ROOT:-$HOME/kev-llama}
PORT=15ba532ce66cc23ff352d4c64739ec45782ba632 PARENT=051142bf849c2c6ad3f23e17a7b5aea2686d9a91
[ -e "$KEV_ROOT" ] && { echo "$KEV_ROOT exists; set KEV_ROOT to a new folder"; exit 1; }
if [ "${KEV_FROM_PATCH:-}" = 1 ]; then
  git clone -q https://github.com/jaredpalmer/kev "$KEV_ROOT"
  git -C "$KEV_ROOT" checkout -q -b llama-port "$PARENT"
  git -C "$KEV_ROOT" -c user.name=kev-port -c user.email=kev-port@localhost am -q --committer-date-is-author-date "$HERE/kev-llama-port.patch"
else
  git clone -q https://github.com/CS230-lol/kev "$KEV_ROOT"
  git -C "$KEV_ROOT" checkout -q "$PORT"
fi
changed=$(git -C "$KEV_ROOT" diff --name-only "$PARENT" HEAD | tr '\n' ' ')
[ "$changed" = "kev/model.py kev/train.py tests/test_model.py " ] || { echo "unexpected port diff: $changed"; exit 1; }
cd "$KEV_ROOT" && uv sync
echo "Kev Llama port ready at $KEV_ROOT ($(git rev-parse --short HEAD))"
