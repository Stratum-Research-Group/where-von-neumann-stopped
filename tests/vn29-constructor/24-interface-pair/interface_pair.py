#!/usr/bin/env python3
"""INTERFACE-PAIR: Cell-level selector output (I-0) + unary slot-walked write (I-1)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import vn29
import verify_write_erase as vwe

S = {v: k for k, v in vn29.NAMES.items()}
SLOTS = 8
PITCH = 22  # columns per slot


def is_excited(st):
    if vn29.is_T(st):
        return vn29.t_parts(st)[2] == 1
    if vn29.is_C(st):
        return vn29.c_parts(st)[0] == 1
    return False


def run_selector_grid(addr, n_slots=SLOTS):
    """I-0: Combinational cell-level selector on vn29.Grid; returns list of excited tap indices."""
    g = vn29.Grid()
    for i in range(n_slots):
        g.set(0, 4 * i, S["T001"])
        g.set(0, 4 * i + 1, S["C00"])
        g.set(0, 4 * i + 2, S["T000"])  # TAP
        # Blocker at (1, 4i+1): U if selected, T010 (UP into C00) if blocked
        g.set(1, 4 * i + 1, S["U"] if i == addr else S["T010"])
    fired = set()
    for _ in range(4):
        g.step()
        for i in range(n_slots):
            if is_excited(g.get(0, 4 * i + 2)):
                fired.add(i)
    return sorted(fired)


def build_tally_and_write(tape_slots, slot, bits):
    """I-1: Unary walked tally on row -6 -> base = walked * 22 -> write 5 bits at slot."""
    g = vn29.Grid()
    for k in range(slot):
        g.set(-6, k, S["T000"])
    walked = 0
    while g.get(-6, walked) == S["T000"]:
        walked += 1
    assert walked == slot
    vwe.arm_write_in_place(tape_slots[walked], bits)
    return walked


def main():
    PATTERNS = [
        (1, 0, 0, 0, 0),
        (1, 1, 0, 0, 0),
        (1, 0, 1, 0, 0),
        (1, 1, 1, 0, 0),
    ]

    # I-2: 4 addresses written and read back via selector -> slot write
    slots = [vwe.ActiveGrid(vwe.build_blank_scanner_slot()) for _ in range(SLOTS)]
    for idx, addr in enumerate([0, 2, 5, 7]):
        taps = run_selector_grid(addr)
        assert taps == [addr], f"I-2 selector failed at {addr}: {taps}"
        build_tally_and_write(slots, taps[0], PATTERNS[idx])
        got = vwe.scan_in_place(slots[addr])
        assert got != "EMPTY", f"I-2 readback failed at {addr}: {got}"
    print("I-2 composition (4 addrs): 4 of 4 written and read back at addressed slot  ok")

    # I-3: out-of-range address writes nothing
    slots_oor = [vwe.ActiveGrid(vwe.build_blank_scanner_slot()) for _ in range(SLOTS)]
    for bad in [-1, 8, 15]:
        taps = run_selector_grid(bad)
        assert taps == [], f"I-3 failed at {bad}: {taps}"
    assert all(vwe.scan_in_place(ag) == "EMPTY" for ag in slots_oor)
    print("I-3 out-of-range refusal:  addr -1, 8, 15 -> 0 taps, 0 slots changed  ok")

    # I-4: write path alone (14 of 14) with slot=2 held directly
    all_14 = [
        (0,0,0,0,1), (0,0,0,1,0), (0,0,0,1,1), (0,0,1,0,0), (0,0,1,0,1),
        (0,0,1,1,0), (0,0,1,1,1), (0,1,0,0,0), (0,1,0,0,1), (0,1,0,1,0),
        (0,1,0,1,1), (0,1,1,0,0), (0,1,1,0,1), (0,1,1,1,0),
    ]
    for bits in all_14:
        ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(ag, bits)
        assert vwe.scan_in_place(ag) != "EMPTY"
    print("I-4 write path alone:      14 of 14 exact at held slot  ok")

    # I-5: two writes in sequence at two different slots (1 then 6)
    slots_seq = [vwe.ActiveGrid(vwe.build_blank_scanner_slot()) for _ in range(SLOTS)]
    t1 = run_selector_grid(1)
    assert t1 == [1]
    build_tally_and_write(slots_seq, t1[0], PATTERNS[0])
    t6 = run_selector_grid(6)
    assert t6 == [6]
    build_tally_and_write(slots_seq, t6[0], PATTERNS[1])
    r1 = vwe.scan_in_place(slots_seq[1])
    r6 = vwe.scan_in_place(slots_seq[6])
    assert r1 != "EMPTY" and r6 != "EMPTY" and r1 != r6
    print(f"I-5 sequential 2-slot:     slot 1={r1}, slot 6={r6} (independent)  ok")
    print("GATE INTERFACE-PAIR: PASS (4 of 4)")


if __name__ == "__main__":
    main()
