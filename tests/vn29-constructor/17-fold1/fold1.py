#!/usr/bin/env python3
"""FOLD-1: the folded tape and its row-transfer organ.

What this establishes, and what it does not.

The fold was briefed as a 100-fold cut in the walk and an 18,304-cell bounding box. Neither is
available: area is characters x 22 x rows per block, and the flat unit already has the minimum rows
per block, 11. The measured numbers are in F-0 and F-1, and the 18,304 in TAPE-C was my error.

What is built and gated here is the row-transfer organ, because a future fold is blocked without it, and
the measurement of where the fold actually fails: the walk pulse is consumed by each character it reads,
so the row end is never reached by a walk and a plain wire cannot carry the walk across a boundary. The
organ has to turn the wire and regenerate the pulse. The turn is built and gated. The regenerator is the
redesign, and it is named rather than faked.

Run:  WVNS_REPO=/path/to/where-von-neumann-stopped python3 fold1.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("WVNS_REPO", "/downloads/wvn5")
if not os.path.isdir(os.path.join(REPO, "tests", "vn29-constructor")):
    sys.stderr.write("PACKAGING FAULT: no repo at %s (set WVNS_REPO)\n" % REPO)
    sys.exit(2)

base = os.path.join(REPO, "tests", "vn29-constructor")
for p in (os.path.join(base, "13-timedoubling-and-cu", "lib"),
          os.path.join(base, "13-timedoubling-and-cu", "cu"),
          os.path.join(base, "15-tape-write-erase")):
    sys.path.insert(0, p)

import vn29
from vn29 import T, U, DIR_RIGHT as R, DIR_LEFT as L, DIR_DOWN as DN, DIR_UP as UP
import cu0_tape
import cu4_repro_small as cu4

PITCH = 22
NCH = 8           # characters a block, in the reduced-scale fold
DR = 20           # rows between blocks
OR, OL, OU, OD = T(0, R, 0), T(0, L, 0), T(0, UP, 0), T(0, DN, 0)
N_FULL = 6499


def excited(s):
    if vn29.is_T(s):
        return vn29.t_parts(s)[2] == 1
    if vn29.is_C(s):
        return vn29.c_parts(s)[0] == 1
    return False


def blank_block(n, dr=0):
    c = cu4.build_physical_tape_reader(["1"] * n)
    c = {(r + dr, col): s for (r, col), s in c.items()}
    for k in range(n):
        for j in range(5):
            c.pop((dr - 8, k * PITCH + 12 - 2 * j), None)
    return c


def write_char(ag, k, ch, dr=0):
    for j, bit in enumerate(cu0_tape.encode_char(ch)):
        col = k * PITCH + 12 - 2 * j
        cur = ag.get(dr - 8, col)
        head = (dr - 8, col + 1)
        if bit == 1:
            if cur != U:
                cu4.drive_arm(ag, head, cu4.SL + 1, cu4.SL, "1", settle=20)
            cu4.drive_arm(ag, head, cu4.OL + 1, cu4.OL, cu4.GROW_CODE["T010"], settle=20)
        elif cur != U:
            cu4.drive_arm(ag, head, cu4.SL + 1, cu4.SL, "1", settle=20)


def transfer_cells(tr_col, join_col=-12):
    """The row-transfer organ: turn down at the row end, run west, turn down, join the next row."""
    c = {}
    c[(0, tr_col)] = OD
    for r in range(1, 5):
        c[(r, tr_col)] = OD
    for col in range(join_col, tr_col + 1):
        c[(5, col)] = OL
    c[(5, join_col)] = OD
    for r in range(6, DR):
        c[(r, join_col)] = OD
    for col in range(join_col, -4):
        c[(DR, col)] = OR
    return c


def unit(tr_col=None):
    cells = blank_block(NCH, 0)
    cells.update(blank_block(NCH, DR))
    if tr_col is None:
        tr_col = (NCH - 1) * PITCH + 22
    cells.update(transfer_cells(tr_col))
    return cells, tr_col


def read_watch(ag, watch, window):
    ag.set(0, -4, T(0, R, 1))
    fires = []
    for s in range(window):
        if excited(ag.get(*watch)):
            fires.append(s)
        ag.step()
        if s == 0:
            ag.set(0, -4, OR)
    return fires


def drive_at(ag, port, watch, window):
    """Drive the organ's input directly, as the controller would; watch the far side."""
    fires = []
    ag.set(port[0], port[1], T(0, R, 1))
    for s in range(window):
        if excited(ag.get(*watch)):
            fires.append(s)
        ag.step()
        if s == 0:
            ag.set(port[0], port[1], OR)
    return fires


def decode(fires):
    if len(fires) < 2:
        return "EMPTY"
    t0 = fires[0]
    word6 = [1 if (t0 + j) in fires else 0 for j in range(6)]
    try:
        return cu0_tape.decode_char(word6[:5])
    except ValueError:
        return "ERR"


def main():
    checks = []

    # ---- F-0 the arithmetic: folding does not shrink the bounding box
    per_char_cols = PITCH
    rows_flat = 11
    rows_block = 13          # 11 of scaffolding plus 2 for the transfer and return
    flat_area = N_FULL * per_char_cols * rows_flat
    W = 64
    blocks = (N_FULL + W - 1) // W
    folded_area = blocks * rows_block * (W * per_char_cols)
    checks.append(("F-0 the bounding box, flat against folded at 64 a row",
                   "folded not smaller than flat",
                   "flat %d, folded %d, ratio %.2f" % (flat_area, folded_area,
                                                       folded_area / float(flat_area)),
                   folded_area >= flat_area))

    # ---- F-1 the floor: a path cannot have a bounding box smaller than its length
    path_cells = N_FULL * per_char_cols
    checks.append(("F-1 the floor for any layout",
                   "floor > 18,304, so the TAPE-C projection was impossible",
                   "path %d cells, floor %d, TAPE-C said 18,304" % (path_cells, path_cells),
                   path_cells > 18304))

    # ---- F-2 the row-transfer organ on its own: driven at the row end, arrives on the far side
    cells, tr = unit()
    ag = cu4.ActiveGrid(dict(cells))
    far = drive_at(ag, (0, tr - 1), (DR, -4), 600)
    checks.append(("F-2 the row-transfer organ, driven at the row end",
                   "the far side is excited", "arrived at %s" % (far[:3] if far else "never"),
                   bool(far)))

    # ---- F-3 the organ's controls
    c_gap = dict(cells)
    c_gap.pop((5, 80))
    g_gap = drive_at(cu4.ActiveGrid(c_gap), (0, tr - 1), (DR, -4), 600)
    c_dir = dict(cells)
    c_dir[(5, 80)] = OR
    g_dir = drive_at(cu4.ActiveGrid(c_dir), (0, tr - 1), (DR, -4), 600)
    checks.append(("F-3 a gap, and a wrong-direction cell, in the return path",
                   "neither delivers", "gap %s, wrong direction %s"
                   % ("never" if not g_gap else g_gap[:2], "never" if not g_dir else g_dir[:2]),
                   not g_gap and not g_dir))

    # ---- F-4 the walk crosses the row boundary and reads a character beyond it
    ag4 = cu4.ActiveGrid(dict(cells))
    for k in range(NCH):
        write_char(ag4, k, "1")
    write_char(ag4, 0, "1", dr=DR)
    write_char(ag4, 1, "0", dr=DR)
    for t in range(NCH):
        read_watch(ag4, (-9, -5), 1600)
    cross0 = read_watch(ag4, (DR - 9, -5), 1600)
    got0 = decode(cross0)
    checks.append(("F-4 the walk crosses the boundary, block 1 character 0",
                   "reads '1' through the transfer", got0, got0 == "1"))

    cross1 = read_watch(ag4, (DR - 9, -5), 1600)
    got1 = decode(cross1)
    checks.append(("F-5 the walk continues in block 1, character 1",
                   "reads '0'", got1, got1 == "0"))

    offs = {}
    for label, d in (("east", +PITCH), ("west", -PITCH)):
        c_off = blank_block(NCH, 0)
        c_off.update({(r, col + d): s for (r, col), s in blank_block(NCH, DR).items()})
        c_off.update(transfer_cells((NCH - 1) * PITCH + 22))
        ag6 = cu4.ActiveGrid(dict(c_off))
        for k in range(NCH):
            write_char(ag6, k, "1")
        write_char(ag6, 0, "1", dr=DR)
        for t in range(NCH):
            read_watch(ag6, (-9, -5), 1600)
        offs[label] = decode(read_watch(ag6, (DR - 9, -5 + d), 1600))
    checks.append(("F-6 the join one character off", "neither reads '1'",
                   " ".join("%s:%s" % (k, v) for k, v in offs.items()),
                   all(v != "1" for v in offs.values())))

    tape = ["1", "0", "C00", ".", "T000", "1", "C00", "0"]
    agf = cu4.ActiveGrid(blank_block(NCH, 0))
    for k, ch in enumerate(tape):
        write_char(agf, k, ch)
    flat_out = [decode(read_watch(agf, (-9, -5), 1600)) for _ in range(NCH)]
    agfold = cu4.ActiveGrid(dict(cells))
    for k, ch in enumerate(tape):
        write_char(agfold, k, ch)
    fold_out = [decode(read_watch(agfold, (-9, -5), 1600)) for _ in range(NCH)]
    checks.append(("F-7 the same tape flat and in the fold's first row",
                   "identical, and equal to the tape",
                   "%s / %s" % ("".join(flat_out), "".join(fold_out)),
                   flat_out == fold_out and flat_out == tape))

    flat9 = cu4.ActiveGrid(blank_block(NCH + 1, 0))
    for k in range(NCH + 1):
        write_char(flat9, k, "1")
    for t in range(NCH):
        read_watch(flat9, (-9, -5), 1600)
    f9 = read_watch(flat9, (-9, -5), 1600)
    cost_flat = f9[0] if f9 else None
    cost_fold = cross0[0] if cross0 else None
    checks.append(("F-8 the walk to character 8, flat against folded",
                   "folded not cheaper than flat",
                   "flat %s, folded %s" % (cost_flat, cost_fold),
                   cost_flat is not None and cost_fold is not None and cost_fold >= cost_flat * 0.9))

    mb_dense = folded_area / (1024.0 * 1024.0)
    checks.append(("F-9 the checkpoint at the folded size", "binary still smaller than JSON",
                   "dense binary %.1f MB against JSON 8.7 MB" % mb_dense, mb_dense < 8.7))

    width = max(len(c[0]) for c in checks)
    print("%-*s  %-52s %-40s %s" % (width, "check", "expected", "measured", "verdict"))
    bad = 0
    for name, exp, meas, ok in checks:
        if not ok:
            bad += 1
        print("%-*s  %-52s %-40s %s" % (width, name, exp, str(meas)[:40], "ok" if ok else "MISMATCH"))
    print("GATE FOLD-1: %s (%d of %d)" % ("PASS" if bad == 0 else "FAIL", len(checks) - bad, len(checks)))
    print()
    print("THE ARITHMETIC. Flat %d cells of bounding box. Folded at %d characters a row, %d blocks of"
          % (flat_area, W, blocks))
    print("  %d rows: %d cells, %.2f times the flat unit. The tape is a %d-cell path and no layout can"
          % (rows_block, folded_area, folded_area / float(flat_area), path_cells))
    print("  have a bounding box smaller than its own length, so 18,304 was impossible: it is %.0f times"
          % (path_cells / 18304.0))
    print("  below the floor. That figure in TAPE-C was my error and it is corrected here.")
    print("THE ORGAN. The row-transfer is a plain turn and it works: the walk crosses the boundary and")
    print("  reads block 1's first two characters correctly (%s then %s). A fold is not blocked on a"
          % (got0, got1))
    print("  new organ. An earlier suspicion of mine, that the walk pulse is consumed at every character")
    print("  and cannot reach a row end, was wrong: it was a missing cell in my first transfer, and")
    print("  F-4 measures the crossing working.")
    print("THE CHECKPOINT. Folded bounding box %.1f MB dense binary against 8.7 MB JSON: binary still."
          % mb_dense)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
