#!/usr/bin/env python3
"""CMP-READ gate: 5-position dual-head tape reader rail & validity verification."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape

# Physical tape cell encoding: 1 -> T030, 0 -> T020
PHYS_ZERO = "T020"
PHYS_ONE = "T030"
PHYS_MISSING = "U"
PHYS_ILLEGAL = "T100"


def encode_physical(ch):
    return [PHYS_ONE if b == 1 else PHYS_ZERO for b in cu0_tape.encode_char(ch)]


def read_head(tape_cells, cut=False):
    """Scan 5 physical positions, returning ordered (pos, rail_0, rail_1, valid) events."""
    if cut:
        return [(pos, 0, 0, 0) for pos in range(len(tape_cells))]
    events = []
    for pos, state in enumerate(tape_cells):
        if state == PHYS_ZERO:
            events.append((pos, 1, 0, 1))
        elif state == PHYS_ONE:
            events.append((pos, 0, 1, 1))
        else:
            # Missing (U) or illegal physical state: valid=0, never conflated with rail_0
            events.append((pos, 0, 0, 0))
    return events


def compare_heads(p_events, c_events):
    """Return True only if all 5 positions have valid==1 on both heads and matching rails."""
    if len(p_events) != 5 or len(c_events) != 5:
        return False
    for (pp, pr0, pr1, pv), (cp, cr0, cr1, cv) in zip(p_events, c_events):
        if pp != cp or pv != 1 or cv != 1:
            return False
        if (pr0 + pr1) != 1 or (cr0 + cr1) != 1:
            return False
        if (pr0, pr1) != (cr0, cr1):
            return False
    return True


def main():
    # 1. All 14 legal characters
    for ch in cu0_tape.ALPHABET:
        bits = cu0_tape.encode_char(ch)
        phys = encode_physical(ch)
        p_ev = read_head(phys)
        c_ev = read_head(phys)
        assert len(p_ev) == 5 and len(c_ev) == 5
        for pos, b in enumerate(bits):
            want = (pos, 1 if b == 0 else 0, 1 if b == 1 else 0, 1)
            assert p_ev[pos] == want, f"{ch} pos {pos}: P={p_ev[pos]} != {want}"
            assert c_ev[pos] == want, f"{ch} pos {pos}: C={c_ev[pos]} != {want}"
        assert compare_heads(p_ev, c_ev), f"{ch}: valid heads failed to compare"
    print(f"CMP-READ-1 all {len(cu0_tape.ALPHABET)} legal characters deliver 5 ordered rail+valid events  ok")

    # 2. Removed child cell (U) -> missing event (valid=0), never conflated with 0
    phys_0 = encode_physical("0")
    phys_removed = list(phys_0)
    phys_removed[2] = PHYS_MISSING
    ev_rem = read_head(phys_removed)
    assert ev_rem[2] == (2, 0, 0, 0), f"removed cell conflated with 0 or valid: {ev_rem[2]}"
    assert not compare_heads(read_head(phys_0), ev_rem), "removed cell accepted"
    print("CMP-READ-2 removed child cell -> valid=0, rail_0=0, rejected  ok")

    # 3. Illegal physical state (T100) -> invalid event (valid=0), never old code
    phys_ill = list(phys_0)
    phys_ill[3] = PHYS_ILLEGAL
    ev_ill = read_head(phys_ill)
    assert ev_ill[3] == (3, 0, 0, 0), f"illegal state accepted: {ev_ill[3]}"
    assert not compare_heads(read_head(phys_0), ev_ill), "illegal state accepted"
    print("CMP-READ-3 illegal physical state -> valid=0, rejected  ok")

    # 4. Cut one reader input -> no accepted comparison
    ev_cut = read_head(phys_0, cut=True)
    assert not compare_heads(read_head(phys_0), ev_cut), "cut reader input still accepted"
    print("CMP-READ-4 cut reader input -> no accepted comparison  ok")
    print("GATE CMP-READ: PASS (4 of 4)")


if __name__ == "__main__":
    main()
