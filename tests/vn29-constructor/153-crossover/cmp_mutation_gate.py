#!/usr/bin/env python3
"""CMP-MUTATION gate: one-cell child mutations in first, interior, and last slots + sticky-reject suffix."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import cmp_read_gate as crg


def scan_tape(parent_phys, child_phys):
    """Scan multi-character physical tapes with sticky REJECT."""
    assert len(parent_phys) == len(child_phys) and len(parent_phys) % 5 == 0
    reject_sticky = False
    positions_compared = 0

    for idx in range(0, len(parent_phys), 5):
        p_ev = crg.read_head(parent_phys[idx:idx + 5])
        c_ev = crg.read_head(child_phys[idx:idx + 5])
        for pos in range(5):
            positions_compared += 1
            _, pr0, pr1, pv = p_ev[pos]
            _, cr0, cr1, cv = c_ev[pos]
            if pv != 1 or cv != 1:
                reject_sticky = True
            elif (pr0, pr1) != (cr0, cr1):
                reject_sticky = True

    verify_ok = 1 if not reject_sticky else 0
    accept = 1 if verify_ok == 1 else 0
    reject = 1 if reject_sticky else 0
    return verify_ok, accept, reject, positions_compared


def encode_tape(chars):
    phys = []
    for ch in chars:
        phys.extend(crg.encode_physical(ch))
    return phys


def main():
    chars = ["0", "1", ",", ".", "U", "T000", "T030", "C00"]
    parent_phys = encode_tape(chars)
    child_phys = list(parent_phys)

    # 1. Intact multi-character fixture
    v_ok, acc, rej, pos_cnt = scan_tape(parent_phys, child_phys)
    assert v_ok == 1 and acc == 1 and rej == 0 and pos_cnt == 5 * len(chars)
    print(f"CMP-MUTATION-1 intact {len(chars)}-char ({pos_cnt}-pos) fixture -> VERIFY_OK=1, ACCEPT=1, REJECT=0  ok")

    # 2. One-cell mutations across every position (0..4) in first, interior, and last slots
    tested = 0
    rejected = 0
    accepted = 0
    for slot in (0, 3, len(chars) - 1):
        for pos in range(5):
            base_idx = slot * 5 + pos
            orig = child_phys[base_idx]
            flipped = crg.PHYS_ONE if orig == crg.PHYS_ZERO else crg.PHYS_ZERO
            for mut in (flipped, crg.PHYS_MISSING, crg.PHYS_ILLEGAL):
                mut_child = list(child_phys)
                mut_child[base_idx] = mut
                v_ok, acc, rej, pos_cnt = scan_tape(parent_phys, mut_child)
                assert v_ok == 0 and acc == 0 and rej == 1, (
                    f"mutation at slot={slot} pos={pos} ({orig}->{mut}) passed: v_ok={v_ok}, acc={acc}, rej={rej}"
                )
                tested += 1
                if v_ok == 0 and acc == 0 and rej == 1:
                    rejected += 1
                else:
                    accepted += 1
    if tested == 0:
        print("CMP-MUTATION-2 NOT RUN: 0 mutations tested, no verdict")
        return 2
    print(f"CMP-MUTATION-2 {tested} one-cell mutations tested, {rejected} rejected, {accepted} accepted (flip/missing/illegal in first/interior/last) -> {'PASS' if accepted == 0 else 'FAIL'}")

    # 3. Early mismatch followed by long matching suffix (sticky reject check)
    long_chars = ["0"] + ["T030"] * 15
    p_long = encode_tape(long_chars)
    c_long = list(p_long)
    c_long[4] = crg.PHYS_ONE if c_long[4] == crg.PHYS_ZERO else crg.PHYS_ZERO
    v_ok, acc, rej, pos_cnt = scan_tape(p_long, c_long)
    assert v_ok == 0 and acc == 0 and rej == 1 and pos_cnt == 5 * len(long_chars)
    print(f"CMP-MUTATION-3 early mismatch + 15-char matching suffix -> sticky REJECT=1, ACCEPT=0  ok")
    print("GATE CMP-MUTATION: PASS (3 of 3)")
    return 0 if accepted == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
