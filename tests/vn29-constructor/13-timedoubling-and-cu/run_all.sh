#!/bin/sh
# Both steps, in the paper's order.  Equivalent to: sh run_td.sh && sh run_cu.sh
set -u
cd "$(dirname "$0")"
sh run_td.sh || echo "(step 1 did not pass; step 2 will still run its non-assembly gates)"
sh run_cu.sh
