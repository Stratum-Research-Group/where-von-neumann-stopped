#!/bin/sh
# Step 1 of 2: time doubling.  Run this first.
#   sh run_td.sh
# Every gate prints GATE <id>: PASS / FAIL.  Exit code is non-zero if any gate
# failed.  Results land in results/.
set -u
cd "$(dirname "$0")"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)' || {
  echo "python3 >= 3.8 required"; exit 2; }
rc=0
for g in td0_corpus td1_exact td2_empty td3_window td4_context td5_throughput td6_composition; do
  t0=$(date +%s)
  python3 "td/$g.py" || rc=1
  echo "  wall: $(( $(date +%s) - t0 )) s"
done
echo
if [ "$rc" -eq 0 ]; then
  echo "STEP 1 (time doubling): all gates passed."
  echo "Step 2 (CU) may now be run.  Nothing assembled may be run before this point."
else
  echo "STEP 1 (time doubling): at least one gate failed.  Do not start step 2's"
  echo "assembly gates (CU-4, CU-5): they are gated on TD-5 passing."
fi
exit "$rc"
