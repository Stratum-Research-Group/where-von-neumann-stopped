#!/usr/bin/env python3
"""SLOT3-SHARED-DELAY: three Step 3 slots on Variant B's band, one shared delay.

STATUS: LAYOUT ONLY. The three slots and the A distribution confluent are built
and the distances are printed; the runs are NOT laid, so this gate measures
nothing yet and exits 1 on purpose.

Generalises step3_slot_from_band_gate.py (3809263), which places one slot and
passes: A from the b0 export row 14, B from the b1 export row 22 through the
one-confluent ordinary-to-special bridge, strobe from the advance train.

WHY THE LAYOUT IS THIS
  One confluent per bit line is the distribution point: it fires once and excites
  the first cell of three runs on the same step, so the three runs must be the
  same length. A run's length parity is fixed by the Manhattan distance it has to
  cover, and padding a run with meanders adds cells two at a time, so the slots
  must be placed so all three runs have the same parity before any padding is
  added. DA at (60,100) with A inputs at (row,94) for rows 66, 86, 106 gives
  Manhattan distances of 12, 32 and 52 from DA, all even, and from DA's three
  usable neighbours 11, 31 and 51, all odd. So the padding is an even number of
  cells for each run and the layout can be equalised with meanders alone.

  Three slots at rows 66, 86 and 106 in column 90 are 20 rows apart, so the slot
  bodies (which span row-5 to row+4) do not touch.

Run:  WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/step3_three_slots_gate.py
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))
import variant_b as vb
import vn29

T, C = vn29.T, vn29.C
R, UP, LEFT, DN = vn29.DIR_RIGHT, vn29.DIR_UP, vn29.DIR_LEFT, vn29.DIR_DOWN
O_R, O_U, O_L, O_D = T(0, R, 0), T(0, UP, 0), T(0, LEFT, 0), T(0, DN, 0)
SO_U = T(1, UP, 0)

COL = 90
SLOT_ROWS = [66, 86, 106]
DA = (60, 100)
TRAIN_ROWS = [50, 54, 58]


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def build(bits_4=(1, 0, 0, 0)):
    cells, owners = vb.build_variant_b(bits_4=bits_4)

    def put(pos, val, who):
        vb.set_guarded(cells, owners, pos, val, who)

    for k, r in enumerate(SLOT_ROWS):
        put((r, COL), C(0, 0), "slot%d_cf" % k)
        put((r + 1, COL), O_R, "slot%d_out" % k)
        for c in range(1, 5):
            put((r, COL + c), O_L, "slot%d_A" % k)
            put((r + 1, COL + c), O_R, "slot%d_arm" % k)
        for rr in range(r - 1, r - 5, -1):
            put((rr, COL), O_D, "slot%d_strobe" % k)
        for rr in range(r + 2, r + 5):
            put((rr, COL), SO_U, "slot%d_B" % k)
    put(DA, C(0, 0), "dist_A")
    return cells, owners


def main():
    cells, _ = build()
    print("cells %d (band + three slots + the A distribution confluent)" % len(cells))
    for k, r in enumerate(SLOT_ROWS):
        print("slot %d: cf (%d,%d)  A input (%d,%d)  arm probe (%d,%d)  "
              "strobe far (%d,%d)  B far (%d,%d)"
              % (k, r, COL, r, COL + 4, r + 1, COL + 4, r - 5, COL, r + 4, COL))
    print("Manhattan from DA %s to each A input: %s"
          % (DA, [manhattan(DA, (r, COL + 4)) for r in SLOT_ROWS]))
    print("Manhattan from DA's neighbours (61,100), (60,99), (60,101): %s"
          % [[manhattan(n, (r, COL + 4)) for r in SLOT_ROWS]
             for n in ((61, 100), (60, 99), (60, 101))])
    print("GATE SLOT3-SHARED-DELAY: layout only, routes not laid, nothing measured")
    return 1


if __name__ == "__main__":
    sys.exit(main())
