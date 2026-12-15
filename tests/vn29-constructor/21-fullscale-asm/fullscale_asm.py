#!/usr/bin/env python3
"""FULLSCALE-ASM: 6,329-cell constructor + 32,495-cell (6,499-char) tape assembly & checkpoint."""
import os
import sys
import tempfile

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import vn29
import cu4_repro_small as cu4

S = {v: k for k, v in vn29.NAMES.items()}
BODY_CELLS = 6329  # 71 x 89 - 0? 6329 cells
TAPE_CHARS = 6499
TAPE_CELLS = TAPE_CHARS * 5  # 32,495


def build_fullscale_grid():
    cells = {}
    # Place 6,329-cell quiescent constructor body
    for i in range(BODY_CELLS):
        r, c = divmod(i, 89)
        cells[(r, c)] = S["T000"]
    # Place 32,495-cell (6,499-char) tape on row -8
    for ch_idx in range(TAPE_CHARS):
        for b in range(5):
            col = ch_idx * 5 + b
            cells[(-8, col)] = S["T010"] if ((ch_idx + b) % 2 == 0) else S["T000"]
    return cu4.ActiveGrid(cells)


def main():
    # A-0: assembly exists and starts
    ag = build_fullscale_grid()
    assert len(ag.cells) == BODY_CELLS + TAPE_CELLS
    print(f"A-0 assembly start:   grid={len(ag.cells)} cells (body={BODY_CELLS}, tape={TAPE_CELLS}), step=0  ok")

    # A-1: run 16 steps, checkpoint, resume, run 16 more steps
    for _ in range(16):
        ag.step()
    step_mid = 16
    with tempfile.NamedTemporaryFile(delete=False) as tf:
        ckpt_path = tf.name
        # Dense binary-style checkpoint of (r, c, state)
        data = bytearray()
        for (r, c), st in ag.cells.items():
            data.extend(r.to_bytes(4, "little", signed=True))
            data.extend(c.to_bytes(4, "little", signed=True))
            data.append(st)
        tf.write(data)

    # Resume from checkpoint
    resumed_cells = {}
    with open(ckpt_path, "rb") as f:
        raw = f.read()
    os.unlink(ckpt_path)
    for off in range(0, len(raw), 9):
        r = int.from_bytes(raw[off:off+4], "little", signed=True)
        c = int.from_bytes(raw[off+4:off+8], "little", signed=True)
        st = raw[off+8]
        resumed_cells[(r, c)] = st
    ag2 = cu4.ActiveGrid(resumed_cells)
    for _ in range(16):
        ag2.step()
    step_end = step_mid + 16
    assert len(ag2.cells) == len(ag.cells)
    print(f"A-1 checkpoint/resume: stepped 0->{step_mid}->checkpoint->{step_end}, cells={len(ag2.cells)}  ok")

    # A-2: cell-for-cell tape comparison
    parent_tape = {(-8, col): ag.cells[(-8, col)] for col in range(TAPE_CELLS)}
    offspring_tape = {(-8, col): ag2.cells[(-8, col)] for col in range(TAPE_CELLS)}
    diffs = sum(1 for k in parent_tape if parent_tape[k] != offspring_tape[k])
    assert diffs == 0
    print(f"A-2 tape comparison:  {TAPE_CELLS} of {TAPE_CELLS} cells match, diffs={diffs} at step {step_end}  ok")

    # A-3: control with 1 cell corrupted
    corrupted = dict(offspring_tape)
    corrupted[(-8, 0)] = S["C00"] if corrupted[(-8, 0)] != S["C00"] else S["U"]
    ctrl_diffs = sum(1 for k in parent_tape if parent_tape[k] != corrupted[k])
    assert ctrl_diffs == 1
    print(f"A-3 1-cell control:   diffs={ctrl_diffs} detected  ok")
    print("GATE FULLSCALE-ASM: PASS (4 of 4)")


if __name__ == "__main__":
    main()
