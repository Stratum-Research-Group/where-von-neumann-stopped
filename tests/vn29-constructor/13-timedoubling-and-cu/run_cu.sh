#!/bin/sh
# Step 2 of 2: the construction unit.  Run after step 1.
#   sh run_cu.sh
# The order matters and the paper's own order of work says so: time doubling
# before anything assembled is run.  CU-0 to CU-2 are tape and organ
# transcription and do not depend on step 1.  CU-3 depends on CU-1.  CU-4 and
# CU-5 depend on TD-5 and refuse to run without it.
set -u
cd "$(dirname "$0")"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)' || {
  echo "python3 >= 3.8 required"; exit 2; }
echo "step 1 status:"
if [ -f results/td5.json ]; then
  python3 -c 'import json;d=json.load(open("results/td5.json"));print("  TD-5 %s (%s)"%(d.get("verdict"),d.get("at")))'
else
  echo "  TD-5 has not been run.  CU-5 will refuse."
fi
echo
for g in cu0_tape cu1_schedule cu2_ops cu3_controller cu4_repro_small cu5_repro_full; do
  t0=$(date +%s)
  python3 "cu/$g.py"
  echo "  wall: $(( $(date +%s) - t0 )) s"
done
echo
echo "NOT BUILT and REFUSED are not failures: they are the gate reporting that the"
echo "organ it tests does not exist yet, which chapter 26 records as a result."
exit 0
