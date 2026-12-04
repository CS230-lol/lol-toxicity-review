#!/usr/bin/env bash
# Kev-on-CONDA fine-tune and transfer evals on Modal. Nothing runs unless you name a step:
#
#   ./launch.sh preflight                 local checks, launcher pin, HF revisions, Modal login, HF secret   (free)
#   ./launch.sh validate 4b|08b           Kev's tokenizer check of the CONDA partitions on Modal CPU        (cents)
#   ./launch.sh train 4b|08b [notok]      the fine-tune, detached; log in $KM_DIR/logs/                     (4b ~3 h, ~$13; 6 h cap)
#   ./launch.sh eval-conda RUN            full CONDA test (Table 2 metrics + toxic), spawned on Modal      (4B about $1.5–2.5)
#   ./launch.sh eval-transfer RUN [SET..] transfer sets, each spawned (default: jigsaw, gametox, lol conda-q)  (4B $0.1–1 each)
#   ./launch.sh collect                   pull and score every spawned eval that has finished; lists the rest   (free)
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
KM_DIR=${KM_DIR:-$HERE}                                # directory that holds kev_modal.py; runs/ and logs/ land here
DATA=${DATA:-$HERE/data}                               # output of make_conda_kev.py / make_transfer_sets.py
SCORES=${SCORES:-$DATA/scores}
TAG=${TAG:-v1}                                        # bump for a re-run: names on the volume are immutable
TRAIN_GPU=${TRAIN_GPU:-H100}
TRAIN_TIMEOUT=${TRAIN_TIMEOUT:-21600}                 # 6 h for an expected ~3 h: a LoRA run saves nothing if the cap hits mid-epoch,
                                                      # and the worst case (~$26 with CPU and memory) stays inside Modal's monthly credit
EVAL_GPU=${EVAL_GPU:-L40S}
EVAL_TIMEOUT=${EVAL_TIMEOUT:-10800}                   # the CONDA test (47,700 questions) can outrun run_evaluate's default 1 h
TRANSFER_TIMEOUT=${TRANSFER_TIMEOUT:-3600}            # a transfer set takes under ~30 min; the cap only bounds what a hung eval can bill
EVALS=${EVALS:-$KM_DIR/logs/evals.tsv}                # one line per spawned eval, every TAG (name, run, data dir, conda|transfer, app id)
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

hub_pin_ok() {  # a released Kev must still be at the Hub revision the fine-tunes started from (train checks the same)
  local size
  case "$1" in jaredpalmer/kev-4b) size=4b ;; jaredpalmer/kev-0.8b) size=08b ;; *) return 0 ;; esac
  set -- $(init_for "$size")
  [ "$(hf_sha "$1")" = "$2" ] || { echo "refusing: $1 is no longer at $2 on the Hub, or the Hub didn't answer"; return 1; }
}

evaluate_one() {  # run, data dir, eval name, conda|transfer, timeout -> spawned on Modal and listed in $EVALS for collect
  # --spawn: the client uploads the set, spawns the eval and exits, so a network error on this machine can't cancel it
  # (a client that died while waiting killed kev4b-conda-v1's scoring). The reports stay on the volume until collect pulls them.
  cd "$KM_DIR" && mkdir -p logs
  if [ -f "$EVALS" ] && awk -F'\t' -v n="$3" '$1 == n {f = 1} END {exit !f}' "$EVALS"; then
    echo "already launched: $3 (listed in $EVALS)"; return 0
  fi
  local log="logs/$3.launch.log" app
  if [ -f "$log" ] && grep -q '^spawned ' "$log"; then
    # an earlier launch spawned the eval but was killed before it got to the manifest: record it, don't launch it again
    echo "recording $3: an earlier launch spawned it (see $KM_DIR/$log) but stopped before listing it"
  else
    hub_pin_ok "$1" || return 1
    [ ! -f "$log" ] || mv "$log" "logs/$3.launch.$(date +%Y%m%d-%H%M%S).log"   # keep a failed attempt's log
    "${MODAL[@]}" run --detach kev_modal.py::evaluate --data "$2" --name "$3" --run "$1" --gpu "$EVAL_GPU" \
      --timeout "$5" --spawn < /dev/null > "$log" 2>&1 || echo "warning: modal exited with status $? for $3"
    if ! grep -q '^spawned ' "$log"; then
      echo "NOT launched: $3. The end of $KM_DIR/$log:"; tail -3 "$log"
      if grep -q '^uploaded \|already exists on the volume' "$log"; then
        echo "the name is used up on the volume: relaunch it under a new TAG (e.g. TAG=v2)"
      fi
      return 1
    fi
  fi
  mv "$log" "logs/$3.log"
  app=$(grep -oE 'ap-[A-Za-z0-9]+' "logs/$3.log" | head -1 || true)
  printf '%s\t%s\t%s\t%s\t%s\n' "$3" "$1" "$2" "$4" "$app" >> "$EVALS"
  echo "spawned $3 (app ${app:-?})"
}

eval_conda() { evaluate_one "$1" "$DATA/conda/test" "eval-conda-$(slug "$1")-$TAG" conda "$EVAL_TIMEOUT"; }

eval_transfer() {  # conda-conda-q repeats eval-conda's toxic and intent questions: add it only for a model you don't run eval-conda on
  local run=$1; shift
  local sets=("$@") failed=() s; [ ${#sets[@]} -gt 0 ] || sets=(jigsaw-conda-q gametox-conda-q lol-conda-q)
  for s in "${sets[@]}"; do
    if [ -d "$DATA/transfer/$s" ]; then
      evaluate_one "$run" "$DATA/transfer/$s" "eval-$s-$(slug "$run")-$TAG" transfer "$TRANSFER_TIMEOUT" || failed+=("$s")
    else echo "no transfer set $DATA/transfer/$s"; failed+=("$s"); fi
  done
  [ ${#failed[@]} -eq 0 ] || { echo "not launched for $run: ${failed[*]}"; return 1; }
}

app_states() {  # "<app id> <state>" for every app Modal still lists (stopped apps drop off the list after a while)
  "${MODAL[@]}" app list --json < /dev/null 2>/dev/null \
    | python3 -I -c 'import json, sys; [print(a["app_id"], a["state"].replace(" ", "_")) for a in json.load(sys.stdin)]'
}

on_volume() {  # eval name -> "yes" if /<name>/result.json is on the volume (run_evaluate writes it last), else "no"
  local listing
  listing=$("${MODAL[@]}" volume ls kev-finetune-runs "/$1" --json < /dev/null 2>/dev/null) || return 1
  python3 -I -c 'import json, sys; print("yes" if any(e["filename"] == sys.argv[2] + "/result.json" for e in json.loads(sys.argv[1])) else "no")' "$listing" "$1"
}

score_one() {  # rows.json, set dir, conda|transfer, model -> $SCORES/<model>__<set>.json and .preds.jsonl
  if [ "$3" = conda ]; then python3 -I "$HERE/score_kev.py" "$1" "$2" --conda --model "$4" --out "$SCORES" < /dev/null
  else python3 -I "$HERE/score_kev.py" "$1" "$2" --model "$4" --out "$SCORES" < /dev/null; fi
}

collect() {  # pull and score each eval in $EVALS that has finished on Modal; say which are still pending or failed. Rerunnable.
  [ -s "$EVALS" ] || { echo "no evals launched yet ($EVALS is missing or empty)"; exit 1; }
  cd "$KM_DIR"
  local manifest current apps listed=1 name run dir mode app state finished sname stem rows scored=0 pending=0 failed=0
  # The manifest is read before the app list, so every eval in it was launched before the list was taken. A later line
  # for the same run and set (a relaunch under a new TAG) supersedes an earlier one: both would write the same score file.
  manifest=$(cat "$EVALS")
  current=$(awk -F'\t' '{last[$2 "\t" $3] = $1} END {for (k in last) print last[k]}' <<< "$manifest")
  apps=$(app_states) || { apps=""; listed=0; }
  while IFS=$'\t' read -r name run dir mode app <&3; do
    grep -qxF "$name" <<< "$current" || continue
    rows="runs/$name/development/rows.json"
    if [ ! -f "runs/$name/result.json" ] || [ ! -s "$rows" ]; then   # download_run renames result.json into place last
      [ -n "$app" ] || app=$(grep -oE 'ap-[A-Za-z0-9]+' "logs/$name.log" 2>/dev/null | head -1 || true)
      state=$(awk -v a="$app" '$1 == a {print $2}' <<< "$apps")
      if [ "$listed" = 1 ] && [ -n "$state" ] && [[ "$state" != stopped* ]]; then
        echo "running $name (app $app, $state)"; pending=$((pending + 1)); continue
      fi
      if ! finished=$(on_volume "$name"); then
        echo "unknown $name: can't list it on the volume"; pending=$((pending + 1)); continue
      fi
      if [ "$finished" != yes ]; then
        if [ "$listed" = 1 ]; then
          echo "FAILED  $name: app ${app:-?} stopped (${state:-no longer listed}) without result.json. Relaunch it under a new TAG (e.g. TAG=v2); collect reads every TAG"
          failed=$((failed + 1))
        else
          echo "unknown $name: no result.json yet, and the app list didn't load"; pending=$((pending + 1))
        fi
        continue
      fi
      if ! { pull "$name" < /dev/null > "logs/pull-$name.log" 2>&1 && [ -f "runs/$name/result.json" ] && [ -s "$rows" ]; }; then
        echo "retry   $name: the pull failed or came back incomplete (see $KM_DIR/logs/pull-$name.log)"; pending=$((pending + 1)); continue
      fi
    fi
    if [ "$mode" = conda ]; then sname=conda-full; else sname=$(basename "$dir"); fi
    stem="$SCORES/${run//\//__}__$sname"
    if [ ! "$stem.json" -nt "$rows" ]; then
      score_one "$rows" "$dir" "$mode" "$run" || { echo "FAILED  $name: score_kev.py failed"; failed=$((failed + 1)); continue; }
    fi
    scored=$((scored + 1))
  done 3<<< "$manifest"
  echo "== $scored scored, $pending pending, $failed failed; scores in $SCORES"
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
  collect) collect ;;
  pull) pull "${1:?run name}" ;;
  regression) regression "${1:?run name}" ;;
  *) sed -n '2,16p' "$0"; exit 2 ;;
esac
