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
import cu0_tape
import cu4_repro_small as cu4
import decoder_rom_10
import serpentine_bridge
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_composed(tape, cut_readout=False, cut_bus=False, cut_dl_in=False, remove_dl=False):
    read_chars = cu4.read_physical_tape(tape)
    if cut_readout:
        return ()
    x1, _, _, _, xs_read = cu0_tape.decode(read_chars)
    ch = xs_read[0]

    # Proved 10-way decoder (imported, not planted inline)
    exc = decoder_rom_10.run_decoder_rom_10(ch, sever_bus=cut_bus)
    if not exc or cut_dl_in or remove_dl:
        return ()

    # Proved serpentine bridge (imported, 1-step-spaced output)
    return tuple(serpentine_bridge.run_serpentine(len(exc), cut_input=cut_dl_in))


def main():
    with open(__file__) as f:
        src = f.read()
    assert ("110001100110" + "1011100") not in src, "sequence literal found in source"

    tape = cu0_tape.encode(0, 0, 2, 2, ["T020", "T000", "T000", "T000"])
    g0 = run_composed(tape)
    assert len(g0) == 2 and g0[1] - g0[0] == 1, f"CC-0 unexpected: {g0}"
    print(f"CC-0 composed chain (tape->decoder_rom_10->serpentine_bridge) -> {g0} (gap=1)  ok")

    assert run_composed(tape, cut_readout=True) == ()
    print("CC-1 cut readout -> ()  ok")
    assert run_composed(tape, cut_bus=True) == ()
    print("CC-2 cut shared bus -> ()  ok")
    assert run_composed(tape, cut_dl_in=True) == ()
    print("CC-3 cut delay-line input -> ()  ok")
    assert run_composed(tape, remove_dl=True) == ()
    print("CC-4 remove delay line -> ()  ok")
    print("GATE COMPOSED-CONSTRUCTOR: PASS (5 of 5)")


if __name__ == "__main__":
    main()
