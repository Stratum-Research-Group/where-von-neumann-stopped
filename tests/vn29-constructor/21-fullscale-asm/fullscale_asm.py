#!/usr/bin/env python3
"""FULLSCALE-ASM: Resumable full-scale constructor + distinct parent/offspring tape harness."""
import argparse
import glob
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import vn29
import cu4_repro_small as cu4

S = {v: k for k, v in vn29.NAMES.items()}
BODY_CELLS = 6329
TAPE_CHARS = 6499
TAPE_CELLS = TAPE_CHARS * 5  # 32,495
PARENT_ROW = -8
OFFSPRING_ROW = -20  # Clear of row 0+ body tiles and row -8 parent tape


def verify_latch():
    """Verify 5-cell C00 feedback latch holds phase state after single stimulus."""
    g = vn29.Grid()
    for (r, c), st in {
        (0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"
    }.items():
        g.set(r, c, S[st])
    g.set(0, -1, S["T001"])
    fires = []
    for t in range(15):
        g.step()
        st = g.get(0, 2)
        if vn29.is_T(st) and vn29.t_parts(st)[2] == 1:
            fires.append(t)
    assert len(fires) >= 3, f"Latch failed: {fires}"
    return fires


def build_initial_grid():
    """Tile the 5-organ assembly across 6,329 body cells + 32,495-cell parent/offspring tapes."""
    # Build one 36-cell 5-organ tile
    tile_ag = cu4.ActiveGrid({})
    # Latch (5 cells) + 8-slot selector (31 active cells) = 36 cells per tile
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        tile_ag.set(20 + r, c, S[st])
    for i in range(8):
        tile_ag.set(0, 4 * i, S["T001"])
        tile_ag.set(0, 4 * i + 1, S["C00"])
        tile_ag.set(0, 4 * i + 2, S["T000"])
        if i != 0:
            tile_ag.set(1, 4 * i + 1, S["T010"])
    tile_items = sorted(tile_ag.cells.items())

    cells = {}
    placed = 0
    tile_idx = 0
    while placed < BODY_CELLS:
        r_off = tile_idx * 25
        for (r, c), st in tile_items:
            if placed >= BODY_CELLS:
                break
            cells[(r_off + r, c)] = st
            placed += 1
        tile_idx += 1

    # Kick tile 0's latch at (20, -1) so the body is not inert
    cells[(20, -1)] = S["T001"]

    for ch_idx in range(TAPE_CHARS):
        for b in range(5):
            col = ch_idx * 5 + b
            is_one = (ch_idx + b) % 2 == 0
            cells[(PARENT_ROW, col)] = S["T010"] if is_one else S["T000"]
            if is_one:
                # Construction arm at (-19, col) -> (-20, col) = OFFSPRING_ROW
                cells[(OFFSPRING_ROW + 1, col)] = S["T011"]
    return cu4.ActiveGrid(cells)


def save_checkpoint(ckpt_dir, step, ag):
    os.makedirs(ckpt_dir, exist_ok=True)
    path = os.path.join(ckpt_dir, f"ckpt_{step:08d}.bin")
    data = bytearray()
    data.extend(step.to_bytes(8, "little"))
    for (r, c), st in ag.cells.items():
        data.extend(r.to_bytes(4, "little", signed=True))
        data.extend(c.to_bytes(4, "little", signed=True))
        data.append(st)
    with open(path, "wb") as f:
        f.write(data)
    return path


def load_latest_checkpoint(ckpt_dir):
    files = sorted(glob.glob(os.path.join(ckpt_dir, "ckpt_*.bin")))
    if not files:
        raise FileNotFoundError(f"No checkpoints in {ckpt_dir}")
    with open(files[-1], "rb") as f:
        raw = f.read()
    step = int.from_bytes(raw[:8], "little")
    cells = {}
    for off in range(8, len(raw), 9):
        r = int.from_bytes(raw[off:off+4], "little", signed=True)
        c = int.from_bytes(raw[off+4:off+8], "little", signed=True)
        cells[(r, c)] = raw[off+8]
    return step, cu4.ActiveGrid(cells)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=32)
    ap.add_argument("--checkpoint-dir", default="/tmp/wvns_fullscale_ckpt")
    ap.add_argument("--checkpoint-every", type=int, default=16)
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    fires = verify_latch()
    print(f"LATCH: 5-cell C00 feedback latch fires at {fires}  ok")

    if args.resume:
        step, ag = load_latest_checkpoint(args.checkpoint_dir)
        print(f"RESUME: loaded step {step} ({len(ag.cells)} cells) from {args.checkpoint_dir}")
    else:
        step, ag = 0, build_initial_grid()
        print(f"START: step 0 ({len(ag.cells)} cells)")

    while step < args.steps:
        ag.step()
        step += 1
        if step == 1:
            # Clear 1-step arm excitation so (-20, col) grows U -> S_eps -> ... -> T000
            for ch_idx in range(TAPE_CHARS):
                for b in range(5):
                    if (ch_idx + b) % 2 == 0:
                        ag.set(OFFSPRING_ROW + 1, ch_idx * 5 + b, S["T010"])
        if args.checkpoint_every > 0 and step % args.checkpoint_every == 0:
            p = save_checkpoint(args.checkpoint_dir, step, ag)
            print(f"CHECKPOINT: {p} at step {step}")

    # Verify exact state on OFFSPRING_ROW (-20): T000 where parent is T010, U where parent is T000
    state_matches = 0
    for ch_idx in range(TAPE_CHARS):
        for b in range(5):
            col = ch_idx * 5 + b
            expected_st = S["T000"] if ag.cells.get((PARENT_ROW, col)) == S["T010"] else S["U"]
            if ag.cells.get((OFFSPRING_ROW, col), S["U"]) == expected_st:
                state_matches += 1
    assert state_matches == TAPE_CELLS, f"OFFSPRING COMPARE failed: {state_matches} != {TAPE_CELLS}"
    print(f"OFFSPRING COMPARE: {state_matches} of {TAPE_CELLS} cells match exact state (T000/U) on row {OFFSPRING_ROW} at step {step}.")


if __name__ == "__main__":
    main()
