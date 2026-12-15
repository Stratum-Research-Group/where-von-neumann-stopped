#!/bin/sh
# usage: sh run_campaign.sh BUDGET_SECONDS cellsfile
BUDGET=${1:-100}; CELLS=${2:-cells2.txt}
SIM=/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell/clearance_repro/clearance/src/antsim
OUT=/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell/clearance_repro/clearance/out
START=$(date +%s)
while read k m n cap; do
  now=$(date +%s); [ $((now-START)) -ge $BUDGET ] && { echo "budget reached"; exit 0; }
  f=$OUT/T_k${k}_m${m}.jsonl
  [ -f "$f.done" ] && continue
  S=$((2*k+2*m))
  : > $f
  i=1
  while [ $i -le $n ]; do
    $SIM --shape toruscloud --k $k --torus $S --dens 0.5 --seed $((9000+i)) --cap $cap --stop-streak 400 >> $f
    i=$((i+1))
  done
  touch "$f.done"
  echo "done k=$k m=$m"
done < $CELLS
echo "all cells done"
