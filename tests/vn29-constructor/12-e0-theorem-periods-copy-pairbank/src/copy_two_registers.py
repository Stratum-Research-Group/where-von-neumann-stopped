#!/usr/bin/env python3
"""Item 3: a Copy that writes two registers from one input -- the two placements the paper names.

Chapter 14, closure 3, names the target: one input pair, two output pairs at least 22 columns or
22 rows apart so two consumers do not collide, both written on the same walk, with the natural
candidates a Copy writing a second copy at input plus (1,42) or input plus (23,21).

This tests the two named placements geometrically, using the ant machine package's own gate
transcription (antlib.py: place(), bfs_corridor()) and its own Copy body. For each placement it
asks the two questions a single walk needs:

  (a) can the ant walk from the first Copy's exit to the second Copy's entry?
  (b) can a corridor carry the value from the first Copy's output pair to the second Copy's
      input pair?

A placement that fails either cannot give a Copy that writes two registers on one walk.

Run: python3 copy_two_registers.py --pkg DIR   (DIR holds antlib.py)
"""
import argparse, os, sys

ap = argparse.ArgumentParser()
ap.add_argument("--pkg", default=".")
a = ap.parse_args()
for c in [a.pkg, ".", "/downloads/ant/antmachine"]:
    if os.path.isfile(os.path.join(c, "antlib.py")):
        sys.path.insert(0, c); break
else:
    sys.exit("cannot find antlib.py; pass --pkg DIR")
from antlib import *

P1 = place('COPY', 0, 0)
BOX = (-60, -60, 160, 160)
print("Copy body: %d by %d cells" % (len(GATES['COPY'][0][0]), len(GATES['COPY'][0])))
print("first Copy: in1 %s, out %s, entry %s, exit %s"
      % (P1['in1'], P1['out'], P1['entry'], P1['exit']))
print()
for ox, oy, label in ((1, 42, "input plus (1,42)"), (23, 21, "input plus (23,21)")):
    P2 = place('COPY', ox, oy)
    forbidden = (set(P1['body']) | set(P2['body']) | set(P1['in1']) | set(P2['in1'])
                 | set(P1['out']) | set(P2['out']))
    sep = min(max(abs(x1 - x2), abs(y1 - y2)) for (x1, y1) in P1['out'] for (x2, y2) in P2['out'])
    print("%s" % label)
    print("  second Copy: in1 %s, out %s, entry %s, exit %s"
          % (P2['in1'], P2['out'], P2['entry'], P2['exit']))
    print("  closest distance between the two output pairs: %d" % sep)
    r_ant = bfs_corridor(P1['exit'], P2['entry'], forbidden, BOX, retries=40)
    print("  (a) ant path, first exit to second entry: %s"
          % ("none" if r_ant is None else "%d cells" % len(r_ant[0])))
    got = []
    for src in P1['out']:
        for dst in P2['in1']:
            r = bfs_corridor(src, dst, forbidden, BOX, retries=40)
            if r is not None:
                got.append((src, dst, len(r[0])))
    print("  (b) value path, first output pair to second input pair: %s"
          % ("none" if not got else "%s" % got))
    print()

# bounded placement sweep, stated grid only, for the record
print("placement sweep over a stated grid: copies at (dx,dy), dx -24..24 step 8, dy 24..56 step 8,")
print("  output pairs at least 22 apart. This bounds placements of two drawn Copy bodies;")
print("  it is not a search over new bodies.")
box = (-60, -60, 160, 160)
both = 0
tested = 0
for dx in range(-24, 25, 8):
    for dy in range(24, 57, 8):
        P2 = place('COPY', dx, dy)
        if P1['body'] & P2['body']:
            continue
        if min(max(abs(x1 - x2), abs(y1 - y2)) for (x1, y1) in P1['out'] for (x2, y2) in P2['out']) < 22:
            continue
        tested += 1
        forbidden = (set(P1['body']) | set(P2['body']) | set(P1['in1']) | set(P2['in1'])
                     | set(P1['out']) | set(P2['out']))
        ra = bfs_corridor(P1['exit'], P2['entry'], forbidden, box, retries=6)
        rv = None
        for src in P1['out']:
            for dst in P2['in1']:
                rv = rv or bfs_corridor(src, dst, forbidden, box, retries=6)
        print("  (%d,%d): ant path %s, value path %s"
              % (dx, dy, "yes" if ra else "no", "yes" if rv else "no"))
        if ra and rv:
            both += 1
print("  placements tested: %d, admitting both paths: %d" % (tested, both))
