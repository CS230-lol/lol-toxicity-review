#!/usr/bin/env bash
# Item 3 queue on one A10G (iris-kev-4b box), then power off. Every step is time-boxed against END (epoch seconds).
#   1. Job 1, 0.8B: speaker-marked CONDA eval, released and Jigsaw-tuned kev-0.8b
#   2. Job 2: kev-0.8b retrained on Jigsaw with only the insult wording changed (only if ec2/INSULT_OK exists)
#   3. Job 1, 4B: Jigsaw-tuned then released kev-4b, each in random-order chunks until its share of the time is up
#   4. comparison tables, shutdown
# Usage (on the box, in tmux): END=<epoch> bash item3_queue.sh
set -uo pipefail
END=${END:?set END to the epoch second by which all GPU work must stop}
PY=${PY:-$HOME/kev/.venv/bin/python}
export KEV_ROOT=${KEV_ROOT:-$HOME/kev} PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
J=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$J/logs"
log() { echo "[$(date '+%F %T %Z')] $*" | tee -a "$J/logs/item3_status"; }
now() { date +%s; }
cap() { local t=$(( $(now) + $1 )); echo $(( t < END ? t : END )); }

cd "$J/conda"
log "start; END $(date -d @"$END")"
for m in jaredpalmer/kev-0.8b CS230-lol/kev-0.8b-jigsaw-toxicity; do
  log "job1 $m"
  $PY kev_conda_spk.py run --model "$m" --until "$(cap 2700)" >> "$J/logs/item3_job1.log" 2>&1 || log "job1 $m FAILED"
done

cd "$J/ec2"
if [ -f INSULT_OK ] && [ $(( $(now) + 4500 + 3600 )) -lt "$END" ]; then
  log "job2 train jigsaw-0.8b-insult2"
  $PY kev_ec2.py train --data data_insult2 --name jigsaw-0.8b-insult2 --init-from jaredpalmer/kev-0.8b \
    >> "$J/logs/item3_job2.log" 2>&1 && log "job2 done" || log "job2 FAILED"
else
  log "job2 skipped (no INSULT_OK or not enough time)"
fi

cd "$J/conda"
half=$(( ( END - $(now) ) / 2 ))
log "job1 4b-jigsaw until $(date -d @$(cap $half))"
$PY kev_conda_spk.py run --model CS230-lol/kev-4b-jigsaw-toxicity --until "$(cap $half)" >> "$J/logs/item3_job1.log" 2>&1 || log "job1 4b-jigsaw FAILED"
log "job1 4b until $(date -d @"$END")"
$PY kev_conda_spk.py run --model jaredpalmer/kev-4b --until "$END" >> "$J/logs/item3_job1.log" 2>&1 || log "job1 4b FAILED"

$PY kev_conda_spk.py compare >> "$J/logs/item3_job1.log" 2>&1 || log "compare FAILED"
log ALL_DONE
sudo shutdown -h now
