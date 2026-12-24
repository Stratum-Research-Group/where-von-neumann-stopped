#!/usr/bin/env python3
"""REG-4 / REG-5 -- which side of the 2x2 ring-vs-hold register a clocked T1xx killer
can clear it from, and whether that killer works on the real scanner grid.

A clocked killer is a class-1 transmission cell whose excited state is re-written
every step. When the clock stops the cell decays to its quiescent T1x0, which is
what makes it a pulse source rather than a permanent kill.

Register cells 0..3 = (-4,2),(-4,3),(-5,3),(-5,2). Port (-4,1). Receiver (-3,3).
HOLD is established by 6 steps of T001 on the port. DEAD = ('T000','C00','T020','T030').

Gates and their expected results, stated before the run:
  REG-4   killing cell 0 from the west, clocked 7 steps, leaves the register in DEAD.
  REG-4b  BREAK: killing cell 2 from the east at the same clock length does NOT
          leave DEAD, so REG-4's assertion can fail. Gate goes red here.
  REG-5   on the blank scanner slot with the tape 2 apart, cell 1 killed from the
          east at 5 clock steps leaves the register in DEAD, and the register
          rings again after one class-0 pulse once the clock has stopped.
  REG-5b  BREAK: with the clock never run the register stays in HOLD, so REG-5's
          DEAD assertion can fail. Gate goes red here.

Run:
  WVNS_REPO=/path/to/checkout PYTHONDONTWRITEBYTECODE=1 \
    python3 reg4-reg5-killer-side.py
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N = vn29.NAMES
U = vn29.U

REG = [(-4, 2), (-4, 3), (-5, 3), (-5, 2)]
PORT = (-4, 1)
RECV = (-3, 3)
HOLDT = ("T001", "C11", "T021", "T031")
DEADT = ("T000", "C00", "T020", "T030")

# (label, killer cell, excited state pointing at the target, target index)
SIDES = [
    ("cell0 from west ", (-4, 1), "T101", 0),
    ("cell0 from south", (-3, 2), "T111", 0),
    ("cell1 from east ", (-4, 4), "T121", 1),
    ("cell2 from east ", (-5, 4), "T121", 2),
    ("cell2 from north", (-6, 3), "T131", 2),
    ("cell3 from west ", (-5, 1), "T101", 3),
    ("cell3 from north", (-6, 2), "T131", 3),
]


def build(cells=None):
    g = vn29.Grid(cells)
    if cells is None:
        for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020",
                           (-5, 2): "T030", (-3, 3): "T030"}.items():
            g.set(r, c, S[st])
    return g


def state(g):
    return tuple(N[g.get(r, c)] for r, c in REG)


def kill_run(pos, excited, fire, steps=40, grid=None, hold_steps=6, clock_from=10):
    g = build(grid)
    traj = []
    for t in range(1, steps + 1):
        g.set(PORT[0], PORT[1], S["T001"] if t <= hold_steps else S["U"])
        if clock_from <= t < clock_from + fire:
            g.set(pos[0], pos[1], S[excited])
        g.step()
        traj.append(state(g))
    return g, traj


def settle_step(traj, steps=40):
    last = traj[-1]
    t0 = steps
    for t in range(steps, 0, -1):
        if traj[t - 1] == last:
            t0 = t
        else:
            break
    return t0


def verdict(st):
    if st == DEADT:
        return "FULL QUIESCENT"
    if "U" in st:
        return "U HOLE at %s" % [REG[i] for i, x in enumerate(st) if x == "U"]
    return "other, no hole"


def main():
    print("=== REG-4: every free cell that faces a register cell, clock length 1..12 ===")
    print("  HOLD t=1..6; killer clocked from t=10 for `fire` steps; state read at t=40")
    print("  side               Q = full quiescent, U = U hole, o = other")
    usable = {}
    for tag, pos, ex, idx in SIDES:
        row = []
        q = []
        for fire in range(1, 13):
            _, traj = kill_run(pos, ex, fire)
            st = traj[-1]
            if st == DEADT:
                row.append("%2d:Q" % fire)
                q.append(fire)
            elif "U" in st:
                row.append("%2d:U" % fire)
            else:
                row.append("%2d:o" % fire)
        print("  %-17s %s" % (tag, " ".join(row)))
        print("      full quiescent at fire = %s" % (q if q else "none"))
        if q:
            usable[tag.strip()] = (pos, ex, q)

    print()
    print("=== REG-4 gate: cell0 killed from the west, 7 clock steps ===")
    _, traj = kill_run((-4, 1), "T101", 7)
    st = traj[-1]
    print("  settled four-cell state: %s -> %s (settles at t=%d)"
          % (str(st), verdict(st), settle_step(traj)))
    assert st == DEADT, "REG-4 failed: %s" % (st,)
    print("  REG-4 ok")

    print("=== REG-4b BREAK: cell2 killed from the east, same 7 clock steps ===")
    _, traj = kill_run((-5, 4), "T121", 7)
    st2 = traj[-1]
    print("  settled four-cell state: %s -> %s" % (str(st2), verdict(st2)))
    assert st2 != DEADT, "REG-4b break did not go red"
    print("  REG-4b ok (the assertion above it can fail)")

    print()
    print("=== REG-5: on the blank scanner slot, tape 2 apart, register at its own coordinates ===")
    import verify_write_erase as vwe
    slot = vwe.build_blank_scanner_slot()
    collide = [c for c in REG + [PORT, RECV] if c in slot]
    print("  slot cells %d ; register cells landing on slot cells: %s" % (len(slot), collide))
    for c in collide:
        print("    %s was %s, the register writes %s" % (str(c), N.get(slot[c]),
              dict({(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020", (-5, 2): "T030"})[c]))
    print("  killer cell (-4,4): %s ; clock cell (-4,5): %s"
          % ("OCCUPIED" if (-4, 4) in slot else "free", "OCCUPIED" if (-4, 5) in slot else "free"))
    g = dict(slot)
    for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020",
                       (-5, 2): "T030", (-3, 3): "T030"}.items():
        g[(r, c)] = S[st]
    gr, traj = kill_run((-4, 4), "T121", 5, grid=g)
    st3 = traj[-1]
    print("  register state at t=40: %s -> %s (settles at t=%d)" % (str(st3), verdict(st3), settle_step(traj)))
    ring = []
    for t in range(41, 81):
        gr.set(PORT[0], PORT[1], S["T001"] if t == 41 else S["U"])
        gr.step()
        ring.append(state(gr))
    distinct = len(set(ring[4:]))
    print("  after the clock stops, one T001 pulse at t=41: %d distinct register states over t=45..80"
          % distinct)
    assert st3 == DEADT, "REG-5 failed: %s" % (st3,)
    assert distinct == 5, "REG-5 failed: register does not ring again (%d distinct)" % distinct
    print("  REG-5 ok")

    print("=== REG-5b BREAK: same grid, clock never run ===")
    g = dict(slot)
    for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020",
                       (-5, 2): "T030", (-3, 3): "T030"}.items():
        g[(r, c)] = S[st]
    _, traj = kill_run((-4, 4), "T121", 0, grid=g)
    st4 = traj[-1]
    print("  register state at t=40: %s -> %s" % (str(st4), verdict(st4)))
    assert st4 != DEADT, "REG-5b break did not go red"
    print("  REG-5b ok (the assertion above it can fail)")
    print("GATE REG-4/REG-5: PASS (4 of 4, with both breaks red)")


if __name__ == "__main__":
    main()
