#!/usr/bin/env python3
"""Figure 46, the vertical advance, as printed: the divergence, measured.

This is a record, not a figure source. The operation does not reach its printed frames from
the ports Figure 46 crops, so there is no event trace to draw; what follows is the run, cell
by cell and bit by bit, against the states the figure prints.

The figure, as the package records it (Burks Fig. 46; chapter 24):

  frame (a)   A1 U        B1 U        A2 T100 (special right)  B2 T100  B3 T010 (ordinary up)
  frame (b)   A1 T030 dn  B1 T020 lf  A2 T010 (ordinary up)    B2 T010  B3 T010
  frame (c)   A1 T100 sr  B1 T100 sr  A2 T010                 B2 T010  B3 T010

  ports       s    left of row 2   (1,-1)   points right into A2
              s'/o left of row 3   (2, 0)   points right into the cell below A2
              o'   below B3        (3, 1)   points up into B3

The printed symbol string is five symbols, U up left down up, which in the book's growth
notation (p. 275) is 1 + 10001 + 1001 + 1010 + 10001 = 1100011001101010001, nineteen bits.

What the run says, in one line: driven as printed, stage (b) matches 2 of 5 cells and stage
(c) cannot be reached from the three printed ports at all. The record names the cells and the
states, and the smallest change of the drive that reaches each frame.

Run: python3 scripts/figures/vadv_divergence.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))

from vn29 import *  # noqa: F401,F403

R, UP, L, DN = 0, 1, 2, 3
SR, SU, SL, SD = T(1, R, 0), T(1, UP, 0), T(1, L, 0), T(1, DN, 0)
OR, OU, OL, OD = T(0, R, 0), T(0, UP, 0), T(0, L, 0), T(0, DN, 0)

A1, B1, A2, B2, B3 = (0, 0), (0, 1), (1, 0), (1, 1), (2, 1)
CELLS = (A1, B1, A2, B2, B3)
LABEL = {A1: "A1", B1: "B1", A2: "A2", B2: "B2", B3: "B3"}

FRAME_A = {A1: U, B1: U, A2: SR, B2: SR, B3: OU}
FRAME_B = {A1: OD, B1: OL, A2: OU, B2: OU, B3: OU}
FRAME_C = {A1: SR, B1: SR, A2: OU, B2: OU, B3: OU}

S_PORT, SP_PORT, O_PORT = (1, -1), (2, 0), (3, 1)
PORT_DIR = {S_PORT: R, SP_PORT: R, O_PORT: UP}
PORTS = (("s", S_PORT), ("s'/o", SP_PORT), ("o'", O_PORT))

# p. 275: the pulse string that leaves each symbol as a quiescent state
SYMBOL = {"U": "1", "right": "10000", "up": "10001", "left": "1001", "down": "1010",
          "sright": "1011", "sup": "1100", "sleft": "1101", "sdown": "1110", "C": "1111"}
SEQ_B = "".join(SYMBOL[s] for s in ["U", "up", "left", "down", "up"])
SEQ_C = "".join(SYMBOL[s] for s in ["U", "sright", "U", "sright"])

SETTLE = 16
C_ENTRY = [((-1, 0), DN), ((0, -1), R)]     # outside the cropped three-port model
C_FEED = "1101111011"


def nm(s):
    if s == U:
        return "U"
    if is_T(s):
        u, a, e = t_parts(s)
        return "T%d%d%d" % (u, a, e)
    if is_C(s):
        e, ep = c_parts(s)
        return "C%d%d" % (e, ep)
    return "S_" + S_NAMES[s - 21]


def build(frame=FRAME_A):
    return Grid({k: v for k, v in frame.items() if v != U})


def port_states(port, klass):
    d = PORT_DIR[port]
    base = T(0, d, 0) if klass == "ordinary" else T(1, d, 0)
    return base + 1, base


def drive(g, port, seq, klass="ordinary", settle=SETTLE, trace=None):
    on, off = port_states(port, klass)
    for i, bit in enumerate(seq):
        g.set(port[0], port[1], on if bit == "1" else off)
        g.step()
        if trace is not None:
            trace.append((i + 1, bit, {p: g.get(*p) for p in CELLS}))
    for _ in range(settle):
        g.set(port[0], port[1], off)
        g.step()
    return g


def score(g, target):
    return sum(1 for k, v in target.items() if g.get(*k) == v)


def show(g):
    return " ".join("%s=%s" % (LABEL[p], nm(g.get(*p))) for p in CELLS)


def misses(g, target):
    return ", ".join("%s %s not %s" % (LABEL[k], nm(g.get(*k)), nm(v))
                     for k, v in target.items() if g.get(*k) != v)


def main():
    print("Figure 46, the vertical advance as printed")
    print("printed string, 19 bits: %s" % SEQ_B)
    print()

    g = build()
    g.run(60)
    print("control, frame (a), 60 steps, no stimulus: %d of 5" % score(g, FRAME_A))
    g = drive(build(), SP_PORT, "0" * len(SEQ_B))
    print("control, s'/o held quiescent for 19 steps: %d of 5" % score(g, FRAME_A))
    print()

    print("stage (b), the printed string into each printed port:")
    for name, port in PORTS:
        for klass in ("ordinary", "special"):
            g = drive(build(), port, SEQ_B, klass)
            print("  into %-4s as %-8s  %d of 5   %s"
                  % (name, klass, score(g, FRAME_B), misses(g, FRAME_B) or "all five match"))
    print()

    print("stage (b), the printed string into s, bit by bit (the port chapter 24 names):")
    trace = []
    g = drive(build(), S_PORT, SEQ_B, "ordinary", trace=trace)
    print("  bit  %s" % "  ".join("%-5s" % LABEL[p] for p in CELLS))
    print("  0    %s" % "  ".join("%-5s" % nm(FRAME_A[p]) for p in CELLS))
    for i, bit, st in trace:
        if i % 1 == 0:
            print("  %-4d %s" % (i, "  ".join("%-5s" % nm(st[p]) for p in CELLS)))
    print("  settle %s" % show(g))
    print()

    print("stage (c) from frame (b), every printed port, both classes:")
    base = {k: v for k, v in FRAME_B.items() if v != U}
    best = (0, "")
    for name, port in PORTS:
        for klass in ("ordinary", "special"):
            g = drive(Grid(dict(base)), port, SEQ_C, klass)
            n = score(g, FRAME_C)
            print("  into %-4s as %-8s  %d of 5   %s"
                  % (name, klass, n, misses(g, FRAME_C) or "all five match"))
            if n > best[0]:
                best = (n, "%s as %s" % (name, klass))
    print("  best from the three printed ports: %d of 5 (%s)" % best)
    print()

    print("the smallest change of the drive that reaches each frame:")
    hits = 0
    for phase in range(7):
        g = Grid({k: v for k, v in FRAME_A.items() if v != U})
        on_sp, off_sp = port_states(SP_PORT, "ordinary")
        on_s, off_s = port_states(S_PORT, "ordinary")
        n = max(len(SEQ_B), phase + 1)
        a = SEQ_B.ljust(n, "0")
        b = ("0" * phase + "1").ljust(n, "0")
        for i in range(n):
            g.set(SP_PORT[0], SP_PORT[1], on_sp if a[i] == "1" else off_sp)
            g.set(S_PORT[0], S_PORT[1], on_s if b[i] == "1" else off_s)
            g.step()
        for _ in range(SETTLE):
            g.set(SP_PORT[0], SP_PORT[1], off_sp)
            g.set(S_PORT[0], S_PORT[1], off_s)
            g.step()
        if score(g, FRAME_B) == 5:
            hits += 1
    print("  (b) the printed string held in s'/o, plus one pulse into s: 5 of 5 at %d of 7"
          " phases" % hits)
    g = drive(build(), SP_PORT, SEQ_B, "ordinary")
    print("      (the string in s'/o alone: %d of 5, %s)"
          % (score(g, FRAME_B), misses(g, FRAME_B)))
    for port, d in C_ENTRY:
        for klass in ("special", "ordinary"):
            g = Grid(dict(base))
            on, off = (T(1, d, 1), T(1, d, 0)) if klass == "special" else (T(0, d, 1), T(0, d, 0))
            for bit in C_FEED:
                g.set(port[0], port[1], on if bit == "1" else off)
                g.step()
            for _ in range(SETTLE):
                g.set(port[0], port[1], off)
                g.step()
            print("  (c) %s into %-7s as %-8s  %d of 5   %s"
                  % (C_FEED, port, klass, score(g, FRAME_C), misses(g, FRAME_C) or "all five match"))


if __name__ == "__main__":
    main()
