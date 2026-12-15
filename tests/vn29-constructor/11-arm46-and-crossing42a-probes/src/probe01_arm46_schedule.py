#!/usr/bin/env python3
"""Probe 01: Figure 46 vertical advance -- which schedule reaches the printed frames.

Runs against the stage-two package's own simulator (vn29.py) and its own transcription of
Figure 46 (frames (a), (b), (c) as read at 1200 dpi with the page's row and column labels).
Nothing here reimplements the transition rule or the arm.

The figure, as the package records it:

  frame (a)   A1 U        B1 U        A2 T100 (special right)  B2 T100  B3 T010 (ordinary up)
  frame (b)   A1 T030 dn  B1 T020 lf  A2 T010 (ordinary up)    B2 T010  B3 T010
  frame (c)   A1 T100 sr  B1 T100 sr  A2 T010                 B2 T010  B3 T010

  ports       s    left of row 2   (1,-1)   points right into A2
              s'/o left of row 3   (2, 0)   points right into the cell below A2
              o'   below B3        (3, 1)   points up into B3

What the package has already measured (these are in the reports; the probe re-runs the
first two as controls rather than as open questions):

  * the string is a temporal schedule: each sub-sequence changes one cell, in the order the
    string lists them;
  * gaps between sub-sequences (0,1,2,4,8 steps) do not fix the frame: 2,3,2,2,2 of 5;
  * a growth sequence needs the target cell in U: into an ordinary cell it does nothing,
    into a special cell the leading bits are eaten by the kill;
  * best single feed: the printed string into s'/o as ordinary, 4 of 5, A2 ends T000 where
    the frame wants T010; the same into o' as ordinary, 4 of 5, same miss;
  * driving 1100011001 into the cell below A2 sets A2 to T010 exactly.

So the open question: is there a schedule -- one feed or two, with a phase offset between
them -- that reaches 5 of 5 on frame (b), and then 5 of 5 on frame (c)?

Tiers, cheapest first. Each is independent; run them in order.

  tier 1  named variants and controls                                  under a second
  tier 2  stage (b): s'/o holds the printed string, s swept over the
          alphabet at every phase                                       about 25 s
  tier 3  stage (c): from a stage (b) 5 of 5, the (c) feed swept over
          the alphabet into s and s'/o at every phase                   about 50 s
  tier 4  stage (b) with BOTH feeds swept over the alphabet, jointly    hours

Usage
  python3 probe01_arm46_schedule.py --pkg DIR [--tier 1|2|3|4] [--out FILE]

  --pkg  the folder that holds vn29.py from the stage-two package. If omitted the script
         tries its own folder, then the current folder, then /downloads/vn/code.

Output: a table on stdout and the same table written to probe01_results.txt (or --out).
Every row is (variant, score out of 5, which cells differ).
"""

import argparse
import itertools
import os
import sys
import time


def find_pkg(explicit):
    here = os.path.dirname(os.path.abspath(__file__))
    for c in [explicit, here, os.getcwd(), "/downloads/vn/code"]:
        if c and os.path.isfile(os.path.join(c, "vn29.py")):
            return c
    sys.stderr.write(
        "cannot find vn29.py. Pass --pkg DIR, where DIR is the folder from the stage-two\n"
        "package that holds vn29.py.\n")
    raise SystemExit(2)


ARGS = argparse.ArgumentParser(add_help=True)
ARGS.add_argument("--pkg", default=None)
ARGS.add_argument("--tier", type=int, default=1)
ARGS.add_argument("--out", default=None)
ARGS.add_argument("--maxlen", type=int, default=3,
                  help="longest symbol sequence swept in tiers 2 to 4 (default 3)")
ARGS.add_argument("--phases", type=int, default=7,
                  help="phase offsets swept, 0..N-1 (default 7)")
OPTS = ARGS.parse_args()
sys.path.insert(0, find_pkg(OPTS.pkg))
from vn29 import *          # noqa: E402,F401,F403  (the package's simulator, unmodified)

R, UP, L, DN = 0, 1, 2, 3
SR, SU, SL, SD = T(1, R, 0), T(1, UP, 0), T(1, L, 0), T(1, DN, 0)
OR, OU, OL, OD = T(0, R, 0), T(0, UP, 0), T(0, L, 0), T(0, DN, 0)


def ex(s):
    """The excited form of a transmission state: what a port cell holds for a 1 bit."""
    return s + 1


# ------------------------------------------------------------------ the figure
A1, B1, A2, B2, B3 = (0, 0), (0, 1), (1, 0), (1, 1), (2, 1)
CELLS = (A1, B1, A2, B2, B3)
FRAME_A = {A1: U, B1: U, A2: SR, B2: SR, B3: OU}
FRAME_B = {A1: OD, B1: OL, A2: OU, B2: OU, B3: OU}
FRAME_C = {A1: SR, B1: SR, A2: OU, B2: OU, B3: OU}

S_PORT = (1, -1)          # s   , left of row 2
SP_PORT = (2, 0)          # s'/o, left of row 3
O_PORT = (3, 1)           # o'  , below B3
PORT_DIR = {S_PORT: R, SP_PORT: R, O_PORT: UP}

# p.275: the pulse sequence for each symbol, as the string of quiescent states it produces
SYMBOLS = [
    ("U", "1"),
    ("right", "10000"),
    ("up", "10001"),
    ("left", "1001"),
    ("down", "1010"),
    ("sright", "1011"),
    ("sup", "1100"),
    ("sleft", "1101"),
    ("sdown", "1110"),
    ("C", "1111"),
]
SEQ_OF = dict(SYMBOLS)
ALPHABET = [s for s, _ in SYMBOLS]

SEQ_B = "".join(SEQ_OF[s] for s in ["U", "up", "left", "down", "up"])   # 1100011001101010001
SEQ_C = "".join(SEQ_OF[s] for s in ["U", "sright", "U", "sright"])      # 1101111011, ten bits
SEQ_A2 = "1100011001"        # measured in the package: sets A2 to T010 from the cell below
SEQ_B_TAIL = "1001101010001"  # the rest of SEQ_B after SEQ_A2

SETTLE = 16
ROWS = []

# Stage (c) with the corrected feed. The three printed ports cannot do it: every cell of
# FRAME_B is ordinary, and under vn29 an ordinary pulse never kills an ordinary cell, so a
# fixed-class feed through s, s'/o or o' leaves A1..B3 unchanged by construction. The feed
# has to enter at row 0 or column 0 as a special pulse, outside the cropped three-port model:
#   (-1,0) pointing down, into A1, or (0,-1) pointing right, into A1.
C_ENTRIES = [((-1, 0), DN), ((0, -1), R)]
C_FEED = "1101111011"       # U, sright, U, sright as special, the feed that reaches FRAME_C


# ------------------------------------------------------------------ driving
def build(frame=FRAME_A):
    return Grid({k: v for k, v in frame.items() if v != U})


def port_states(port, klass):
    """(excited, quiescent) form of the pulse a port carries: its class and its direction."""
    d = PORT_DIR.get(port, R)
    base = T(0, d, 0) if klass == "ord" else T(1, d, 0)
    return base + 1, base


def drive(g, port, seq, klass="ord", settle=SETTLE):
    on, off = port_states(port, klass)
    for bit in seq:
        g.set(port[0], port[1], on if bit == "1" else off)
        g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off)
        g.step()
    return g


def drive2(g, f1, f2, settle=SETTLE):
    """Two feeds at once, each (port, seq, klass), left-aligned with independent phases."""
    p1, s1, k1 = f1
    p2, s2, k2 = f2
    n = max(len(s1), len(s2))
    s1 = s1.ljust(n, "0")
    s2 = s2.ljust(n, "0")
    on1, off1 = port_states(p1, k1)
    on2, off2 = port_states(p2, k2)
    for i in range(n):
        g.set(p1[0], p1[1], on1 if s1[i] == "1" else off1)
        g.set(p2[0], p2[1], on2 if s2[i] == "1" else off2)
        g.step()
    for _ in range(settle):
        g.set(p1[0], p1[1], off1)
        g.set(p2[0], p2[1], off2)
        g.step()
    return g


def score(g, target):
    miss = [(k, NAMES[g.get(*k)], NAMES[v]) for k, v in target.items() if g.get(*k) != v]
    return len(target) - len(miss), miss


CELLNAME = {A1: "A1", B1: "B1", A2: "A2", B2: "B2", B3: "B3"}


def show(g):
    return " ".join("%s=%s" % (CELLNAME[p], NAMES[g.get(*p)]) for p in CELLS)


def fmt_miss(miss):
    return ", ".join("%s %s->%s" % (CELLNAME[k], got, want) for k, got, want in miss)


def row(label, n, miss, extra=""):
    ROWS.append((label, n, fmt_miss(miss), extra))
    print("  %-56s %d of 5   %s" % (label, n, fmt_miss(miss) or "all five match"))


def note(label):
    """A line that goes into the results file without being a score row."""
    ROWS.append((label, None, "", ""))
    print("  " + label)


def c_feed(seq=C_FEED):
    """Score stage (c) from FRAME_B with a special feed at either entry cell."""
    base = {k: v for k, v in FRAME_B.items() if v != U}
    best = (0, None)
    for port, d in C_ENTRIES:
        for klass in ("spc", "ord"):
            g = Grid(dict(base))
            on, off = (T(1, d, 1), T(1, d, 0)) if klass == "spc" else (T(0, d, 1), T(0, d, 0))
            for bit in seq:
                g.set(port[0], port[1], on if bit == "1" else off)
                g.step()
            for _ in range(SETTLE):
                g.set(port[0], port[1], off)
                g.step()
            n, m = score(g, FRAME_C)
            row("(c) feed %s into %s as %s" % (seq, port, klass), n, m)
            if n > best[0]:
                best = (n, (port, klass, g))
    return best


def sequences(maxlen=None, alphabet=None):
    maxlen = maxlen or OPTS.maxlen
    alphabet = alphabet or ALPHABET
    out = []
    for L in range(1, maxlen + 1):
        for combo in itertools.product(alphabet, repeat=L):
            out.append("".join(SEQ_OF[s] for s in combo))
    return out


# ------------------------------------------------------------------ tiers
def controls():
    print("controls (nothing should move without a stimulus)")
    g = build()
    g.run(60)
    n, m = score(g, FRAME_A)
    row("frame (a), 60 steps, no stimulus", n, m)
    g = drive(build(), SP_PORT, "0" * len(SEQ_B))
    n, m = score(g, FRAME_A)
    row("port s'/o held quiescent for %d steps" % len(SEQ_B), n, m)
    print()


def tier1():
    print("tier 1: named variants, stage (b), target frame (b)")
    for pname, port in (("s", S_PORT), ("s'/o", SP_PORT), ("o'", O_PORT)):
        g = drive(build(), port, SEQ_B, "ord")
        n, m = score(g, FRAME_B)
        row("printed string into %s as ordinary" % pname, n, m)
    for pname, port in (("s", S_PORT), ("s'/o", SP_PORT), ("o'", O_PORT)):
        g = drive(build(), port, SEQ_B, "spc")
        n, m = score(g, FRAME_B)
        row("printed string into %s as special" % pname, n, m)
    for pname, port in (("s'/o", SP_PORT), ("o'", O_PORT)):
        g = drive(build(), port, SEQ_A2, "ord")
        n, m = score(g, FRAME_B)
        row("A2 train %s into %s as ordinary" % (SEQ_A2, pname), n, m)
    print()
    print("tier 1: stage (c) with the corrected feed, both entry cells")
    c_feed()
    print()
    print("tier 1: split train -- A2 train into s'/o, the rest into s at a delay")
    on_sp, off_sp = port_states(SP_PORT, "ord")
    on_s, off_s = port_states(S_PORT, "ord")
    for d in range(0, 13):
        g = build()
        b = "0" * d + SEQ_B_TAIL
        n_steps = max(len(SEQ_A2), len(b))
        a = SEQ_A2.ljust(n_steps, "0")
        b = b.ljust(n_steps, "0")
        for i in range(n_steps):
            g.set(SP_PORT[0], SP_PORT[1], on_sp if a[i] == "1" else off_sp)
            g.set(S_PORT[0], S_PORT[1], on_s if b[i] == "1" else off_s)
            g.step()
        for _ in range(SETTLE):
            g.set(SP_PORT[0], SP_PORT[1], off_sp)
            g.set(S_PORT[0], S_PORT[1], off_s)
            g.step()
        sc, m = score(g, FRAME_B)
        row("s'/o=%s, s starts at +%d" % (SEQ_A2, d), sc, m)
    print()


def tier2():
    """Stage (b): one feed holds the printed string, the other is swept."""
    seqs = sequences()
    print("tier 2: stage (b) -- s'/o holds the printed string, s swept over %d sequences "
          "x %d phases" % (len(seqs), OPTS.phases))
    t0 = time.time()
    fives = []
    best = (0, None)
    for seq in seqs:
        for d in range(OPTS.phases):
            g = drive2(build(), (SP_PORT, SEQ_B, "ord"), (S_PORT, "0" * d + seq, "ord"))
            n, m = score(g, FRAME_B)
            if n == 5:
                fives.append((seq, d))
            if n > best[0]:
                best = (n, (seq, d, m))
    n, (seq, d, m) = best
    row("best over %d runs (%.0f s)" % (len(seqs) * OPTS.phases, time.time() - t0), n, m)
    if fives:
        print("  5 of 5 variants: %d of %d runs" % (len(fives), len(seqs) * OPTS.phases))
        seen = sorted({s for s, _ in fives}, key=len)
        print("  sequences that reach 5 of 5: %s" % ", ".join(seen[:20]))
        print("  phases that reach 5 of 5: %s" % sorted({d for _, d in fives}))
        note("5 of 5 variants: %d of %d" % (len(fives), len(seqs) * OPTS.phases))
        note("shortest second feed that reaches 5 of 5: %s at phase %d"
             % (seen[0], min(d for s2, d in fives if s2 == seen[0])))
        note("phases that reach 5 of 5: %s" % sorted({d for _, d in fives}))
    else:
        print("  no 5 of 5 variant in this tier")
    print()
    return fives


def tier3(b_seq=None, b_phase=0):
    """Stage (c): from a stage (b) 5 of 5, sweep the (c) feed."""
    if b_seq is None:
        found = tier2()
        if not found:
            print("tier 3 needs a stage (b) 5 of 5; none found")
            return
        b_seq, b_phase = found[0]
    g_b = drive2(build(), (SP_PORT, SEQ_B, "ord"), (S_PORT, "0" * b_phase + b_seq, "ord"))
    n, m = score(g_b, FRAME_B)
    print("tier 3: stage (c) from the stage (b) state reached by s %s at +%d (%d of 5 at (b))"
          % (b_seq, b_phase, n))
    print("  frame (b) state: %s" % show(g_b))
    # the (c) drive starts from the five frame (b) cells only. Passing g_b.cells would leave
    # the quiescent port cells drive2 set at (1,-1) and (2,0) in the grid, which changes the
    # confluent conjunctions the (c) feed has to work through.
    base_c = {k: v for k, v in FRAME_B.items() if v != U}
    seqs = sequences()
    for pname, port in (("s", S_PORT), ("s'/o", SP_PORT), ("o'", O_PORT)):
      for klass in ("ord", "spc"):
        t0 = time.time()
        fives = []
        best = (0, None)
        for seq in seqs:
            for d in range(OPTS.phases):
                g = drive(Grid(dict(base_c)), port, "0" * d + seq, klass)
                sc, mm = score(g, FRAME_C)
                if sc == 5:
                    fives.append((seq, d))
                if sc > best[0]:
                    best = (sc, (seq, d, mm))
        sc, (seq, d, mm) = best
        row("(c) into %s as %s, best of %d runs (%.0f s)"
            % (pname, klass, len(seqs) * OPTS.phases, time.time() - t0), sc, mm)
        if fives:
            print("   5 of 5 at (c): %d variants, sequences %s, phases %s"
                  % (len(fives), sorted({s for s, _ in fives})[:12],
                     sorted({p for _, p in fives})))
            note("(c) into %s as %s: 5 of 5 variants %d, shortest %s at phase %d"
                 % (pname, klass, len(fives), sorted({s for s, _ in fives}, key=len)[0],
                    min(p for _, p in fives)))
        else:
            print("   no 5 of 5 at (c) into %s as %s" % (pname, klass))
        g = drive(Grid(dict(base_c)), port, SEQ_C, klass)
        sc2, mm2 = score(g, FRAME_C)
        row("   (c) printed string %s into %s as %s" % (SEQ_C, pname, klass), sc2, mm2)
    print("stage (c) with the corrected feed, both entry cells:")
    c_feed()
    print()


def tier4():
    """Stage (b) with both feeds swept jointly."""
    seqs = sequences()
    total = len(seqs) * len(seqs) * OPTS.phases * OPTS.phases
    print("tier 4: stage (b) -- both feeds swept, %d sequences each, phases 0..%d each"
          % (len(seqs), OPTS.phases - 1))
    print("  %d runs. This is the long tier: it prints a line every 20000 runs and every" % total)
    print("  5 of 5 variant it finds, as it goes.")
    t0 = time.time()
    done = 0
    fives = 0
    best = (0, None)
    for s1 in seqs:
        for s2 in seqs:
            for d1 in range(OPTS.phases):
                for d2 in range(OPTS.phases):
                    g = drive2(build(), (SP_PORT, "0" * d1 + s1, "ord"),
                               (S_PORT, "0" * d2 + s2, "ord"))
                    n, m = score(g, FRAME_B)
                    done += 1
                    if n == 5:
                        fives += 1
                        print("  5 of 5: s'/o %s at +%d, s %s at +%d" % (s1, d1, s2, d2))
                    if n > best[0]:
                        best = (n, (s1, d1, s2, d2, m))
                    if done % 20000 == 0:
                        print("  %d of %d runs, %.0f s, best so far %d of 5"
                              % (done, total, time.time() - t0, best[0]))
    n, (s1, d1, s2, d2, m) = best
    row("tier 4 best over %d runs (%.0f s)" % (done, time.time() - t0), n, m)
    print("  s'/o %s at +%d, s %s at +%d; 5 of 5 variants: %d" % (s1, d1, s2, d2, fives))
    print()


def main():
    print("probe 01: Figure 46 vertical advance, schedule search")
    print("package: %s" % sys.path[0])
    print("frame (a): %s" % show(build()))
    print()
    if OPTS.tier == 1:
        controls()
        tier1()
    elif OPTS.tier == 2:
        controls()
        tier2()
    elif OPTS.tier == 3:
        controls()
        tier3()
    else:
        controls()
        tier4()
    out = OPTS.out or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "probe01_results.txt")
    with open(out, "w") as f:
        f.write("probe 01, Figure 46 vertical advance, tier %d\n" % OPTS.tier)
        f.write("package: %s\n\n" % sys.path[0])
        for label, n, miss, extra in ROWS:
            if n is None:
                f.write("%s\n" % label)
            else:
                f.write("%-56s %d of 5   %s\n" % (label, n, miss or "all five match"))
    print("results written to %s" % out)


if __name__ == "__main__":
    main()
