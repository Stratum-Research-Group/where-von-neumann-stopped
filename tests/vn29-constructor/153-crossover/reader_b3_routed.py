#!/usr/bin/env python3
"""READER-B3-ROUTED: the standalone reader band, shifted 20 columns west, with b3
routed out of store 3's b port to a readout gate.

The band is built by tape_reader_mc.build_mc_and_store(band_dx=20), so the stores,
the four start gates, the SO bus and the four H-tree leaves are the standalone ones
cell for cell, only 20 columns west. The shift is inside the builder, not a
translation of a finished grid: the tape row, the pitch and the bit columns do not
move, and the tape tap still runs down column 80.

Why 20: at COL0 66 store 3's b port is (12,79) and drives (12,80), which is the tap
vertical, so b3 has no free output. At COL0 46 the b port is (12,59), drives
(12,60), and column 60 is free all the way up: store 3's cells end at 58 and the bus
ends at 42. The bus loses the same 20 (bus_lead=20), so the j -> store map is the
standalone's: leaf tick 144 + 19j + 20 against bus tick 143 + 19j + 20.

Gone from this reader: the so_delay_3 chain (53 rows at cg-2) and the exit-to-j3
detour that fed store 3 out of band at (20,-8).
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import tape_reader_mc as trm
import cu4_repro_small as cu4
import vn29
import pp1

BAND_DX = 20
COL0_ROUTED = [c - BAND_DX for c in trm.COL0]        # -8, 10, 28, 46
R_STORE_ROUTED = [trm.R_STORE] * 4                   # 10, 10, 10, 10
B3_PORT = (trm.R_STORE + 2, COL0_ROUTED[3] + 13)     # (12, 59)
B3_UP = 60           # b3 rises here: east of store 3 (46..58) and of the bus (ends at 42)
B3_DOWN = 84         # ... and comes down here: 4 columns east of the one-character tap
GATE = (22, B3_DOWN + 2)          # readout confluent, below the band and east of the tap
STROBE_IN = (GATE[0] + 1, GATE[1])                   # (23,86), driven from below
PROBE = (GATE[0], GATE[1] + 2)                       # (22,88), gate output


def readout_pos(tape_chars):
    """(gate, strobe input, probe) for a tape of this length.

    The b3 route has to come down east of the tap, and the tap sits at
    80 + CHAR_PITCH * (n_chars - 1), so the readout moves east with the tape.
    """
    down = 84 + trm.CHAR_PITCH * (len(tape_chars) - 1)
    gate = (22, down + 2)
    return gate, (gate[0] + 1, gate[1]), (gate[0], gate[1] + 2)


def _wire_path(cells, owners, pts, owner, final):
    """Lay a wire along pts, each cell pointing at the next, the last at final."""
    for i, pos in enumerate(pts):
        nxt = pts[i + 1] if i + 1 < len(pts) else final
        dr, dc = nxt[0] - pos[0], nxt[1] - pos[1]
        assert abs(dr) + abs(dc) == 1, ("wire step not adjacent", pos, nxt)
        d = trm.O_R if dc == 1 else trm.O_L if dc == -1 else trm.O_D if dr == 1 else trm.O_U
        trm.set_wire(cells, owners, pos, d, owner)


def b3_route(tape_chars):
    """Store 3's b port to the readout gate, as an ordered list of cells.

    The band is closed on every side: the tape row at -10 (columns 0..tap), the SO bus
    at row 0, the tap vertical at column tap (rows -9..19) and the tape-to-root run at
    row 20 (columns 16..tap). Nothing can cross the tape row between column 0 and the
    tap, so the route leaves upward at column 60, crosses west of the tape's start,
    runs east one row above the tape, and comes down the open east side, four columns
    past the tap. It keeps to row -2 over the band: the four SO start gates are
    confluents on row 0, and a confluent emits into any transmission cell that does
    not point at it, so a wire on row -1 picks up all four of them.
    """
    down = 84 + trm.CHAR_PITCH * (len(tape_chars) - 1)
    gate, _, _ = readout_pos(tape_chars)
    pts = []
    pts += [(r, B3_UP) for r in range(12, -3, -1)]      # 12,60 up to -2,60
    pts += [(-2, c) for c in range(B3_UP - 1, -2, -1)]  # -2,59 west to -2,-1
    pts += [(r, -1) for r in range(-3, -12, -1)]        # -3,-1 up to -11,-1
    pts += [(-11, c) for c in range(0, down + 1)]       # -11,0 east to -11,down
    pts += [(r, down) for r in range(-10, gate[0] + 1)]  # -10,down down to 22,down
    pts += [(gate[0], gate[1] - 1)]                     # 22,down+1 into the gate
    return pts


def build_routed(tape_chars, attach_readout=True):
    """The standalone band, 20 columns west, plus the b3 route and readout gate."""
    cells = trm.build_mc_and_store(tape_chars, band_dx=BAND_DX)
    owners = {pos: "band" for pos in cells}

    if attach_readout:
        gate, strobe_in, probe = readout_pos(tape_chars)
        _wire_path(cells, owners, b3_route(tape_chars), "route_b3_out", final=gate)
        trm.set_wire(cells, owners, gate, vn29.C(0, 0), "readout_gate")
        trm.set_wire(cells, owners, strobe_in, trm.O_U, "readout_strobe")
        for c in (gate[1] + 1, gate[1] + 2):
            trm.set_wire(cells, owners, (gate[0], c), trm.O_R, "readout_gate")
    return cells


def read_bits(ag):
    return [1 if pp1.excited(ag.get(R_STORE_ROUTED[j] + 2, COL0_ROUTED[j] + 13)) else 0 for j in range(4)]


def probe_pulses(ag, steps, probe=PROBE, strobe_at=None, strobe_cell=STROBE_IN):
    """Steps the grid; returns the steps at which the gate output is excited."""
    hits = []
    for t in range(1, steps):
        if strobe_at is not None and t == strobe_at:
            ag.set(strobe_cell[0], strobe_cell[1], vn29.T(0, vn29.DIR_UP, 1))
        ag.step()
        if pp1.excited(ag.get(*probe)):
            hits.append(t)
    return hits


def build_routed_relaid(tape_chars, attach_readout=True):
    """Symmetric relayout of exit1_htree (r=16..20 -> r=24..28) with four local 16-cell SO jogs."""
    cells = build_routed(tape_chars, attach_readout=attach_readout)
    relaid = {}
    for (r, c), s in cells.items():
        if 16 <= r <= 20 and -12 <= c <= 53:
            relaid[(r + 8, c)] = s
        else:
            relaid[(r, c)] = s
    for cg in (-12, 6, 24, 42):
        for r in range(16, 24):
            relaid[(r, cg)] = trm.O_U
        # Local 16-cell SO jog on r=1..2 west of cg: (1,cg) -> (1,cg-8) -> (2,cg-8) -> (2,cg-1) -> (2,cg)
        relaid[(1, cg)] = trm.O_L
        for c in range(cg - 1, cg - 8, -1):
            relaid[(1, c)] = trm.O_L
        relaid[(1, cg - 8)] = trm.O_D
        relaid[(2, cg - 8)] = trm.O_R
        for c in range(cg - 7, cg):
            relaid[(2, c)] = trm.O_R
    for r in range(20, 28):
        relaid[(r, 54)] = trm.O_D
    relaid[(28, 54)] = trm.O_L
    return relaid


def main():
    for ch, exp_bits in (("T030", [0, 1, 0, 1]), ("T020", [0, 1, 0, 0])):
        ag = cu4.ActiveGrid(build_routed([ch], attach_readout=True))
        for _ in range(400):
            ag.step()
        got = read_bits(ag)
        print(f"{ch}: held={got} (expected {exp_bits})")
        assert got == exp_bits, f"{ch}: {got} != {exp_bits}"

    # readout gate: the b3 line is a level - it rises at t=460 (measured, all five
    # characters with b3=1) and never rises when b3=0 - so a strobe after that fires
    # the gate exactly once for b3=1 and never for b3=0. The strobe is injected at the
    # gate's own input cell, (23,86); a bare cell above it would be swallowed by the
    # unexcitable-cell tree instead of conducting.
    STROBE_T = 500
    hits030 = probe_pulses(cu4.ActiveGrid(build_routed(["T030"])), 700, strobe_at=STROBE_T)
    hits020 = probe_pulses(cu4.ActiveGrid(build_routed(["T020"])), 700, strobe_at=STROBE_T)
    print(f"readout gate strobed at t={STROBE_T}: T030 probe={hits030}  T020 probe={hits020}")
    assert len(hits030) == 1 and hits020 == [], (hits030, hits020)
    print("GATE READER-B3-ROUTED: PASS (2 of 2)")


if __name__ == "__main__":
    main()
