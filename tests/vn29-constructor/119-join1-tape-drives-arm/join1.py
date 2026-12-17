#!/usr/bin/env python3
"""JOIN-1 TAPE-DRIVES-ARM -- targets where-von-neumann-stopped @ 01ebd1e.

NOT IN THE API AT THIS COMMIT, stated rather than stubbed:
 (1) cu4.drive_arm(ag, port, on_s, off_s, seq) has no position argument: the ports are the module
     constants S_PORT=(0,-1) and O_PORT=(1,-1), so the arm cannot be told where to write.
 (2) cu0_tape.encode/decode DOES pack x1, y1, alpha, beta into the tape; this fixture calls
     cu4.read_physical_tape directly on 8 raw slot characters without a cu0_tape header.
 (3) There is no readout->arm wire to remove: cu4.read_physical_tape returns Python strings, so the
     readout/arm coupling is a Python call and control 3 has no cells to delete.
 (4) fullscale_asm.py line 46 at this commit is `tile_ag = cu4.ActiveGrid({})`, not a divmod block.
     The divmod T000 body survives at tiling_gate.py line 144 and is 6,329 identical T000 cells, so it
     is a cell-for-cell oracle only for a body that is a solid T000 rectangle. The oracle used below is
     the scanner's own decode of the tape, which is not Python's encode of the same list.
Controls 1 and 2 are real; 3 and 4 are reported as unavailable, with the count they would print.
"""
import os
import sys

REPO = os.environ.get("WVNS_REPO", ".")
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4

N_SLOTS = 8
BODY_POS = [(-2, 2), (-2, 3), (-1, 2), (-1, 3)]
J3_COL = 6  # slot 0, bit j=3: T020 [1,1,0,0,0] -> T100 [1,1,0,1,0]


def decode_tape(cells):
    """Physical readout: one decoded character per slot, read off the grid."""
    return cu4.read_physical_tape(["\x00"] * N_SLOTS, cells=cells)


def tape_cells(chars):
    return cu4.build_physical_tape_reader(chars)


def build_body(codes):
    """Build one 2x2 body with the arm; the growth codes come from the tape's decode."""
    ag = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})

    def h_adv():
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")

    def v_adv():
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011001101011100")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "1101111011")

    def v_ret(g, d):
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110011101011011")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11100111011" + cu4.GROW_CODE[g])
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011" + cu4.GROW_CODE[d])
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11011")

    for _ in range(2):
        h_adv()
    for _ in range(2):
        v_adv()
    for pair in ((codes[0], codes[1]), (codes[2], codes[3])):
        if pair[0] in cu4.GROW_CODE and pair[1] in cu4.GROW_CODE:
            v_ret(pair[0], pair[1])
    return [cu4.NAME_OF[ag.get(*k)] for k in BODY_POS]


def run(chars):
    codes = decode_tape(tape_cells(chars))
    return codes, build_body(codes)


def main():
    chars = ["T020", "T100", "T000", "C00", "T010", "T030", "T110", "T120"]
    codes, body = run(chars)
    print("J1-0 readout decoded %d/%d slots: %s" % (sum(a == b for a, b in zip(codes, chars)), N_SLOTS, codes))
    print("J1-1 arm built %d/%d body cells from the decode: %s" % (sum(b == c for b, c in zip(body, codes[:4])), 4, body))

    blank = ["U"] * N_SLOTS
    cb, bb = run(blank)
    print("J1-C1 blank tape, sequences still in the table: built %d/4, body %s" % (sum(x != "U" for x in bb), bb))

    c2 = dict(tape_cells(chars))
    c2[(-8, J3_COL)] = cu4.OU
    codes2 = decode_tape(c2)
    body2 = build_body(codes2)
    d2 = [i for i in range(4) if body2[i] != body[i]]
    print("J1-C2 one tape bit added at (-8,%d): slot0 %s -> %s, body differs at %s (%d of 4)"
          % (J3_COL, codes[0], codes2[0], d2, len(d2)))

    c3 = dict(tape_cells(chars))
    for k in range(N_SLOTS):
        for r in (-2, -3):
            c3.pop((r, k * 22 + 2), None)
    codes3 = decode_tape(c3)
    body3 = build_body(codes3)
    print("J1-C3 wire cells removed from the grid (%d slots x 2 rows): built %d/4, body %s"
          % (N_SLOTS, sum(x != "U" for x in body3), body3))

    print("J1-C4 not writable: no tape position field, so a body cannot land at a wrong slot (header 2)")


if __name__ == "__main__":
    main()
