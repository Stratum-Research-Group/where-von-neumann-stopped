#!/usr/bin/env python3
"""SEQUENCER-4PHASE: 4-latch ring (READ -> ERASE -> WRITE -> ADVANCE -> READ) with clear-cut break."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
PHASES = ["READ", "ERASE", "WRITE", "ADVANCE"]
LATCH_ROWS = [0, 4, 8, 12]


def run_4latch_ring(cut_clear_read=False, cycles=2):
    """Run 4 2x2 latches in a ring; phase k+1 clears phase k. If cut_clear_read, READ repeats."""
    g = vn29.Grid()
    for r0 in LATCH_ROWS:
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010"}.items():
            g.set(r0 + dr, dc, S[st])

    seq = []
    for cyc in range(cycles):
        for k, name in enumerate(PHASES):
            r0 = LATCH_ROWS[k]
            # Set phase k latch to HOLD (6-step drive)
            for _ in range(6):
                g.set(r0, -1, S["T001"])
                g.step()
            g.set(r0, -1, S["U"])
            g.step()
            # Record any phase whose latch is currently HOLD
            for j, jname in enumerate(PHASES):
                rj = LATCH_ROWS[j]
                if g.get(rj, 1) == S["C11"]:
                    seq.append(jname)
            # Phase k clears previous phase (k-1) % 4 via clocked T101 (unless cut_clear_read)
            prev_k = (k - 1) % 4
            if not (cut_clear_read and prev_k == 0):
                rp = LATCH_ROWS[prev_k]
                for _ in range(7):
                    g.set(rp, -1, S["T101"])
                    g.step()
                g.set(rp, -1, S["U"])
                for _ in range(5):
                    g.step()
    return seq


def main():
    seq_ok = run_4latch_ring(cut_clear_read=False, cycles=2)
    # Each step sees the newly set phase (plus previous until cleared), ending with 2 full cycles
    assert seq_ok[0] == "READ" and "ERASE" in seq_ok and "WRITE" in seq_ok and "ADVANCE" in seq_ok
    assert seq_ok.count("READ") >= 2, f"SEQ4-0 did not repeat READ: {seq_ok}"
    print(f"SEQ4-0 4-latch ring (2 cycles): {len(seq_ok)} events, READ count={seq_ok.count('READ')}  ok")

    seq_brk = run_4latch_ring(cut_clear_read=True, cycles=2)
    # With READ's clear cut, READ stays HOLD and repeats on every subsequent phase
    assert seq_brk.count("READ") > seq_ok.count("READ"), f"SEQ4-1 break failed: {seq_brk}"
    print(f"SEQ4-1 cut clear(READ): READ repeats {seq_brk.count('READ')} times (vs {seq_ok.count('READ')})  ok")
    print("GATE SEQUENCER-4PHASE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
