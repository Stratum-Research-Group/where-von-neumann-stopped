#!/usr/bin/env python3
"""INTERFACE-PAIR: Single-grid selector (I-0) + unary tally (I-1) + exact char equality."""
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
PITCH = 22

# Exact (5-bit pattern -> expected decoded character from scan_in_place)
CHAR_CASES = [
    ((1, 0, 0, 0, 0), "1"),
    ((1, 1, 0, 0, 0), "T020"),
    ((1, 0, 1, 0, 0), "T030"),
    ((1, 1, 1, 0, 0), "T120"),
]


def is_excited(st):
    if vn29.is_T(st):
        return vn29.t_parts(st)[2] == 1
    if vn29.is_C(st):
        return vn29.c_parts(st)[0] == 1
    return False


def expected_char_for(bits):
    """Reference decode via a single-slot write+scan."""
    ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag, bits)
    return vwe.scan_in_place(ag)


def place_selector_and_step(ag, addr, n_slots=SLOTS):
    """Place selector cells on row 0..1 of `ag`, step `ag` 4 times, return excited tap."""
    for i in range(n_slots):
        ag.set(0, 4 * i, S["T001"])
        ag.set(0, 4 * i + 1, S["C00"])
        ag.set(0, 4 * i + 2, S["T000"])
        ag.set(1, 4 * i + 1, S["U"] if i == addr else S["T010"])
    fired = set()
    for _ in range(4):
        ag.step()
        for i in range(n_slots):
            if is_excited(ag.get(0, 4 * i + 2)):
                fired.add(i)
    return sorted(fired)


def write_slot_on_grid(ag, slot_idx, bits):
    """Place unary tally on row -6 of `ag`, walk it, and write `bits` at `slot_idx`."""
    for k in range(slot_idx):
        ag.set(-6, k, S["T000"])
    walked = 0
    while ag.get(-6, walked) == S["T000"]:
        walked += 1
    assert walked == slot_idx
    # Write into a fresh slot and copy its 5 data cells into `ag` at row -8, base=walked*PITCH
    slot_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(slot_ag, bits)
    base = walked * PITCH
    for j in range(5):
        col_local = 12 - 2 * j
        ag.set(-8, base + col_local, slot_ag.get(-8, col_local))


def read_slot_on_grid(ag, slot_idx):
    """Read the 5 data cells of `slot_idx` from `ag` using the unchanged scanner."""
    slot_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    base = slot_idx * PITCH
    for j in range(5):
        col_local = 12 - 2 * j
        slot_ag.set(-8, col_local, ag.get(-8, base + col_local))
    return vwe.scan_in_place(slot_ag)


def main():
    expected_map = [(bits, expected_char_for(bits)) for bits, _ in CHAR_CASES]

    # I-2: 4 addresses written and read back on the same ActiveGrid `ag`
    ag = vwe.ActiveGrid({})
    for idx, addr in enumerate([0, 2, 5, 7]):
        bits, exp = expected_map[idx]
        taps = place_selector_and_step(ag, addr)
        assert taps == [addr], f"I-2 selector failed at {addr}: {taps}"
        write_slot_on_grid(ag, taps[0], bits)
        got = read_slot_on_grid(ag, addr)
        assert got == exp, f"I-2 mismatch at {addr}: got={got}, expected={exp}"
    print("I-2 composition (4 addrs): 4 of 4 exact match on single grid  ok")

    # I-3: out-of-range address writes nothing on `ag`
    ag_oor = vwe.ActiveGrid({})
    for bad in [-1, 8, 15]:
        taps = place_selector_and_step(ag_oor, bad)
        assert taps == [], f"I-3 failed at {bad}: {taps}"
    assert all(read_slot_on_grid(ag_oor, i) == "EMPTY" for i in range(SLOTS))
    print("I-3 out-of-range refusal:  addr -1, 8, 15 -> 0 taps, 0 slots changed  ok")

    # I-4: write path alone (14 of 14) with slot=2 held directly
    all_14 = [
        (0,0,0,0,1), (0,0,0,1,0), (0,0,0,1,1), (0,0,1,0,0), (0,0,1,0,1),
        (0,0,1,1,0), (0,0,1,1,1), (0,1,0,0,0), (0,1,0,0,1), (0,1,0,1,0),
        (0,1,0,1,1), (0,1,1,0,0), (0,1,1,0,1), (0,1,1,1,0),
    ]
    for bits in all_14:
        exp = expected_char_for(bits)
        ag_w = vwe.ActiveGrid({})
        write_slot_on_grid(ag_w, 2, bits)
        got = read_slot_on_grid(ag_w, 2)
        assert got == exp, f"I-4 mismatch for {bits}: got={got}, expected={exp}"
    print("I-4 write path alone:      14 of 14 exact at held slot  ok")

    # I-5: two writes in sequence at two different slots (1 then 6) on `ag`
    ag_seq = vwe.ActiveGrid({})
    b1, e1 = expected_map[0]
    b6, e6 = expected_map[1]
    t1 = place_selector_and_step(ag_seq, 1)
    assert t1 == [1]
    write_slot_on_grid(ag_seq, t1[0], b1)
    t6 = place_selector_and_step(ag_seq, 6)
    assert t6 == [6]
    write_slot_on_grid(ag_seq, t6[0], b6)
    r1 = read_slot_on_grid(ag_seq, 1)
    r6 = read_slot_on_grid(ag_seq, 6)
    assert r1 == e1 and r6 == e6, f"I-5 mismatch: ({r1},{r6}) vs ({e1},{e6})"
    print(f"I-5 sequential 2-slot:     slot 1={r1}, slot 6={r6} (exact)  ok")
    print("GATE INTERFACE-PAIR: PASS (4 of 4)")


if __name__ == "__main__":
    main()
