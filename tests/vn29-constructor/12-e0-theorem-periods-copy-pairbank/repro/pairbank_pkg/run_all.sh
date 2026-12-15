#!/bin/sh
# regenerates every log and table in this package
set -e
python3 pairread.py  > /dev/null
python3 pairroute.py > /dev/null
python3 toolkit.py   > /dev/null
python3 approach.py  > /dev/null
python3 dualbank.py  > /dev/null
echo "pairread.log pairroute.log pca_output.txt tables_sobol_morris.txt tables_mi_kmeans.txt approach.log dualbank.log pairread_rows.json written"
