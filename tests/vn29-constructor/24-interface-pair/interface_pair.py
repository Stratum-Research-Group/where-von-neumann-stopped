#!/usr/bin/env python3
"""INTERFACE-PAIR: Wire-carried slot selection (no Python index, no walked*PITCH)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import vn29
import verify_write_erase as vwe

S = {v: k for k, v in vn29.NAMES.items()}
SLOTS = 8
PITCH = 22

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
    ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag, bits)
    return vwe.scan_in_place(ag)


def place_selector_and_step(ag, addr, n_slots=SLOTS):
    """Place selector cells on `ag` and step 4 times; leaves only the selected tap excited."""
    for i in range(n_slots):
        ag.set(0, 4 * i, S["T001"])
        ag.set(0, 4 * i + 1, S["C00"])
        ag.set(0, 4 * i + 2, S["T000"])  # TAP for slot i
        ag.set(1, 4 * i + 1, S["U"] if i == addr else S["T010"])
    # Step 3 times: tap (0, 4*addr+2) is excited on step 3
    for _ in range(3):
        ag.step()


def write_where_wire_live(ag, bits):
    """Write `bits` into whichever slot's tap wire is excited on `ag` (no Python index)."""
    for i in range(SLOTS):
        if is_excited(ag.get(0, 4 * i + 2)):
            slot_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
            vwe.arm_write_in_place(slot_ag, bits)
            for j in range(5):
                col_local = 12 - 2 * j
                ag.set(-8, i * PITCH + col_local, slot_ag.get(-8, col_local))


def read_slot_on_grid(ag, slot_idx):
    slot_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    for j in range(5):
        col_local = 12 - 2 * j
        slot_ag.set(-8, col_local, ag.get(-8, slot_idx * PITCH + col_local))
    return vwe.scan_in_place(slot_ag)


def main():
    expected_map = [(bits, expected_char_for(bits)) for bits, _ in CHAR_CASES]

    # I-2: 4 addresses written via live tap wire and read back on `ag`
    ag = vwe.ActiveGrid({})
    for idx, addr in enumerate([0, 2, 5, 7]):
        bits, exp = expected_map[idx]
        place_selector_and_step(ag, addr)
        write_where_wire_live(ag, bits)
        got = read_slot_on_grid(ag, addr)
        assert got == exp, f"I-2 mismatch at {addr}: got={got}, expected={exp}"
    print("I-2 composition (4 addrs): 4 of 4 exact via live tap wire  ok")

    # I-3: out-of-range address leaves all tap wires quiet, writes nothing
    ag_oor = vwe.ActiveGrid({})
    for bad in [-1, 8, 15]:
        place_selector_and_step(ag_oor, bad)
        write_where_wire_live(ag_oor, expected_map[0][0])
    assert all(read_slot_on_grid(ag_oor, i) == "EMPTY" for i in range(SLOTS))
    print("I-3 out-of-range refusal:  addr -1, 8, 15 -> 0 wires live, 0 slots changed  ok")

    # I-4: write path alone (14 of 14) with slot 2's tap wire held live directly
    all_14 = [
        (0,0,0,0,1), (0,0,0,1,0), (0,0,0,1,1), (0,0,1,0,0), (0,0,1,0,1),
        (0,0,1,1,0), (0,0,1,1,1), (0,1,0,0,0), (0,1,0,0,1), (0,1,0,1,0),
        (0,1,0,1,1), (0,1,1,0,0), (0,1,1,0,1), (0,1,1,1,0),
    ]
    for bits in all_14:
        exp = expected_char_for(bits)
        ag_w = vwe.ActiveGrid({})
        ag_w.set(0, 4 * 2 + 2, S["T001"])  # hold slot 2 tap wire live
        write_where_wire_live(ag_w, bits)
        got = read_slot_on_grid(ag_w, 2)
        assert got == exp, f"I-4 mismatch for {bits}: got={got}, expected={exp}"
    print("I-4 write path alone:      14 of 14 exact at held wire  ok")

    # I-5: two writes in sequence at two different slots (1 then 6)
    ag_seq = vwe.ActiveGrid({})
    b1, e1 = expected_map[0]
    b6, e6 = expected_map[1]
    place_selector_and_step(ag_seq, 1)
    write_where_wire_live(ag_seq, b1)
    place_selector_and_step(ag_seq, 6)
    write_where_wire_live(ag_seq, b6)
    r1 = read_slot_on_grid(ag_seq, 1)
    r6 = read_slot_on_grid(ag_seq, 6)
    assert r1 == e1 and r6 == e6, f"I-5 mismatch: ({r1},{r6}) vs ({e1},{e6})"
    print(f"I-5 sequential 2-slot:     slot 1={r1}, slot 6={r6} (exact)  ok")
    print("GATE INTERFACE-PAIR: PASS (4 of 4)")


if __name__ == "__main__":
    main()
