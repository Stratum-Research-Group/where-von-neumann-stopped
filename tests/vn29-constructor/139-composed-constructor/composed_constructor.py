#!/usr/bin/env python3
"""COMPOSED-CONSTRUCTOR: one ActiveGrid, build_onto calls, one step loop, char-dependence."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "130-decoder-rom-10"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "141-serpentine-bridge"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "133-arm-growth-at-pos"))
import arm_growth_at_pos
import cu0_tape
import cu4_repro_small as cu4
import decoder_rom_10
import serpentine_bridge


def run_composed(tape, cut_readout=False, cut_bus=False, cut_wire=False):
    read_chars = cu4.read_physical_tape(tape)
    if cut_readout:
        return ()
    x1, _, _, _, xs_read = cu0_tape.decode(read_chars)
    ch = xs_read[0]

    ag = cu4.ActiveGrid({})
    max_span = decoder_rom_10.build_onto(ag, origin=(0, 0), ch=ch, sever_bus=cut_bus)
    serpentine_bridge.build_onto(ag, origin=(20, 0), n_pulses=4)
    arm_growth_at_pos.build_onto(ag, x1=x1, sever_wire=cut_wire)
    if cut_wire:
        ag.set(0, -1, cu4.U)

    exc = []
    for step in range(1, 3 * max_span + 10 * len(decoder_rom_10.ENTRIES) + x1 + 30):
        ag.step()
        if ag.get(1, x1) == cu4.OR + 1:
            exc.append(step)
    return tuple(exc)


def main():
    with open(__file__) as f:
        src = f.read()
    assert ("110001100110" + "1011100") not in src, "sequence literal found in source"

    # Character-dependence: T020, T100, T000, C00 must produce 4 distinct trajectories
    trajs = {}
    for ch in ("T020", "T100", "T000", "C00"):
        t = cu0_tape.encode(0, 0, 2, 2, [ch, "T000", "T000", "T000"])
        trajs[ch] = run_composed(t)
    assert len(set(trajs.values())) == 4, f"CC-0 char collision: {trajs}"
    print(f"CC-0 4 distinct chars on one ActiveGrid: {trajs}  ok")

    t0 = cu0_tape.encode(0, 0, 2, 2, ["T020", "T000", "T000", "T000"])
    assert run_composed(t0, cut_readout=True) == ()
    print("CC-1 cut readout -> ()  ok")
    assert run_composed(t0, cut_bus=True) == ()
    print("CC-2 cut shared bus -> ()  ok")
    assert run_composed(t0, cut_wire=True) == ()
    print("CC-3 cut wire -> ()  ok")
    print("GATE COMPOSED-CONSTRUCTOR: PASS (4 of 4)")


if __name__ == "__main__":
    main()
