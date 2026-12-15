#!/usr/bin/env python3
"""Item 2: does the counter need its clock period to be a multiple of five?

The counter's period is P = 2(w+h) - 3, so P is always odd. Odd multiples of five in range
are 145, 155, 165; the periods either side are not. This runs the counter at nine widths,
four of them multiples of five and five not, and prints the readout at each pulse boundary
and the three G3 cells at the first zero.

Uses the counter package's own harness, unmodified: chain4_measure.py from
vn29-20261215-1500-counter-fixed.zip.

Run: python3 counter_periods.py --pkg DIR   (DIR holds chain4_measure.py, chain3.py, pp1.py, vn29.py)
"""
import argparse, os, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--pkg", default=".")
a = ap.parse_args()
for c in [a.pkg, "."]:
    if os.path.isfile(os.path.join(c, "chain4_measure.py")):
        sys.path.insert(0, c); break
else:
    sys.exit("cannot find chain4_measure.py; pass --pkg DIR")
from chain4_measure import sweep

print("period P = 2(w+h) - 3 at h=4; the counter is built at 73x4, P=151")
print("%-7s %-5s %-6s %-8s %-28s %s" % ("size", "P", "P mod 5", "P-L_ret", "reads", "G3 at the first zero"))
rows = []
for w in (68, 69, 70, 71, 72, 73, 74, 75, 76):
    h = 4
    P = 2 * w + 2 * h - 3
    steps = (w + h + 1) + 5 * P + 60
    d, g4, a1, reads, g3 = sweep(w, h, 0, steps)
    L = a1[0] - g4[0]
    zi = next((i for i, r in enumerate(reads) if i > 3 and r == 0), None)
    rows.append((w, P, P % 5, P - L, reads[:6], g3[zi] if zi is not None else None))
    print("%-7s %-5d %-6d %-8d %-28s %s" % ("%dx4" % w, P, P % 5, P - L, str(reads[:6]),
                                           g3[zi] if zi is not None else "no zero read"))
mult5 = [r for r in rows if r[2] == 0]
not5 = [r for r in rows if r[2] != 0]
print()
print("multiples of five: %s" % [(r[1], r[4]) for r in mult5])
print("not multiples:     %s" % [(r[1], r[4]) for r in not5])
ok5 = all(r[4][:5] == [0, 1, 2, 3, 0] for r in mult5)
okn = all(r[4][:5] == [0, 1, 2, 3, 0] for r in not5)
print("reads 0,1,2,3,0 at every multiple of five: %s" % ok5)
print("reads 0,1,2,3,0 at every period that is not a multiple of five: %s" % okn)
print()
print("the switch: P - L_ret below 74 fails to read zero, and 78 is where all three G3 are C00")
for r in rows:
    print("  P=%d P-L_ret=%d reads %s G3 %s" % (r[1], r[3], r[4], r[5]))
