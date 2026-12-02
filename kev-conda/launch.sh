#!/usr/bin/env bash
# Kev-on-CONDA fine-tune and transfer evals on Modal. Nothing runs unless you name a step:
#
#   ./launch.sh preflight                 local checks, launcher pin, HF revisions, Modal login, HF secret   (free)
#   ./launch.sh validate 4b|08b           Kev's tokenizer check of the CONDA partitions on Modal CPU        (cents)
#   ./launch.sh train 4b|08b [notok]      the fine-tune, detached; log in $KM_DIR/logs/                     (4b ~3 h, ~$13; 6 h cap)
#   ./launch.sh eval-conda RUN            full CONDA test (Table 2 metrics + toxic), then scores it locally  (~$1)
#   ./launch.sh eval-transfer RUN [SET..] transfer sets (default: the four conda-q sets), then scores them   (~$0.5 each)
#   ./launch.sh pull NAME                 download a finished run's reports into $KM_DIR/runs/NAME
#   ./launch.sh regression NAME           the forgetting check alone, for a run whose job stopped before it (~15 min, ~$1)
#
# RUN is a run name on the Modal volume (e.g. kev4b-conda-v1) or a Hub id (jaredpalmer/kev-4b, CS230-lol/...).
# Private CS230-lol models need KEV_HF_SECRET=<Modal secret holding HF_TOKEN> in the environment.
# Why the two Nov 10 launches failed: a "." in --name (only letters, digits, - and _ are allowed), and the modal command
# kept in a zsh string variable, which zsh passes as one word. MODAL below is an array, so that can't happen.
set -euo pipefail

MODAL=(uvx --from modal==1.6.3 modal)
HERE=$(cd "$(dirname "$0")" && pwd)
KM_DIR=${KM_DIR:-$HOME/code/cs230/transfer}           # kev_modal.py; runs/ and logs/ land here
DATA=${DATA:-$HOME/code/cs230/data/kev-conda}         # output of make_conda_kev.py / make_transfer_sets.py
SCORES=${SCORES:-$DATA/scores}
TAG=${TAG:-v1}                                        # bump for a re-run: names on the volume are immutable
TRAIN_GPU=${TRAIN_GPU:-H100}
TRAIN_TIMEOUT=${TRAIN_TIMEOUT:-21600}                 # 6 h for an expected ~3 h: a LoRA run saves nothing if the cap hits mid-epoch,
                                                      # and the worst case (~$26 with CPU and memory) stays inside Modal's monthly credit
EVAL_GPU=${EVAL_GPU:-L40S}
EVAL_TIMEOUT=${EVAL_TIMEOUT:-10800}                   # the CONDA test (47,700 questions) can outrun run_evaluate's default 1 h
KEV_REF_EXPECTED=fc4a17e194bca35a48c57211392ec49ea54a94ac   # the Kev commit the Jigsaw and LoL fine-tunes used
export KEV_HF_SECRET=${KEV_HF_SECRET:-}

init_for() {  # size -> released checkpoint and the revision the other fine-tunes started from
  case "$1" in
    4b)  echo "jaredpalmer/kev-4b 6cfce5c2fa4b4bd64026336ab649c5ca78857d52" ;;
    08b) echo "jaredpalmer/kev-0.8b bf75a6a8848ea6960ff2ed108d9ed44c2941174f" ;;
    *)   echo "size must be 4b or 08b" >&2; exit 2 ;;
  esac
}

slug() { echo "$1" | tr 'A-Z' 'a-z' | sed -E 's#[^a-z0-9_-]+#-#g; s#^-+##' | cut -c1-48; }

hf_sha() { curl -s --max-time 15 "https://huggingface.co/api/models/$1" | python3 -I -c "import json,sys; print(json.load(sys.stdin).get('sha'))"; }

preflight() {
  echo "== local checks"; python3 -I "$HERE/check_prep.py" | tail -1
  echo "== launcher"; test -f "$KM_DIR/kev_modal.py" || { echo "missing $KM_DIR/kev_modal.py"; exit 1; }
  grep -q "\"KEV_REF\": \"$KEV_REF_EXPECTED\"" "$KM_DIR/kev_modal.py" && echo "kev_modal.py pins Kev $KEV_REF_EXPECTED (same as Jigsaw/LoL)" \
    || echo "WARNING: kev_modal.py pins a different KEV_REF than the Jigsaw/LoL fine-tunes"
  echo "== released checkpoints on the Hub"
  for s in 4b 08b; do set -- $(init_for $s); got=$(hf_sha "$1"); [ "$got" = "$2" ] && echo "$1 at $got (same as the other fine-tunes)" || echo "WARNING: $1 is now $got, expected $2"; done
  echo "== Modal"; "${MODAL[@]}" profile current
  if "${MODAL[@]}" secret list 2>/dev/null | grep -qiE "hugging|hf"; then echo "an HF secret exists; export KEV_HF_SECRET=<its name> before evaluating private CS230-lol models"
  else echo "no HF secret found: private CS230-lol models can't be loaded. Create one: ${MODAL[*]} secret create huggingface-secret HF_TOKEN=hf_..."; fi
  [ -n "$KEV_HF_SECRET" ] && echo "KEV_HF_SECRET=$KEV_HF_SECRET" || true
}

validate() {
  set -- $(init_for "$1")
  cd "$KM_DIR" && "${MODAL[@]}" run kev_modal.py::validate --data "$DATA/conda" --init-from "$1"
}

train() {
  local size=$1 variant=${2:-} data name
  set -- $(init_for "$size")
  data=$DATA/conda; name="kev${size}-conda-${TAG}"
  if [ "$variant" = "notok" ]; then data=$DATA/conda-notok; name="kev${size}-conda-notok-${TAG}"; fi
  [ "$(hf_sha "$1")" = "$2" ] || { echo "refusing: $1 is no longer at $2 on the Hub (results would not match the other fine-tunes)"; exit 1; }
  echo "training $name from $1 on $data ($TRAIN_GPU, timeout ${TRAIN_TIMEOUT}s)"
  cd "$KM_DIR" && mkdir -p logs
  # --spawn: the client uploads, spawns the run and exits, so a network error on this machine can't cancel it
  # (a client that died while waiting killed kev4b-conda-v1's scoring). Logs and reports stay on Modal until pulled.
  nohup "${MODAL[@]}" run --detach kev_modal.py::train --data "$data" --name "$name" --init-from "$1" \
    --epochs 1 --lr 2e-5 --replay 2000 --gpu "$TRAIN_GPU" --timeout "$TRAIN_TIMEOUT" --spawn > "logs/train-$name.log" 2>&1 &
  echo "started (pid $!); the app id is in $KM_DIR/logs/train-$name.log. Follow: ${MODAL[*]} app logs <ap-id>"
  echo "when the app shows stopped in '${MODAL[*]} app list': ./launch.sh pull $name (reports land in $KM_DIR/runs/$name/)"
}

evaluate_one() {  # run, data dir, eval name -> runs/<name>/development/rows.json
  # --detach: if this shell dies, the remote eval still finishes; then ./launch.sh pull NAME and run score_kev.py by hand
  cd "$KM_DIR" && mkdir -p logs
  "${MODAL[@]}" run --detach kev_modal.py::evaluate --data "$2" --name "$3" --run "$1" --gpu "$EVAL_GPU" --timeout "$EVAL_TIMEOUT" 2>&1 | tee "logs/$3.log"
}

eval_conda() {
  local run=$1 name; name="eval-conda-$(slug "$run")-$TAG"
  evaluate_one "$run" "$DATA/conda/test" "$name"
  python3 -I "$HERE/score_kev.py" "$KM_DIR/runs/$name/development/rows.json" "$DATA/conda/test" --conda --model "$run" --out "$SCORES"
}

eval_transfer() {
  local run=$1; shift
  local sets=("$@"); [ ${#sets[@]} -gt 0 ] || sets=(conda-conda-q jigsaw-conda-q gametox-conda-q lol-conda-q)
  for s in "${sets[@]}"; do
    local name; name="eval-$s-$(slug "$run")-$TAG"
    evaluate_one "$run" "$DATA/transfer/$s" "$name"
    python3 -I "$HERE/score_kev.py" "$KM_DIR/runs/$name/development/rows.json" "$DATA/transfer/$s" --model "$run" --out "$SCORES"
  done
}

pull() { cd "$KM_DIR" && "${MODAL[@]}" run kev_modal.py::pull --name "$1"; }

regression() {  # run_train's forgetting check for a run whose job stopped before it; spawned like train, pull when it stops
  cd "$KM_DIR" && mkdir -p logs
  nohup "${MODAL[@]}" run --detach kev_modal.py::regression --name "$1" --gpu "$TRAIN_GPU" > "logs/regression-$1.log" 2>&1 &
  echo "started (pid $!); the app id is in $KM_DIR/logs/regression-$1.log"
  echo "when '${MODAL[*]} app list' shows it stopped: ./launch.sh pull $1"
}

step=${1:-}; [ $# -gt 0 ] && shift
case "$step" in
  preflight) preflight ;;
  validate) validate "${1:?size: 4b or 08b}" ;;
  train) train "${1:?size: 4b or 08b}" "${2:-}" ;;
  eval-conda) eval_conda "${1:?run name or Hub id}" ;;
  eval-transfer) eval_transfer "${1:?run name or Hub id}" "${@:2}" ;;
  pull) pull "${1:?run name}" ;;
  regression) regression "${1:?run name}" ;;
  *) sed -n '2,16p' "$0"; exit 2 ;;
esac
