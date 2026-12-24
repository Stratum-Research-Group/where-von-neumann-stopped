#!/usr/bin/env python3
"""ARM-GROWTH-AT-POS: one train at tape-named x1 grows a new cell where there was U == drive_arm."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import cu4_repro_small as cu4


def build_onto(ag, x1=0, sever_wire=False):
    """Lay arm origin_tip at `x1` onto `ag`."""
    ag.set(0, x1, cu4.SR)
    ag.set(0, x1 + 1, cu4.SR)
    ag.set(1, x1, cu4.OR)
    ag.set(1, x1 + 1, cu4.OU)
    ag.set(1, x1 - 1, cu4.U if sever_wire else cu4.OR)


def run_growth(x1, sever_wire=False):
    seq = "1100011001101011100"  # v_adv_O: grows new cell(s) north of origin_tip
    # Reference: drive_arm at x1=0 (origin_tip shifted to x1)
    ag_ref = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, seq)
    ref_new = {k: v for k, v in ag_ref.cells.items() if k[0] < 0 and v != cu4.U}

    # Supply-driven wire at tape-decoded x1
    ag = cu4.ActiveGrid({(0, x1): cu4.SR, (0, x1 + 1): cu4.SR, (1, x1): cu4.OR, (1, x1 + 1): cu4.OU})
    ag.set(1, x1 - 1, cu4.OR)  # O_PORT at x1 - 1
    for i, b in enumerate(seq):
        ag.set(1, x1 - 2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    if sever_wire:
        ag.set(1, x1 - 1, cu4.U)
    for _ in range(len(seq) + 6):
        ag.step()

    got_new = {(r, c - x1): v for (r, c), v in ag.cells.items() if r < 0 and v != cu4.U}
    return got_new, ref_new


def main():
    t0 = cu0_tape.encode(0, 0, 2, 2, ["T020", "T000", "T000", "T000"])
    x0 = cu0_tape.decode(cu4.read_physical_tape(t0))[0]
    g0, r0 = run_growth(x0)
    assert len(g0) > 0 and g0 == r0, f"AGAP-0 mismatch: {g0} != {r0}"
    print(f"AGAP-0 x1={x0} -> {len(g0)} new cells grown == drive_arm cell-for-cell  ok")

    t1 = cu0_tape.encode(2, 0, 2, 2, ["T020", "T000", "T000", "T000"])
    x1 = cu0_tape.decode(cu4.read_physical_tape(t1))[0]
    g1, r1 = run_growth(x1)
    assert x1 == 2 and g1 == r1, f"AGAP-1 mismatch at x1={x1}: {g1} != {r1}"
    print(f"AGAP-1 x1={x1} -> {len(g1)} new cells grown at shifted x1 == drive_arm  ok")

    g_sev, _ = run_growth(x0, sever_wire=True)
    assert g_sev == {}, f"AGAP-2 severed wire grew {g_sev}"
    print("AGAP-2 severed wire -> 0 new cells grown  ok")
    print("GATE ARM-GROWTH-AT-POS: PASS (3 of 3)")


if __name__ == "__main__":
    main()
