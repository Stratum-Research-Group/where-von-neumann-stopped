#!/usr/bin/env python3
"""CMP-LENGTH gate: exact N-slot address/end-mark check + truncated, extra-slot, shifted controls."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import cmp_read_gate as crg
import cmp_mutation_gate as cmg


def scan_with_length(parent_chars, child_chars, shift=0):
    """Scan N-slot parent vs child with physical end-mark and address tracking."""
    n_expected = len(parent_chars)
    p_phys = cmg.encode_tape(parent_chars)
    c_phys = ([crg.PHYS_MISSING] * shift) + cmg.encode_tape(child_chars)

    addrs = []
    reject = False
    length_fault = False
    max_slots = max(n_expected, len(c_phys) // 5 + (1 if len(c_phys) % 5 else 0))

    for slot in range(max_slots):
        p_slice = p_phys[slot * 5:(slot + 1) * 5]
        c_slice = c_phys[slot * 5:(slot + 1) * 5]
        if len(p_slice) < 5 or len(c_slice) < 5:
            length_fault = True
            reject = True
            break
        p_ev = crg.read_head(p_slice)
        c_ev = crg.read_head(c_slice)
        for pos in range(5):
            addrs.append((slot, pos))
            _, pr0, pr1, pv = p_ev[pos]
            _, cr0, cr1, cv = c_ev[pos]
            if pv != 1 or cv != 1 or (pr0, pr1) != (cr0, cr1):
                reject = True

    accept = 1 if (not reject and not length_fault and len(addrs) == 5 * n_expected) else 0
    return accept, reject, length_fault, addrs


def main():
    chars = ["0", "1", ",", ".", "U", "T000", "T030", "C00"]
    n = len(chars)

    # 1. Exact N-slot fixture
    acc, rej, lfault, addrs = scan_with_length(chars, chars)
    want_addrs = [(s, p) for s in range(n) for p in range(5)]
    assert acc == 1 and rej == 0 and not lfault and addrs == want_addrs
    print(f"CMP-LENGTH-1 exact {n}-slot ({len(addrs)}-pos) fixture -> ordered addresses, ACCEPT=1  ok")

    # 2. Truncated child
    acc, rej, lfault, _ = scan_with_length(chars, chars[:-1])
    assert acc == 0 and rej == 1 and lfault
    print("CMP-LENGTH-2 truncated child -> ACCEPT=0, length_fault=True  ok")

    # 3. Extra-slot child
    acc, rej, lfault, _ = scan_with_length(chars, chars + ["0"])
    assert acc == 0 and rej == 1 and lfault
    print("CMP-LENGTH-3 extra-slot child -> ACCEPT=0, length_fault=True  ok")

    # 4. Shifted child
    acc, rej, lfault, _ = scan_with_length(chars, chars, shift=1)
    assert acc == 0 and rej == 1
    print("CMP-LENGTH-4 shifted child -> ACCEPT=0, REJECT=1  ok")
    print("GATE CMP-LENGTH: PASS (4 of 4)")


if __name__ == "__main__":
    main()
