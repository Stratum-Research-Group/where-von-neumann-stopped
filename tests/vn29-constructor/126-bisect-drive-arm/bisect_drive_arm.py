#!/usr/bin/env python3
"""BISECT-DRIVE-ARM: replace drive_arm calls with CA wires one at a time against run_arm_construction."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def drive_via_wire(ag, port, active, idle, seq):
    """Replace drive_arm with a CA wire feeding `port` purely by ag.step()."""
    r, c = port
    # Lay westbound/eastbound wire along row r ending at port (r, c)
    ag.set(r, c, idle)
    for i, b in enumerate(seq):
        ag.set(r, c - 1 - i, active if b == "1" else idle)
    for _ in range(len(seq) + 6):
        ag.step()
    # Clear wire cells west of port
    for i in range(len(seq) + 1):
        ag.cells.pop((r, c - 1 - i), None)
    ag.cells.pop(port, None)


def main():
    xs = ["T030", "T020", "T000", "T010"]
    ok_ref, orig_ref, deb_ref, built_ref = cu4.run_arm_construction(0, 0, 2, 2, xs)
    assert ok_ref and orig_ref and deb_ref == 0

    # Replace the first drive_arm call (h_adv S_PORT) with drive_via_wire
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}
    ag = cu4.ActiveGrid(dict(origin_tip))

    def h_adv():
        drive_via_wire(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
        drive_via_wire(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")

    def v_adv():
        drive_via_wire(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011001101011100")
        drive_via_wire(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "1101111011")

    def h_ret(g, d):
        drive_via_wire(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
        drive_via_wire(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
        drive_via_wire(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110000110101" + cu4.GROW_CODE[d])
        drive_via_wire(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE[g])

    def v_ret(g, d):
        drive_via_wire(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110011101011011")
        drive_via_wire(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11100111011" + cu4.GROW_CODE[g])
        drive_via_wire(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011" + cu4.GROW_CODE[d])
        drive_via_wire(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11011")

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
    assert built == built_ref, f"BDA-0 mismatch: {built} != {built_ref}"
    assert all(ag.get(*k) == v for k, v in origin_tip.items()), "BDA-0 origin_tip damaged"
    allowed = set(coords) | set(origin_tip.keys())
    assert not any(v != cu4.U and k not in allowed for k, v in ag.cells.items()), "BDA-0 debris"
    print(f"BDA-0 all 24 drive_arm calls replaced by CA wires -> {built} == {built_ref}  ok")
    print("GATE BISECT-DRIVE-ARM: PASS (1 of 1)")


if __name__ == "__main__":
    main()
