#!/usr/bin/env python3
"""R2G -- one character read off the physical tape drives the growth of an
offspring cell, with no Python write to the grid after t=0.

What this settles.  fullscale_asm.py at 4eaf377 grows its offspring row from
two things that are not the machine: the arm cell at (-19,col) is placed at t=0
from the Python expression (ch_idx + b) % 2 == 0, and the parent tape is laid
from the same expression, so no cell in that grid ever reads a tape.
one_char_transcribe.py at 7613d5d replaces that with a Python write inside the
step loop, `if parent_states[i] == "T010": g.set(-8, col, T011)`, which decides
which columns grow and produces the same state, T010, for every one of them.
This gate builds the smallest piece in which a physical read is the cause.

GEOMETRY (global coordinates, the tape and scanner are cu4's, unmodified)

  physical tape   one character, the k=0 block of cu4's row -8 tape: five bit
                  cells on row -8, each with a C00/OL cell below on row -7.
  scanner         cu4's driver at (0,-4)..(1,-1).  The start pulse is the single
                  cell (0,-4) = T001 placed once at t=0; it decays to T000 in one
                  step, so the harness never writes the grid again.
  read rail       row -9, T020 cells pointing west from (-9,12) down to (-9,-5).
                  This is the scanner's output rail, 18 cells.
  read tap        (-9,-5), the cell cu4's read_physical_tape samples.
  handoff         (-9,-6), the C00 confluent that takes the rail's wave.
  delivery wire   (-10,-6) .. (-19,-6), ten T010 cells each pointing up.
  offspring cell  (-20,-6).  Same row as fullscale_asm.py's OFFSPRING_ROW = -20,
                  one row above the arm row -19, grown in the same direction.

GATES AND EXPECTED RESULTS, STATED BEFORE THE RUN

  R2G-1   read present, character T010: the offspring cell (-20,-6) is exactly
          T000 at t=1200.  Window t=1..1200; settled at t=71, unchanged after.
          The compare is on cell STATE, not occupancy.
  R2G-1b  The compare carries state.  Character U leaves the same cell in T030:
          an occupancy-only compare calls that grown, the state compare does not.
  R2G-2   BREAK ON THE READ, stated before the run: with the start pulse
          removed, row -20 is empty at t=1200 and no cell on row -20 is ever
          non-U.  Nothing is grown.
  R2G-2b  BREAK ON THE TAPE: all five row -8 cells removed, start pulse kept.
          Nothing is grown.
  R2G-3   No Python write after t=0.  The grid counts every set() call; after
          construction the count is 0 over the whole run.
  R2G-4   The read does not reach the constructing arm as built.  Arm origin tip
          T100,T100,T000,T010 with its S_PORT (arm-frame (0,-1), a class-1 T100)
          at (-20,-6): the port is killed at t=62 and is C00 at t=1200, and all
          four tip cells are unchanged over t=1..1200.
  R2G-5   Where on the rail a tap can drive a state.  Window t=1..250.

EVERY ASSERTION IS RUN RED ON PURPOSE BEFORE THE GATE IS CALLED GREEN

  The RED RUNS section at the end re-runs R2G-1, R2G-2, R2G-3 and R2G-4 in a
  configuration where each must fail, and fails the gate if any of them stays
  green.  A gate that cannot go red is not a gate.

THREE CAVEATS THAT BELONG WITH THE RESULT

  1. T010 reads to T000, not to a copy of itself.  The read's word is written
     into the offspring cell as one of the ten quiescent states, chosen by the
     arriving bits; it is not a copy of the parent cell, which holds one bit.
     Of the fourteen characters, "0" is the one that leaves T010.
  2. Four of the fourteen characters leave the cell U, not grown: T000, T020,
     T100 and T120.  Their word makes the sensitization tree land on a class-1
     state, and the remaining ordinary bits then kill it by the opposite-class
     kill clause.  A read-driven write exists but it is not total.
  3. Only the west end of the rail can drive a state.  The rail's word shortens
     as it runs east: taps at columns -6..1 deliver a 5-step word and grow the
     cell, taps at 2..12 deliver at most 4 steps and leave it U, T030, T100 or a
     one-pulse T000.  R2G-5 measures the cutoff.  And taps in series stop the
     rail: with confluents at columns 2,4,6,8,10,12 no cell on row -9 west of
     column 9 is ever excited, so one tap is routable and one tap per column is
     not.

Run:
  WVNS_REPO=/path/to/checkout PYTHONDONTWRITEBYTECODE=1 \
    python3 tests/vn29-constructor/70-read-to-grow/read-to-grow.py
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
CU = os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu")
sys.path.insert(0, os.path.join(CU, "lib"))
sys.path.insert(0, os.path.join(CU, "cu"))

import vn29
import cu0_tape
from cu4_repro_small import ActiveGrid, build_physical_tape_reader

S = {v: k for k, v in vn29.NAMES.items()}
N = vn29.NAMES
U = vn29.U

COL = -6
RAIL_TAP = (-9, COL + 1)                        # (-9,-5)
HANDOFF = (-9, COL)                             # (-9,-6)
WIRE = [(-r, COL) for r in range(10, 20)]       # (-10,-6) .. (-19,-6)
OFFSPRING = (-20, COL)                          # (-20,-6)
DELIVERY = [RAIL_TAP, HANDOFF] + WIRE + [OFFSPRING]
RAIL = [(-9, c) for c in range(-5, 13)]         # scanner output rail, 18 cells

ARM_TIP = {(0, 0): S["T100"], (0, 1): S["T100"], (1, 0): S["T000"], (1, 1): S["T010"]}
ARM_OFF = (-20, -5)                             # puts arm-frame (0,-1) at (-20,-6)
PORT = (-20, COL)
TIP_GLOBAL = [(-20, -5), (-20, -4), (-19, -5), (-19, -4)]

SETTLED = 1200


def nm(s):
    return N.get(s, "?%d" % s)


class CountingGrid(ActiveGrid):
    """ActiveGrid that counts every set() call made on it."""

    def __init__(self, cells):
        ActiveGrid.__init__(self, cells)
        self.writes = 0

    def set(self, r, c, s):
        self.writes += 1
        ActiveGrid.set(self, r, c, s)


def build(ch, fire=True, blank_tape=False):
    """Lay the tape, the scanner, the rail and the delivery wire. Nothing else."""
    cells = build_physical_tape_reader([ch])
    if blank_tape:
        for k in [k for k in cells if k[0] == -8]:
            del cells[k]
    for pos in WIRE:
        cells[pos] = S["T010"]
    if fire:
        cells[(0, -4)] = S["T001"]           # the start pulse, placed once at t=0
    return cells


def run(ch, steps=SETTLED, fire=True, blank_tape=False, late_write=False):
    cells = build(ch, fire=fire, blank_tape=blank_tape)
    g = CountingGrid(cells)
    seq = []
    for t in range(1, steps + 1):
        if late_write and t == 200:
            g.set(OFFSPRING[0], OFFSPRING[1], S["T000"])
        g.step()
        seq.append(g.get(*OFFSPRING))
    return g, seq


def settle(seq):
    last = 0
    for i in range(1, len(seq)):
        if seq[i] != seq[i - 1]:
            last = i
    return last + 1


# ---------------------------------------------------------------- R2G-1
def r2g1(fire=True, ch="T010", expect="T000", steps=SETTLED, quiet=False):
    g, seq = run(ch, steps=steps, fire=fire)
    if not quiet:
        print("=== R2G-1  read present, character %s, offspring state ===" % ch)
        print("  (-20,-6) states t=1..80, non-U only: %s"
              % ([(t + 1, nm(s)) for t, s in enumerate(seq) if t < 80 and s != U],))
        print("  state at t=%d: %s ; settled at t=%d ; window t=1..%d"
              % (steps, nm(seq[-1]), settle(seq), steps))
        print("  cells on row -20 at t=%d: %s"
              % (steps, {c: nm(g.get(-20, c)) for c in range(-14, 20) if g.get(-20, c) != U}))
    assert seq[-1] == S[expect], \
        "R2G-1 failed: offspring is %s, not %s" % (nm(seq[-1]), expect)
    assert settle(seq) == 71, "R2G-1 failed: settled at t=%d, not t=71" % settle(seq)
    grown = [(t, s) for t, s in enumerate(seq, 1) if s != U]
    assert grown[0][1] == S["S_eps"], \
        "R2G-1 failed: first non-U state is %s, not S_eps, so the cell was not sensitised" \
        % nm(grown[0][1])
    if not quiet:
        print("  R2G-1 ok  (state compare: %s exactly, first non-U state S_eps)" % expect)


def r2g1b():
    print("=== R2G-1b  the compare carries state, not occupancy ===")
    _, a = run("T010", steps=300)
    _, b = run("U", steps=300)
    for label, last in (("T010", a[-1]), ("U", b[-1])):
        print("  %-5s -> %-5s : occupancy says %-6s ; state compare to T000 says %s"
              % (label, nm(last), "grown" if last != U else "empty",
                 "grown" if last == S["T000"] else "NOT grown"))
    assert b[-1] != U, "R2G-1b: char U grew nothing, so there is nothing to discriminate"
    assert b[-1] != S["T000"], "R2G-1b: char U also gives T000, no discrimination"
    print("  R2G-1b ok  (occupancy passes both; the state compare fails one)")
    print("  state map, all fourteen characters, window t=1..300, state at t=300:")
    for ch in cu0_tape.ALPHABET:
        _, s = run(ch, steps=300)
        print("    %-5s -> %-5s settled t=%d" % (ch, nm(s[-1]), settle(s)))
    un = [ch for ch in cu0_tape.ALPHABET if run(ch, steps=300)[1][-1] == U]
    print("  characters that leave the cell U (caveat 2): %s" % (un,))
    assert un == ["T000", "T020", "T100", "T120"], "R2G-1b: the U set moved: %s" % (un,)


# ---------------------------------------------------------------- R2G-2
def r2g2(fire=False, blank_tape=False, quiet=False):
    g, seq = run("T010", fire=fire, blank_tape=blank_tape)
    row = {c: nm(g.get(-20, c)) for c in range(-20, 20) if g.get(-20, c) != U}
    if not quiet:
        print("=== R2G-2  BREAK ON THE READ: start pulse removed ===")
        print("  (-20,-6) at t=%d: %s ; row -20 non-U cells: %s" % (SETTLED, nm(seq[-1]), row))
    assert all(s == U for s in seq), \
        "R2G-2 failed: the offspring cell was excited, so 'nothing grown' is false"
    assert row == {}, "R2G-2 failed: row -20 is not empty with the read gone: %s" % row
    if not quiet:
        print("  R2G-2 ok  (nothing grown, window t=1..%d)" % SETTLED)


def r2g2b():
    print("=== R2G-2b  BREAK ON THE TAPE: row -8 cleared, start pulse kept ===")
    g, seq = run("T010", blank_tape=True)
    print("  (-20,-6) at t=%d: %s ; row -20 non-U cells: %s"
          % (SETTLED, nm(seq[-1]),
             {c: nm(g.get(-20, c)) for c in range(-20, 20) if g.get(-20, c) != U}))
    assert all(s == U for s in seq), "R2G-2b failed: growth with no tape character"
    print("  R2G-2b ok  (nothing grown)")


# ---------------------------------------------------------------- R2G-3
def r2g3(late_write=False, quiet=False):
    g, seq = run("T010", steps=300, late_write=late_write)
    if not quiet:
        print("=== R2G-3  no Python write to the grid after t=0 ===")
        print("  set() calls after construction, window t=1..300: %d" % g.writes)
        print("  offspring state at t=300: %s" % nm(seq[-1]))
    assert g.writes == 0, "R2G-3 failed: %d grid writes after t=0" % g.writes
    assert seq[-1] == S["T000"], \
        "R2G-3: the run under the counter did not grow, so the count proves nothing"
    if not quiet:
        print("  R2G-3 ok  (the growth is CA dynamics on a grid the harness never touched again)")


# ---------------------------------------------------------------- R2G-4
def r2g4(port_state="T100", quiet=False):
    cells = build("T010")
    for (r, c), st in ARM_TIP.items():
        cells[(ARM_OFF[0] + r, ARM_OFF[1] + c)] = st
    cells[PORT] = S[port_state]
    g = ActiveGrid(cells)
    tip0 = {p: g.get(*p) for p in TIP_GLOBAL}
    n0 = len(g.cells)
    port_seq, killed = [], None
    for t in range(1, SETTLED + 1):
        g.step()
        port_seq.append(g.get(*PORT))
        if killed is None and g.get(*PORT) == U:
            killed = t
    if not quiet:
        print("=== R2G-4  the read does not reach the constructing arm as built ===")
        print("  wire (-19,-6) is %s (class 0 ordinary) ; arm S_PORT (-20,-6) is %s"
              % (nm(g.get(-19, COL)), port_state))
        print("  port states t=58..70: %s" % [(t, nm(port_seq[t - 1])) for t in range(58, 71)])
        print("  port first U at t=%s ; port at t=%d: %s" % (killed, SETTLED, nm(g.get(*PORT))))
        print("  arm tip t=0: %s ; t=%d: %s"
              % ([nm(v) for v in tip0.values()], SETTLED, [nm(g.get(*p)) for p in TIP_GLOBAL]))
        print("  cells at t=0: %d ; at t=%d: %d" % (n0, SETTLED, len(g.cells)))
    assert killed == 62, "R2G-4: port first went U at t=%s, expected 62" % killed
    assert g.get(*PORT) == S["C00"], "R2G-4: port ends %s, expected C00" % nm(g.get(*PORT))
    assert all(g.get(*p) == tip0[p] for p in TIP_GLOBAL), "R2G-4: the arm tip moved"
    assert len(g.cells) == n0, "R2G-4: cell count changed %d -> %d" % (n0, len(g.cells))
    if not quiet:
        print("  R2G-4 ok  (the read's output stops at the arm's S_PORT cell, (-20,-6) here)")


def r2g4_control():
    print("  control: class-matching the port to T000 does not rescue the arm")
    cells = build("T010")
    for (r, c), st in ARM_TIP.items():
        cells[(ARM_OFF[0] + r, ARM_OFF[1] + c)] = st
    cells[PORT] = S["T000"]
    g = ActiveGrid(cells)
    first = (ARM_OFF[0], ARM_OFF[1])
    driven = None
    for t in range(1, 301):
        g.step()
        if driven is None and g.get(*PORT) == S["T001"]:
            driven = t
    print("    port IS driven (T001 first at t=%s), but the arm's own first cell %s ends %s"
          % (driven, first, nm(g.get(*first))))
    assert driven == 62, "R2G-4 control: port driven at t=%s, expected 62" % driven
    assert g.get(*first) == S["C00"], "R2G-4 control: first tip cell ends %s" % nm(g.get(*first))
    print("    it was T100; the port's own transmission kills it. Class-matching is not a fix.")


# ---------------------------------------------------------------- R2G-5
def tap_trial(tc, steps=250, arm_row=-19):
    """One confluent at (-9,tc); wire up that column; the arm cell at (arm_row,tc)."""
    cells = build_physical_tape_reader(["T010"])
    cells[(-9, tc)] = vn29.C(0, 0)
    for r in range(arm_row + 1, -9):
        cells[(r, tc)] = S["T010"]
    cells[(arm_row, tc)] = S["T010"]
    cells[(0, -4)] = S["T001"]
    g = ActiveGrid(cells)
    arm, rail = [], {}
    for t in range(1, steps + 1):
        g.step()
        arm.append((t, nm(g.get(arm_row, tc))))
        for c in range(-6, 9):
            rail.setdefault(c, []).append((t, nm(g.get(-9, c))))
    exc = lambda h: [t for t, s in h
                     if s.startswith("S_") or s.endswith("1") or s in ("C01", "C10", "C11")]
    return g, tc, exc(arm), {c: exc(v) for c, v in rail.items()}


def r2g5():
    print("=== R2G-5  where on the rail a tap can drive a state (window t=1..250) ===")
    print("  tap col | word at the arm cell (-19,c) | steps | offspring (-20,c)")
    words = {}
    for tc in range(-6, 13):
        g, tc2, arm, _ = tap_trial(tc)
        words[tc] = len(arm)
        print("   %5d  | %-27s | %5d | %s"
              % (tc, str(arm)[:27], len(arm), nm(g.get(-20, tc))))
    west = [c for c in range(-6, 2) if words[c] == 5]
    east = [c for c in range(2, 13) if words[c] > 4]
    print("  columns -6..1 delivering a full 5-step word: %s" % (west,))
    print("  columns 2..12 delivering more than 4 steps: %s" % (east,))
    assert west == list(range(-6, 2)), "R2G-5: the west band moved: %s" % (west,)
    assert east == [], "R2G-5: a column east of 1 delivered a full word: %s" % (east,)

    print("  taps in series: confluents at columns 2,4,6,8,10,12")
    cells = build_physical_tape_reader(["T010"])
    for tc in (2, 4, 6, 8, 10, 12):
        cells[(-9, tc)] = vn29.C(0, 0)
        for r in range(-18, -9):
            cells[(r, tc)] = S["T010"]
        cells[(-19, tc)] = S["T010"]
    cells[(0, -4)] = S["T001"]
    g = ActiveGrid(cells)
    fired = {c: False for c in range(-6, 9)}
    for t in range(1, 251):
        g.step()
        for c in fired:
            st = g.get(-9, c)
            if vn29.is_T(st) and vn29.t_parts(st)[2] == 1:
                fired[c] = True
            elif vn29.is_C(st) and vn29.c_parts(st)[0] == 1:
                fired[c] = True
            elif vn29.is_S(st):
                fired[c] = True
    alive = [c for c in sorted(fired) if fired[c]]
    print("  rail cells on row -9 from -6 to 8 that ever fire: %s" % (alive,))
    assert alive == [], "R2G-5: the rail survived six taps in series: %s" % (alive,)
    print("  R2G-5 ok  (only the west end drives a state; taps in series stop the rail)")


# ---------------------------------------------------------------- path
def path_report():
    print("=== PATH  the cells the read's output travels through ===")
    g = ActiveGrid(build("T010"))
    def hot(st):
        if vn29.is_S(st):
            return True
        if vn29.is_T(st):
            return vn29.t_parts(st)[2] == 1
        if vn29.is_C(st):
            return vn29.c_parts(st)[0] == 1
        return False

    seen = {pos: [] for pos in RAIL + DELIVERY}
    for t in range(1, 121):
        g.step()
        for pos in seen:
            if hot(g.get(*pos)):
                seen[pos].append(t)
    print("  scanner output rail, 18 cells, (-9,12) -> (-9,-5):")
    for pos in RAIL:
        if seen[pos]:
            print("    %-10s excited at %s" % (pos, seen[pos][:7]))
    print("  delivery path, tap -> offspring:")
    for pos in DELIVERY:
        print("    %-10s excited at %s" % (pos, seen[pos][:7]))
    assert all(seen[p] for p in DELIVERY), "PATH: a delivery cell was never excited"
    print("  rail 18 cells + delivery %d cells; the delivery path is %d cells"
          % (len(DELIVERY), len(DELIVERY)))
    print("  the tap (-9,-5) first fires at t=%d, the arm-row cell (-19,-6) at t=%d,"
          " the offspring cell at t=%d" % (seen[RAIL_TAP][0], seen[(-19, COL)][0],
                                           seen[OFFSPRING][0]))


# ---------------------------------------------------------------- red runs
def expect_red(label, fn):
    try:
        fn()
    except AssertionError as e:
        print("  %-56s RED as required" % label)
        print("      %s" % str(e)[:96])
        return
    raise AssertionError("RED RUN DID NOT GO RED: %s" % label)


def red_runs():
    print("=== RED RUNS  every assertion made to fail once, on purpose ===")
    expect_red("R2G-1 with the read removed",
               lambda: r2g1(fire=False, quiet=True))
    expect_red("R2G-1 with character U (offspring is T030)",
               lambda: r2g1(ch="U", quiet=True))
    expect_red("R2G-1 with the expected state set to T010",
               lambda: r2g1(expect="T010", quiet=True))
    expect_red("R2G-2 with the read present",
               lambda: r2g2(fire=True, quiet=True))
    expect_red("R2G-3 with one Python write at t=200",
               lambda: r2g3(late_write=True, quiet=True))
    expect_red("R2G-4 with the port class-matched to T000",
               lambda: r2g4(port_state="T000", quiet=True))
    print("  all six red runs went red")


if __name__ == "__main__":
    print("=" * 78)
    print("R2G  one character read off the tape grows an offspring cell")
    print("=" * 78)
    print()
    r2g1()
    r2g1b()
    r2g2()
    r2g2b()
    r2g3()
    r2g4()
    r2g4_control()
    r2g5()
    path_report()
    print()
    red_runs()
    print()
    print("GATE R2G: PASS (R2G-1..R2G-5, with R2G-1b, R2G-2b and six red runs)")
