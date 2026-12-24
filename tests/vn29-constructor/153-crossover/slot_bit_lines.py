#!/usr/bin/env python3
"""SLOT-BIT-LINES: two bit lines per slot, each a routed reader's delivered level.

Why not one band with more taps (measured, and it is the finding):
  the routed band is sealed. Its four leaf gates sit at (2, cg-1), one per bit, and each
  fires exactly on that bit (probe3: b0 at t=167, b1 at 186, b2 at 205, b3 at 224 for the
  ten characters). But every tap is enclosed: row 0 is the SO bus from column -174 to 41,
  rows 16/18 are the H-tree runs, row 20 is the tape-to-root run from 16 to 80, and the
  four H-tree verticals at -12, 6, 24, 42 cut the interior into four sealed strips. A BFS
  over every free cell from (2,5) and (2,23) to any cell below row 24 reaches nothing.
  So a second bit cannot leave that band, and the level cannot be tapped either (a T cell
  reads only the cell it points at).

What is built instead, and it is cell level: a second routed reader per slot, on its own
tape row, with the rail order permuted so that bit 1 of the character sits on rail 3, the
one rail the band delivers. Two bands, two delivered levels, no host act after t=0.

DELIVERED: bit 3 of the character from band A (identity rails), bit 1 from band B
(rails permuted to b0,b2,b3,b1). Both are levels at the far end of their own routes.
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
for _p in ("13-timedoubling-and-cu/cu", "13-timedoubling-and-cu/lib", "07-clock-sizing-and-boundary",
           "149-tape-reader-mc", "153-crossover", "09-decoder-and-recognizer"):
    sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", _p))
import cu4_repro_small as cu4
import vn29
import tape_reader_mc as tr
import reader_b3_routed as rbr

O_R = vn29.T(0, vn29.DIR_RIGHT, 0)
BAND_ROW = {0: 0, 1: 40}          # band A at rows -11..23, band B 40 lower
PERM = (0, 2, 3, 1)               # rail j carries bit PERM[j]; rail 3 carries bit 1
FAR_COL = 84                      # each band's b3 route descends this column


def excited(st):
    return ((vn29.is_T(st) and vn29.t_parts(st)[2] == 1)
            or (vn29.is_C(st) and vn29.c_parts(st)[0] == 1))


def _rewrite_rails(cells, ch, code):
    """Rewrite the five-cell tape rails of a built band to `code` (4 chars)."""
    for c in range(0, 80):                      # the loop, not the tap at column 80
        cells[(tr.R_TAPE, c)] = tr.O_R
    for j, bit in enumerate(code):
        if bit == "1":
            cells[(tr.R_TAPE, 57 - 19 * j)] = vn29.T(0, vn29.DIR_RIGHT, 1)


def build_slot(ch, permute_b=False, sever_b=False):
    """Two bands for one character. Returns (cells, probes, owners)."""
    cells, owner = {}, {}

    def put(pos, st, who):
        if pos in cells:
            raise AssertionError("collision at %s: %s vs %s" % (pos, owner[pos], who))
        cells[pos] = st
        owner[pos] = who

    for band in (0, 1):
        ro = BAND_ROW[band]
        who = "band%d" % band
        b = rbr.build_routed([ch], attach_readout=True)
        if band == 1 and permute_b:
            _rewrite_rails(b, ch, [tr.CHAR_CODE[ch][k] for k in PERM])
        for (r, c), st in b.items():
            put((r + ro, c), st, who)
    if sever_b:
        # Two cells, not one: a one-cell gap in a level line does not sever it. Measured:
        # removing (55,84) alone still leaves the far end excited from t=457, because the
        # U cell in the gap becomes S_eps and the Figure 10 tree relays the level on.
        # Removing (54,84) and (55,84) takes the far end to 0 for all 800 steps.
        for r in (BAND_ROW[1] + 14, BAND_ROW[1] + 15):
            cells.pop((r, FAR_COL), None)
    probes = {"bit3": (BAND_ROW[0] + 15, FAR_COL), "bit1": (BAND_ROW[1] + 15, FAR_COL)}
    return cells, probes, owner


def read_lines(ag, probes):
    return {k: 1 if excited(ag.get(*p)) else 0 for k, p in probes.items()}


def run(ch, steps=800, permute_b=False, sever_b=False):
    cells, probes, _ = build_slot(ch, permute_b=permute_b, sever_b=sever_b)
    ag = cu4.ActiveGrid(cells)
    seen = {k: [] for k in probes}
    for t in range(1, steps + 1):
        ag.step()
        for k, p in probes.items():
            if excited(ag.get(*p)):
                seen[k].append(t)
    return seen, len(cells)


def expected(ch):
    code = tr.CHAR_CODE[ch]
    return {"bit3": int(code[3]), "bit1": int(code[1])}


def level(seen, key):
    """A line carries a bit iff its far end is excited for a sustained run, not one step."""
    return 1 if len(seen[key]) > 100 else 0
