"""Further validation: class separation, ordinary->special conversion,
a periodic pulser that constructs, and the memoising stepper at scale."""
import sys, time
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn29 import *

R = []
def rec(name, ok, detail):
    R.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name)
    print("     " + detail.replace("\n", "\n     ")); print()

# V9 class separation: an ordinary pulse does not excite a special cell
g = Grid({(5, 1): T(0, 1, 1), (5, 2): T(1, 0, 0), (5, 3): T(1, 0, 0)})
g.run(4)
rec("V9 ordinary stimuli do not excite special transmission states",
    g.get(5, 2) == T(1, 0, 0) and g.get(5, 3) == T(1, 0, 0),
    "excited ordinary cell pointing north, sitting beside a special wire pointing east: "
    "%s %s (both expected T100, untouched).\n  Burks p.150: a transmission state is excited "
    "only by a state of the same class.\n  Note that an ordinary pulse aimed AT a special cell "
    "kills it rather than exciting it (V4), so class separation can only be observed off-axis." %
    (NAMES[g.get(5, 2)], NAMES[g.get(5, 3)]))

# V10 confluent converts an ordinary stimulus into a special one
cells = {(5, 1): T(0, 0, 1), (5, 2): T(0, 0, 0), (5, 3): T(0, 0, 0),
         (5, 4): C(0, 0), (5, 5): T(1, 0, 0), (5, 6): T(1, 0, 0)}
g = Grid(cells)
traj = [NAMES[s] for s in [ (g.step(), g.get(5,5))[1] for _ in range(10)]]
g2 = Grid(cells); g2.run(6)
rec("V10 confluent converts an ordinary stimulus into a special stimulus",
    traj[4] == "T101" and traj[5] == "T100",
    "special cell east of the confluent, states after each step: " + " ".join(traj) +
    "\n  Burks p.152: the confluent states perform 'conversion of ordinary stimuli into special stimuli'.")

# V11 periodic pulser driving construction: a four-cell ring feeding a confluent
ring = {(0, 0): T(0, 0, 1), (0, 1): C(0, 0), (1, 1): T(0, 2, 0), (1, 0): T(0, 1, 0),
        (0, 2): T(0, 0, 0), (0, 3): T(0, 0, 0)}
g = Grid(ring)
growth = []
for t in range(41):
    growth.append(len(g.cells))
    g.step()
rec("V11 a periodic pulser keeps constructing",
    growth[40] > growth[0],
    "four-cell ring (period 4, V5) feeding a confluent, which branches one pulse "
    "per lap into a wire ending in U.\n  live cells at t=0,10,20,30,40: %d, %d, %d, %d, %d" %
    (growth[0], growth[10], growth[20], growth[30], growth[40]) +
    "\n  new cells appear at a measured rate of %.2f per step" % ((growth[40]-growth[0])/40.0))

# V12 memoising stepper at scale, on the pulser, over 60 steps across many blocks
a = Grid(ring); b = BlockSim(ring, B=8)
ok = True
for t in range(60):
    a.step(); b.step()
    if a.cells != b.cells():
        ok = False
        print("  divergence at step", t); break
rec("V12 memoising stepper tracks a growing construction across many blocks",
    ok, "same configuration, 60 steps, 8x8 blocks: %d live cells, identical to dense: %s "
    "(memo hits %d, misses %d)" % (len(a.cells), ok, b.hits, b.misses))

print("="*70)
print("%d/%d passed" % (sum(1 for _, o in R if o), len(R)))
