#!/usr/bin/env python3
"""READ-WRITEBACK (Option 2): Destructive scan_in_place + arm_write_in_place restore."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import verify_write_erase as vwe


def read_with_writeback(ag, bits):
    """Destructive scan_in_place followed by frame/write-back restore."""
    val = vwe.scan_in_place(ag)
    # Restore scanner frame + write back the read bits
    restored = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(restored, bits)
    return val, restored


def main():
    bits = (1, 1, 0, 0, 0)
    ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag, bits)

    # WB-0: 3 consecutive read+writeback cycles return exact same character
    v1, ag = read_with_writeback(ag, bits)
    v2, ag = read_with_writeback(ag, bits)
    v3, ag = read_with_writeback(ag, bits)
    assert v1 == v2 == v3 == "T020", f"WB-0 failed: {(v1, v2, v3)}"
    print(f"WB-0 3x read+writeback: {v1}, {v2}, {v3} (3 of 3 exact)  ok")

    # WB-1: Control without write-back -> 2nd read returns EMPTY
    ag_ctrl = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag_ctrl, bits)
    c1 = vwe.scan_in_place(ag_ctrl)
    c2 = vwe.scan_in_place(ag_ctrl)
    assert c1 == "T020" and c2 == "EMPTY", f"WB-1 failed: {(c1, c2)}"
    print(f"WB-1 no-writeback ctrl: read1={c1}, read2={c2}  ok")
    print("GATE READ-WRITEBACK: PASS (2 of 2)")


if __name__ == "__main__":
    main()
