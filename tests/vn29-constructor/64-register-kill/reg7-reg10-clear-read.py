#!/usr/bin/env python3
"""REG-7..REG-10 -- clearing the 2x2 ring-vs-hold register from RING, re-driving it
after the clear, doing it with cells only, and reading it with one cell.

Register cells 0..3 = (-4,2),(-4,3),(-5,3),(-5,2). Port (-4,1). Receiver (-3,3).
WRITE output (-2,4). The grid is the min_controller grid (period-5 clock chain plus
the register), so WRITE exists.

DEAD = ('T000','C00','T020','T030'). HOLD = ('T001','C11','T021','T031').
A clocked killer is a class-1 cell whose excited state is re-written each step; when
the clock stops it decays to its quiescent T1x0.

Gates and expected results, stated before the run:
  REG-7   clear from RING at each of the five ring phases, killer clocked 7 steps:
          all five settle to DEAD.
  REG-7b  BREAK: the same five with the clock one step short (6). Not all five are
          DEAD, so REG-7's assertion can fail.
  REG-8   from HOLD, clear at 7 clock steps, then one T001 on the port: the register
          rings (5 distinct states over t=45..80), then a 6-step drive gives HOLD and
          WRITE fires at least twice.
  REG-8b  BREAK: the same with the clock one step short (6): the register does not ring.
  REG-9   the killer as cells only: killer, firing confluent, wire and clock placed
          once, only the clock written afterwards. The register still clears to DEAD.
          4 cells beyond the register.
  REG-9b  BREAK: clock cell removed, nothing fires: HOLD persists.
  REG-10  one read cell east of the register at (-4,4) separates all three states:
          HOLD -> T001 at every step, DEAD -> T000 at every step, RING -> T001 one
          step in five. Cost: 1 cell.
  REG-10b BREAK: read cell removed, the read position is U in all three states.

Run:
  WVNS_REPO=/path/to/checkout PYTHONDONTWRITEBYTECODE=1 \
    python3 reg7-reg10-clear-read.py
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N = vn29.NAMES
U = vn29.U

REG = [(-4, 2), (-4, 3), (-5, 3), (-5, 2)]
PORT = (-4, 1)
RECV = (-3, 3)
WRITE = (-2, 4)
READ = (-4, 4)
HOLDT = ("T001", "C11", "T021", "T031")
DEADT = ("T000", "C00", "T020", "T030")


def build():
    g = vn29.Grid()
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010",
                       (0, 2): "T000"}.items():
        g.set(r, c, S[st])
    g.set(0, 3, S["C00"])
    g.set(-1, 3, S["T010"])
    g.set(-2, 3, S["C00"])
    g.set(-2, 4, S["T000"])
    for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020",
                       (-5, 2): "T030", (-3, 3): "T030"}.items():
        g.set(r, c, S[st])
    return g


def state(g):
    return tuple(N[g.get(r, c)] for r, c in REG)


def run_clear(start_k, fire, steps=60):
    """RING at t=1; killer clocked at t=15+start_k for `fire` steps."""
    g = build()
    traj = []
    for t in range(1, steps + 1):
        port = S["T001"] if t == 1 else S["U"]
        if 15 + start_k <= t < 15 + start_k + fire:
            port = S["T101"]
        g.set(PORT[0], PORT[1], port)
        g.step()
        traj.append(state(g))
    return traj


def reg7():
    print("=== REG-7: clear from RING at each of the five phases, killer clocked 7 steps ===")
    settled = {}
    for k in range(5):
        traj = run_clear(k, 7)
        settled[k] = traj[-1]
        print("  k=%d killer starts t=%2d -> %-36s %s"
              % (k, 15 + k, str(traj[-1]), "DEAD" if traj[-1] == DEADT else "NOT DEAD"))
    n = sum(1 for v in settled.values() if v == DEADT)
    print("  full quiescent: %d of 5" % n)
    assert n == 5, "REG-7 failed: only %d of 5" % n
    print("  REG-7 ok")


def reg7b():
    print("=== REG-7b BREAK: same five, clock one step short (6) ===")
    settled = {}
    for k in range(5):
        traj = run_clear(k, 6)
        settled[k] = traj[-1]
        print("  k=%d -> %-36s %s" % (k, str(traj[-1]), "DEAD" if traj[-1] == DEADT else "NOT DEAD"))
    n = sum(1 for v in settled.values() if v == DEADT)
    print("  full quiescent: %d of 5" % n)
    assert n != 5, "REG-7b break did not go red"
    print("  REG-7b ok (REG-7's assertion can fail)")


def run_redrive(fire, steps=131):
    g = build()
    traj = []
    fires = []
    for t in range(1, steps + 1):
        port = S["U"]
        if t <= 6:
            port = S["T001"]
        if 10 <= t < 10 + fire:
            port = S["T101"]
        if t == 41 or 81 <= t <= 86:
            port = S["T001"]
        g.set(PORT[0], PORT[1], port)
        g.set(0, -1, S["T001"] if t == 1 else S["U"])
        g.step()
        traj.append(state(g))
        if g.get(*WRITE) == S["T001"]:
            fires.append(t)
    return traj, fires


def reg8():
    print()
    print("=== REG-8: clear from HOLD, re-drive with one pulse, then hold again ===")
    traj, fires = run_redrive(7)
    ring = set(traj[44:80])
    hold = set(traj[86:])
    after_hold = [f for f in fires if f > 86]
    print("  state at t=40 (after the clear): %s" % (traj[39],))
    print("  after one T001 at t=41: %d distinct over t=45..80 -> %s"
          % (len(ring), "RING" if len(ring) == 5 else str(sorted(ring))))
    print("  after the 6-step drive at t=81..86: %s" % (str(sorted(hold)),))
    print("  WRITE fires: %s" % fires)
    assert traj[39] == DEADT, "REG-8: register not quiescent after the clear"
    assert len(ring) == 5, "REG-8: register does not ring after the pulse"
    assert hold == {HOLDT}, "REG-8: register does not reach HOLD"
    assert len(after_hold) >= 2, "REG-8: WRITE does not fire after the hold"
    print("  REG-8 ok")


def reg8b():
    print("=== REG-8b BREAK: same, clock one step short (6) ===")
    traj, fires = run_redrive(6)
    ring = set(traj[44:80])
    print("  state at t=40: %s" % (traj[39],))
    print("  after one T001 at t=41: %d distinct over t=45..80 -> %s"
          % (len(ring), "RING" if len(ring) == 5 else str(sorted(ring))))
    assert len(ring) != 5, "REG-8b break did not go red"
    print("  REG-8b ok (REG-8's ring assertion can fail)")


def reg9(with_clock=True, steps=60):
    """HOLD by a 6-step drive; then the killer is cells only. Only the clock cell is written."""
    g = build()
    traj = []
    cells = []
    for t in range(1, steps + 1):
        if t <= 6:
            g.set(PORT[0], PORT[1], S["T001"])
        elif t == 7:
            # placed once: killer at the port, firing confluent, wire, clock cell
            g.set(PORT[0], PORT[1], S["T100"])
            g.set(-4, 0, S["C00"])
            g.set(-4, -1, S["T000"])
            g.set(-4, -2, S["T000"])
        if with_clock and 10 <= t < 17:
            g.set(-4, -2, S["T001"])
        g.step()
        traj.append(state(g))
        cells.append((N[g.get(-4, -2)], N[g.get(-4, -1)], N[g.get(-4, 0)], N[g.get(-4, 1)]))
    return traj, cells


def reg9_gate():
    print()
    print("=== REG-9: killer as cells only (clock, wire, firing confluent, killer) ===")
    traj, cells = reg9(True)
    print("  cells beyond the register: 4  -> (-4,-2) clock, (-4,-1) wire, (-4,0) firing confluent, (-4,1) killer")
    print("  nothing is written after t=7 except the clock cell")
    for i in range(6, 22):
        print("    t=%2d  clock,wire,conf,killer = %s   register %s" % (i + 1, cells[i], traj[i]))
    print("  state at t=40: %s -> %s" % (traj[39], "DEAD" if traj[39] == DEADT else "NOT DEAD"))
    assert traj[39] == DEADT, "REG-9 failed: %s" % (traj[39],)
    print("  REG-9 ok")


def reg9b():
    print("=== REG-9b BREAK: clock cell never fires ===")
    traj, cells = reg9(False)
    print("  state at t=40: %s -> %s" % (traj[39], "HOLD" if traj[39] == HOLDT else "not hold"))
    assert traj[39] == HOLDT, "REG-9b break did not go red"
    print("  REG-9b ok (REG-9's clear assertion can fail)")


def reg10(kind, read_cell=True, steps=40):
    g = build()
    if read_cell:
        g.set(READ[0], READ[1], S["T000"])
    sig = []
    traj = []
    for t in range(1, steps + 1):
        port = S["U"]
        if kind == "hold" and t <= 6:
            port = S["T001"]
        if kind == "ring" and t == 1:
            port = S["T001"]
        g.set(PORT[0], PORT[1], port)
        g.step()
        traj.append(state(g))
        sig.append(N[g.get(*READ)])
    return traj, sig


def reg10_gate():
    print()
    print("=== REG-10: one read cell east of the register at (-4,4) ===")
    sigs = {}
    for kind in ("ring", "hold", "dead"):
        traj, sig = reg10(kind)
        body = sig[10:]
        fires = [i + 11 for i, x in enumerate(body) if x == "T001"]
        sigs[kind] = (tuple(sorted(set(body))), len(fires))
        print("  %-5s register %-34s read cell states %-16s T001 at steps %s"
              % (kind, str(sorted(set(traj[10:]))), str(sorted(set(body))), fires[:8]))
    print("  signatures: HOLD = T001 every step ; DEAD = T000 every step ; RING = T001 one step in five")
    print("  cost: 1 cell")
    assert sigs["hold"] == (("T001",), 30), "REG-10: HOLD signature wrong: %s" % (sigs["hold"],)
    assert sigs["dead"] == (("T000",), 0), "REG-10: DEAD signature wrong: %s" % (sigs["dead"],)
    assert sigs["ring"] == (("T000", "T001"), 6), "REG-10: RING signature wrong: %s" % (sigs["ring"],)
    assert len(set(sigs.values())) == 3, "REG-10: signatures are not distinct"
    print("  REG-10 ok")


def reg10b():
    print("=== REG-10b BREAK: read cell removed ===")
    for kind in ("ring", "hold", "dead"):
        traj, sig = reg10(kind, read_cell=False)
        print("  %-5s read position states over t=11..40: %s" % (kind, sorted(set(sig[10:]))))
        assert set(sig[10:]) == {"U"}, "REG-10b break did not go red for %s" % kind
    print("  REG-10b ok (REG-10's signature assertion can fail)")


if __name__ == "__main__":
    reg7()
    reg7b()
    reg8()
    reg8b()
    reg9_gate()
    reg9b()
    reg10_gate()
    reg10b()
    print("GATE REG-7..REG-10: PASS (8 of 8, with all four breaks red)")
