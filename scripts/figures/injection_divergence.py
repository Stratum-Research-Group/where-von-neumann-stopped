#!/usr/bin/env python3
"""Figure 49, the starting-stimulus injection, as printed: the divergence, measured.

This is a record, not a figure source. Chapter 24 carries the injection as unread, and the
one reading available here, the 600-dpi mixed-class one, delivers no pulse at all. What the
run supports is the negative and the two class-consistent drives that do work, so there is
no trace to draw.

The block, as the retreat suite builds it (Burks Fig. 49; chapter 24):

    receiver   (-2,4) and (-2,5), the two cells the starting stimulus has to set
    arm tip    (-1,3) T100  (-1,4) T100
               ( 0,3) T110  ( 0,4) T010
    ports      o  (1,4)  below the tip's right column, ordinary-up
               s  (1,3)  below the tip's left column, special-up

A pass is one excited pulse arriving at (-2,5), which is the starting stimulus, with the arm
tip left as it was.

Run: python3 scripts/figures/injection_divergence.py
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

RECV = ((-2, 4), (-2, 5))
TIP = {(-1, 3): SR, (-1, 4): SR, (0, 3): SU, (0, 4): OU}
PORT_NAME = {(1, 4): "o", (1, 3): "s"}
PORT_STATE = {(1, 4): OU, (1, 3): SU}

READINGS = [
    ("as read at 600 dpi, mixed class, ordinary receiver",
     OR, [((1, 4), "11100"), ((1, 4), "1"), ((1, 3), "11011")]),
    ("class-consistent, ordinary stimulus, ordinary receiver",
     OR, [((1, 4), "110001"), ((1, 4), "1"), ((1, 3), "11011")]),
    ("class-consistent, special stimulus, special receiver",
     SR, [((1, 4), "11100"), ((1, 3), "1"), ((1, 4), "11011")]),
]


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


def run(steps_spec, recv=OR, settle=12, trace=False):
    g = Grid({RECV[0]: recv, RECV[1]: recv})
    g.cells.update(TIP)
    fired, fired_at = False, None
    t = 0
    for port, seq in steps_spec:
        off = PORT_STATE[port]
        on = off + 1
        for bit in seq + "0" * settle:
            g.set(port[0], port[1], on if bit == "1" else off)
            g.step()
            t += 1
            if not fired and g.get(*RECV[1]) == recv + 1:
                fired, fired_at = True, t
            if trace:
                print("    t=%2d %s  receiver %s %s  tip %s"
                      % (t, bit, nm(g.get(*RECV[0])), nm(g.get(*RECV[1])),
                         "  ".join("%s=%s" % (p, nm(g.get(*p))) for p in TIP)))
        g.set(port[0], port[1], U)
    restored = all(g.get(*p) == v for p, v in TIP.items())
    return fired, fired_at, restored, g


def main():
    print("Figure 49, the starting-stimulus injection")
    print("receiver %s, arm tip %s" % (RECV, "  ".join("%s=%s" % (p, nm(v)) for p, v in TIP.items())))
    print()
    for name, recv, spec in READINGS:
        print("%s (receiver %s)" % (name, nm(recv)))
        for port, seq in spec:
            print("  %-2s %s %s into %s" % (PORT_NAME[port], nm(PORT_STATE[port]), seq, port))
        fired, at, restored, g = run(spec, recv)
        print("  starting pulse at %s: %s%s" % (RECV[1], "yes" if fired else "no",
                                                 (" at t=%d" % at) if fired else ""))
        print("  tip after the drive: %s   restored: %s"
              % ("  ".join("%s=%s" % (p, nm(g.get(*p))) for p in TIP), restored))
        print()


if __name__ == "__main__":
    main()
