"""sw7_budget.py -- is the decline with d an artefact of the fixed step budget?

A shorter budget bites harder in higher d, because more rules need longer to
settle, so a falling settling fraction could be a property of the budget
rather than of the geometry.  This re-runs a few high dimensions at a larger
budget on the SAME rules (the sample is regenerated from the same seed) and
reports how much the settling fraction moves.

    python3 sw7_budget.py "40,50,60,70,80,90,100" 60000 100
"""

import json
import os
import sys
import time

import numpy as np

import swlib as S

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261214


def main():
    dims = [int(v) for v in sys.argv[1].split(",")]
    steps = int(sys.argv[2])
    n = int(sys.argv[3])
    pmax = 5000
    out = []
    for d in dims:
        rng = np.random.default_rng([SEED, d])
        rules = []
        for i in range(n):
            rules.append((S.rand_elem(d, rng), S.rand_elem(d, rng)))
        t0 = time.time()
        hist = {}
        rows = []
        for i, (x0, x1) in enumerate(rules):
            v, r = S.period_verdict(x0, x1, steps, pmax=pmax)
            hist[v["cls"]] = hist.get(v["cls"], 0) + 1
            rows.append({"i": i, "cls": v["cls"], "period": v["period"],
                         "drift": float(r["drift"])})
            if i % 20 == 0:
                print("  d=%d %d/%d %s %.0fs" % (d, i, n, v["cls"],
                                                 time.time() - t0), flush=True)
        settled = sum(1 for r in rows if r["cls"] != "unbounded")
        out.append({"d": d, "n": n, "steps": steps, "pmax": pmax,
                    "hist": hist, "settled": settled, "frac": settled / n})
        print("d=%d at %d steps: settled %d/%d = %.3f (%.0fs)" % (
            d, steps, settled, n, settled / n, time.time() - t0), flush=True)
    with open(os.path.join(HERE, "out_budget_%d.json" % steps), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote out_budget_%d.json" % steps)


if __name__ == "__main__":
    main()
