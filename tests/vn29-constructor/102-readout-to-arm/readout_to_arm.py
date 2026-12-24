#!/usr/bin/env python3
"""READOUT-TO-ARM: 1 root pulse -> readout drives arm O_PORT to grow/write target cell."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_readout_to_arm(tape_bit, sever_arm_wire=False):
    g = vn29.Grid()
    # Bus + quiescent 5-cell latch at col 0
    g.set(0, 0, S["C00"])
    g.set(-1, 0, S["T010"])
    g.set(-2, 0, S["T000"])
    g.set(-2, 1, S["C00"])
    g.set(-3, 1, S["T020"])
    g.set(-3, 0, S["T010"])
    g.set(-2, 2, S["T000"])

    # Tape bit at (-2, 3): T000 if 1 else U
    if tape_bit:
        g.set(-2, 3, S["T000"])

    # Wire from readout (-2, 3) -> (-2, 4) -> arm O_PORT (-2, 5) -> target (-2, 6)=U
    if not sever_arm_wire:
        g.set(-2, 4, S["T000"])
    g.set(-2, 5, S["T000"])  # arm O_PORT

    assert all(v != S["T001"] for v in g.cells.values()), "planted T001 found"
    g.set(0, -1, S["T001"])  # single root pulse

    wrote_step = None
    for step in range(1, 30):
        g.step()
        if g.get(-2, 6) != S["U"] and wrote_step is None:
            wrote_step = step
    return wrote_step, vn29.NAMES[g.get(-2, 6)]


def main():
    s0, st0 = run_readout_to_arm(tape_bit=1)
    assert s0 is not None and st0 != "U", f"RTA-0 failed: step={s0}, state={st0}"
    print(f"RTA-0 tape=1 -> readout drove arm target (-2,6): U->{st0} at step {s0}  ok")

    s1, st1 = run_readout_to_arm(tape_bit=0)
    assert s1 is None and st1 == "U", f"RTA-1 tape=0 wrote: step={s1}, state={st1}"
    print(f"RTA-1 tape=0 -> arm target (-2,6)={st1}  ok")

    s2, st2 = run_readout_to_arm(tape_bit=1, sever_arm_wire=True)
    assert s2 is None and st2 == "U", f"RTA-2 severed wire wrote: step={s2}, state={st2}"
    print(f"RTA-2 severed readout->arm wire -> arm target (-2,6)={st2}  ok")
    print("GATE READOUT-TO-ARM: PASS (3 of 3)")


if __name__ == "__main__":
    main()
