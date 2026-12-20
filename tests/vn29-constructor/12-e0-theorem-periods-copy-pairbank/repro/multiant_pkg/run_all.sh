#!/bin/sh
# Regenerates every number and log in this package. Deterministic; fixed seeds.
set -e
python3 interfere.py    > interfere.log 2>&1
python3 rendezvous.py   > rendezvous.log 2>&1
python3 -c "import rules; open('rules.log','w').write('\n'.join(rules.test_roles())+'\n')"
python3 rules3.py       > rules3.log 2>&1
python3 carry_geo.py    > carry_geo.log 2>&1
python3 design_rules.py > design_rules.log 2>&1
echo "done: interfere.log rendezvous.log rules.log rules3.log carry_geo.log design_rules.log"
echo "outputs: pca_output.txt tables_sobol_morris.txt tables_mi_kmeans.txt rules_rows.json"
