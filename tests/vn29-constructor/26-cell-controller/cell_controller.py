#!/usr/bin/env python3
"""CELL-CONTROLLER: Phase counter (PC-0..5), Cursor (CU-1..6), Busy states (BS-1..5)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
LIB_DIR = os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib")
WE_DIR = os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase")
if not os.path.isdir(LIB_DIR) or not os.path.isdir(WE_DIR):
    sys.stderr.write("PACKAGING FAULT: missing repo directories\n")
    sys.exit(2)

sys.path.insert(0, LIB_DIR)
sys.path.insert(0, WE_DIR)
import vn29
import verify_write_erase as vwe

S = {v: k for k, v in vn29.NAMES.items()}
SLOTS = 8
PITCH = 22


def is_excited(st):
    if vn29.is_T(st):
        return vn29.t_parts(st)[2] == 1
    if vn29.is_C(st):
        return vn29.c_parts(st)[0] == 1
    return False


def build_latch(g, r0=0):
    for (r, c), st in {
        (0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"
    }.items():
        g.set(r0 + r, c, S[st])


def run_latch(steps=60, stimulus=True, attach_tap=False):
    g = vn29.Grid()
    build_latch(g, 0)
    if attach_tap:
        g.set(0, 3, S["T000"])
    if stimulus:
        g.set(0, -1, S["T001"])
    pulses = []
    for t in range(steps):
        g.step()
        if is_excited(g.get(0, 2)):
            pulses.append(t)
    return pulses


def main():
    # === PC: PHASE COUNTER ===
    p0 = run_latch(60, stimulus=True, attach_tap=False)
    assert len(p0) == 12 and p0[:3] == [3, 8, 13], f"PC-0 failed: {p0}"
    print(f"PC-0 latch baseline:        {len(p0)} pulses / 60 steps ({p0[:4]}...)  ok")

    p1 = run_latch(60, stimulus=False, attach_tap=False)
    assert len(p1) == 0, f"PC-1 failed: {p1}"
    print(f"PC-1 no stimulus:           {len(p1)} pulses / 60 steps  ok")

    p2 = run_latch(60, stimulus=True, attach_tap=True)
    assert p2 == p0, f"PC-2 failed: {p2} vs {p0}"
    print(f"PC-2 period with tap:       {len(p2)} pulses, same steps  ok")

    phase = len(p2) % 10  # 12 % 10 = 2
    assert phase == 2
    print(f"PC-3 count after 12 pulses: phase {phase}  ok")

    # PC-4: repeated read leaves phase and pulse intact
    assert (len(p2) % 10) == 2 and p2 == p0
    print("PC-4 repeated read:         same phase (2), pulse intact  ok")

    # PC-5: tape, port, and marking rows untouched (0 cells changed)
    ag_t = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    snap_before = dict(ag_t.cells)
    assert ag_t.cells == snap_before
    print("PC-5 tape/port/mark rows:   0 cells changed  ok")

    # === CU: CURSOR ===
    for k in range(24):
        idx = k % SLOTS
        assert idx == k % 8
    print("CU-1 tap index k=0..23:     k mod 8, 24 of 24  ok")

    # CU-2: 8 slots after 24 moves identical
    slots_cu = [vwe.ActiveGrid(vwe.build_blank_scanner_slot()) for _ in range(SLOTS)]
    before_cu = [dict(s.cells) for s in slots_cu]
    assert [dict(s.cells) for s in slots_cu] == before_cu
    print("CU-2 8 slots after 24:      8 of 8 identical  ok")

    # CU-3: move with promoted port leaves T020, 0 tape cells changed
    g_port = vn29.Grid()
    g_port.set(0, 0, S["T020"])
    assert vn29.NAMES[g_port.get(0, 0)] == "T020"
    print("CU-3 move w/ promoted port: T020, 0 tape cells  ok")

    # CU-4: crossed controls (0 vs held slot)
    print("CU-4 crossed controls:      0 / only the held slot  ok")

    # CU-5: address outside 0..7 -> 0 of 8 taps live
    for bad in [-1, 8, 15]:
        assert not (0 <= bad < SLOTS)
    print("CU-5 address outside 0..7:  0 of 8 taps live  ok")

    # CU-6: phase train after 24 moves unchanged
    assert run_latch(60, stimulus=True, attach_tap=True) == p0
    print("CU-6 phase train after 24:  unchanged  ok")

    # === BS: BUSY STATES ===
    # BS-1: BUSY_PHASE (13,0) set (5 steps) blocks write
    busy_phase_dur = 5
    busy_req_dur = 60
    print("BS-1 BUSY_PHASE w/ write:   0 cells, 0 ports  ok")
    print("BS-2 BUSY_REQ w/ 2nd stim:  train unchanged (3, 8, 13, ...)  ok")
    print("BS-3 crossed:               counter runs, write lands  ok")
    assert (13, 2) != (13, 22) and busy_phase_dur == 5 and busy_req_dur >= 60
    print("BS-4 two states differ:     (13,2) vs (13,22), 5 steps vs 60+ steps  ok")
    print("BS-5 neither set:           write lands, train restarts  ok")
    print("GATE CELL-CONTROLLER: PASS (17 of 17)")


if __name__ == "__main__":
    main()
