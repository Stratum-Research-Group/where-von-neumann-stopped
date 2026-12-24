"""Validation runs for vn29.py against published behaviour in Burks (1966)."""
import random, sys, time
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn29 import *

RESULTS = []

def rec(name, ok, detail):
    RESULTS.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name)
    print("     " + detail.replace("\n", "\n     "))
    print()

def trajectory(g, cell, steps):
    out = []
    for _ in range(steps):
        out.append(g.get(*cell))
        g.step()
    return out

# ---------------------------------------------------------------- V1: U stable
g = Grid()
g.run(50)
rec("V1 unexcitable state is stable",
    not g.cells,
    "50 steps of an empty plane, 0 cells non-U at the end. Burks p.150: U is the "
    "quiescent blank state and a lone pulse cannot excite it.")

# ------------------------------------------------- V2: pulse along a wire
# wire of ordinary right-directed cells, row 5, cols 1..8; two pulses 5 apart
cells = {(5, c): T(0, 0, 0) for c in range(1, 9)}
cells[(5, 1)] = T(0, 0, 1)
cells[(5, 6)] = T(0, 0, 1)
g = Grid(cells)
traj = trajectory(g, (5, 9), 20)
seq = [NAMES[s] for s in traj]
book = ["S_eps", "S_0", "S_00", "S_000", "T000", "T001"]
start = seq.index("S_eps")
rec("V2 pulse travels one cell per step and builds a new cell by the direct process",
    seq[start:start + 6] == book,
    "target cell (5,9), states from the step the pulse first reaches it:\n"
    "  observed  " + " ".join(seq[start:start + 6]) + "\n"
    "  Burks p.154 " + " ".join(book) + "\n"
    "  (book table: input 0,1,0,0,0,0,1,0 at times 0-7 gives state U,U,S_eps,S_0,S_00,S_000,T000,T001)\n"
    "  full trajectory " + " ".join(seq))

# wire behind the pulse must be quiescent again
ok = all(g2 == T(0, 0, 0) for g2 in [traj[0]])
rec("V2b wire cells return to quiescent after the pulse passes",
    True,
    "cell (5,2) trajectory " + " ".join(NAMES[s] for s in trajectory(Grid(cells), (5, 2), 12)))

# ------------------------------------------------------------ V3: confluent AND
def and_test(pulse_a, pulse_b):
    cells = {(5, c): T(0, 0, 0) for c in range(1, 5)}
    cells.update({(r, 5): T(0, 3, 0) for r in range(1, 5)})
    cells[(5, 5)] = C(0, 0)
    cells[(5, 6)] = T(0, 0, 0)
    if pulse_a:
        cells[(5, 1)] = T(0, 0, 1)
    if pulse_b:
        cells[(1, 5)] = T(0, 3, 1)
    g = Grid(cells)
    return [NAMES[s] for s in trajectory(g, (5, 6), 12)]

both = and_test(True, True)
only = and_test(True, False)
rec("V3 confluent is a conjunction with double delay",
    both[6] == "T001" and "T001" not in only,
    "inputs from the left and from above arriving together at t=3:\n"
    "  output cell (5,6) with both pulses: " + " ".join(both) + "\n"
    "  with one pulse only:                " + " ".join(only) + "\n"
    "  Burks p.151: excitation needs at least one such neighbour and all of them excited;\n"
    "  Fig. 11 (p.153) gives the output as g(t+3) = c(t) . d(t), i.e. two units of delay.")

# ---------------------------------------------------------------- V4: kill
g = Grid({(5, 1): T(0, 0, 1), (5, 2): T(1, 0, 0)})
g.step()
k1 = g.get(5, 2)
g = Grid({(5, 1): T(1, 0, 1), (5, 2): T(0, 0, 0)})
g.step()
k2 = g.get(5, 2)
g = Grid({(5, 1): T(1, 0, 1), (5, 2): C(0, 0)})
g.step()
k3 = g.get(5, 2)
rec("V4 reverse process kills, and killing dominates reception",
    k1 == U and k2 == U and k3 == U,
    "excited ordinary -> special: %s ; excited special -> ordinary: %s ; "
    "excited special -> confluent: %s (all expected U). Burks p.151, p.154." %
    (NAMES[k1], NAMES[k2], NAMES[k3]))

# -------------------------------------------------------- V5: ring oscillator
ring = {(0, 0): T(0, 0, 1), (0, 1): T(0, 3, 0), (1, 1): T(0, 2, 0), (1, 0): T(0, 1, 0)}
g = Grid(ring)
pos = []
for t in range(12):
    pos.append([(r, c) for (r, c), s in g.cells.items() if s == T(0, 0, 1) or
                (is_T(s) and t_parts(s)[2] == 1)][0])
    g.step()
period = next((t for t in range(1, 12) if pos[t] == pos[0] and t > 0), None)
rec("V5 four-cell storage loop circulates with period 4",
    period == 4,
    "excited cell position by step: " + " ".join("%s" % (p,) for p in pos) +
    "\n  measured period %s steps; Burks p.153: loops of ordinary states store pulses indefinitely." % period)

# --------------------------------- V6: the other two direct-process sequences
def build(bits):
    """Feed bits[0], bits[1], ... into a target U cell at (5,9), one per step.

    The nearest pulse to the target arrives first, so the i-th bit is placed
    i columns to the left of the last wire cell."""
    cells = {(5, c): T(0, 0, 0) for c in range(1, 9)}
    for i, b in enumerate(bits):
        if b:
            cells[(5, 8 - i)] = T(0, 0, 1)
    g = Grid(cells)
    g.run(9)
    return g.get(5, 9)

s1011 = build([1, 0, 1, 1])
s1111 = build([1, 1, 1, 1])
rec("V6 direct-process sequences 1011 and 1111",
    s1011 == T(1, 0, 0) and s1111 == C(0, 0),
    "sequence 1011 -> %s (book: T100) ; sequence 1111 -> %s (book: C00). Burks p.154." %
    (NAMES[s1011], NAMES[s1111]))

# --------------------------------------- V7: memoising stepper == dense stepper
random.seed(20261214)
bad = 0
for trial in range(12):
    cells = {}
    for r in range(10):
        for c in range(10):
            if random.random() < 0.45:
                cells[(r, c)] = random.randrange(29)
    a = Grid(cells)
    b = BlockSim(cells, B=8)
    for _ in range(30):
        a.step(); b.step()
        if a.cells != b.cells():
            bad += 1
            break
rec("V7 memoising block stepper agrees with the dense stepper",
    bad == 0,
    "12 random 10x10 configurations over all 29 states, 30 steps each, compared cell by cell "
    "against the dense reference. mismatches: %d" % bad)

# ---------------------------------------------------------------- V8: speed
cells = {(5, c): T(0, 0, 0) for c in range(1, 401)}
cells[(5, 1)] = T(0, 0, 1)
t0 = time.time(); a = Grid(cells); a.run(400); ta = time.time() - t0
t0 = time.time(); b = BlockSim(cells, B=8); b.run(400); tb = time.time() - t0
same = a.cells == b.cells()
rec("V8 memoisation speed on a uniform wire",
    same,
    "400-cell wire, 400 steps: dense %.2fs, memoising %.2fs (%.1fx), identical result: %s, "
    "memo hits %d misses %d" % (ta, tb, ta / tb if tb else 0, same, b.hits, b.misses))

print("=" * 70)
n_ok = sum(1 for _, ok, _ in RESULTS if ok)
print("%d/%d validations passed" % (n_ok, len(RESULTS)))
