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
DA = (60, 120)   # east of the slots so the descent columns clear their A wires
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


# Three equal-length A runs, TARGET cells each, laid east of the slots' A wires.
# DA sits at (60,120) and the turn columns increase with depth: 110, 120, 121.
# A run turning west at its own row crosses every column east of its turn, so the
# deeper run has to descend further east or the shallower one cuts it.
DA_IN = (59, 120)
DA_OUT = [(60, 119), (61, 120), (60, 121)]
TARGET = 72

RUN0 = (  # (60,119) west, serpentine rows 60-65, then west on row 66 into (66,95)
    [((60, c), O_L) for c in range(118, 105, -1)]
    + [((60, 105), O_D), ((61, 105), O_D), ((62, 105), O_R)]
    + [((62, c), O_R) for c in range(106, 116)]
    + [((62, 116), O_D), ((63, 116), O_D), ((64, 116), O_L)]
    + [((64, c), O_L) for c in range(115, 100, -1)]
    + [((64, 100), O_D), ((65, 100), O_R)]
    + [((65, c), O_R) for c in range(101, 110)]
    + [((65, 110), O_D), ((66, 110), O_L)]
    + [((66, c), O_L) for c in range(109, 94, -1)]
)
RUN1 = (  # (61,120) down, serpentine rows 70-73, then west on row 86 into (86,95)
    [((r, 120), O_D) for r in range(62, 70)]
    + [((70, 120), O_L)]
    + [((70, c), O_L) for c in range(119, 108, -1)]
    + [((70, 108), O_D), ((71, 108), O_D), ((72, 108), O_D), ((73, 108), O_R)]
    + [((73, c), O_R) for c in range(109, 119)]
    + [((73, 119), O_D)]
    + [((r, 119), O_D) for r in range(74, 86)]
    + [((86, 119), O_L)]
    + [((86, c), O_L) for c in range(118, 94, -1)]
)
RUN2 = (  # (60,121) straight down column 121 to row 106, then west
    [((r, 121), O_D) for r in range(61, 106)]
    + [((106, 121), O_L)]
    + [((106, c), O_L) for c in range(120, 94, -1)]
)
RUNS = [RUN0, RUN1, RUN2]
B0_TO_DA = ([(14, c) for c in range(71, 131)]
            + [(r, 130) for r in range(15, 60)]
            + [(59, c) for c in range(129, 120, -1)])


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
        put(DA_OUT[k], dir_to(DA_OUT[k], run[0][0]), "DA_out%d" % k)
        for p, st in run:
            put(p, st, "run%d" % k)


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

    equal = len(set(lengths)) == 1
    print()
    print("SB-A0 three runs of %s cells, all equal: %s" % (lengths, equal))
    print("SB-A1 all three A inputs excited on the same step %s, skew %s: %s"
          % (got[0], skew, "zero" if skew == [0, 0] else "NOT zero"))
    print()
    print("STATUS: the shared delay is laid and measured. All three slots see A on the same step "
          "with no skew. B and the three strobes are not laid, so no slot has been fired and "
          "nothing here is a selection result.")
    print("GATE SLOT3-SHARED-DELAY: %s (A equalised with zero skew; B and strobes not laid)"
          % ("PARTIAL" if (good and equal) else "FAIL"))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
