#!/bin/sh
SIM=/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell/clearance_repro/clearance/src/antsim
OUT=/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell/clearance_repro/clearance/out
for spec in "8 200 2000000" "16 200 2000000" "32 200 2000000" "64 200 2000000" "128 200 2000000" "256 200 12000000" "512 60 30000000"; do
  set -- $spec; k=$1; n=$2; cap=$3
  f=$OUT/OPEN_k$k.jsonl; [ -f "$f.done" ] && continue
  : > $f; i=1
  while [ $i -le $n ]; do $SIM --shape cloud --k $k --dens 0.5 --seed $((9000+i)) --cap $cap --stop-streak 400 >> $f; i=$((i+1)); done
  touch "$f.done"; echo "open plane k=$k done"
done
