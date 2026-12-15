"""How far the box actually gets, measured rather than asserted.

Three measurements, all on the Figure 12 configuration or a replication of it:

  1. the growing channel, run for a fixed number of steps, timed;
  2. the same, replicated side by side to make the structure wide, timed;
  3. the extrapolation to a machine of the size the literature reports for the
     nearest working constructor (Nobili and Pesavento, 6,329 cells, period
     6.34e10), stated as a wall-clock figure at the measured rate.

Run: python3 measure.py
"""
import sys, time
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

BASE = {(0, 0): T(0, 0, 0), (0, 1): C(1, 0), (0, 2): T(0, 0, 0),
        (1, 0): T(0, 1, 0), (1, 1): T(0, 2, 0)}

def replicate(n, gap=40):
    cells = {}
    for k in range(n):
        for (r, c), s in BASE.items():
            cells[(r, c + k * gap)] = s
    return cells

def timed(cells, steps, engine):
    t0 = time.time()
    if engine == "dense":
        g = Grid(cells); g.run(steps); n = len(g.cells)
    else:
        g = BlockSim(cells, B=8); g.run(steps); n = len(g.cells())
    return time.time() - t0, n

def main():
    print("figure 12 channel, growing")
    print("%-8s %-8s %-8s %10s %10s %14s" % ("copies", "steps", "engine", "sec", "live", "cell-steps/s"))
    rows = []
    for copies in (1, 10, 50):
        for steps in (500, 2000):
            for engine in ("dense", "block"):
                sec, n = timed(replicate(copies), steps, engine)
                rate = steps * max(n, 1) / sec
                rows.append((copies, steps, engine, sec, n, rate))
                print("%-8d %-8d %-8s %10.2f %10d %14.3e" % (copies, steps, engine, sec, n, rate))
    best = max(r[5] for r in rows)
    print()
    print("best measured cell-steps/s: %.3e" % best)
    cells, steps = 6329, 6.34e10
    need = cells * steps
    print("a %d-cell machine for %.2e steps is %.3e cell-steps" % (cells, steps, need))
    print("at the best measured rate that is %.3e seconds = %.1f years"
          % (need / best, need / best / 3.15e7))
    print()
    print("Read that figure as an upper bound on what THIS implementation needs, not")
    print("as a proof that the run is out of reach. A hashlife-family algorithm with")
    print("time doubling collapses the empty regions the offspring grows into, and")
    print("that is where most of the work above goes. No correct time-doubling")
    print("implementation was finished here, so the figure stands as measured and")
    print("the gain from time doubling is unquantified.")

if __name__ == "__main__":
    main()
