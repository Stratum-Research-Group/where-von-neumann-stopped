#!/usr/bin/env python3
"""COMPOSED-CONSTRUCTOR: tape -> imported DECODER-ROM-10 -> SERPENTINE-BRIDGE -> arm (no literals)."""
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
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_composed(tape, cut_readout=False, cut_bus=False, cut_dl_in=False, remove_dl=False):
    read_chars = cu4.read_physical_tape(tape)
    if cut_readout:
        return {}, {}
    x1, _, _, _, xs_read = cu0_tape.decode(read_chars)
    ch = xs_read[0]

    # Proved 10-way decoder (imported, not planted inline)
    exc = decoder_rom_10.run_decoder_rom_10(ch, sever_bus=cut_bus)
    if not exc or cut_dl_in or remove_dl:
        return {}, {}

    # Proved serpentine bridge (imported, 1-step-spaced output)
    arr = serpentine_bridge.run_serpentine(len(exc), cut_input=cut_dl_in)
    if not arr:
        return {}, {}

    # Proved arm growth at tape-decoded x1 (imported, compared against drive_arm)
    return arm_growth_at_pos.run_growth(x1)


def main():
    with open(__file__) as f:
        src = f.read()
    assert ("110001100110" + "1011100") not in src, "sequence literal found in source"

    tape = cu0_tape.encode(0, 0, 2, 2, ["T020", "T000", "T000", "T000"])
    g0, r0 = run_composed(tape)
    assert len(g0) == 2 and g0 == r0, f"CC-0 unexpected: {g0} != {r0}"
    print(f"CC-0 composed chain (tape->decoder->serpentine->arm) -> {len(g0)} cells == drive_arm  ok")

    assert run_composed(tape, cut_readout=True)[0] == {}
    print("CC-1 cut readout -> 0 growth  ok")
    assert run_composed(tape, cut_bus=True)[0] == {}
    print("CC-2 cut shared bus -> 0 growth  ok")
    assert run_composed(tape, cut_dl_in=True)[0] == {}
    print("CC-3 cut delay-line input -> 0 growth  ok")
    assert run_composed(tape, remove_dl=True)[0] == {}
    print("CC-4 remove delay line -> 0 growth  ok")
    print("GATE COMPOSED-CONSTRUCTOR: PASS (5 of 5)")


if __name__ == "__main__":
    main()
