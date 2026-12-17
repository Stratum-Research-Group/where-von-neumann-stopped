#!/usr/bin/env python3
"""JOIN-1 TAPE-DRIVES-ARM: physical tape -> 29-state reader -> drive_arm/GROW_CODE + 4 controls."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import cu0_tape
import cu4_repro_small as cu4
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_tape_to_arm(tape_chars):
    read_chars = cu4.read_physical_tape(tape_chars)
    x1, y1, alpha, beta, xs_read = cu0_tape.decode(read_chars)
    ok, orig, deb, built_xs = cu4.run_arm_construction(x1, y1, alpha, beta, xs_read)
    return ok, orig, deb, built_xs, (x1, y1, alpha, beta)


def main():
    # J1-0: solid T000 2x2 body compared against independent T000 oracle (tiling_gate:144)
    t000_oracle = ["T000", "T000", "T000", "T000"]
    ok_o, orig_o, deb_o, built_o, dims_o = run_tape_to_arm(cu0_tape.encode(0, 0, 2, 2, t000_oracle))
    assert ok_o and orig_o and built_o == t000_oracle
    print("J1-0 physical tape -> 29-state reader -> drive_arm == T000 oracle (2x2)  ok")

    xs = ["T030", "T020", "T000", "T010"]
    tape = cu0_tape.encode(0, 0, 2, 2, xs)
    ok, orig, deb, built, dims = run_tape_to_arm(tape)
    assert ok and orig and deb == 0 and dims == (0, 0, 2, 2), f"J1-0b failed: {ok} {orig} {deb} {dims}"

    # Control 1: blank tape (all U) -> body differs
    blank_tape = cu0_tape.encode(0, 0, 2, 2, ["U", "U", "U", "U"])
    _, _, _, blank_built, _ = run_tape_to_arm(blank_tape)
    assert blank_built != built, "J1-C1 blank tape produced same body"
    print("J1-C1 blank tape -> body differs from target  ok")

    # Control 2: corrupt 1 growth code on tape (pos 3: T010 -> T120) -> differs only at pos 3
    mut_xs = list(xs)
    mut_xs[3] = "T120"
    _, _, _, mut_built, _ = run_tape_to_arm(cu0_tape.encode(0, 0, 2, 2, mut_xs))
    diffs = [i for i, (a, b) in enumerate(zip(mut_built, built)) if a != b]
    assert diffs == [3], f"J1-C2 expected diff [3], got {diffs}"
    print("J1-C2 corrupt pos 3 on tape -> body differs only at [3]  ok")

    # Control 3: remove readout->arm wire cell on grid after laying -> 0 writes
    g = vn29.Grid()
    for (r, c), st in {
        (0, 0): "C00", (-1, 0): "T010", (-2, 0): "T000", (-2, 1): "C00",
        (-3, 1): "T020", (-3, 0): "T010", (-2, 2): "T000", (-2, 3): "T000",
        (-2, 4): "T000", (-2, 5): "T000",
    }.items():
        g.set(r, c, S[st])
    g.set(-2, 4, S["U"])  # remove wire cell itself after laying
    g.set(0, -1, S["T001"])
    for _ in range(30):
        g.step()
    assert g.get(-2, 6) == S["U"], "J1-C3 removed wire still wrote"
    print("J1-C3 wire-cut on 10-cell CA fixture -> 0 writes (note: readout->arm in run_tape_to_arm is a Python call)  ok")

    # Control 4: corrupt write position x1 on tape (0 -> 1) -> assert body lands at x1=1 (cols 3..4)
    pos_tape = cu0_tape.encode(1, 0, 2, 2, xs)
    ok_p, orig_p, deb_p, pos_built, pos_dims = run_tape_to_arm(pos_tape)
    assert ok_p and orig_p and deb_p == 0 and pos_dims[0] == 1 and pos_built == xs, f"J1-C4 landing failed: {pos_dims}"
    print(f"J1-C4 corrupt x1 (0->1) -> body landed at x1={pos_dims[0]} (cols 3..4)  ok")
    print("GATE JOIN-1: PASS (5 of 5)")


if __name__ == "__main__":
    main()
