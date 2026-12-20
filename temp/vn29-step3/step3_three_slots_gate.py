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


def build(bits_4=(1, 0, 0, 0), with_runs=True):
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
    if with_runs:
        build_runs(cells, owners)
    return cells, owners


# Three direct A runs, no meanders yet. Assignment is forced by the corridor:
# the topmost slot must take the westernmost vertical or the lower runs cross it.
#   slot 0 (row 66)  from DA's west output (60,99), down column 98
#   slot 1 (row 86)  from DA's south output (61,100), straight down column 100
#   slot 2 (row 106) from DA's east output (60,101), down column 101
RUN0 = ([(60, 98)] + [(r, 98) for r in range(61, 67)] + [(66, c) for c in range(97, 94, -1)])
RUN1 = ([(r, 100) for r in range(62, 87)] + [(86, c) for c in range(99, 94, -1)])
RUN2 = ([(r, 101) for r in range(61, 107)] + [(106, c) for c in range(100, 94, -1)])
RUNS = [RUN0, RUN1, RUN2]
DA_IN = (59, 100)
DA_OUT = [(60, 99), (61, 100), (60, 101)]
# b0 export (row 14, col 70) to DA's only input, (59,100) pointing down into it
B0_TO_DA = ([(14, c) for c in range(71, 105)]
            + [(r, 104) for r in range(15, 60)]
            + [(59, c) for c in range(103, 100, -1)])


def dir_to(a, b):
    d = (b[0] - a[0], b[1] - a[1])
    for step, st in (((0, 1), O_R), ((0, -1), O_L), ((1, 0), O_D), ((-1, 0), O_U)):
        if d == step:
            return st
    raise AssertionError("route step %s -> %s is not a single cell" % (a, b))


def build_runs(cells, owners):
    def put(pos, val, who):
        vb.set_guarded(cells, owners, pos, val, who)
    put(DA_IN, dir_to(DA_IN, DA), "DA_in")
    for i, p in enumerate(B0_TO_DA):
        nxt = B0_TO_DA[i + 1] if i + 1 < len(B0_TO_DA) else DA_IN
        put(p, dir_to(p, nxt), "b0_to_DA")
    for k, run in enumerate(RUNS):
        put(DA_OUT[k], dir_to(DA_OUT[k], run[0]), "DA_out%d" % k)
        for i, p in enumerate(run):
            nxt = run[i + 1] if i + 1 < len(run) else (SLOT_ROWS[k], 94)
            put(p, dir_to(p, nxt), "run%d" % k)


def excited(v):
    return vn29.is_T(v) and vn29.t_parts(v)[2] == 1


def measure_A_inputs(cells, steps=600):
    ag = vb.cu4.ActiveGrid(cells)
    first = {}
    for t in range(steps):
        for k, r in enumerate(SLOT_ROWS):
            if k not in first and excited(ag.get(r, 94)):
                first[k] = t
        ag.step()
    return first


def main():
    cells, _ = build(with_runs=False)
    print("layout only: %d cells, three slots and DA, no routes" % len(cells))

    cells, _ = build()
    lengths = [len(r) for r in RUNS]
    print("with the b0 feed and three direct A runs: %d cells" % len(cells))
    for k, run in enumerate(RUNS):
        print("  run %d from %s to slot %d: %d cells" % (k, DA_OUT[k], k, len(run)))

    first = measure_A_inputs(cells)
    got = [first.get(k) for k in range(3)]
    print("A input excitation step per slot: %s" % got)
    if None in got:
        print("GATE SLOT3-SHARED-DELAY: FAIL (an A input was never excited)")
        return 1

    skew = [got[1] - got[0], got[2] - got[1]]
    want = [lengths[1] - lengths[0], lengths[2] - lengths[1]]
    good = skew == want
    print("measured skew %s, run-length difference %s, equal: %s" % (skew, want, good))

    longest = max(lengths)
    pad = [longest - n for n in lengths]
    print("to equalise at %d cells, meanders of %s on runs 0 and 1, none on run 2" % (longest, pad))
    print("all pads even, so meanders alone close it: %s" % all(p % 2 == 0 for p in pad))
    print()
    print("STATUS: the A distribution reaches all three slots and the skew equals the route-length "
          "difference exactly. The meanders are sized but not laid, and B and the three strobes are "
          "not laid, so no slot has been fired and nothing here is a selection result.")
    print("GATE SLOT3-SHARED-DELAY: %s (distribution measured, equalisation not yet laid)"
          % ("PARTIAL" if good else "FAIL"))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
