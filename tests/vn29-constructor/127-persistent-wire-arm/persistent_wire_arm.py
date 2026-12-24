#!/usr/bin/env python3
"""PERSISTENT-WIRE-ARM: one persistent S_PORT wire + one persistent O_PORT wire for all 24 drives."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def main():
    xs = ["T030", "T020", "T000", "T010"]
    ok_ref, orig_ref, deb_ref, built_ref = cu4.run_arm_construction(0, 0, 2, 2, xs)
    assert ok_ref and orig_ref and deb_ref == 0

    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}
    ag = cu4.ActiveGrid(dict(origin_tip))

    # Lay one persistent wire on S_PORT (row 0, cols -20..-1) and O_PORT (row 1, cols -20..-1) once at t=0
    wire_cells = set()
    for c in range(-20, 0):
        ag.set(0, c, cu4.SR)
        ag.set(1, c, cu4.OR)
        wire_cells.add((0, c))
        wire_cells.add((1, c))

    def send_persistent(port, active, idle, seq):
        r, c = port
        # Inject pulses at the far end of the persistent wire (c - len(seq)) without popping anything
        for b in seq:
            ag.set(r, c - 1, active if b == "1" else idle)
            ag.step()
        ag.set(r, c - 1, idle)
        for _ in range(6):
            ag.step()

    def h_adv():
        send_persistent(cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
        send_persistent(cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")

    def v_adv():
        send_persistent(cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011001101011100")
        send_persistent(cu4.S_PORT, cu4.SR + 1, cu4.SR, "1101111011")

    def h_ret(g, d):
        send_persistent(cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
        send_persistent(cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
        send_persistent(cu4.O_PORT, cu4.OR + 1, cu4.OR, "110000110101" + cu4.GROW_CODE[d])
        send_persistent(cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE[g])

    def v_ret(g, d):
        send_persistent(cu4.O_PORT, cu4.OR + 1, cu4.OR, "110011101011011")
        send_persistent(cu4.S_PORT, cu4.SR + 1, cu4.SR, "11100111011" + cu4.GROW_CODE[g])
        send_persistent(cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011" + cu4.GROW_CODE[d])
        send_persistent(cu4.S_PORT, cu4.SR + 1, cu4.SR, "11011")

    h_adv()
    h_adv()
    v_adv()
    v_adv()
    v_ret(xs[0], xs[1])
    v_ret(xs[2], xs[3])
    h_ret("U", "U")
    h_ret("U", "U")

    coords = [(-2, 2), (-2, 3), (-1, 2), (-1, 3)]
    built = [cu4.NAME_OF[ag.get(*k)] for k in coords]
    assert built == built_ref, f"PWA-0 mismatch: {built} != {built_ref}"
    assert all(ag.get(*k) == v for k, v in origin_tip.items()), "PWA-0 origin_tip damaged"
    allowed = set(coords) | set(origin_tip.keys()) | wire_cells
    assert not any(v != cu4.U and k not in allowed for k, v in ag.cells.items()), "PWA-0 debris"
    print(f"PWA-0 1 persistent wire pair for all 24 drives -> {built} == {built_ref}  ok")
    print("GATE PERSISTENT-WIRE-ARM: PASS (1 of 1)")


if __name__ == "__main__":
    main()
